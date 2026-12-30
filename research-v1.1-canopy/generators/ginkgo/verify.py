"""Independent schema/deformation and density audit, no Blender required."""
import json,math,collections,statistics
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/'model.json').read_text())
assert d['species']=='ginkgo'
w=d['wood'];n=len(w['vertices']);assert len(w['colors'])==n
assert all(len(f)>=3 and 0<=min(f)<=max(f)<n for f in w['faces'])
def check(rs):
 ids=set();groups=set()
 for a in rs:
  assert a['id'] not in ids;ids.add(a['id']);groups.add(a['group'])
  assert len(a['verts'])==18 and len(a['lod_verts'])==14
  assert all(math.isfinite(x) for v in a['verts'] for x in v)
  assert len(a['color'])==4 and all(0<=x<=1 for x in a['color'])
  for v,f in [('verts','faces'),('lod_verts','lod_faces')]:
   assert all(len(q)>=3 and 0<=min(q)<=max(q)<len(a[v]) for q in a[f])
 assert ids==set(range(len(rs)));return groups
assert check(d['base'])==check(d['authored'])==set(range(65))
mx=0.;fixed=0;changed=0
for a,b in zip(d['base'],d['authored']):
 assert all(a[k]==b[k] for k in ('id','group','tip','faces','color','lod_faces'))
 for va,vb in ((a['verts'],b['verts']),(a['lod_verts'],b['lod_verts'])):
  delta=[y-x for x,y in zip(va[0],vb[0])]
  mx=max(mx,max(abs(y-x-t) for vx,vy in zip(va,vb) for x,y,t in zip(vx,vy,delta)))
 if a['tip']:
  assert a['verts']==b['verts'] and a['lod_verts']==b['lod_verts'];fixed+=1
 if a['verts']!=b['verts']:changed+=1
assert mx<2e-6
def occ(rs):
 c=collections.Counter()
 for a in rs:
  centroid=[sum(v[i] for v in a['verts'])/len(a['verts']) for i in range(3)]
  c[tuple(math.floor(v/.22) for v in centroid)]+=1
 return {'occupied_voxels':len(c),'leaves_per_occupied_mean':statistics.mean(c.values()),'dense_8plus_voxels':sum(x>=8 for x in c.values()),'max_leaves':max(c.values())}
info={'leaves':len(d['base']),'tip_unchanged':fixed,'relocated':changed,'groups':65,'max_translation_roundoff_m':mx,'wood_verts':n,'wood_faces':len(w['faces']),'leaves_full_triangles':len(d['base'])*14,'leaves_lod_triangles':len(d['base'])*10,'base_density':occ(d['base']),'authored_density':occ(d['authored'])}
(p/'verification.json').write_text(json.dumps(info,indent=2))
print(json.dumps(info,indent=2))
