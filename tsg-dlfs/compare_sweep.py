import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tsg-canopy-foundation'))
from pixels import read_png
p=Path('results/native-sweep')
def compare(a,b):
 shape,x=read_png(p/(a+'.png'));shape2,y=read_png(p/(b+'.png'));assert shape==shape2
 w,h,c=shape;bg=x[:3]
 roi=[i for i in range(w*h) if x[i*c:i*c+3]!=bg or y[i*c:i*c+3]!=bg]
 total=0;maxd=0;changed=0;gt8=0
 for i in roi:
  d=[abs(x[i*c+j]-y[i*c+j]) for j in range(3)]
  total+=sum(d);maxd=max(maxd,*d);changed+=any(d);gt8+=max(d)>8
 return dict(roi=len(roi),changed=changed,above8=gt8,mae=total/(3*len(roi)),max=maxd)

r={}
for d in ["0.01","0.025","0.05","0.1","0.2","0.65"]:
 a="shift-"+d+"-direct";b="shift-"+d+"-stale";auto="shift-"+d+"-auto"
 r[d]={"stale":compare(a,b),"auto":compare(a,auto)}
 assert r[d]["auto"]["changed"]==0
 print(d,r[d],flush=True)
(Path("results")/"pixel-metrics-sweep.json").write_text(json.dumps(r,indent=2))
