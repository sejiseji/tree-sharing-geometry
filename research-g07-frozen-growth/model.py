"""G07 finite integer growth model; synthetic, not botanical calibration."""
from dataclasses import dataclass, asdict, replace
from itertools import product
from copy import deepcopy
from pathlib import Path
import json, hashlib, math

# Longitudinal/radial units abstract, not physical millimetres.
CUT_RADIUS=4
AXIAL_UNIT=10
@dataclass(frozen=True)
class Organ:
    id:int; parent:int; slot:int; sign:int; axis:int
    length:int; radius:int; length_cap:int; radius_cap:int
    born:int; phase:str; wait:int; lineage:str; cell:str
@dataclass(frozen=True)
class Bud:
    id:int; host:int; slot:int; sign:int; ready:int; wait:int; lineage:str
    cells:tuple; length_cap:int=4; radius_cap:int=6
@dataclass(frozen=True)
class Proposal:
    kind:str; key:int; wait:int; w:int; c:int; cells:tuple=(); draw:int=-1

def draw(seed,tick,bid):
    # stable integer hash (not cryptographic simulation claim)
    return int.from_bytes(hashlib.sha256(f'{seed}:{tick}:bud:{bid}'.encode()).digest()[:4],'big')
def phase(o, support, wounded=False):
    if wounded:return 'dormant'
    if o.length<o.length_cap:return 'active-long'
    if o.radius<min(o.radius_cap,support):return 'active-radial'
    if o.radius<o.radius_cap:return 'dormant'
    return 'mature'
def point(p,axis,offset):
    return (p[0]+(offset if axis==0 else 0),p[1]+(offset if axis==1 else 0))
def geometry(wood):
    out={}
    for i,o in sorted(wood.items()):
        if o.parent<0: start=(0,0)
        else:
            h=wood[o.parent];center=point(out[h.id][0],h.axis,h.sign*o.slot*AXIAL_UNIT)
            start=point(center,1-h.axis,o.sign*h.radius)
        # Axis 0 horizontal, axis 1 vertical; axial grid is ten radial units per slot.
        out[i]=(start,point(start,o.axis,o.sign*o.length*AXIAL_UNIT))
    return out

def center_of(o,start,slot):return point(start,o.axis,o.sign*slot*AXIAL_UNIT)

def initial(form,seed=11,cap=14,no_bud=False,thin=False):
    # A/B/C distinct length/radii/slots, same model rules.
    root=Organ(0,-1,0,1,1,8+form,8,10+form,10,-4,'active-long',0,'root','root')
    a=Organ(1,0,2+form,1,0,4+form,5,6+form,7,-3,'active-long',0,'A','A-initial')
    b=Organ(2,0,5+form,-1,0,3,2+form,5,6,-3,'active-long',0,'B','B-initial')
    # Thin side branch is an independent origin; its supported child cannot reach cut threshold.
    c=Organ(3,0,1,1,0,3,2,3,2 if thin else 3,-2,'mature' if thin else 'active-radial',0,'C','C-initial')
    z=Organ(4,1,3,1,1,2,1,3,3,-2,'active-long',0,'A','A-tip')
    buds={10:Bud(10,2,2,1,2,0,'ordinary',('B-u','B-v')),
          11:Bud(11,3,1,-1,2,0,'ordinary',('C-u','C-v'),4,6)}
    # Latent survivor close to the future cut; not a cut-face sprout.
    if not no_bud: buds[12]=Bud(12,1,1,1,999,0,'prune',('P-u','P-v'))
    return dict(tick=0,seed=seed,cap=cap,wood={o.id:o for o in (root,a,b,c,z)},buds=buds,scars=[],
                next_id=5,next_bud=13,removed=[],total=[0,0],history_birth=[],no_bud=no_bud)
def serialize(s):
    g=geometry(s['wood'])
    return dict(tick=s['tick'],wood=[dict(**asdict(s['wood'][k]),start=g[k][0],end=g[k][1]) for k in sorted(s['wood'])],
                buds=[asdict(s['buds'][k]) for k in sorted(s['buds'])],scars=deepcopy(s['scars']),
                next_id=s['next_id'],next_bud=s['next_bud'],removed=sorted(s['removed']),total=s['total'][:],births=deepcopy(s['history_birth']))
def wounded(s,id):return any(x['host']==id for x in s['scars'])
def eligible(s,id,slot):
    o=s['wood'].get(id)
    return bool(o and o.parent>=0 and o.radius>=CUT_RADIUS and 1<slot<o.length and not any(x['host']==id and x['slot']==slot for x in s['scars']))
