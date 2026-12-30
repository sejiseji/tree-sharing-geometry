"""Independent integration contract: source state, bound and phase caches, and finite pixel support.
No biology model; source selection is a deterministic partial-edit fixture, not U06 environment output."""
from pathlib import Path
from collections import defaultdict
from random import Random
from dataclasses import dataclass
import json,hashlib,sys,itertools,math
from typing import Any
src=Path(sys.argv[1]);out=Path(sys.argv[2])
def digest(o:Any)->str:
 return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def groups(ls):
 out=defaultdict(list)
 for r in ls:out[str(r['group'])].append(r)
 return {k:sorted(v,key=lambda l:str(l['id'])) for k,v in out.items()}
def geom(g):
 return digest(g)
def bbox(records):
 lo=[math.inf]*3;hi=[-math.inf]*3
 for rec in records:
  for key in ('verts','lod_verts'):
   for v in rec.get(key,[]):
    for j,x in enumerate(v):
     lo[j]=min(lo[j],x);hi[j]=max(hi[j],x)
 assert all(math.isfinite(x) for x in lo+hi)
 return lo,hi
def union(a,b):
 return [min(x,y) for x,y in zip(a[0],b[0])],[max(x,y) for x,y in zip(a[1],b[1])]
def within(box,records):
 lo,hi=box
 return all(lo[j]<=x<=hi[j] for r in records for key in ('verts','lod_verts') for v in r.get(key,[]) for j,x in enumerate(v))
@dataclass(frozen=True)
class BoundKey:
 geometry:str
 proxy:str
 wind_envelope:str
 pose:str
def scene_cert(geometry,light,camera,clock,pipeline):
 return digest([sorted(geometry.items()),light,camera,clock,pipeline])
def phase_key(source_group,world_pose,axis,frequency,shader):
 # Source group center definition (frozen base inputs) independent of current leaf positions.
 return digest([source_group,world_pose,axis,frequency,shader])
summary={}
for species in ['camphor','pine','ginkgo','cedar']:
 model=json.loads((src/species/'model.json').read_text()); base=groups(model['base']);auth=groups(model['authored'])
 assert set(base)==set(auth)
 B={};A={};P={};bounds={}
 for k in base:
  a,b=base[k],auth[k]
  assert [r['id'] for r in a]==[r['id'] for r in b]
  for x,y in zip(a,b):
   assert (x['id'],x['group'],x['tip'],x['faces'],x['color'])==(y['id'],y['group'],y['tip'],y['faces'],y['color'])
   if x['tip']:assert x['verts']==y['verts']
  B[k]=geom(a);A[k]=geom(b);P[k]=phase_key(B[k],'identity origin','tree local up',(2.12,2.12*.81),'CPFS-v1')
  bounds[k]=union(bbox(a),bbox(b))
  assert within(bounds[k],a) and within(bounds[k],b)
 # Partial edit of existing authored candidates only. This does not claim environmental adaptation.
 chosen=set(sorted(base)[::4])
 current={k:A[k] if k in chosen else B[k] for k in B}
 changed={k for k in B if current[k]!=B[k]}
 # Bound key source geometry plus proxy input; unchanged entries are reusable even if other groups changed.
 orig={k:BoundKey(B[k],B[k],'wind-v1','identity origin') for k in B}
 nxt={k:BoundKey(current[k],current[k],'wind-v1','identity origin') for k in B}
 assert {k for k in B if orig[k]!=nxt[k]}==changed
 s0=scene_cert(B,'light-A','camera-A','clock-A','opaque-local')
 s1=scene_cert(current,'light-A','camera-A','clock-A','opaque-local')
 assert (s0==s1)==(not changed)
 assert s1!=scene_cert(current,'light-B','camera-A','clock-A','opaque-local')
 assert s1!=scene_cert(current,'light-A','camera-B','clock-A','opaque-local')
 assert all(P[k]==phase_key(B[k],'identity origin','tree local up',(2.12,2.12*.81),'CPFS-v1') for k in B)
 assert all(P[k]!=phase_key(B[k],'translated','tree local up',(2.12,2.12*.81),'CPFS-v1') for k in B)
 # A deliberately distinct revision for atlas mesh-index mapping prevents reuse of stale vertex/group binding.
 atlas0={k:digest([P[k],B[k]]) for k in base}
 atlas1={k:digest([P[k],current[k]]) for k in base}
 assert {k for k in base if atlas0[k]!=atlas1[k]}==changed
 rows=[]
 for k in sorted(base):
  rows.append({'group':k,'source_hash':B[k],'authored_hash':A[k],'partial_hash':current[k],
               'new_bound_required':k in changed,'support_union':bounds[k],'static_phase_key':P[k],
               'atlas_binding_changed':k in changed})
 summary[species]={'groups':len(base),'record_count':len(model['base']),'authored_groups_changed':sum(B[k]!=A[k] for k in B),
     'partial_edit_changed':len(changed),'reusable_geometric_bounds':len(base)-len(changed),
     'reusable_static_phases':len(base),'new_atlas_binding_required':len(changed),'whole_image_certificate_invalidated':s0!=s1}
 (out/f'{species}-groups.json').write_text(json.dumps(rows,indent=2))
 print(species,summary[species],flush=True)
# Synthetic exact pixel support and global budget composition.
rng=Random(12751)
W=32;H=32;N=W*H
def rect():
 x=rng.randrange(W);y=rng.randrange(H);w=rng.randint(1,10);h=rng.randint(1,10)
 return sum(1<<(j*W+i) for j in range(y,min(H,y+h)) for i in range(x,min(W,x+w)))
def allocator(candidates,budget):
 # Greedy savings per maximum new pixel; not an optimal knapsack solver.
 remaining=candidates.copy(); chosen=[];u=0
 while remaining:
  valid=[(i,c) for i,c in enumerate(remaining) if (u|c[1]).bit_count()<=budget]
  if not valid:break
  i,c=max(valid,key=lambda p:(p[1][2]/max(1,(u|p[1][1]).bit_count()-u.bit_count()),-p[1][0]))
  remaining.pop(i);chosen.append(c);u|=c[1]
 return chosen,u
cases=10000;union_strict=0;additional=0
for case in range(cases):
 cs=[(i,rect(),rng.randint(1,400)) for i in range(8)];budget=rng.randint(25,220)
 chosen,u=allocator(cs,budget)
 assert u.bit_count()<=budget
 # Actual independent changes may cancel. Only the support set is assumed.
 image=rng.getrandbits(N);old=image
 for _,m,_ in chosen:image^=m&rng.getrandbits(N)
 changed=image^old
 assert (changed&~u)==0 and changed.bit_count()<=budget
 summ=sum(x[1].bit_count() for x in chosen)
 assert u.bit_count()<=summ
 union_strict+=u.bit_count()<summ
 additional+=summ>budget
# Counterexample: a nonlocal filter (e.g. dilation/shadow) can change pixels outside support.
original=0;new=1<<100;support=new
blur=lambda b:b|(b<<1)
assert ((blur(original)^blur(new))&~support)!=0
# Exact support containment does not guarantee relative IoU on a tiny feature.
assert (1<<100).bit_count()==1 # one disappearing foreground pixel can be 100% of its mask.
result={'species':summary,'finite_support_cases':cases,'overlap_saves_budget':union_strict,'union_accepts_sum_over_budget':additional,
        'nonlocal_filter_counterexample':True,'relative_IoU_counterexample':True,'model':'synthetic partial authored fixture; no new geometry or botanical claim'}
(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS',result)
