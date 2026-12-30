import json,math,statistics
from pathlib import Path
P=Path(__file__).resolve().parent
m=json.loads((P/'model.json').read_text());a,b=m['base'],m['authored']
assert m['species']=='cedar' and len(a)==len(b) and len({r['id'] for r in a})==len(a)
w=m['wood'];assert len(w['colors']) in (len(w['faces']),len(w['vertices']))
def valid(v,f):
 assert all(len(p)==3 and all(math.isfinite(x) for x in p) for p in v)
 assert all(len(r)>=3 and len(set(r))==len(r) and all(0<=i<len(v) for i in r) for r in f)
def color(c):assert len(c)==4 and all(0<=x<=1 for x in c)
valid(w['vertices'],w['faces']);[color(c) for c in w['colors']]
def tri(f):return sum(len(r)-2 for r in f)
def centroid(v):return tuple(sum(p[k] for p in v)/len(v) for k in range(3))
counts=[0]*4;max_error=0;shift=0;groups={}
for x,y in zip(a,b):
 assert all(x[k]==y[k] for k in ('id','group','tip','faces','lod_faces','color'))
 color(x['color']);valid(x['verts'],x['faces']);valid(y['verts'],y['faces']);valid(x['lod_verts'],x['lod_faces']);valid(y['lod_verts'],y['lod_faces'])
 assert len(x['verts'])==len(y['verts']) and len(x['lod_verts'])==len(y['lod_verts'])
 d=tuple(y['verts'][0][k]-x['verts'][0][k] for k in range(3));s=math.sqrt(sum(r*r for r in d))
 for key in ('verts','lod_verts'):
  err=max(abs(q[k]-p[k]-d[k]) for p,q in zip(x[key],y[key]) for k in range(3))
  max_error=max(max_error,err);assert err<2.1e-6
 if x['tip']:
  assert x==y
  counts[0]+=1
 if s>1e-5:
  counts[1]+=1;shift=max(shift,s)
 counts[2]+=tri(x['faces']);counts[3]+=tri(x['lod_faces'])
 assert tri(x['lod_faces'])<=tri(x['faces'])
 groups.setdefault(x['group'],[[],[]])
 groups[x['group']][0].append(centroid(x['verts']));groups[x['group']][1].append(centroid(y['verts']))
def nns(k):
 return [min(math.dist(p,q) for j,q in enumerate(g[k]) if i!=j) for g in groups.values() for i,p in enumerate(g[k])]
ns=[nns(i) for i in range(2)]
out=dict(species='cedar',height=max(p[2] for r in a for p in r['verts']),wood_vertices=len(w['vertices']),wood_triangles=tri(w['faces']),groups=len(groups),sprigs=len(a),tip_identical=counts[0],translated=counts[1],max_shift_m=shift,rigid_translation_residual_m=max_error,foliage_triangles=counts[2],lod_triangles=counts[3],nearest_neighbor_mean_m=[statistics.mean(n) for n in ns],nearest_neighbor_median_m=[statistics.median(n) for n in ns],nearest_neighbor_below_0_15_m=[sum(x<.15 for x in n) for n in ns])
(P/'audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