def cut(s,id,slot):
    assert eligible(s,id,slot),(id,slot)
    w=s['wood'];removed={i for i,o in w.items() if o.parent==id and o.slot>=slot}
    while True:
        nxt=removed|{i for i,o in w.items() if o.parent in removed}
        if nxt==removed:break
        removed=nxt
    s['removed']+=sorted(removed)
    for i in removed:del w[i]
    s['buds']={i:b for i,b in s['buds'].items() if b.host not in removed and not(b.host==id and b.slot>=slot)}
    s['scars']=[x for x in s['scars'] if x['host'] not in removed and not(x['host']==id and x['slot']>=slot)]
    w[id]=replace(w[id],length=slot,phase='dormant')
    s['scars'].append(dict(host=id,slot=slot,tick=s['tick']))
    # Existing dormant buds only; newly born organs carry their own latent near-cut bud.
    possible=sorted((b for b in s['buds'].values() if b.host==id and b.slot==slot-1 and b.lineage=='prune'),key=lambda b:b.id)
    if possible:
        b=possible[0];s['buds'][b.id]=replace(b,ready=s['tick']+1)
    return dict(host=id,slot=slot,removed=sorted(removed),activated=[b.id for b in possible[:1]])
def shape_key(o,support,scar):return (o.length,o.radius,o.length_cap,o.radius_cap,support,scar)
def shape_action(key):
    l,r,lc,rc,support,scar=key
    if scar:return 'dormant'
    if l<lc:return 'active-long'
    if r<min(rc,support):return 'active-radial'
    return 'mature' if r==rc else 'dormant'
def proposals(s,cache=None,reverse=False,stats=None):
    w=s['wood']; p=[]; phases={}
    for i,o in sorted(w.items(),reverse=reverse):
        support=w[o.parent].radius if o.parent>=0 else o.radius_cap
        k=shape_key(o,support,wounded(s,i))
        if cache is not None and k in cache:
            a=cache[k];stats[1]+=1
        else:
            a=shape_action(k)
            if cache is not None:cache[k]=a
            if stats is not None:stats[0]+=1
        phases[i]=a
        if a=='active-long':p.append(Proposal('long',i,o.wait,1,2))
        if a=='active-radial':p.append(Proposal('radial',i,o.wait,2,1))
    draws={}
    occupied={(o.parent,o.slot,o.sign)for o in w.values()}
    for i,b in sorted(s['buds'].items(),reverse=reverse):
        host=w[b.host]
        if b.ready>s['tick'] or b.slot>=host.length or (b.host,b.slot,b.sign) in occupied:continue
        if any(x['host']==b.host and x['slot']==b.slot for x in s['scars']):continue
        u=draw(s['seed'],s['tick'],i);draws[i]=u
        # deterministic candidate order with a stable per-bud draw; no sequential RNG consumption
        cells=b.cells if u%4 else tuple(reversed(b.cells))
        p.append(Proposal('birth',i,b.wait,2,3,cells,u))
    return p,phases,draws

def priority(p):return (-p.wait,{'birth':0,'radial':1,'long':2}[p.kind],p.key)
def resolve(p,budget,cap,used,mode='joint'):
    avail=list(budget); live=0; winners=[]
    queue=sorted(p,key=priority) if mode=='joint' else p
    used=set(used)
    for a in queue:
        if a.w>avail[0] or a.c>avail[1]:continue
        cell=None
        if a.kind=='birth':
            if live>=cap:continue
            cell=next((x for x in a.cells if x not in used),None)
            if cell is None:continue
            used.add(cell);live+=1
        avail[0]-=a.w;avail[1]-=a.c; winners.append((a,cell))
    return winners,avail

def step(s,easy,cache=None,reverse=False,stats=None,mode='joint',fixed_budget=(3,4)):
    pre=serialize(s);p,phases,draws=proposals(s,cache,reverse,stats)
    budget=(sum(a.w for a in p),sum(a.c for a in p)) if easy else fixed_budget
    win,left=resolve(p,budget,s['cap']-len(s['wood']),{o.cell for o in s['wood'].values()},mode)
    w=s['wood']; bs=s['buds']; wg={(a.kind,a.key):cell for a,cell in win}; old_w=w.copy()
    for i,o in old_w.items():
        a=phases[i];kind={'active-long':'long','active-radial':'radial'}.get(a)
        paid=(kind,i) in wg
        w[i]=replace(o,length=o.length+int(paid and kind=='long'),radius=o.radius+int(paid and kind=='radial'),
                     wait=(0 if paid or kind is None else o.wait+1),phase=a)
    born=[]
    req={a.key for a in p if a.kind=='birth'}
    for i,b in list(bs.items()):
        if ('birth',i) not in wg:
            if i in req:bs[i]=replace(b,wait=b.wait+1)
            continue
        # Birth ID order determined by resolver, not dict traversal -> allocate below.
    for a,cell in win:
        if a.kind!='birth':continue
        b=bs.pop(a.key);host=old_w[b.host];i=s['next_id'];s['next_id']+=1
        # Child support capped by parent's pre-state; no new dependency on same-tick radial grants.
        w[i]=Organ(i,host.id,b.slot,b.sign,1-host.axis,1,1,b.length_cap,b.radius_cap,s['tick']+1,'active-long',0,b.lineage,cell)
        birth=dict(id=i,host=b.host,slot=b.slot,bud=b.id,tick=s['tick']+1,cell=cell,draw=a.draw)
        s['history_birth'].append(birth);born.append(birth)
        # Distinct near-cut bud site 1, dormant until pruning; ordinary successor site 3, later activation.
        for slot,sign,ready,lineage,cells in [(1,b.sign,999,'prune',(f'{i}-p',f'{i}-q')),
                  (3,-b.sign,s['tick']+5,'ordinary',(f'{i}-u',f'{i}-v'))]:
            j=s['next_bud'];s['next_bud']+=1
            bs[j]=Bud(j,i,slot,sign,ready,0,lineage,cells)
    s['tick']+=1
    # Stage field is committed-state classification, not previous proposal stage.
    for i,o in list(w.items()):
        w[i]=replace(o,phase=phase(o,w[o.parent].radius if o.parent>=0 else o.radius_cap,wounded(s,i)))
    s['total'][0]+=budget[0]-left[0];s['total'][1]+=budget[1]-left[1]
    return dict(pre=pre,proposals=[asdict(a)for a in sorted(p,key=priority)],draws=sorted(draws.items()),budget=budget,remaining=left,
                grants=[dict(**asdict(a),cell=cell)for a,cell in win],born=born,post=serialize(s))

