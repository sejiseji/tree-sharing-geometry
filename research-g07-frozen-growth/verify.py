"""Independent replay checker. Does not import the generator."""
import json,hashlib
from pathlib import Path
data=json.loads(Path('results.json').read_text())
def ids(records):return {x['id']:x for x in records}
def shift(x,axis,d):
    x=x[:];x[axis]+=d;return x
def rank(a):return (-a['wait'], ['birth','radial','long'].index(a['kind']),a['key'])
def stage(o,w,scars):
    if o['id'] in {x['host'] for x in scars}:return 'dormant'
    if o['length']!=o['length_cap']:return 'active-long'
    rmax=o['radius_cap']
    if o['parent']!=-1:rmax=min(rmax,w[o['parent']]['radius'])
    if o['radius']<rmax:return 'active-radial'
    return 'mature' if o['radius']==o['radius_cap']else'dormant'
def geom(q):
    w=ids(q['wood']);assert len(w)==len(q['wood'])
    for i,o in w.items():
        assert 0<o['length']<=o['length_cap'] and 0<o['radius']<=o['radius_cap']
        if o['parent']<0:assert i==0 and o['start']==[0,0]
        else:
            h=w[o['parent']];assert h['id']<i and h['axis']!=o['axis']
            assert 0<o['slot']<h['length'] and o['radius']<=h['radius']
            t=shift(h['start'],h['axis'],10*h['sign']*o['slot'])
            assert shift(t,o['axis'],h['radius']*o['sign'])==o['start']
        assert shift(o['start'],o['axis'],10*o['length']*o['sign'])==o['end']
    assert len(set(o['cell']for o in w.values()))==len(w)
    for scar in q['scars']:assert scar['slot']==w[scar['host']]['length']
    assert not set(w)&set(q['removed'])
    return w
stats=dict(ticks=0,proposals=0,grants=0,births=0,draws=0,attachments=0,cuts=0,resource_denials=0)
for case,v in data['cases'].items():
    cap=5 if case=='cap-release' else 14;prev=None
    for h in v['history']:
        a,b=h['pre'],h['post']; wa,wb=geom(a),geom(b); buds=ids(a['buds'])
        assert a['tick']+1==b['tick']
        if prev is not None:
            exp=set(ids(prev['wood']))
            for c in h['cuts']:
                p=ids(prev['wood']);o=p[c['host']];assert o['radius']>=4 and 1<c['slot']<o['length']
                roots={i for i,x in p.items()if x['parent']==c['host'] and x['slot']>=c['slot']}
                # independently climb ancestor chains.
                rm=set()
                for i in p:
                    j=i
                    while j>=0:
                        if j in roots:rm.add(i);break
                        j=p[j]['parent']
                assert set(c['removed'])==rm
                exp-=rm;assert wa[c['host']]['length']==c['slot']
                assert all(buds[i]['slot']==c['slot']-1 and buds[i]['host']==c['host'] and buds[i]['ready']==a['tick']+1 for i in c['activated'])
            assert set(wa)==exp and a['total']==prev['total'] and a['next_id']==prev['next_id']
        stats['cuts']+=len(h['cuts'])
        # Independent enumeration of expected eligible proposals.
        proposals={}
        for i,o in wa.items():
            ph=stage(o,wa,a['scars'])
            if ph.startswith('active'):
                k='long' if ph.endswith('long') else 'radial';proposals[k,i]=(1,2)if k=='long'else(2,1)
        drawmap=dict(h['draws'])
        for i,x in buds.items():
            if x['ready']>a['tick'] or x['slot']>=wa[x['host']]['length']:continue
            if any((z['parent'],z['slot'],z['sign'])==(x['host'],x['slot'],x['sign'])for z in wa.values()):continue
            if any((z['host'],z['slot'])==(x['host'],x['slot'])for z in a['scars']):continue
            proposals['birth',i]=(2,3)
            u=int(hashlib.sha256(f"11:{a['tick']}:bud:{i}".encode()).hexdigest()[:8],16)
            assert drawmap[i]==u
        assert set(drawmap)=={i for k,i in proposals if k=='birth'}
        p=h['proposals'];assert {(z['kind'],z['key']):(z['w'],z['c'])for z in p}==proposals
        assert len(p)==len(proposals) and p==sorted(p,key=rank)
        for z in p:
            if z['kind']=='birth':
                x=buds[z['key']];assert z['draw']==drawmap[z['key']]
                assert z['cells']==(x['cells'] if z['draw']%4 else x['cells'][::-1])
                assert z['wait']==x['wait']
            else:assert z['wait']==wa[z['key']]['wait']
        # Reconstruct stable greedy reservation by comparing cumulative accepted cost,
        # capacity, and list of unoccupied candidate cells. No model code imports.
        used=[o['cell']for o in wa.values()];paid=[0,0];count=len(wa);chosen=[]
        for z in p:
            possible=(paid[0]+z['w']<=h['budget'][0] and paid[1]+z['c']<=h['budget'][1])
            free=[c for c in z['cells']if c not in used];birth=z['kind']=='birth'
            if birth:possible=possible and count<cap and bool(free)
            if not possible:
                stats['resource_denials']+=int(paid[0]+z['w']>h['budget'][0] or paid[1]+z['c']>h['budget'][1]);continue
            cell=free[0]if birth else None
            if birth:used.append(cell);count+=1
            chosen.append(dict(z,cell=cell));paid[0]+=z['w'];paid[1]+=z['c']
        assert chosen==h['grants'] and [h['budget'][i]-paid[i]for i in range(2)]==h['remaining']
        assert [a['total'][i]+paid[i]for i in range(2)]==b['total']
        grants={(z['kind'],z['key'])for z in chosen}
        for i,o in wa.items():
            q=wb[i];assert q['length']==o['length']+int(('long',i)in grants)
            assert q['radius']==o['radius']+int(('radial',i)in grants)
            assert q['phase']==stage(q,wb,b['scars'])
        assert len(wb)<=cap
        new=set(wb)-set(wa);assert new==set(range(a['next_id'],b['next_id']))
        assert new=={x['id']for x in h['born']}
        for record,z in zip(h['born'],[z for z in chosen if z['kind']=='birth']):
            i=record['id'];x=buds[z['key']];o=wb[i]
            assert (o['parent'],o['slot'],o['sign'],o['cell'])==(x['host'],x['slot'],x['sign'],z['cell'])
            assert (o['born'],o['length'],o['radius'])==(b['tick'],1,1)
            assert record['tick']==b['tick'] and record['draw']==z['draw']
            assert all((x['host'],x['slot'])!=(s['host'],s['slot']) for s in a['scars'])
        assert b['births']==a['births']+h['born']
        stats['ticks']+=1;stats['proposals']+=len(p);stats['grants']+=len(chosen);stats['births']+=len(new);stats['draws']+=len(drawmap);stats['attachments']+=len(wb)-1
        prev=b
    assert prev==v['final']
    if v['second'] is not None:
        assert any(z['host']==v['first'] and z['tick']>v['second'] and z['slot']==1 for z in prev['births'])
print('INDEPENDENT REPLAY PASS',json.dumps(stats))
Path('verify-results.json').write_text(json.dumps(stats,indent=2)+'\n')
