import json,collections
from simulate import C,initial,direct,state_digest
dry=[json.loads(l) for l in open('results/history.jsonl')]
wet,_,_=direct(False)
es=[initial(),initial()];reports=[]
for t in range(len(dry)):
 for i,gs in enumerate((dry[t]['grants'],wet[t][0])):
  for o in gs:es[i][o]+=1
 if t+1 in (18,36,44,52,72,96,150,200):
  traces=[]
  for e in es:
   traces.append([{'root_stages':sum(e[i] for i,o in enumerate(C) if o['tree']==j and o['role']=='root'),
                   'leaf_stages':sum(e[i] for i,o in enumerate(C) if o['tree']==j and o['role']=='leaf')} for j in range(3)])
  reports.append({'t':t+1,'dry':traces[0],'normal':traces[1]})
with open('results/drought-control.json','w') as f:json.dump(reports,f,indent=2)
print(json.dumps(reports,indent=2))
