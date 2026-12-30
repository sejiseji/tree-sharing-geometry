"""Independent audit of all accepted moves and source mesh contracts.
Does not import environment_layout.py or use its incremental counters."""
import json,math,hashlib
import os
from pathlib import Path
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent
F=json.loads((P/'fixture.json').read_text());R=json.loads((P/'results.json').read_text())
count=0;views=0;geometry=0
def scalar(x):return sum(a*b for a,b in zip(x,(12,2,6,1)))
def full(precomputed,sel,shade,removed):
    space=defaultdict(Counter);light=defaultdict(Counter);s=0;m=0
    for g,b in sel.items():
        assert g not in removed
        for cell,moved in precomputed[g][b]:
            t=g[0];space[cell][t]+=1;light[cell[0:2]][t]+=1
            s+=int(cell[0:2] in shade and cell[2]<shade[cell[0:2]]);m+=moved
    def cross(counter):
        total=0
        for d in counter.values():
            arr=sorted(d.items())
            for i,(_,a) in enumerate(arr):
                for _,b in arr[i+1:]:total+=a*b
        return total
    return cross(space),cross(light),s,m
for spec,fixture in F.items():
    r=R[spec];src=Path(os.environ.get('TSG_SOURCE_ROOT',str(P.parent/'tsg-density-crown-trial')))/spec/'model.json'
    assert hashlib.sha256(src.read_bytes()).hexdigest()==fixture['info']['source_sha256']
    model=json.loads(src.read_text())
    for a,b,z in zip(model['base'],model['authored'],fixture['records'],strict=True):
        assert (a['id'],a['group'],a['tip'])==(b['id'],b['group'],b['tip'])==(z['id'],z['group'],z['tip'])
        assert a['faces']==b['faces'] and a['color']==b['color']
        d=[q-p for p,q in zip(a['verts'][0],b['verts'][0])]
        assert max(abs((q-p)-d[i])for v,w in zip(a['verts'],b['verts'])for i,(p,q) in enumerate(zip(v,w)))<.00006
        assert not z['use_auth'] or (not z['tip'] and math.sqrt(sum(x*x for x in d))<.45003)
        assert not z['tip'] or a['verts']==b['verts']
        assert z['use_auth'] or z['base']==z['auth']
        geometry+=1
    def prep(kind):
        places={int(t):p for t,p in r['placements'][kind].items()}
        out=defaultdict(lambda:[[],[]])
        for t,(ox,oy,a) in places.items():
            c,s=math.cos(a),math.sin(a)
            for z in fixture['records']:
                for b,key in ((0,'base'),(1,'auth')):
                    x,y,h=z[key]
                    cell=(math.floor(2*(x*c-y*s+ox)),math.floor(2*(x*s+y*c+oy)),math.floor(2*h))
                    out[t,z['group']][b].append((cell,int(b and z['use_auth'])))
        return out
    stand=prep('alone');forest=prep('forest')
    final={}
    for name,p,prev in [('alone',stand,None),('crowd',forest,None),('shade',forest,'crowd'),('remove_neighbours',stand,'shade'),('reverse',forest,None),('prune',forest,'crowd')]:
        q=r[name];removed={tuple(g)for g in r['removed_groups']} if name=='prune' else set()
        shade={(x,y):z for x,y,z in r['shade_cells']} if name=='shade' else {}
        sel={g:(final[prev].get(g,0) if prev else 0) for g in p if g not in removed}
        val=full(p,sel,shade,removed)
        assert list(val)==q['before']
        for step in q['moves']:
            g=tuple(step['group']);assert sel[g]!=step['mode'];sel[g]=step['mode']
            new=full(p,sel,shade,removed)
            assert list(a-b for a,b in zip(new,val))==step['delta'],(spec,name,step)
            assert scalar(new)==step['cost'] and scalar(new)<scalar(val)
            val=new;count+=1
        assert list(val)==q['after'];assert [[t,g,s]for (t,g),s in sorted(sel.items())]==q['selected']
        final[name]=sel;views+=1
    print(spec,'six independent full-history scenarios PASS',flush=True)
print('independent direct accepted move checks',count,'scenarios',views,'source geometry records',geometry,'PASS',flush=True)
