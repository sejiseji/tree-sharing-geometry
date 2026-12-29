import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tsg-canopy-foundation'))
from pixels import read_png
p=Path('results/native-depth')
pairs=[('fixed-direct','fixed-split'),('fixed-direct','fixed-proxy'),('fixed-direct','no-wood-proxy'),('object-direct','object-stale'),('object-direct','object-auto'),('moved-direct','moved-stale'),('moved-direct','moved-auto'),('fixed-direct','return-cached')]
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
for a,b in pairs:
 r[b]=compare(a,b);print(a,b,r[b])
# Binary alpha: no multisample resolve in this restricted test.
shape,v=read_png(p/'rear-bake.png');assert shape[2]==4
r['bake_alpha_values']=sorted(set(v[3::4]))
(Path('results')/'pixel-metrics-depth.json').write_text(json.dumps(r,indent=2))
