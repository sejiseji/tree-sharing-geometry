"""Compare equivalent direct and incremental computation, without embedding the expensive audit oracle.
Same full history retained by both; correctness comparison after each timed run."""
from simulate import *
from statistics import median
def fast(disturb=True):
 e=initial();wait={i:0 for i in range(N) if elig(i,e)}
 counts=full_light(e);cols=light_columns(counts);history=[];start=time.perf_counter()
 for t in range(420):
  if not wait:break
  groups=collections.defaultdict(list)
  for i in wait:groups[CELL[i][e[i]]].append(i)
  grants,balances,blocked=settle(groups,wait,cols,t,disturb)
  for i in grants:
   o=C[i];old=e[i]
   if o['role']=='leaf':
    for stage,sign in ((old,-1),(old+1,1)):
     if not stage:continue
     c=cell(o['centers'][stage-1]);x,y,z=c
     value=counts[c]+sign*stage
     if value:counts[c]=value;cols.setdefault((x,y),{})[z]=value
     else:
      counts.pop(c,None)
      cols[(x,y)].pop(z,None)
      if not cols[(x,y)]:cols.pop((x,y))
   e[i]+=1
   if e[i]==stages[i]:del wait[i]
   else:wait[i]=t+1
  for i in grants:
   for child in children[i]:
    if child not in wait and elig(child,e):wait[child]=t+1
  history.append((grants,balances,state_digest(e),blocked))
 assert e==stages
 return history,time.perf_counter()-start
runs=[]
for i in range(3):
 a,_,d=direct(True);b,f=fast(True);assert a==b
 runs.append({'direct_sec':d,'frontier_sec':f})
 print(runs[-1],flush=True)
report={'runs':runs,'direct_median_sec':median(r['direct_sec'] for r in runs),'frontier_median_sec':median(r['frontier_sec'] for r in runs),'scope':'pure simulation and same full event history; excludes geometry reconstruction, GPU, disk IO'}
json.dump(report,open('results/benchmark.json','w'),indent=2)
print(report)
