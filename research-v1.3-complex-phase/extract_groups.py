"""Exact group-center inputs for the v1.1 shader phase definitions, from frozen geometry."""
import json,sys,collections,csv
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2])
with out.open('w',newline='') as f:
 wr=csv.writer(f,lineterminator="\n");wr.writerow(['species','group','x','y','z','vertices'])
 for s in ['camphor','pine','ginkgo','cedar']:
  md=json.loads((root/s/'model.json').read_text());groups=collections.defaultdict(lambda:[0.,0.,0.,0])
  for l in md['base']:
   a=groups[l['group']]
   for v in l['verts']:
    for i in range(3):a[i]+=v[i]
    a[3]+=1
  for k,v in sorted(groups.items(),key=lambda x:str(x[0])):
   wr.writerow([s,k,*(v[i]/v[3] for i in range(3)),v[3]])
print('group center snapshot',sum(1 for _ in out.open())-1)
