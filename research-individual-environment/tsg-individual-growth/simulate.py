"""Finite guide-prefix growth. Synchronous parent eligibility, discrete per-cell settlement,
persistent organ stages, local changes, incremental light dependency counts.
The prescribed guide is not a biological trajectory; it is a target mesh."""
import math,json,hashlib,collections,time,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tsg-individual-environment'))
from nes import soil_supply
C=json.load(open('results/catalog.json'));N=len(C)
children=collections.defaultdict(list)
for o in C:
 if o['parent']>=0:children[o['parent']].append(o['id'])
stages=[o['n'] for o in C]
def cell(p):return tuple(math.floor(v) for v in p)
def domain(o):return 'soil' if o['role']=='root' or (o['role']=='wood' and o['level']==5) else 'crown'
def initial():
 e=[0]*N
 for i,o in enumerate(C):
  if o['parent']<0:e[i]=2
 return e
def elig(i,e):
 o=C[i];p=o['parent']
 return e[i]<o['n'] and (p<0 or e[p]>=max(2,o['slot']+1))
def full_light(e):
 d=collections.Counter()
 for i,o in enumerate(C):
  if o['role']=='leaf' and e[i]>0:d[cell(o['centers'][e[i]-1])]+=e[i]
 return d
def light_columns(counts):
 cols=collections.defaultdict(dict)
 for (x,y,z),d in counts.items():
  if d:cols[x,y][z]=d
 return cols
