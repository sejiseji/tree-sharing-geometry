import bpy,json,sys,hashlib,random,time,math
from pathlib import Path
from mathutils import Vector as V
out=Path(__file__).resolve().parent;sys.path.insert(0,str(out))
from model import transaction,descendants
r=json.loads((out/'integration.json').read_text())
def digest(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def read(path):
 bpy.ops.wm.open_mainfile(filepath=str(path))
 result={}; geometries={}
 for ob in bpy.context.scene.objects:
  role=ob.get('role')
  if role not in ('wood','leaves','root'):continue
  mesh=ob.data
  if role=='root':
   result[role]=digest(([(tuple(v.co)) for v in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons],[p.material_index for p in mesh.polygons],ob['layout'],tuple(ob.matrix_world)))
   continue
  refs=json.loads(ob['layout']);ids=json.loads(ob['stable_ids']) if 'stable_ids' in ob else list(range(len(refs)))
  if role=='wood':wids=ids
  result[role]={};geometries[role]={};fi=0
  for i,z in zip(ids,refs):
   parent=z[0];slot=z[1];n,k=z[4:6] if role=='wood' else (1,15);start=z[3] if role=='wood' else z[2]
   vs=[tuple(mesh.vertices[j].co) for j in range(start,start+n*k)]
   nf=(n-1)*k+2 if role=='wood' else 9
   fs=[]
   for p in mesh.polygons[fi:fi+nf]:
    fs.append((tuple(j-start for j in p.vertices),p.material_index,p.use_smooth,tuple(tuple(mesh.color_attributes['CanopyColor'].data[j].color) for j in p.loop_indices)))
   # parent remapping is performed once all objects have been read.
   geometries[role][i]=(parent,slot,n,k,vs)
   result[role][i]=digest((vs,fs))
   fi+=nf
  assert fi==len(mesh.polygons)
 for role,gs in geometries.items():
  geometries[role]={i:(wids[p] if p>=0 else -1,s,n,k,v) for i,(p,s,n,k,v) in gs.items()}
 return result,geometries
old,og=read(out/r['source']);pr,pg=read(out/'pruned.blend');new,ng=read(out/'regrown.blend')
assert old['root']==pr['root']==new['root']
for role,removed,inserted in [('wood',r['removed_wood'],r['new_wood']),('leaves',r['removed_leaves'],r['new_leaves'])]:
 assert set(pr[role])==set(old[role])-set(removed)
 assert set(new[role])==set(pr[role])|{q['id'] for q in inserted}
 assert {i:old[role][i] for i in pr[role]}==pr[role]=={i:new[role][i] for i in pr[role]}
 assert all(og[role][i]==pg[role][i]==ng[role][i] for i in pr[role])
 assert all(i>=len(old[role]) for i in set(new[role])-set(pr[role]))
 # Independently reconstruct full geometry reference from original input + generated catalog; saved float32 vertices within rounding.
 for d in inserted:
  p,s,n,k,v=ng[role][d['id']]
  assert (p,s)==(d['parent'],d['socket']) and len(v)==len(d['vertices'])
  assert max(abs(a-b) for x,y in zip(v,d['vertices']) for a,b in zip(x,y))<1e-6
def center(g,i):
 p,s,n,k,v=g
 return sum((V(x) for x in v[i*k:(i+1)*k]),V())/k
maxsocket=0;maxleaf=0
for d in r['new_wood']:
 i=d['id'];p,s,n,k,v=ng['wood'][i]
 assert p<i and 0<=s<ng['wood'][p][2]
 dist=(center(ng['wood'][i],0)-center(ng['wood'][p],s)).length;maxsocket=max(maxsocket,dist)
 assert dist<2e-6
 radius=[sum((V(x)-center(ng['wood'][i],j)).length for x in v[j*k:(j+1)*k])/k for j in range(n)]
 assert all(x>y-1e-6 for x,y in zip(radius,radius[1:]));assert radius[-1]<radius[0]
for d in r['new_leaves']:
 i=d['id'];p,s,n,k,v=ng['leaves'][i]
 dist=((V(v[0])+V(v[1]))/2-center(ng['wood'][p],s)).length;maxleaf=max(maxleaf,dist);assert dist<2e-6
# Independent parent ancestry and malformed transaction cases.
R={i:(p,s,0 if p<0 else 1,n) for i,(p,s,n,k,v) in og['wood'].items()}
rng=random.Random(9205); trials=0;invalid=0
for _ in range(300):
 cut=rng.randrange(1,len(R))
 # independently evaluate every ancestor chain as reference.
 def is_desc(i):
  while i>=0:
   if i==cut:return True
   i=R[i][0]
  return False
 expected={i for i in R if is_desc(i)}
 stage,deleted=transaction(R,cut,{},len(R))
 assert expected==deleted and stage=={i:R[i] for i in R if i not in expected}
 trials+=1
 for req in ({len(R):(cut,0,1,3)},{1:(0,0,1,3)},{len(R):(0,999999,1,3)},{len(R):(len(R),0,1,3)}):
  snapshot=dict(R)
  try:transaction(R,cut,req,len(R))
  except ValueError:invalid+=1
  else:raise AssertionError('invalid accepted')
  assert R==snapshot
# Saved regenerated branch not clone of original.
assert len(r['removed_wood'])!=len(r['new_wood'])
metrics={'old':r['source_counts'],'preserved':r['survivors'],'removed':[len(r['removed_wood']),len(r['removed_leaves'])],'new':r['inserted'],'root_geometry_identical':True,'socket_max_m':maxsocket,'leaf_max_m':maxleaf,'independent_ancestry_trials':trials,'invalid_transactions_refused':invalid,'retained_geometry_material_colors_exact':True,'new_catalog_matches_saved_geometry':True}
(out/'verification.json').write_text(json.dumps(metrics,indent=2))
print(metrics)
