"""Independent selector and output audit on all observed frames."""
import json, hashlib, collections, itertools, math,sys
from pathlib import Path
root=Path(sys.argv[1]);plan=json.loads((root/'plan.json').read_text());keys=json.loads((root/'keys.json').read_text())
enter=[math.inf,650,250,95];retain=[math.inf,750,300,115]
def oracle(prev,u,cost,row,p):
 if u<0 or not math.isfinite(u) or p['shadow'] or p['pass']!='main' or p['variant']!='Auth' or row is None:return 0
 previous_safe=row['ok'][prev] and (prev==0 or u<=retain[prev])
 valid=[0]+[x for x in (1,2,3) if row['ok'][x] and u<=(retain[x] if x<=prev else enter[x]) and (x<=prev or not previous_safe or row['transition'][prev][x])]
 # Tie resolution independent of fold: lowest geometry cost, then lower level.
 return min(valid,key=lambda x:(cost[x],x))
def eq(a,b):return hashlib.sha256(a.read_bytes()).digest()==hashlib.sha256(b.read_bytes()).digest()
summary={}
for sp in (sys.argv[2:] or ['camphor','cedar','pine','ginkgo']):
 d=root/sp;m=json.loads((d/'metadata.json').read_text());c=json.loads((d/'cert.json').read_text());r=json.loads((d/'runtime.json').read_text())
 assert c['context']==m['context'];assert len(r)==len(plan);assert m['triangles'][0]>0
 prev=0;exact=0;changes=[];views=[];pending=-1;count=0;cooldown=0
 for i,(p,row) in enumerate(zip(plan,r)):
  assert row['index']==i and row['key']==keys[i] and row['previous']==prev and abs(row['t']-p['t'])<1e-12 and row['wind']==row['t']
  n=row['level'];cert=c['rows'].get(keys[i]);base=oracle(prev,row['projected'],m['triangles'],cert,p)
  cooldown=max(0,cooldown-1)
  u=row['projected'];safe=cert is not None and cert['ok'][prev] and (prev==0 or 0<=u<=retain[prev]) and not p['shadow'] and p['pass']=='main' and p['variant']=='Auth'
  if base>prev and safe:
   count=count+1 if pending==base else 1;pending=base
   expected=prev if count<2 or cooldown>0 else base
   if expected==base:pending=-1;count=0
  else:
   pending=-1;count=0;expected=base
  if expected<prev:cooldown=4
  assert n==expected,(sp,i,row,expected)
  assert row['triangles']==m['triangles'][n]
  if cert is None:
   assert n==0 and eq(d/f'r-{i:03d}.png',d/f'unknown-{i:03d}.png'),(sp,i,'unknown')
  else:
   assert cert['ok'][n] and eq(d/f'r-{i:03d}.png',d/f'c-{i:03d}-{n}.png'),(sp,i,'image mismatch')
   met=cert['metrics'][n];budget=c['policy'];assert met['iou']>=budget['iou_floor'][n] and met['screen_diff']<=budget['screen_delta_max'][n] and met['sky_lost']<=budget['sky_lost_max'][n] and met['rgb_union']<=budget['rgb_union_max'][n]
   views.append({**met,'level':n,'index':i})
  exact+=1
  if n!=prev:
   changes.append({'i':i,'from':prev,'to':n,'screen_delta':cert['transition_diff'][prev][n] if cert else None})
  prev=n
 bench=json.loads((d/'benchmark.json').read_text())
 b={}
 for x in bench:b.setdefault((x['distance'],x['level']),[]).append(x['gpu_ms'])
 summary[sp]={'states':len(r),'exact_image_matches':exact,'unknown_direct':sum(not p['certify'] for p in plan),'levels':dict(collections.Counter(x['level'] for x in r)),'leaf_triangles':m['triangles'],'switches':changes,
 'selected_approximate':sum(x['level']>0 for x in r),'max_selected_screen_delta':max(x['screen_diff'] for x in views),'gpu_ms':{str(k):[min(v),max(v)] for k,v in b.items()}}
# Exhaustive small policy table against separate iterative formulation.
cases=0
for prev,u,flags,trans,cost in itertools.product(range(4),[0,90,95,95.001,115,115.001,250,300,650,750,751,math.inf],range(8),range(8),[(100,80,40,20),(100,50,65,20),(100,100,100,100),(100,70,70,20)]):
 ok=[True]+[bool(flags&(1<<n)) for n in range(3)]
 matrix=[[True]+[bool(trans&(1<<n)) for n in range(3)] for _ in range(4)]
 row={'ok':ok,'transition':matrix};p={'shadow':False,'pass':'main','variant':'Auth'}
 v=oracle(prev,u,cost,row,p);best=0
 if math.isfinite(u):
  for n in range(1,4):
   if not ok[n] or u>(retain[n] if n<=prev else enter[n]) or cost[n]>=cost[best]:continue
   if ok[prev] and (prev==0 or u<=retain[prev]) and n>prev and not matrix[prev][n]:continue
   best=n
 assert v==best and ok[v] and cost[v]<=cost[0]
 cases+=1
out={'species':summary,'exhaustive_policy_states':cases,'total_exact_image_matches':sum(v['exact_image_matches'] for v in summary.values())}
(root/'verification.json').write_text(json.dumps(out,indent=2))
for sp,s in summary.items():print(sp,s['levels'],s['exact_image_matches'],'switches',s['switches'])
print('PASS',out['total_exact_image_matches'],'images',cases,'policy states')
