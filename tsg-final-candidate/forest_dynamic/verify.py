"""Independent chronology audit, no model imports."""
import json
from pathlib import Path
P=Path(__file__).parent
data=json.loads((P/'timeline.json').read_text());fixture=json.loads((P/'fixture.json').read_text())
buds={b['id']:b for b in fixture['buds']};current={k:(500,0,v['start_mm'],[])for k,v in buds.items()}
for t in data['ticks']:
    active=set(t['active_trees'])
    expected={k for k,v in buds.items()if v['tree'] in active}
    assert {r['bud'] for r in t['updates']}==expected and len(t['updates'])==len(expected)
    for r in t['updates']:
        k=r['bud'];b=buds[k];old_goal,old_credit,tip,ss=current[k]
        raw=r['raw_target'];assert 0<=raw<=1000
        delta=raw-old_goal;ng=old_goal+(150 if delta>150 else -150 if delta< -150 else delta)
        assert ng==r['goal'];credit=old_credit+ng;end=[x+y for x,y in zip(tip,b['step_mm'])]
        assert r['probe_cell']==[n//1000 for n in end]
        if credit>=2400:
            s=r['appended'];assert s=={'id':f'{k}:{len(ss)}','tick':t['tick'],'start_mm':tip,'end_mm':end}
            credit-=2400;ss.append(s);tip=end
        else:assert r['appended'] is None
        assert credit==r['credit'];current[k]=(ng,credit,tip,ss)
for b in data['buds']:
    g,c,tip,ss=current[b['id']]
    assert (b['goal'],b['credit'],b['segments'])==(g,c,ss)
print('Independent chronological audit:',sum(len(t['updates'])for t in data['ticks']),'bud transitions;',sum(len(b['segments'])for b in data['buds']),'append-only segments PASS')
