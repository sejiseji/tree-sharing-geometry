"""U06-E: bounded candidate selection under finite geometric environmental costs.
Not botanical growth, irradiance, collision geometry, or optical rendering."""
import json, math, hashlib, collections, argparse, time, random
import os
from pathlib import Path
from copy import deepcopy
P=Path(__file__).resolve().parent
SRC=Path(os.environ.get('TSG_SOURCE_ROOT',str(P.parent/'tsg-density-crown-trial')))
SPECIES=('camphor','pine','ginkgo','cedar')
VOX=0.5; CAP=0.45; WSPACE=12; WLIGHT=2; WSHADE=6; WMOVE=1
def mean(v): return tuple(sum(p[i] for p in v)/len(v) for i in range(3))
def dist(a,b):return math.dist(a,b)
def extract(spec):
    f=SRC/spec/'model.json';d=json.loads(f.read_text())
    records=[];rejected=0;fixed=0;mx=0;identity=0
    for a,b in zip(d['base'],d['authored'],strict=True):
        assert (a['id'],a['group'],a['tip'],a['faces'],a['color'],len(a['verts']))==(b['id'],b['group'],b['tip'],b['faces'],b['color'],len(b['verts']))
        if 'corner_colors' in a:assert a['corner_colors']==b['corner_colors']
        a0,b0=mean(a['verts']),mean(b['verts']);delta=tuple(y-x for x,y in zip(a0,b0));m=dist(a0,b0);mx=max(mx,m)
        assert max(abs((q-p)-delta[j])for v,w in zip(a['verts'],b['verts'])for j,(p,q) in enumerate(zip(v,w)))<0.00005,(spec,a['id'])
        if a['tip']:assert a['verts']==b['verts'];fixed+=1
        allowed=not a['tip'] and 1e-6<m<=CAP
        if not a['tip'] and m>CAP:rejected+=1
        if m<=1e-6:identity+=1
        records.append({'id':a['id'],'group':a['group'],'tip':a['tip'],'base':[round(x,7)for x in a0],'auth':[round(x,7)for x in b0] if allowed else [round(x,7)for x in a0],'use_auth':allowed})
    assert len(records)==len(d['base']) and len(set(x['id']for x in records))==len(records)
    info={'source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'records':len(records),'groups':len(set(x['group']for x in records)),'fixed_tips':fixed,'over_cap':rejected,'identity':identity,'max_source_move_m':mx,'approved':sum(x['use_auth']for x in records)}
    return {'species':spec,'info':info,'records':records}
def world(v,placement):
    x,y,z=v;cx,cy,angle=placement;c,s=math.cos(angle),math.sin(angle)
    return x*c-y*s+cx,x*s+y*c+cy,z
def cell(p):return tuple(math.floor(x/VOX)for x in p)
def keys(counter):
    c=collections.Counter()
    for k,v in counter.items():c[k[:2]]+=v
    return c
def difference(old,new):
    return {k:new.get(k,0)-old.get(k,0)for k in old.keys()|new.keys() if new.get(k,0)!=old.get(k,0)}
def groups(f,placements,disabled=()):
    G=collections.defaultdict(list)
    for r in f['records']:G[r['group']].append(r)
    out={}
    for t,p in placements.items():
        for gid,rs in sorted(G.items()):
            if (t,gid) in disabled:continue
            options=[]
            for mode in ('base','auth'):
                v=collections.Counter(cell(world(r[mode],p))for r in rs)
                options.append((v,keys(v)))
            out[t,gid]={'options':options,'count':len(rs),'changed':sum(r['use_auth']for r in rs)}
    return out
class Costs:
    def __init__(self,G,selection,shade):
        self.G=G;self.x=dict(selection);self.shade=shade
        self.space=collections.defaultdict(collections.Counter);self.light=collections.defaultdict(collections.Counter)
        for (t,g),b in self.x.items():
            for mp,counts in zip((self.space,self.light),G[t,g]['options'][b]):
                for cell,n in counts.items():mp[cell][t]+=n
    def shade_count(self,v):return sum(n for c,n in v.items()if c[:2] in self.shade and c[2]<self.shade[c[:2]])
    def parts(self):
        def cross(mp):
            return sum((sum(c.values())**2-sum(x*x for x in c.values()))//2 for c in mp.values())
        sha=sum(self.shade_count(self.G[g]['options'][b][0])for g,b in self.x.items())
        moves=sum(self.G[g]['changed'] for g,b in self.x.items() if b)
        return cross(self.space),cross(self.light),sha,moves
    def delta(self,g):
        b=self.x[g];t=g[0];a=self.G[g]['options'];dif=[difference(x,y)for x,y in zip(a[b],a[1-b])]
        ds=0;dl=0
        for dic,mp,i in zip(dif,(self.space,self.light),range(2)):
            v=sum(q*(sum(mp.get(k,{}).values())-mp.get(k,{}).get(t,0))for k,q in dic.items())
            if i==0:ds=v
            else:dl=v
        sh=self.shade_count(a[1-b][0])-self.shade_count(a[b][0])
        dm=(1-2*b)*self.G[g]['changed']
        return (ds,dl,sh,dm),dif
    def flip(self,g,dif):
        t=g[0]
        for dic,mp in zip(dif,(self.space,self.light)):
            for key,v in dic.items():
                mp[key][t]+=v
                assert mp[key][t]>=0
                if not mp[key][t]:del mp[key][t]
                if not mp[key]:del mp[key]
        self.x[g]=1-self.x[g]
def cost(p):return sum(a*b for a,b in zip(p,(WSPACE,WLIGHT,WSHADE,WMOVE)))
def independent(f,placements,select,shade,disabled=()):
    # Rebuild from individual record centroids, independent of group counters/keys.
    S={};L={};sh=mv=0
    for t,p in sorted(placements.items()):
        for r in f['records']:
            if (t,r['group']) in disabled:continue
            b=select[t,r['group']]
            v=r['auth'] if b else r['base'];c=cell(world(v,p))
            a=S.setdefault(c,{})
            a[t]=a.get(t,0)+1
            a=L.setdefault(c[:2],{})
            a[t]=a.get(t,0)+1
            sh+=int(c[:2] in shade and c[2]<shade[c[:2]])
            mv+=int(b and r['use_auth'])
    def pair(mp):
        return sum(x*y for d in mp.values()for i,x in d.items()for j,y in d.items()if i<j)
    return pair(S),pair(L),sh,mv
def run(f,placements,shade=None,initial=None,reverse=False,disabled=()):
    G=groups(f,placements,disabled);shade=shade or {}
    init={g:int((initial or {}).get(g,0))for g in G}
    E=Costs(G,init,shade)
    before=E.parts();assert before==independent(f,placements,E.x,shade,disabled)
    steps=[];proposals=0;full_checks=1
    for sweep in range(40):
        n=0
        for g in sorted(G,reverse=reverse):
            d,dif=E.delta(g);proposals+=1
            if cost(d)<0:
                # compare exact full potential plus all components independently before/after accepted flip;
                # expensive oracle deliberately not part of adaptive runtime timings.
                old=E.parts();E.flip(g,dif);new=E.parts()
                assert tuple(x+y for x,y in zip(old,d))==new
                steps.append({'sweep':sweep,'group':list(g),'mode':E.x[g],'delta':list(d),'cost':cost(new)})
                n+=1
        exact=independent(f,placements,E.x,shade,disabled);assert exact==E.parts();full_checks+=1
        if n==0:break
    else:raise AssertionError('iteration cap')
    assert all(cost(E.delta(g)[0])>=0 for g in G)
    after=E.parts()
    return {'before':list(before),'after':list(after),'before_cost':cost(before),'after_cost':cost(after),'proposals':proposals,'accepted':len(steps),'checks':full_checks,'sweeps':sweep+1,'moves':steps,'selected':[[t,g,b]for (t,g),b in sorted(E.x.items())]}
def neg():
    # stale support: leaving old occupied cell matters just as entering new one.
    # Empty destination has no current competitors but removal from a crowded cell decreases cost.
    G={(0,0):{'options':[(collections.Counter({(0,0,0):1}),collections.Counter({(0,0):1})),(collections.Counter({(1,0,0):1}),collections.Counter({(1,0):1}))],'changed':1},
       (1,0):{'options':[(collections.Counter({(0,0,0):2}),collections.Counter({(0,0):2})),(collections.Counter({(1,0,0):2}),collections.Counter({(1,0):2}))],'changed':2}}
    E=Costs(G,{(0,0):0,(1,0):0},{})
    d,dif=E.delta((0,0));assert d==(-2,-2,0,1) and cost(d)<0
    # Two independently favorable proposals cannot both be committed simultaneously:
    # both move into same empty cell and all competition returns, plus movement penalty.
    assert cost(E.delta((1,0))[0])<0
    doub=Costs(G,{(0,0):1,(1,0):1},{});assert cost(doub.parts())>cost(E.parts())
    E.flip((0,0),dif);assert E.parts()==(0,0,0,1) and cost(E.delta((1,0))[0])>0
    # absence of a neighbour releases competition but external shade still changes choice.
    solo=Costs({(0,0):G[0,0]},{(0,0):0},{(0,0):4})
    assert solo.parts()==(0,0,1,0) and cost(solo.delta((0,0))[0])<0
    # projected competition can occur without shared 3D cell
    A={ (0,0):G[0,0], (1,0):{'options':[(collections.Counter({(0,0,9):1}),collections.Counter({(0,0):1}))]*2,'changed':0}}
    E=Costs(A,{(0,0):0,(1,0):0},{});assert E.parts()[:2]==(0,1)
    # tie must not move; costs strictly descend, finite choices terminate
    assert cost((0,0,0,0))==0
def randomized():
    rng=random.Random(8101);trials=300
    for i in range(trials):
        G={}
        for t in range(3):
            for g in range(3):
                a=[]
                for b in range(2):
                    cnt=collections.Counter((rng.randrange(4),rng.randrange(4),rng.randrange(5))for _ in range(10))
                    a.append((cnt,keys(cnt)))
                G[t,g]={'options':a,'changed':rng.randrange(10)}
        select={g:rng.randrange(2)for g in G};shade={(1,1):3,(2,3):2};C=Costs(G,select,shade)
        for g in sorted(G):
            old=C.parts();delta,dif=C.delta(g)
            next=dict(C.x);next[g]=1-next[g];D=Costs(G,next,shade)
            assert D.parts()==tuple(x+y for x,y in zip(old,delta))
            C.flip(g,dif);assert C.parts()==D.parts()
    return trials*9
def run_all(refresh=False):
    if refresh or not (P/'fixture.json').is_file():
        fixtures={s:extract(s)for s in SPECIES}
        (P/'fixture.json').write_text(json.dumps(fixtures,separators=(',',':')))
    else:fixtures=json.loads((P/'fixture.json').read_text())
    result={}
    for spec,f in fixtures.items():
        spacing={'camphor':5.0,'pine':5.1,'ginkgo':4.8,'cedar':3.1}[spec]
        alone={1:(0,0,0)}
        forest={0:(-spacing,-.20,.35),1:(0,0,0),2:(spacing,.30,-.40)}
        shade={(x,y):24 for x in range(-2,6)for y in range(-7,7)}
        start=run(f,alone);crowd=run(f,forest)
        sh=run(f,forest,shade,{(t,g):b for t,g,b in crowd['selected']})
        after=run(f,alone,{}, {(t,g):b for t,g,b in sh['selected'] if t==1})
        assert start['after'][3]==after['after'][3]==0
        reverse=run(f,forest,reverse=True)
        # Explicit U05-like removal of foliage groups on the two neighbouring sides.
        # This is a finite support test only, not cutting/regrowing actual branch geometry.
        distances=collections.defaultdict(list)
        for t in (0,2):
            for r in f['records']:
                x,y,z=world(r['base'],forest[t])
                distances[t,r['group']].append(abs(x))
        disabled=set()
        for t in (0,2):
            ranked=sorted((sum(v)/len(v),g)for g,v in distances.items()if g[0]==t)
            disabled.update(g for _,g in ranked[:max(1,len(ranked)//4)])
        pr=run(f,forest,{}, {(t,g):b for t,g,b in crowd['selected']},disabled=disabled)
        result[spec]={'info':f['info'],'placements':{'alone':alone,'forest':forest},'shade_cells':[[x,y,z]for (x,y),z in shade.items()],'alone':start,'crowd':crowd,'shade':sh,'remove_neighbours':after,'reverse':reverse,'prune':pr,'removed_groups':[list(x)for x in sorted(disabled)]}
        print(spec,'groups',f['info']['groups'],'approved',f['info']['approved'],'cap reject',f['info']['over_cap'],'crowd',crowd['before'],crowd['after'],'shade after',sh['after'],'return',after['after'],'reverse',reverse['after'],'prune',len(disabled),pr['accepted'],pr['before'],pr['after'],flush=True)
    neg();n=randomized();print('negative cases 5, randomized delta checks',n,'PASS')
    (P/'results.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--refresh-fixture',action='store_true');args=parser.parse_args();run_all(args.refresh_fixture)
