import json,math
from pathlib import Path
import simulate as s
c=s.C; hist=[json.loads(l) for l in open('results/history.jsonl')]
wet,_,_=s.direct(False);es=[s.initial(),s.initial()];reports=[];snap={}
for t in range(max(len(hist),len(wet))):
 for i,g in enumerate((hist[t]['grants'] if t<len(hist) else [],wet[t][0] if t<len(wet) else [])):
  for o in g:es[i][o]+=1
 if t+1 in (36,52,72,96,len(wet)):snap[t+1]=es[1][:]
 if t+1 in (18,36,44,52,72,96,150,max(len(hist),len(wet))):
  reports.append({'t':t+1,**{k:[{'root_stages':sum(e[i] for i,o in enumerate(c) if o['tree']==j and o['role']=='root'),'leaf_stages':sum(e[i] for i,o in enumerate(c) if o['tree']==j and o['role']=='leaf')} for j in range(3)] for k,e in zip(('dry','normal'),es)}})
Path('results/drought-control.json').write_text(json.dumps(reports,indent=2))
Path('results/snapshots-wet.json').write_text(json.dumps({'snapshots':snap},separators=(',',':')))
with open('results/catalog.csv','w') as f:
 for o in c:
  data=[o['parent'],o['slot'],o['n'],int(s.domain(o)=='soil'),int(o['role']=='leaf'),o['tree']]
  data += [math.floor(x) for p in o['centers'] for x in p]
  f.write(','.join(map(str,data))+'\n')
with open('results/grants.csv','w') as f:
 for row in hist:f.write(','.join(map(str,row['grants']))+'\n')
