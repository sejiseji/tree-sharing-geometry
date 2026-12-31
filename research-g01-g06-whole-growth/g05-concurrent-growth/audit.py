"""Independent retained/pruned graph and shared resource pool verification."""
import json,math,os,sys,subprocess,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'results';sys.path.insert(0,str(D/'source'))
from organ_codec import decode
R=json.loads((D/'source/registry.json').read_text());m=json.loads((P/'source_buds.json').read_text())
rep=json.loads((P/'concurrent.json').read_text());name=rep['tree'];rr=R[name];w=rr['wood_layout'];dead=set(m[name]['states']['cut']['wood_removed']);branches=rep['branches'];ids={a['id']:a for a in branches}
aids=[v for a in branches for v in (a['id'],a['bud'])];assert len(aids)==len(set(aids)) and min(aids)>=len(w)
tv=decode((D/'source/trunk.tsgo').read_bytes())[0];bv=decode((D/'source/branch.tsgo').read_bytes())[0]
used=set();maxgap=0;retained=set();out=[];j=0
for a in branches:
    i=a['parent'];slot=a['slot'];v=a['vertex'];p=a['anchor'];g=a['gen']
    assert (i,slot,v) not in used;used.add((i,slot,v))
    if a['old_parent']:
        assert i not in dead and g==1
        if i==0:
            src=tv;off=rr['channels']['trunk']['v0'];K=w[0][5];assert slot!=rep['wound']['slot'] and math.dist(p,rep['wound']['world'])>=.12
        else:
            src=bv;off=rr['channels']['branch']['v0']-w[9][3]+w[i][3];K=w[i][5];assert w[i][2]==1 and slot not in {r[1]for r in w if r[0]==i};retained.add(i)
        q=src[off+slot*K+v]
    else:
        par=ids[i];assert par['gen']==g-1 and par['ready']==(g-1)*8 and par['lineage']==a['lineage']
        assert 0<slot<len(par['rings'])-1
        q=par['rings'][slot][v]
    assert math.dist(p,q)<1e-7
    center=[sum(x[k]for x in a['child_first_ring'])/len(a['child_first_ring'])for k in range(3)]
    maxgap=max(maxgap,math.dist(p,center));assert maxgap<2e-6
    c=a['choice']
    if 'bank' in c:
        for p in c['points']:out.append('P '+str(j)+' '+' '.join(map(str,p)))
        for bi,b in enumerate(c['bank']):
            fields=[j,bi,*b,*c['normal'],*c['goal'],*c.get('heading',(0,0,0)),c.get('intent',2),c['pressure'][bi],c['score'][bi],c['weight'][bi]]
            out.append('R '+' '.join(map(str,fields)))
        out.append('S '+str(j)+' '+str(c['seed'])+' '+str(c['idx'])+' '+str(c['ticket']));j+=1
assert retained==set(rep['old_hosts'])
states={i:0 for i in ids};stock=[0,0];inc=[0,0];spend=[0,0];by_tick={}
for row in rep['ledger']:by_tick.setdefault(row[0],[]).append(row)
for tick,rows in sorted(by_tick.items()):
    assert {r[2]for r in rows}=={'pruned','retained'}
    for _,i,line,parent,old,new,iw,ic,rw,rc in rows:
        a=ids[i];assert a['gen']==tick//8+1 and line==a['lineage'] and states[i]==old and new==old+1
        if not a['old_parent']:assert states[parent]==8
        stock[0]+=iw;stock[1]+=ic;inc[0]+=iw;inc[1]+=ic
        stock[0]-=1;stock[1]-=2;spend[0]+=1;spend[1]+=2;assert stock==[rw,rc] and min(stock)>=0;states[i]=new
    assert stock==[0,0]
assert set(states.values())=={8} and inc==spend==rep['income']==rep['spent']
print('PASS',len(branches),'actual surface attachments,',len(retained),'retained parent branches,',len(rep['ledger']),'grants, both lineages active every tick, max gap m',maxgap,'unified supply',inc)
with tempfile.TemporaryDirectory() as t:
    p=Path(t);(p/'in').write_text('\n'.join(out));subprocess.run([os.environ.get('RUSTC','rustc'),'-O',str(D/'audit.rs'),'-o',str(p/'audit')],check=True);subprocess.run([str(p/'audit'),str(p/'in'),str(j)],check=True)
