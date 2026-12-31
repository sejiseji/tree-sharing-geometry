"""Independent source/parent identity, actual surface anchors, shared-resource and probability oracle."""
import json,math,sys,os,subprocess,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'results-refined';sys.path.insert(0,str(D/'source'))
from organ_codec import decode
R=json.loads((D/'source/registry.json').read_text());M=json.loads((P/'source_buds.json').read_text())
tv=decode((D/'source/trunk.tsgo').read_bytes())[0];bv=decode((D/'source/branch.tsgo').read_bytes())[0]
fixture=json.loads((P/'bud_probabilities.json').read_text())
out=[];j=0;all_count=0;grants=0;maxgap=0;outside=0
for name in ("broad","open","lean"):
    rep=json.loads((P/(name+'-growth.json')).read_text());rr=R[name];w=rr['wood_layout'];dead=set(M[name]['states']['cut']['wood_removed']);branches=rep['branches'];ids={a['id']:a for a in branches}
    used=set();seen=set();depth={};children={};lead_roots=0;terminals=0
    for a in branches:
        i=a['parent'];slot=a['slot'];v=a['vertex'];p=a['anchor'];g=a['gen']
        assert a['id']>=len(w) and a['bud']>=len(w) and a['id'] not in seen and a['bud'] not in seen
        seen.update((a['id'],a['bud']));assert (i,slot,v) not in used;used.add((i,slot,v))
        if a['old_parent']:
            assert i not in dead and g==1;depth[a['id']]=1;lead_roots+=1
            if i==0:
                src=tv;off=rr['channels']['trunk']['v0'];K=w[0][5]
                assert slot!=rep['wound']['slot'] and math.dist(p,rep['wound']['world'])>=.12
                sel=a['choice'];f=next(r for r in fixture if r['tree']==name and r['goal']=='wide' and r['intent']==2)
                assert f['rows'][sel['g03_index']][0]==a['bud'] and f['rows'][sel['g03_index']][5]>0
            else:
                src=bv;off=rr['channels']['branch']['v0']-w[9][3]+w[i][3];K=w[i][5]
                assert w[i][2]==1 and slot not in {r[1]for r in w if r[0]==i}
            q=src[off+slot*K+v]
        else:
            par=ids[i];assert par['kind']=='leader' and par['gen']==g-1 and par['lineage']==a['lineage'];assert 0<slot<len(par['rings'])-1
            q=par['rings'][slot][v];depth[a['id']]=depth[i]+1;children.setdefault(i,[]).append(a['kind'])
        assert depth[a['id']]==g and math.dist(p,q)<1e-7
        center=[sum(x[k]for x in a['child_first_ring'])/len(a['child_first_ring'])for k in range(3)]
        maxgap=max(maxgap,math.dist(p,center));assert maxgap<3e-6
        c=a['choice']
        if 'bank' in c:
            for q in c['points']:out.append('P '+str(j)+' '+' '.join(map(str,q)))
            for bi,b in enumerate(c['bank']):
                end=[p[z]+b[z]/100 for z in range(3)];valid=(sum(x*y for x,y in zip(b,c['normal']))>0 and sum(x*y for x,y in zip(b,c['heading']))>0 and any(b) and math.hypot(*end[:2])<=c['limit'][0]+2e-6 and .3-2e-6<=end[2]<=c['limit'][1]+2e-6)
                assert valid==c['valid'][bi],(name,a['id'],bi)
                fields=[j,bi,*b,*c['normal'],*c['goal'],*c['heading'],c['intent'],int(valid),c['pressure'][bi],c['score'][bi],c['weight'][bi]]
                out.append('R '+' '.join(map(str,fields)))
            out.append('S '+str(j)+' '+str(c['seed'])+' '+str(c['idx'])+' '+str(c['ticket']));j+=1
    for i,kinds in children.items():
        assert kinds.count('leader')<=1 and kinds.count('side')<=1
    for a in branches:
        if a['kind']=='side':assert a['id'] not in children;terminals+=1
    for l in ('pruned','retained'):
        assert max(depth[a['id']]for a in branches if a['lineage']==l)==rep['depths'][l]
    assert lead_roots<=9 and len(branches)<=lead_roots*(30+14)
    states={i:0 for i in ids};stock=[0,0];inc=[0,0];spend=[0,0];by_tick={}
    for row in rep['ledger']:by_tick.setdefault(row[0],[]).append(row)
    both=0
    for tick,rows in sorted(by_tick.items()):
        both+=len({r[3]for r in rows})==2
        for _,i,parent,line,old,new,iw,ic,rw,rc in rows:
            a=ids[i];assert a['gen']==tick//4+1 and line==a['lineage'] and states[i]==old and new==old+1
            if not a['old_parent']:assert states[parent]==4
            stock[0]+=iw;stock[1]+=ic;inc[0]+=iw;inc[1]+=ic;stock[0]-=1;stock[1]-=2;spend[0]+=1;spend[1]+=2
            assert stock==[rw,rc] and min(stock)>=0;states[i]=new
        assert stock==[0,0]
    assert set(states.values())=={4} and inc==spend==rep['income']
    all_count+=len(branches);grants+=len(rep['ledger'])
    print('PASS',name,'depths',rep['depths'],'branches',len(branches),'initial leader sectors',lead_roots,'terminal side shoots',terminals,'both-lineage ticks',both,'grants',len(rep['ledger']))
print('PASS total',all_count,'actual mesh attachments,',grants,'shared-pool grants, max base center error',maxgap)
with tempfile.TemporaryDirectory() as t:
    p=Path(t);(p/'in').write_text('\n'.join(out));subprocess.run([os.environ.get('RUSTC','rustc'),'-O',str(D/'audit.rs'),'-o',str(p/'audit')],check=True);subprocess.run([str(p/'audit'),str(p/'in'),str(j)],check=True)
