import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent;base=here.parents[1]/'tsg-growth-history';nes=base.parent/'tsg-nes';sys.path.insert(0,str(base.parent/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
C=json.loads((base/'results/catalog.json').read_text());states=json.loads((base/'results/snapshots.json').read_text())['snapshots']
specs=json.loads((nes/'specimens.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sources={};objects={};blocks={};orig_hash={}
for s in specs:
 with bpy.data.libraries.load(str(nes/'results'/f"responsive-{s['id']}"/'shared.blend'),link=False) as (source,dst):dst.objects=list(source.objects)
 for ob in dst.objects:
  role=ob.get('role')
  if role not in ('wood','leaves','root'):continue
  key=(s['id'],'leaf' if role=='leaves' else role);bpy.context.scene.collection.objects.link(ob);ob.location+=V(s['origin']);ob.name=f"tree{s['id']}/{role}"
  objects[key]=ob;data=rows(ob.data);sources[key]=(data,list(ob.data.materials))
  orig_hash[key]=exact_hash(data)
  records=json.loads(ob['layout']);b=[];f0=0
  for rec in records:
   if key[1]=='wood':_,_,_,start,n,k=rec;nf=(n-1)*k+2
   elif key[1]=='root':start,n,k,nf=rec['first'],rec['rings'],rec['sides'],rec['face_count']
   else:_,_,start=rec;n,k,nf=4,15,9
   b.append((start,n,k,f0,nf));f0+=nf
  assert f0==len(data[1]);color_offsets=[0]
  for f in data[1]:color_offsets.append(color_offsets[-1]+len(f))
  blocks[key]=(b,color_offsets)
def payload(o,e):
 if e==0:return None
 key=o['tree'],o['role'];data,_=sources[key];b,color_offsets=blocks[key];start,n,k,f0,nf=b[o['local']]
 v,f,m,s,c=data
 if o['role']=='leaf':
  if e==4:vs=v[start:start+15]
  else:
   pet=(V(v[start])+V(v[start+1]))*.5
   vs=[tuple(pet+(V(p)-pet)*(e/4)) for p in v[start:start+15]]
  return (vs,[tuple(j-start for j in row) for row in f[f0:f0+nf]],m[f0:f0+nf],s[f0:f0+nf],None if c is None else c[color_offsets[f0]:color_offsets[f0+nf]])
 # One ring is a zero-length visible seed, no surface until a second ring exists.
 if e<2:return None
 nside=(e-1)*k+1;nc=nside+1 if e==n else nside
 vs=v[start:start+e*k];fs=[tuple(j-start for j in row) for row in f[f0:f0+nc]]
 ms=m[f0:f0+nc];ss=s[f0:f0+nc];cs=None if c is None else c[color_offsets[f0]:color_offsets[f0+nc]]
 if e<n:
  # Temporary endcap uses the mature endcap's attribute arity, preserving existing side surfaces.
  fs.append(tuple(range((e-1)*k,e*k)));ms=ms+[m[f0+nf-1]];ss=ss+[s[f0+nf-1]]
  if cs is not None:cs=cs+c[color_offsets[f0+nf-1]:color_offsets[f0+nf]]
 assert all(0<=i<len(vs) for row in fs for i in row)
 return vs,fs,ms,ss,cs
by_key={}
for o in C:by_key.setdefault((o['tree'],o['role']),[]).append(o)
cache={};prior=[-1]*len(C);metrics=[]
def assemble(stage):
 changed=0
 for o in C:
  i=o['id'];e=stage[i]
  if prior[i]!=e:
   cache[i]=payload(o,e);prior[i]=e;changed+=1
 # Independent direct materialization from immutable source for each visible organ.
 assert all(cache[o['id']]==payload(o,stage[o['id']]) for o in C)
 result={}
 for key,os in by_key.items():
  data,mats=sources[key];v=[];f=[];m=[];s=[];c=[] if data[4] is not None else None
  for o in os:
   q=cache[o['id']]
   if q is None:continue
   vv,ff,mm,ss,cc=q;off=len(v);v+=vv;f.extend(tuple(j+off for j in row) for row in ff);m+=mm;s+=ss
   if c is not None:c+=cc
  old=objects[key].data;mesh=bpy.data.meshes.new(objects[key].name+' • Growth')
  mesh.from_pydata(v,[],f);mesh.update()
  for mat in mats:mesh.materials.append(mat)
  mesh.polygons.foreach_set('material_index',m);mesh.polygons.foreach_set('use_smooth',s)
  if c is not None and f:
   attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[x for col in c for x in col]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0
  objects[key].data=mesh
  if old.users==0:bpy.data.meshes.remove(old)
  if all(stage[o['id']]==o['n'] for o in os):
   assert rows(mesh)==data and exact_hash(rows(mesh))==orig_hash[key],key
  result[str(key)]={'vertices':len(v),'faces':len(f)}
 return changed,result

# Export one compact, batched mesh per tree component. Three leaf LODs share baked color semantics.
def material(name,double):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=not double
 n=m.node_tree.nodes;p=next(a for a in n if a.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.91;p.inputs['Specular IOR Level'].default_value=.13
 attr=n.new('ShaderNodeVertexColor');attr.layer_name='CanopyColor';m.node_tree.links.new(attr.outputs['Color'],p.inputs['Base Color'])
 return m
bark=material('TSG Wood',False);fol=material('TSG Foliage',True)
def build(name,v,f,col,mat,transform,smooth=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.materials.append(mat)
 if smooth is not None:mesh.polygons.foreach_set('use_smooth',smooth)
 mesh.update()
 attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[x for cc in col for x in cc]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0
 ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob);ob.matrix_world=transform.copy();return ob
def export_variants(t):
 clones=[]
 for key,ob in objects.items():
  tree,role=key;v,f,m,s,c=rows(ob.data)
  if not f:continue
  if c is None:
   c=[tuple(ob.data.materials[m[i]].diffuse_color) for i,row in enumerate(f) for _ in row]
  mat=fol if role=='leaf' else bark
  name=f'T{tree}_'+({'leaf':'Near','wood':'Wood','root':'Root'}[role])
  clones.append(build(name,v,f,c,mat,ob.matrix_world,s))
  if role!='leaf':continue
  offc=0;vv=[[],[]];ff=[[],[]];cc=[[],[]]
  assert len(v)%15==0 and len(f)%9==0
  for i in range(len(v)//15):
   p=[V(q) for q in v[i*15:i*15+15]]
   ncorner=sum(len(q) for q in f[i*9:i*9+9]);colors=c[offc:offc+ncorner];offc+=ncorner
   color=tuple(sum(q[j] for q in colors)/len(colors) for j in range(4))
   for j,ids in enumerate(([0,1,5,6,7,8,9,10,14],None)):
    if j==0:
     points=[p[k] for k in ids];faces=[(0,1,4,3,2),(2,3,6,5),(3,4,7,6),(5,6,8),(6,7,8)]
    else:
     points=[(p[0]+p[1])*.5,p[10],p[14],p[8]];faces=[(0,1,2),(0,2,3)]
    offset=len(vv[j]);vv[j].extend(tuple(k) for k in points);ff[j].extend(tuple(k+offset for k in row) for row in faces);cc[j].extend([color]*sum(map(len,faces)))
  for j,label in enumerate(('Mid','Far')):
   clones.append(build(f'T{tree}_{label}',vv[j],ff[j],cc[j],fol,ob.matrix_world))
 bpy.ops.object.select_all(action='DESELECT')
 for ob in clones:ob.select_set(True)
 filename=here/'assets'/f'stage-{t}.glb';bpy.ops.export_scene.gltf(filepath=str(filename),export_format='GLB',use_selection=True,export_animations=False)
 for ob in clones:
  mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
  if mesh.users==0:bpy.data.meshes.remove(mesh)
 print('exported stage',t,filename.stat().st_size,flush=True)
for tick in (18,36,52,96,200):
 changed,_=assemble(states[str(tick)]);export_variants(tick)