def run(form,easy,cut_tick,method,repeat=True,thin=False,no_bud=False,cap=14,steps=24):
    s=initial(form,cap=cap,thin=thin,no_bud=no_bud);cache={} if method=='cache' else None;stats=[0,0];hist=[];first=None;second=None
    for t in range(steps):
        ev=[]
        if t==cut_tick:ev.append(cut(s,1,2))
        if repeat and second is None and first is not None and eligible(s,first,2):
            ev.append(cut(s,first,2));second=t
        h=step(s,easy,cache,method=='reverse',stats=stats);h['cuts']=ev;hist.append(h)
        for b in h['born']:
            if b['host']==1 and first is None:first=b['id']
    return dict(history=hist,first=first,second=second,stats=stats,final=serialize(s))

def conflict_demo():
    p=[Proposal('birth',100,0,2,3,('S','a'),0),Proposal('birth',101,0,2,3,('S','b'),0)]
    def compact(res):return [(a.key,c)for a,c in res[0]]
    assert compact(resolve(p,(4,6),2,set()))==compact(resolve(p[::-1],(4,6),2,set()))
    # Explicit ordered competing reservation model, not literally the game's stochastic generator.
    return dict(joint=compact(resolve(p,(4,6),2,set())),joint_reverse=compact(resolve(p[::-1],(4,6),2,set())),
       ordered=compact(resolve(p,(4,6),2,set(),'ordered')),ordered_reverse=compact(resolve(p[::-1],(4,6),2,set(),'ordered')),
       disjoint_shared_budget=compact(resolve([replace(p[0],cells=('a',)),replace(p[1],cells=('b',))],(2,3),2,set())))

def main():
    cases={};summary={};same=0
    for f,e,t in product(range(3),[True,False],[1,5]):
        k=f'form{f+1}-{"easy" if e else "finite"}-cut{t}'
        a=run(f,e,t,'direct');b=run(f,e,t,'cache');c=run(f,e,t,'reverse')
        assert a['history']==b['history']==c['history'] and a['final']==b['final']==c['final']
        same+=len(a['history']);cases[k]=a
        q=a['final']; summary[k]=dict(recut=a['second'],first=a['first'],births=len(q['births']),live=len(q['wood']),total=q['total'],cache=b['stats'])
    for k,params in [('no-bud',dict(no_bud=True)),('thin-parent',dict(thin=True)),('cap-release',dict(cap=5))]:
        a=run(0,True,1,'direct',repeat=False,**params);cases[k]=a
        summary[k]=dict(recut=a['second'],first=a['first'],births=len(a['final']['births']),live=len(a['final']['wood']),total=a['final']['total'])
    assert cases['no-bud']['first'] is None
    # Thin parent's children can never exceed its radius cap; actual run proves witness.
    tc=cases['thin-parent']['final'];assert any(o['parent']==3 and o['radius']==2 and o['phase']=='dormant' for o in tc['wood'])
    assert len(cases['cap-release']['final']['births'])==1 and len(cases['cap-release']['final']['wood'])==5
    assert all(cases[f'form{f+1}-easy-cut1']['second'] is not None for f in range(3))
    for k,a in cases.items():
        if a['second'] is not None:assert any(x['host']==a['first'] and x['tick']>a['second'] and x['slot']==1 for x in a['final']['births'])
    assert all(any(o['id']==2 and o['radius']>2+f for o in cases[f'form{f+1}-easy-cut1']['final']['wood'])for f in range(3))
    for f in range(3):
        assert [(o["id"],o["radius"])for o in cases[f'form{f+1}-easy-cut1']['final']["wood"]]!=[(o["id"],o["radius"])for o in cases[f'form{f+1}-easy-cut5']['final']["wood"]]
    out=dict(scope='synthetic finite integer slots and reservation cells',matched_ticks=same,summary=summary,competition=conflict_demo(),cases=cases)
    Path('results.json').write_text(json.dumps(out,separators=(',',':')));print(json.dumps({k:v for k,v in out.items()if k!='cases'},indent=2))
if __name__=='__main__':main()