def capacity(key,col,t,disturb):
 domain,x,y,z=key
 if domain=='soil':
  # Each tick has a new abstract soil allowance; a local dry spell pauses this cell class.
  if disturb and 12<=t<44 and -2<=x<=1 and -2<=y<=2:return 0
  return max(2,soil_supply((x,y,z))//12)
 incoming=max(0,1000-sum(v for h,v in col.get((x,y),{}).items() if h>z))
 return 8+incoming//50
def settle(groups,wait,col,t,disturb):
 grants=[];balance=[];blocked=0
 for k,ids in sorted(groups.items()):
  s=capacity(k,col,t,disturb)
  ordered=sorted(ids,key=lambda i:(wait[i],i));chosen=ordered[:s]
  grants.extend(chosen);balance.append((k,s,len(chosen),s-len(chosen)))
  blocked+=len(ids)-len(chosen)
 return sorted(grants),balance,blocked
def key_direct(i,e):
 o=C[i];return (domain(o),*cell(o['centers'][e[i]]))
CELL=[[(domain(o),*cell(p)) for p in o['centers']] for o in C]
def state_digest(e):return hashlib.sha256(bytes(e)).hexdigest()
# Independent full scan reference; snapshots cannot see grants from the same tick.
def direct(disturb=True):
 e=initial();wait=[-1]*N;history=[];scans=0;start=time.perf_counter()
 for t in range(420):
  if e==stages:break
  cols=light_columns(full_light(e));groups=collections.defaultdict(list)
  for i,o in enumerate(C):
   scans+=1
   if elig(i,e):
    if wait[i]<0:wait[i]=t
    groups[key_direct(i,e)].append(i)
  grants,balances,blocked=settle(groups,wait,cols,t,disturb)
  old=e[:]
  for i in grants:
   assert elig(i,old)
   e[i]+=1;wait[i]=t+1
   if e[i]==stages[i]:wait[i]=-1
  history.append((grants,balances,state_digest(e),blocked))
 else:raise RuntimeError('max ticks')
 assert e==stages
 return history,scans,(time.perf_counter()-start)
# Ready-frontier and incremental leaf-count/dependency index. Never caches a grant.
def incremental(reference,disturb=True):
 e=initial();wait={i:0 for i in range(N) if elig(i,e)};counts=full_light(e);cols=light_columns(counts);history=[];snap={0:e[:]};scans=0;changed_cols=0;full_cols=0;start=time.perf_counter()
 for t in range(420):
  if e==stages:break
  groups=collections.defaultdict(list)
  for i,w in wait.items():
   scans+=1
   assert elig(i,e)
   groups[CELL[i][e[i]]].append(i)
  grants,balances,blocked=settle(groups,wait,cols,t,disturb)
  assert grants==reference[t][0] and balances==reference[t][1] and blocked==reference[t][3]
  # Parent checks use the immutable pre-commit snapshot.
  assert all(elig(i,e) for i in grants)
  affected=set();gset=set(grants)
  for i in grants:
   o=C[i];old=e[i]
   if o['role']=='leaf':
    for stage,sign in ((old,-1),(old+1,1)):
     if stage:
      c=cell(o['centers'][stage-1]);counts[c]+=sign*stage;affected.add(c[:2])
      if not counts[c]:del counts[c]
   e[i]+=1
   if e[i]==stages[i]:del wait[i]
   else:wait[i]=t+1
  for i in grants:
   for child in children[i]:
    if child not in wait and elig(child,e):wait[child]=t+1
  # Recompute only affected light columns, including old and new footprint.
  for xy in affected:
   vals={z:d for (x,y,z),d in counts.items() if (x,y)==xy}
   if vals:cols[xy]=vals
   else:cols.pop(xy,None)
  changed_cols+=len(affected);full_cols+=len(cols)
  assert counts==full_light(e) and cols==light_columns(counts)
  assert state_digest(e)==reference[t][2]
  assert set(wait)=={i for i in range(N) if elig(i,e)} # independent readiness oracle
  history.append(dict(tick=t+1,grants=len(grants),blocked=blocked,light_columns=len(cols),changed_columns=len(affected),resource_cells=len(balances),digest=state_digest(e),
       stage_sums=[sum(e[i] for i,o in enumerate(C) if o['tree']==j) for j in range(3)],
       leaf_progress=[sum(e[i] for i,o in enumerate(C) if o['tree']==j and o['role']=='leaf') for j in range(3)]))
  t1=t+1
  if t1 in (18,36,52,72,96,120,150,180,220,260) or e==stages:snap[t1]=e[:]
 assert e==stages and len(history)==len(reference)
 json.dump({'snapshots':snap,'history':history},open('results/snapshots.json','w'),separators=(',',':'))
 # Independent replay contract stores the sorted grants per tick and resource settlements.
 with open('results/history.jsonl','w') as f:
  for t,(g,b,h,n) in enumerate(reference):f.write(json.dumps({'tick':t,'grants':g,'balances':b,'hash':h,'blocked':n},separators=(',',':'))+'\n')
 return dict(ticks=len(history),ready_scans=scans,changed_light_columns=changed_cols,full_light_columns=full_cols,incremental_seconds=time.perf_counter()-start,
   total_organs=N,total_growth_steps=sum(stages)-sum(initial()),snapshots=list(snap),full_visible_organs=sum(1 for o in C))
if __name__=='__main__':
 ref,scans,sec=direct(True);r=incremental(ref,True);r.update(direct_scans=scans,direct_seconds=sec)
 # Counterfactual with no dry period, identical guide and starting state.
 no_dry,scans2,sec2=direct(False)
 r['no_drought_ticks']=len(no_dry)
 # Count root growth steps in the dry area during the dry period: none in drought, compare no drought.
 def region_events(hist):
  n=0
  e=initial()
  for t,(gs,bs,h,nblock) in enumerate(hist):
   for i in gs:
    k=key_direct(i,e)
    if 12<=t<44 and k[0]=='soil' and -2<=k[1]<=1 and -2<=k[2]<=2:n+=1
    e[i]+=1
  return n
 r['drought_region_grants']=region_events(ref);r['no_drought_region_grants']=region_events(no_dry)
 assert r['drought_region_grants']==0 and r['no_drought_region_grants']>0
 json.dump(r,open('results/metrics.json','w'),indent=2);print(json.dumps(r,indent=2))
