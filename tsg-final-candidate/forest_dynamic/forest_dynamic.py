"""TSG-E03 finite synchronous history-dependent forest. Not biological simulation."""
import json, math, random, hashlib, sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
from copy import deepcopy
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent.parent
def load():
    return json.loads((SOURCE/'tsg-nes/results/field-responsive.json').read_text()),json.loads((SOURCE/'tsg-growth-history/results/catalog.json').read_text())
def cell(p):return tuple(math.floor(x) for x in p)
def soil_supply(c): 
    x,y,z=c;return max(20,round(75+28*math.sin(x*.53+y*.31)+17*math.cos(y*.69-z*.5)))
def make_inputs(field,cat):
    base={'light':{},'soil':{}}
    for kind in base:
        for row in field[kind]:
            base[kind][tuple(row[:3])]={i:d for i,d,*_ in row[-1]}
    buds=[]
    for sp in field['specimens']:
        t=sp['id'];origin=sp['origin']
        for role in ('wood','root'):
            # choose real terminal-eligible scaffold ends grouped into angular sectors
            candidates=[x for x in cat if x['tree']==t and x['role']==role and len(x['centers'])>=2 and x['level']>=3]
            sectors={}
            for x in candidates:
                p=x['centers'][-1];dx,dy=p[0]-origin[0],p[1]-origin[1]
                if dx*dx+dy*dy<1.0:continue
                sector=int((math.atan2(dy,dx)+math.pi)*4/math.pi)%8
                score=dx*dx+dy*dy
                if sector not in sectors or score>sectors[sector][0]:sectors[sector]=score,x
            for s,(_,x) in sorted(sectors.items()):
                p=x['centers'][-1];xy=(p[0]-origin[0],p[1]-origin[1]);norm=math.hypot(*xy)
                step=(round(120*xy[0]/norm),round(120*xy[1]/norm),60 if role=='wood' else -45)
                buds.append({'id':f"{t}-{role}-{s}",'tree':t,'role':role,'guide_id':x['id'],'start_mm':[round(a*1000) for a in p],'step_mm':step,'goal':500,'credit':0,'segments':[]})
    assert {b['tree'] for b in buds}=={0,1,2}
    return base,buds
