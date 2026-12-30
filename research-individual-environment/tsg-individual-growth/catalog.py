"""Extract ordered immutable organ guides from the actual saved NES-responsive meshes."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;nes=base.parent/'tsg-individual-environment'
specs=json.loads((nes/'specimens.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);catalog=[]
for s in specs:
 i=s['id'];origin=V(s['origin']);offset=len(catalog)
 with bpy.data.libraries.load(str(nes/'results'/f'responsive-{i}'/'shared.blend'),link=False) as (source,dst):dst.objects=list(source.objects)
 wood=next(o for o in dst.objects if o.get('role')=='wood');root=next(o for o in dst.objects if o.get('role')=='root');leaf=next(o for o in dst.objects if o.get('role')=='leaves')
 w=json.loads(wood['layout']);rr=json.loads(root['layout']);ll=json.loads(leaf['layout'])
 wc={};rc={}
 def avg(mesh,start,k):return sum((mesh.vertices[start+j].co for j in range(k)),V())/k
 for j,(parent,slot,level,first,N,K) in enumerate(w):
  p=-1 if parent<0 else wc[parent]
  oid=len(catalog);wc[j]=oid
  centers=[tuple(avg(wood.data,first+i*K,K)+origin) for i in range(N)]
  catalog.append(dict(id=oid,tree=s['id'],role='wood',local=j,parent=p,slot=slot,level=level,n=N,centers=centers))
 for r in rr:
  old=r.get('old_seam');par=r['parent'];parent=rc[par] if par>=0 else wc[old]
  slot=r['slot'] if par>=0 else 0 if old==0 else w[old][4]-1
  oid=len(catalog);rc[r['id']]=oid
  centers=[tuple(avg(root.data,r['first']+j*r['sides'],r['sides'])+origin) for j in range(r['rings'])]
  catalog.append(dict(id=oid,tree=s['id'],role='root',local=r['id'],parent=parent,slot=slot,level=5,n=r['rings'],centers=centers))
 for j,(twig,slot,start) in enumerate(ll):
  oid=len(catalog);cen=avg(leaf.data,start,15);pet=avg(leaf.data,start,2)
  centers=[tuple(pet+(cen-pet)*(k/4)+origin) for k in (1,2,3,4)]
  catalog.append(dict(id=oid,tree=s['id'],role='leaf',local=j,parent=wc[twig],slot=slot,level=6,n=4,centers=centers))
 print('catalog',s['id'],len(catalog)-offset,flush=True)
assert all(x['id']==j and (x['parent']<j) for j,x in enumerate(catalog))
(base/'results/catalog.json').write_text(json.dumps(catalog,separators=(',',':')))
