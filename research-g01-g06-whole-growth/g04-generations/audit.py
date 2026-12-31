"""Independent graph/geometry/ledger verification; Rust direct density oracle."""
import json,math,os,subprocess,tempfile,sys
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'results';sys.path.insert(0,str(D/'source'))
from organ_codec import decode
R=json.loads((D/'source/registry.json').read_text());m=json.loads((P/'source_buds.json').read_text());f=json.loads((P/'bud_probabilities.json').read_text());reports=json.loads((P/'generations.json').read_text())
tv=decode((D/'source/trunk.tsgo').read_bytes())[0]
out=[];j=0;maxgap=0;ledgers=0;branch_count=0
for rep in reports:
    name=rep['tree'];branches=rep['branches'];ids={a['id']:a for a in branches}
    source_ids=set(range(rep['old_wood_count']));all_ids=[v for a in branches for v in (a['id'],a['bud'])]
    assert len(all_ids)==len(set(all_ids)) and not source_ids.intersection(all_ids)
    assert [sum(a['gen']==g for a in branches)for g in range(1,5)]==[1,2,4,8]
    wound=rep['wound']['world'];rr=R[name];off=rr['channels']['trunk']['v0'];K=rr['wood_layout'][0][5]
    used=set()
    for a in branches:
        assert (a['parent'],a['slot'],a['vertex']) not in used;used.add((a['parent'],a['slot'],a['vertex']))
        p=a['anchor'];g=a['gen'];parent=a['parent'];slot=a['slot'];vertex=a['vertex']
        if parent:
            b=ids[parent];assert b['gen']==g-1 and b['ready']==(g-1)*8;assert 0<slot<len(b['rings'])-1
            q=b['rings'][slot][vertex]
        else:
            q=tv[off+slot*K+vertex];assert slot!=rep['wound']['slot'] and math.dist(p,wound)>=.12
            z=a['choice'];fixture=next(r for r in f if r['tree']==name and r['goal']=='wide' and r['intent']==2);assert fixture['rows'][z['g03_index']][0]==a['bud'] and fixture['rows'][z['g03_index']][5]>0
        assert math.dist(p,q)<1e-7
        center=[sum(v[i]for v in a['child_first_ring'])/len(a['child_first_ring'])for i in range(3)]
        error=math.dist(p,center);maxgap=max(maxgap,error);assert error<2e-6
        branch_count+=1
        if parent:
            c=a['choice']
            for p in c['points']:out.append('P '+str(j)+' '+' '.join(map(str,p)))
            for i,v in enumerate(c['bank']):
                fields=[j,i,*v,*c['normal'],*c['goal'],c['pressure'][i],c['score'][i],c['weight'][i]]
                out.append('R '+' '.join(map(str,fields)))
            out.append('S '+str(j)+' '+str(c['seed'])+' '+str(c['idx'])+' '+str(c['ticket']));j+=1
    states={a['id']:0 for a in branches};water=carbon=0
    by_tick={}
    for row in rep['ledger']:by_tick.setdefault(row[0],[]).append(row)
    for tick,rows in sorted(by_tick.items()):
        water+=len(rows);carbon+=2*len(rows)
        for _,i,parent,old,new,w,c in rows:
            assert ids[i]['gen']==tick//8+1 and states[i]==old and new==old+1
            assert not parent or states[parent]==8
            water-=1;carbon-=2;assert w==water and c==carbon and w>=0 and c>=0
            states[i]=new;ledgers+=1
    assert all(v==8 for v in states.values())
print('PASS graph:',branch_count,'actual mesh attachments; max base centroid gap m:',maxgap,'resource grants:',ledgers)
with tempfile.TemporaryDirectory() as t:
    p=Path(t);(p/'in').write_text('\n'.join(out));subprocess.run([os.environ.get('RUSTC','rustc'),'-O',str(D/'audit.rs'),'-o',str(p/'audit')],check=True);subprocess.run([str(p/'audit'),str(p/'in')],check=True)
