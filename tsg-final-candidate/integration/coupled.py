"""Compose E02 reduced transport schedule -> globally bounded POGS growth grants.
Radial age is an independent appearance clock, not a second use of tokens.
The transport graph and POGS are one-way coupled, not plant physiology."""
from pathlib import Path
import json,sys,os,collections,time
here=Path(__file__).resolve().parent;base=here.parents[1];growth=base/'tsg-growth-history'
sys.path.insert(0,str(growth));cwd=os.getcwd();os.chdir(growth)
from simulate import C, N, CELL, stages, initial, children, elig, domain, full_light, light_columns, capacity, cell, state_digest
os.chdir(cwd)
transport=json.loads((here.parent/'transport/results/integration-long.json').read_text())
K=256  # declared scale: one abstract E02 permit authorizes up to K finite geometric steps, no carry or repeat
def role(o):
 return 'root' if domain(o)=='soil' else 'trunk' if o['role']=='wood' and o['level']==0 else 'crown'
ROLES=[(o['tree'],role(o)) for o in C]
stage_cache=here/'results'
def simulate(scenario,fast):
 quotas={(r['tick'],r['tree'],k):v*K for r in transport['scenarios'][scenario] for k,v in r['growth_permit'].items()}
 e=initial();wait={i:0 for i in range(N) if elig(i,e)};counts=full_light(e);cols=light_columns(counts)
 log=[];snap={0:e[:]};start=time.perf_counter()
 for t in range(transport['tick_count']):
  if e==stages:break
  if not fast:
   counts=full_light(e);cols=light_columns(counts)
   ready={i for i in range(N) if elig(i,e)}
   wait={i:wait.get(i,t) for i in ready}
  Q={k[1:]:v for k,v in quotas.items() if k[0]==t}
  initial_q=dict(Q);S={};g=[];budget={}
  # Single canonical queue and two resource constraints: cell capacity and per-tree role quota.
  for i in sorted(wait,key=lambda j:(wait[j],j)):
   k=CELL[i][e[i]]
   if k not in S:S[k]=capacity(k,cols,t,scenario=='dry');budget[k]=S[k]
   q=ROLES[i]
   if S[k] and Q[q]:
    S[k]-=1;Q[q]-=1;g.append(i)
  assert all(0<=S[k]<=budget[k] for k in S)
  assert all(0<=Q[k]<=initial_q[k] for k in Q)
  g.sort();old=e[:] if not fast else None
  affected=set()
  for i in g:
   o=C[i];oldstage=e[i];assert elig(i,old if old is not None else e) # eligible set fixed before commit
   if fast and o['role']=='leaf':
    for stage,sign in ((oldstage,-1),(oldstage+1,1)):
     if stage:
      c=cell(o['centers'][stage-1]);x,y,z=c;value=counts[c]+sign*stage
      if value:counts[c]=value;cols.setdefault((x,y),{})[z]=value
      else:
       counts.pop(c,None);cols[x,y].pop(z,None)
       if not cols[x,y]:cols.pop((x,y))
   e[i]+=1
   if e[i]==stages[i]:del wait[i]
   else:wait[i]=t+1
  for i in g:
   for j in children[i]:
    if j not in wait and elig(j,e):wait[j]=t+1
  log.append({'t':t+1,'grants':g,'digest':state_digest(e),'quotas':{f'{i}:{r}':[initial_q[i,r],initial_q[i,r]-Q[i,r],Q[i,r]] for i,r in sorted(Q)},
              'cells':len(budget),'tree_progress':[sum(e[i] for i,o in enumerate(C) if o['tree']==j) for j in range(3)]})
  if t+1 in (18,36,52,72,96,120,160,200,250,300,400,500,600) or e==stages:snap[t+1]=e[:]
 return {'events':log,'snapshots':snap,'end':e,'elapsed_sec':time.perf_counter()-start}
if __name__=='__main__':
 report={}
 for scenario in ('normal','dry'):
  a=simulate(scenario,False);b=simulate(scenario,True)
  assert a['events']==b['events'] and a['end']==b['end']
  p=stage_cache/f'coupled-{scenario}.json';p.write_text(json.dumps({'snapshots':b['snapshots'],'history':b['events']},separators=(',',':')))
  report[scenario]={'ticks':len(b['events']),'mature':b['end']==stages,'steps':sum(len(r['grants']) for r in b['events']),'direct_sec':a['elapsed_sec'],'frontier_sec':b['elapsed_sec'],'snapshots':list(b['snapshots']),'final':b['events'][-1]['tree_progress']}
  print(scenario,report[scenario],flush=True)
 a=json.loads((stage_cache/'coupled-normal.json').read_text())['history'];b=json.loads((stage_cache/'coupled-dry.json').read_text())['history']
 for t in (44,72,96,120):
  if t<=len(a) and t<=len(b):print('progress',t,a[t-1]['tree_progress'],b[t-1]['tree_progress'])
 (stage_cache/'coupled-metrics.json').write_text(json.dumps(report,indent=2))
