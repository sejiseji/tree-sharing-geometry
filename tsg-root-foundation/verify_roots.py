"""Independently inspect saved mesh buffers. Layout supplies indices only, not positions."""
import bpy,sys,json,struct,hashlib,math,copy
from pathlib import Path
from mathutils import Vector as V
out=Path(sys.argv[sys.argv.index('--')+1])
root=next(o for o in bpy.context.scene.objects if o.get('role')=='root')
wood=next(o for o in bpy.context.scene.objects if o.get('role')=='wood')
leaf=next(o for o in bpy.context.scene.objects if o.get('role')=='leaves')
def canonical(o):
 m=o.data
 return (b''.join(struct.pack('<3f',*v.co) for v in m.vertices)+b''.join(struct.pack('<I',p.loop_total)+struct.pack('<'+'I'*p.loop_total,*p.vertices) for p in m.polygons)+b''.join(struct.pack('<BB',p.material_index,p.use_smooth) for p in m.polygons)+(b''.join(struct.pack('<4f',*c.color) for c in m.color_attributes['CanopyColor'].data) if 'CanopyColor' in m.color_attributes else b''))
def sha(o):return hashlib.sha256(canonical(o)).hexdigest()
vertices=[root.matrix_world@v.co for v in root.data.vertices]
faces=[tuple(p.vertices) for p in root.data.polygons]
layout=json.loads(root['layout']);old=json.loads(wood['layout'])
def oldring(oid):
 _,_,lev,f,n,k=old[oid];i=0 if oid==0 else n-1
 return [wood.matrix_world@wood.data.vertices[f+i*k+j].co for j in range(k)]
def avg(v):return sum(v,V())/len(v)
def verify(vs,fs,records):
 if not all(all(math.isfinite(x) for x in v) for v in vs):raise ValueError("nonfinite")
 rings=[];rad=[];start=0;f0=0;external=set();errors=[];max_root_surface=-100;largest_rise=0
 for i,r in enumerate(records):
  p=r['parent'];slot=r['slot'];n=r['rings'];k=r['sides'];f=r['first'];fc=r['face_count'];oid=r.get('old_seam')
  if r['id']!=i or f!=start or r['face_first']!=f0 or n<2 or k<3 or fc!=(n-1)*k+2:raise ValueError("layout")
  end=f+n*k
  if end>len(vs) or f0+fc>len(fs):raise ValueError("coverage")
  for row in fs[f0:f0+fc]:
   if any(j<f or j>=end for j in row):raise ValueError("cross organ")
  rr=[vs[f+j*k:f+(j+1)*k] for j in range(n)]
  cc=[avg(ring) for ring in rr]
  rho=[sum((v-c).length for v in ring)/k for c,ring in zip(cc,rr)]
  if min(rho)<=0:raise ValueError("zero width")
  if any((a-b).length<1e-6 for a,b in zip(cc,cc[1:])):raise ValueError("zero path")
  largest_rise=max(largest_rise,max(b-a for a,b in zip(rho,rho[1:])))
  if any(b>a+max(2e-6,.012*a) for a,b in zip(rho,rho[1:])):raise ValueError("radius grows")
  if p==-1:
   if oid is None or not 0<=oid<=8 or oid in external:raise ValueError("external seam")
   external.add(oid)
   exact=sorted(tuple(x) for x in rr[0])==sorted(tuple(x) for x in oldring(oid))
   if not exact:raise ValueError("old ring seam mismatch")
  else:
   if oid is not None or not 0<=p<i or not 0<=slot<len(rings[p]):raise ValueError("parent order or slot")
   err=(cc[0]-rings[p][slot]).length;errors.append(err)
   if err>2e-6:raise ValueError("detached socket")
   if rho[0]>rad[p][slot]+2e-6:raise ValueError("child root wider")
  if oid!=0:
   max_root_surface=max(max_root_surface,max(v.z for ring in rr for v in ring))
  rings.append(cc);rad.append(rho);start=end;f0+=fc
 if start!=len(vs) or f0!=len(fs) or external!=set(range(9)):raise ValueError("incomplete")
 return dict(organs=len(records),seams=len(external),socket_count=len(errors),max_socket_gap_m=max(errors),max_nonstock_z_m=max_root_surface,
             max_measured_radius_rise_m=largest_rise,minimum_z_m=min(v.z for v in vs),max_horizontal_radius_m=max(math.hypot(v.x,v.y) for v in vs),
             descending_count=sum(r['kind']=='descending' for r in records),descending_from_lateral=sum(r['kind']=='descending' and records[r['parent']]['kind']!='stock' for r in records))
report=verify(vertices,faces,layout)
tests={}
# Geometry does not inherit validity from projected overlap or metadata.
for name in ('detached','wrong_parent','old_seam_shift','cross_organ'):
 v=list(vertices);f=list(faces);r=copy.deepcopy(layout)
 if name=='detached':
  t=next(x for x in r if x['kind']=='descending');start=t['first'];end=start+t['rings']*t['sides']
  for j in range(start,end):v[j]=v[j]+V((0,.4,0))
 elif name=='wrong_parent':
  t=next(x for x in r if x['kind']=='descending');t['parent']=t['id']
 elif name=='old_seam_shift':
  v[0]=v[0]+V((.01,0,0))
 else:
  t=r[1];j=t['face_first'];row=list(f[j]);row[0]=0;f[j]=tuple(row)
 try:verify(v,f,r)
 except ValueError as e:tests[name]=str(e)
 else:raise RuntimeError('negative case survived: '+name)
report.update(root_sha=sha(root),old_wood_sha=sha(wood),old_leaf_sha=sha(leaf),negative_cases=tests)
out.with_suffix('.bin').write_bytes(canonical(root))
out.with_suffix('.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
