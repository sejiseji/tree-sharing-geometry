# Independent inspection of actual saved Blender buffers, not generated coordinates.
import bpy,json,sys,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent.parent
sys.path.insert(0,str(BASE/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
profile=json.loads((HERE/'radial-profile.json').read_text())
def load(path):
 with bpy.data.libraries.load(str(path),link=False) as (a,b):b.objects=list(a.objects)
 return [o for o in b.objects if o.get('role') in ('wood','root','leaves')]
def geom(ob):
 v=[tuple(x.co) for x in ob.data.vertices];rr=json.loads(ob['layout'])
 if ob['role']=='wood':rr=[dict(id=i,parent=p,slot=s,level=l,first=f,rings=n,sides=k,old_seam=None) for i,(p,s,l,f,n,k) in enumerate(rr)]
 result=[]
 for r in rr:
  f,n,k=r['first'],r['rings'],r['sides'];rings=[v[f+j*k:f+(j+1)*k] for j in range(n)]
  centers=[tuple(sum(p[d] for p in ring)/k for d in range(3)) for ring in rings]
  rad=[sum(math.dist(p,c) for p in ring)/k for ring,c in zip(rings,centers)]
  result.append((r,rings,centers,rad))
 return result
def audit(ge,orig,prof,t):
 nseams=0;maxgap=0;maxerror=0;maxcenter=0;nr=0;ns=0;maxrise=0
 for role in ('wood','root'):
  for (r,rs,cs,rad),(o,os,oc,orr),p in zip(ge[role],orig[role],[x for x in prof if x['role']==role]):
   assert r['id']==p['local'] and len(rad)==len(p['base']) and r==o
   for j,b in enumerate(p['base']):
    q=(b+(1024-b)*t//200)/1024
    err=abs(rad[j]-orr[j]*q); maxerror=max(maxerror,err); maxcenter=max(maxcenter,math.dist(cs[j],oc[j]));nr+=1
    assert err<2e-6 and rad[j]>0
   for a,b in zip(rad,rad[1:]):
    assert b<=a+max(2e-6,.012*a);maxrise=max(maxrise,b-a)
   if r['parent']>=0:
    par=ge[role][r['parent']];j=r['slot'];g=math.dist(cs[0],par[2][j]);maxgap=max(maxgap,g);ns+=1
    assert g<2e-6 and rad[0]<=par[3][j]+2e-6, (role,r,g,rad[0],par[3][j])
   elif role=='root':
    w=ge['wood'][r['old_seam']];j=0 if r['old_seam']==0 else -1
    assert sorted(rs[0])==sorted(w[1][j]);nseams+=1
   if role=='root' and r['old_seam']!=0:
    assert max(p[2] for ring in rs for p in ring)<2e-6
 assert nseams==9
 assert maxcenter<2e-6
 return dict(rings=nr,exact_seams=nseams,sockets=ns,max_socket_gap_m=maxgap,max_center_shift_m=maxcenter,max_radius_error_m=maxerror,max_taper_rise_m=maxrise)
sources={};source_rows={}
for tree in profile['trees']:
 i=tree['tree'];obs=load(BASE/'tsg-nes/results'/f'responsive-{i}'/'shared.blend')
 sources[i]={o['role']:geom(o) for o in obs if o['role']!='leaves'}
 source_rows[i]={o['role']:rows(o.data) for o in obs}
report=[]
for t in (0,100,200):
 # Open saved file so object's name matches tree identity, not library auto-suffix.
 bpy.ops.wm.open_mainfile(filepath=str(HERE/f'radial-{t}.blend'))
 for tree in profile['trees']:
  i=tree['tree'];ob={k:bpy.data.objects[f'tree{i}/{k}'] for k in ('wood','root','leaves')}
  ge={k:geom(x) for k,x in ob.items() if k!='leaves'}
  result=audit(ge,sources[i],tree['organs'],t)
  for role,o in ob.items():
   a=rows(o.data); b=source_rows[i][role]
   assert a[1:]==b[1:]
   if role=='leaves' or t==200: assert exact_hash(a)==exact_hash(b) and a==b
  result.update(tree=i,tick=t);report.append(result)
# Explicit invalid seam: common center but mismatched radial coefficients.
r=sources[0]['wood'][0][1][0];c=sources[0]['wood'][0][2][0]
scale=lambda f: sorted(tuple(c[d]+f*(p[d]-c[d]) for d in range(3)) for p in r)
a,b=scale(.5),scale(.75);assert a!=b
gap=max(min(math.dist(p,q) for q in a) for p in b);assert gap>0
# Exhaustive finite integer model check (all bases, all ticks).
for t in range(201):
 vals=[b+(1024-b)*t//200 for b in range(1,1025)]
 assert vals==sorted(vals) and min(vals)>0 and max(vals)==1024
 if t: assert all(b+(1024-b)*(t-1)//200<=v for b,v in enumerate(vals,1))
assert vals==[1024]*1024
out=dict(stage_checks=report,negative_mismatched_seam_gap_m=gap,finite_coefficients_checked=201*1024,maturity='all nine original object meshes exact including leaves and attributes')
(HERE/'audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
