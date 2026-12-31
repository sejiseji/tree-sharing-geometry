"""Illustrative finite contract; not a biological simulator or original TSG validation."""
from dataclasses import dataclass
import json
from itertools import product
@dataclass(frozen=True)
class Bud:
    id:str
    lineage:str
    x:int
    z:int
    demand:int=8
# A's branches are removed at tick 2. B and C survive. A and B share a light column.
INITIAL=(Bud('a1','A',0,4),Bud('a2','A',1,4),Bud('b','B',0,1),Bud('c','C',2,1))
NEW=Bud('r','A-new',0,2)
def get_key(b,live):
    # Complete input for this deliberately finite observation. No global resource grants are cached.
    return (b.x,b.z,tuple(sorted(p.z for p in live if p.x==b.x and p.z>b.z)))
def result(k):
    return max(0,6-2*len(k[2]))
def oracle(b,live):
    return max(0,6-2*sum(p.x==b.x and p.z>b.z for p in live))
def run(prune, easy, shade, method):
    live={b.id:b for b in INITIAL}; phase={b.id:0 for b in INITIAL}; wait={b.id:0 for b in INITIAL}
    cache={}; historical=set(live); steps=[]; checks=0; total_eval=total_reuse=0
    t_done={}; pending=0
    for tick in range(16):
        if prune and tick==2:
            live={i:b for i,b in live.items() if b.lineage!='A'}
            pending=1 # wound remains closed; one new nearby independent bud matures after delay
        if pending and tick==3:
            assert NEW.id not in historical
            live[NEW.id]=NEW;phase[NEW.id]=wait[NEW.id]=0;historical.add(NEW.id)
            pending=0
        active=[b for b in live.values() if phase[b.id]<b.demand]
        lights={}
        for b in active:
            key=get_key(b,list(live.values())) if shade else (b.x,b.z,())
            if method=='shared' and key in cache:
                light=cache[key];total_reuse+=1
            else:
                light=result(key);cache[key]=light;total_eval+=1
            truth=oracle(b,list(live.values())) if shade else 6
            assert light==truth;checks+=1;lights[b.id]=light
        # One common finite resource pool; EASY external supply covers active demand.
        w_supply=len(active) if easy else min(2,len(active)); c_supply=2*w_supply
        # deterministic fairness via waiting; light as second priority, stable ID tie-break
        queue=sorted(active,key=lambda b:(-wait[b.id],-lights[b.id],b.id))
        winners=[b.id for b in queue[:min(w_supply,c_supply//2)]]
        w=c=0
        for b in active:
            i=b.id
            if i in winners:
                phase[i]+=1;wait[i]=0;w+=1;c+=2
                if phase[i]==b.demand:t_done[i]=tick+1
            else: wait[i]+=1
        assert 0<=w<=w_supply and 0<=c<=c_supply and len(winners)==len(set(winners))
        assert set(winners)<={b.id for b in active} and 'wound' not in winners
        assert all(phase[i]<=8 for i in historical)
        steps.append(dict(tick=tick+1,live=sorted(live),phase={i:phase[i]for i in sorted(live)},light=lights,grants=winners,w_supply=w_supply,c_supply=c_supply,w_used=w,c_used=c))
    return dict(steps=steps,completed=t_done,checked=checks,eval=total_eval,reuse=total_reuse)
cases={}
for prune,easy,shade in product((False,True),repeat=3):
    a=run(prune,easy,shade,'direct');b=run(prune,easy,shade,'shared')
    assert a['steps']==b['steps'] and a['completed']==b['completed']
    cases[f'prune={prune},easy={easy},shade={shade}']=b
# Loss and budget effects on survivor's trajectory under same parameters.
def traj(prune,easy,shade,id):
    return [s['phase'].get(id)for s in cases[f'prune={prune},easy={easy},shade={shade}']['steps']]
assert traj(False,True,False,'b')==traj(True,True,False,'b')
assert traj(False,False,False,'b')!=traj(True,False,False,'b')
def light(prune,easy,shade,id):
    return [s['light'].get(id)for s in cases[f'prune={prune},easy={easy},shade={shade}']['steps']]
assert light(False,True,True,'b')!=light(True,True,True,'b')
out={'scope':'synthetic finite four active buds, not actual plant or FPS benchmark','cases':cases,
 'summaries':{n:{'completed':v['completed'],'checks':v['checked'],'pure_evaluations':v['eval'],'pure_reuses':v['reuse']}for n,v in cases.items()},
 'survivor_B':{f'prune={p},easy={e}':traj(p,e,False,'b')for p,e in product((False,True),repeat=2)},
 'survivor_B_light_easy':{str(p):light(p,True,True,'b')for p in (False,True)}}
print(json.dumps({k:v for k,v in out.items() if k!='cases'},ensure_ascii=False,indent=2))
open(__file__.replace('model.py','results.json'),'w').write(json.dumps(out,ensure_ascii=False,indent=2))