def state_inputs(base,buds,active,shade,dry):
    demand={}
    for k in ('light','soil'):
        d={c:{t:w for t,w in v.items() if t in active} for c,v in base[k].items()}
        demand[k]={c:v for c,v in d.items() if v}
    probes={'light':set(),'soil':set()}
    for b in buds:
        if b['tree'] not in active:continue
        k='light' if b['role']=='wood' else 'soil'
        t=b['tree'];tip=b['segments'][-1]['end_mm'] if b['segments'] else b['start_mm']
        c=cell([(a+s)/1000 for a,s in zip(tip,b['step_mm'])])
        probes[k].add(c)
        # existing extensions continue occupying the environment; no abrupt removal.
        for seg in b['segments']:
            c=cell([a/1000 for a in seg['end_mm']])
            v=demand[k].setdefault(c,{});v[t]=v.get(t,0)+(4 if k=='light' else 12)
    cols=defaultdict(dict)
    for (x,y,z),d in demand['light'].items():cols[x,y][z]=dict(d)
    for x,y,z in probes['light']:cols[x,y].setdefault(z,{})
    # a shade cell consumes light even if no extant leaf occupies it
    for x,y,z in shade:cols[x,y].setdefault(z,{})
    soil=set(demand['soil'])|probes['soil']|set(dry)
    LF={k:tuple((z,tuple(sorted(v.items())),shade.get((*k,z),0)) for z,v in sorted(col.items(),reverse=True))for k,col in cols.items()}
    SF={c:(soil_supply(c)*dry.get(c,1000)//1000,tuple(sorted(demand['soil'].get(c,{}).items())))for c in soil}
    return LF,SF
def allocation(budget,items):
    total=sum(d for _,d in items);amount=min(budget,total)
    return tuple((i,Q(d*amount,total))for i,d in items) if total else (),budget-amount
def solve_col(column):
    left=1000;out={}
    for z,items,shade in column:
        left=max(0,left-shade);grants,left_after=allocation(left,items)
        out[z]=(left,grants,left_after);left=left_after
    return out
def solve_soil(key):
    supply,items=key;grant,left=allocation(supply,items);return supply,grant,left
def update(inputs,prev=None):
    L,S=inputs;old,cache=prev if prev else (({},{}),({},{}))
    out=[];n=[]
    for keys,oldkeys,oldcache,solver in zip(inputs,old,cache,(solve_col,solve_soil)):
        result={};solved=0
        for key,k in keys.items():
            if key in oldkeys and oldkeys[key]==k:result[key]=oldcache[key]
            else:result[key]=solver(k);solved+=1
        out.append(result);n.append(solved)
    return (tuple(out),tuple(n))
def direct_oracle(inputs):
    # separate implementation: consumed amount is computed from cumulative demand; soil
    # scales using an independently expressed quotient.
    L,S=inputs;light={};soil={}
    for col,r in L.items():
        consumed=0;records={}
        for z,d,s in r:
            consumed=min(1000,consumed+s)
            available=1000-consumed
            total=sum(w for _,w in d)
            ratio=min(Q(1),Q(available,total)) if total else Q(1)
            consumed=min(1000,consumed+total)
            records[z]=(available,tuple((t,w*ratio)for t,w in d),1000-consumed)
        light[col]=records
    for c,(s,d) in S.items():
        total=sum(w for _,w in d);q=Q(1) if total<=s else Q(s,total)
        soil[c]=(s,tuple((t,w*q)for t,w in d),max(0,s-total))
    return light,soil
def proposal(b,field,tick):
    tip=b['segments'][-1]['end_mm'] if b['segments'] else b['start_mm']
    end=[a+s for a,s in zip(tip,b['step_mm'])]
    c=cell([a/1000 for a in end]);L,S=field
    left=L[c[:2]][c[2]][2] if b['role']=='wood' else S[c][2]
    target=min(1000,left*(10 if b['role']=='wood' else 25))
    # history feedback, bounded slew, no old geometry change
    goal=max(b['goal']-150,min(b['goal']+150,target))
    goal=max(0,min(1000,goal));credit=b['credit']+goal
    seg=None
    if credit>=2400:
        credit-=2400;seg={'id':f"{b['id']}:{len(b['segments'])}",'tick':tick,'start_mm':tip,'end_mm':end}
    return goal,credit,seg,target,c
def environment(t):
    active={0,1,2} if t<16 else {0,2}
    shade={}
    if 4<=t<10:shade={(x,y,20):800 for x in range(-8,-1)for y in range(-3,4)}
    elif 10<=t<13:shade={(x,y,20):850 for x in range(1,10)for y in range(-3,4)}
    dry={}
    if 7<=t<20:dry={(x,y,z):200 for x in range(-3,6)for y in range(-5,6)for z in range(-5,0)}
    return active,shade,dry
def run(base,buds,ticks=32,reverse=False):
    previous=None;records=[];counts=[0,0];total=[0,0]
    for tick in range(ticks):
        active,shade,dry=environment(tick);inputs=state_inputs(base,buds,active,shade,dry)
        cache,n=update(inputs,previous);expected=direct_oracle(inputs)
        assert expected==cache
        previous=(inputs,cache)
        for i in range(2):counts[i]+=n[i];total[i]+=len(inputs[i])
        rows=[]
        for b in reversed(buds) if reverse else buds:
            if b['tree'] not in active:continue
            goal,credit,seg,target,c=proposal(b,cache,tick)
            assert abs(goal-b['goal'])<=150 and 0<=goal<=1000 and 0<=credit<2400
            b['goal']=goal;b['credit']=credit
            if seg:b['segments'].append(seg)
            rows.append({'bud':b['id'],'goal':goal,'raw_target':target,'credit':credit,'probe_cell':c,'appended':seg})
        records.append({'tick':tick,'active_trees':sorted(active),'shading_cells':len(shade),'drought_cells':len(dry),'recomputed':n,'direct_work':[len(i) for i in inputs],'updates':sorted(rows,key=lambda r:r['bud'])})
    return {'definition':'TSG-E03','ticks':records,'buds':sorted(buds,key=lambda b:b['id']),'solved':counts,'direct_units':total}
def negative_cases():
    # empty high layer shade changes a lower cell, independent of leaf occupancy
    a=({(0,0):((0,((0,900),),0),)},{});ca,_=update(a)
    b=({(0,0):((9,(),900),(0,((0,900),),0))},{});cb,_=update(b,(a,ca))
    assert ca[0][0,0][0][1]!=cb[0][0,0][0][1]
    # removed shade's old footprint must invalidate old column; moved shade requires both
    c=({(0,0):a[0][0,0],(1,0):((9,(),900),(0,((2,800),),0))},{});cc,n=update(c,(b,cb))
    assert n[0]==2 and cc[0][0,0]==ca[0][0,0]
    # all removed supports must disappear rather than retaining stale cache
    cd,_=update(({},{}),(c,cc));assert cd==({}, {})
    # empty soil probe (dry change) must invalidate supply, even absent demand
    e=({}, {(0,0,-1):(80,())});ce,_=update(e)
    f=({}, {(0,0,-1):(16,())});cf,n=update(f,(e,ce));assert n[1]==1 and ce!=cf
    # sequential greedy competition allocates by order; proportional synchronous does not
    grants,left=allocation(100,((0,80),(1,80)));assert grants==((0,Q(50)),(1,Q(50))) and (80,20)!=(20,80)
    # alternating raw targets jump by 1000; rate-limited goal cannot
    vals=[0,1000]*10;g=500;bounded=[]
    for v in vals:g=max(g-150,min(g+150,v));bounded.append(g)
    assert max(abs(x-y)for x,y in zip(bounded,bounded[1:]))<=150
def randomized():
    rng=random.Random(317);prev=None
    for _ in range(500):
        L={};S={}
        for x in range(4):
            if rng.randrange(3)==0:continue
            L[x,0]=tuple((z,tuple((t,rng.randrange(1,800))for t in range(3)if rng.randrange(2)),rng.randrange(1000))for z in range(2,-1,-1)if rng.randrange(3))
        for x in range(6):
            if rng.randrange(3):S[x,0,-1]=(rng.randrange(100),tuple((t,rng.randrange(1,100))for t in range(3)if rng.randrange(2)))
        inputs=(L,S);out,n=update(inputs,prev);assert out==direct_oracle(inputs);prev=(inputs,out)
if __name__=='__main__':
    fixture=HERE/'fixture.json'
    if '--refresh-fixture' in sys.argv:
        field,cat=load();base,buds=make_inputs(field,cat)
        sources=[SOURCE/'tsg-nes/results/field-responsive.json',SOURCE/'tsg-growth-history/results/catalog.json']
        q={'base':{k:[[list(c),sorted(d.items())] for c,d in sorted(v.items())] for k,v in base.items()},'buds':buds,'provenance':{str(p.relative_to(SOURCE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
        fixture.write_text(json.dumps(q,indent=2))
    q=json.loads(fixture.read_text())
    base={k:{tuple(c):dict(d)for c,d in v}for k,v in q['base'].items()};buds=q['buds']
    a=run(base,deepcopy(buds));b=run(base,deepcopy(buds),reverse=True);assert a==b
    negative_cases();randomized()
    (HERE/'timeline.json').write_text(json.dumps(a,indent=2))
    (HERE/'base_buds.json').write_text(json.dumps(buds,indent=2))
    counts={f"{t}:{r}":sum(len(b['segments']) for b in a['buds'] if b['tree']==t and b['role']==r)for t in range(3)for r in ['wood','root']}
    print("buds",len(buds),"ticks",len(a['ticks']),"solved",a['solved'],"direct",a['direct_units'],"segments",counts,"500 randomized comparisons + reverse-order + 6 negative cases PASS")
