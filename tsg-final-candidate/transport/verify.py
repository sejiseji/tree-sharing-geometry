import csv,json,pathlib,collections,sys
P=pathlib.Path(__file__).resolve().parent
long='--long' in sys.argv; args=[a for a in sys.argv[1:] if a!='--long']; ticks=600 if long else 80; rowsdir=P/'results'/('long' if long else '.')
source=pathlib.Path(args[0]) if args else P.parents[1]/'tsg-growth-history/results/catalog.json'
if args and not source.is_file(): raise FileNotFoundError(source)
if source.exists():
    print('catalog derivation: checked original catalog')
    data=json.loads(source.read_text()); ids={x['id']:x for x in data}; mapped={}; counts=collections.Counter()
    for x in data:
        node='root' if x['role']=='root' else 'trunk' if x['parent']==-1 else 'crown'
        assert x['role'] in ['wood','leaf','root'] and x['tree'] in range(3)
        mapped[x['id']]=node; counts[x['tree'],node,x['role']]+=1
        if x['parent']>=0: assert ids[x['parent']]['tree']==x['tree']
    edges=collections.Counter((ids[x['id']]['tree'],mapped[x['parent']],mapped[x['id']]) for x in data if x['parent']>=0 and mapped[x['parent']]!=mapped[x['id']])
    assert all((a,b) in (('trunk','root'),('trunk','crown'),('crown','root')) for t,a,b in edges)
    meta={'source_count':len(data),'groups':[{'tree':t,'node':n,'role_counts':{r:c for (tt,nn,r),c in counts.items() if tt==t and nn==n}} for t in range(3) for n in ['root','trunk','crown']], 'contracted_edges':[{'tree':t,'from':a,'to':b,'count':c} for (t,a,b),c in sorted(edges.items())]}
    (P/'results/graph.json').write_text(json.dumps(meta,indent=2)+'\n')
else:
    print('catalog derivation: NOT checked; using frozen grouped counts')
    meta=json.loads((P/'results/graph.json').read_text())
assert meta['source_count']==30165==sum(sum(g['role_counts'].values()) for g in meta['groups'])
scenarios={}
for name in ('normal','dry'):
    rust=list(csv.reader((rowsdir/f'{name}.csv').open())); trace=[]; states=[[[0,0] for _ in range(3)] for _ in range(3)]; flights=[[[0,0] for _ in range(3)] for _ in range(3)]
    for tick in range(ticks):
        caps=(12,2,12) if name=='dry' and 12<=tick<44 else (12,12,12)
        # Independent exact integer allocation: priority order by (round,id).
        requests=sorted((round_,tree) for tree,cap in enumerate(caps) for round_ in range(cap))[:34]
        for tree in range(3):
            g=sum(i==tree for _,i in requests)
            before=[sum(row[k] for row in states[tree]+flights[tree]) for k in range(2)]
            merged=[[s[k]+f[k] for k in range(2)] for s,f in zip(states[tree],flights[tree])];merged[0][0]+=g
            r,t,c=merged; growth=[min(r[1],3),min(*t,1),0]
            r[1]-=growth[0];t[0]-=growth[1];t[1]-=growth[1]
            photo=min(c[0],5);c[0]-=photo;c[1]+=2*photo; growth[2]=min(*c,3);c[0]-=growth[2];c[1]-=growth[2]
            rw=min(r[0],12);tw=min(t[0],12);tc=min(t[1],12);cc=min(c[1],12)
            r[0]-=rw;t[0]-=tw;t[1]-=tc;c[1]-=cc
            states[tree]=[r,t,c]; flights[tree]=[[0,tc],[rw,cc],[tw,0]]
            used=[photo+growth[1]+growth[2],sum(growth)]
            after=[sum(row[k] for row in states[tree]+flights[tree]) for k in range(2)]
            assert [before[0]+g,before[1]+2*photo]==[after[k]+used[k] for k in range(2)]
            row=[tick,tree,g,2*photo,*used,*growth,*sum(states[tree],[]),*sum(flights[tree],[]),*before]
            assert row==list(map(int,rust[len(trace)])),(name,tick,tree,row,rust[len(trace)])
            trace.append({'scenario':name,'tick':tick,'tree':tree,'water_supply':g,'carbon_supply':2*photo,'used':dict(zip(['water','carbon'],used)), 'growth_permit':dict(zip(['root','trunk','crown'],growth)),'growth_allowed':dict(zip(['root','trunk','crown'],map(bool,growth))),'remaining':dict(zip(['root','trunk','crown'],states[tree])),'in_transit':dict(zip(['root','trunk','crown'],flights[tree]))})
    assert len(trace)==len(rust)==ticks*3
    scenarios[name]=trace
summaries={name:{str(tree):{role:sum(x['growth_permit'][role] for x in rows if x['tree']==tree) for role in ['root','trunk','crown']} for tree in range(3)} for name,rows in scenarios.items()}
assert summaries['dry']['1']['crown']<summaries['normal']['1']['crown']
(P/'results'/('integration-long.json' if long else 'integration.json')).write_text(json.dumps({'schema':'TSG-E02/1','scope':'finite abstract integer 9-node contracted graph; not plant physiology','resources':['water','carbon'],'latency_ticks':1,'tick_count':ticks,'dry_interval':[12,44],'scenarios':scenarios,'growth_totals':summaries},indent=2)+'\n')
print(f'{ticks*6} rows, {ticks*6*23} scalar fields, conservation and independent reference exact',summaries)
