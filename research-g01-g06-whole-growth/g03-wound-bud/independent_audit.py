"""Independent exhaustive distance oracle; exports raw integers to Rust."""
import json,math,subprocess,os,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent;P=D/'results'
m=json.loads((P/'source_buds.json').read_text());f=json.loads((P/'bud_probabilities.json').read_text())
bank=[]
for i in range(16):
    a=math.tau*i/16
    for run,rise in ((300,60),(240,140),(140,260)):
        bank.append((round(run*math.cos(a)/4)*4,round(run*math.sin(a)/4)*4,round(rise/4)*4))
with tempfile.TemporaryDirectory() as t:
    p=Path(t);out=[]
    for j,r in enumerate(f):
        q=m[r['tree']];goal=(300,0,60) if r['goal']=='wide' else (140,0,260)
        for x in q['states']['cut']['points']:out.append('P '+str(j)+' '+' '.join(map(str,x)))
        buds={b['id']:b for b in q['buds']}
        for bid,i,eligible,pressure,score,weight in r['rows']:
            b=buds[bid];w=q['wound'];v=bank[i]
            # Structural flag is computed without consulting b.live.
            ok=b['slot']!=w['slot'] and b['slot'] not in q['occupied'] and bid>=q['wood_count'] and b['host']==0
            fields=[j,bid,i,*b['p'],*b['normal'],*w['p'],*v,*goal,r['intent'],int(ok),int(eligible),pressure,score,weight]
            out.append('R '+' '.join(map(str,fields)))
        for seed,(idx,ticket) in enumerate(r['samples']):out.append(f'S {j} {seed} {idx} {ticket}')
    (p/'in').write_text('\n'.join(out))
    rust=os.environ.get('RUSTC','rustc')
    subprocess.run([rust,'-O',str(D/'audit.rs'),'-o',str(p/'audit')],check=True)
    subprocess.run([str(p/'audit'),str(p/'in')],check=True)
