import numpy as np,json,math
from pathlib import Path
import sys
p=Path(sys.argv[sys.argv.index('--')+1])
data=json.loads((p/'metrics.json').read_text())
CUT=json.loads(Path('results/split.json').read_text())['cut_godot_z']
def read(label):return np.fromfile(p/(label+'.rgb'),dtype=np.uint8).reshape(960,960,3).astype(np.int16)
def inspect(a,b):
 ma=np.any(a!=a[0,0],axis=2);mb=np.any(b!=a[0,0],axis=2);roi=ma|mb
 d=np.abs(a-b);per=d.mean(axis=2);peak=d.max(axis=2)
 n=int(roi.sum())
 # 16x16 tiles, 32+ foreground pixels.
 count=roi.reshape(60,16,60,16).sum(axis=(1,3))
 ts=per.reshape(60,16,60,16).sum(axis=(1,3))
 tilemax=float((ts[count>=32]/count[count>=32]).max()) if np.any(count>=32) else 0.0
 return dict(roi=n,mae=float(d[roi].mean()),bad_frac=float((peak[roi]>8).mean()),silhouette_iou=float((ma&mb).sum()/n),tilemax=tilemax,tile95=float(np.percentile(ts[count>=32]/count[count>=32],95)) if np.any(count>=32) else 0.0)
def allowed(q):
 return q['mae']<=3.0 and q['bad_frac']<=.06 and q['silhouette_iou']>=.98 and q['tilemax']<=30.0 and q['tile95']<=12.0
def temporal(a,b,ar,br):
 # deviation in frame-to-frame change, measured against corresponding directly rendered path.
 roi=np.any((a!=a[0,0])|(b!=b[0,0])|(ar!=ar[0,0])|(br!=br[0,0]),axis=2)
 return float(np.abs((b-a)-(br-ar))[roi].mean())
rows=[];prev={}
for s in data['samples']:
 l=s['label'];direct=read(l+'-direct');naive=read(l+'-naive');warp=read(l+'-warp')
 n=inspect(direct,naive);w=inspect(direct,warp)
 d=s['distance'];delta=max(abs(s['dx']),abs(s['dy']))
 f=960/(2*math.tan(math.radians(45)/2))
 # Screen displacement bound for planar proxy, conservatively use full encoded depth range.
 upper=f*delta*abs(1/(d-CUT)-1/(d+8))
 candidate='naive' if allowed(n) else 'warp' if allowed(w) else 'direct'
 # Finite calibrated path only. For unknown states no runtime validation certificate.
 chosen={'warp':warp,'naive':naive,'direct':direct}[candidate]
 tw=None;tn=None;tc=None
 if s['type']=='path' and d in prev:
  last=prev[d]
  tw=temporal(last[0],direct,last[2],warp);tn=temporal(last[0],direct,last[1],naive)
  tc=temporal(last[0],direct,last[3],chosen)
  if tc>4.5:
   candidate='direct';chosen=direct;tc=temporal(last[0],direct,last[3],chosen)
  assert tc<=4.5
 if s['type']=='path':prev[d]=(direct,naive,warp,chosen)
 rows.append(dict(**s,naive=n,warp=w,naive_pass=allowed(n),warp_pass=allowed(w),choice=candidate,plane_parallax_upper_px=upper,temporal_naive=tn,temporal_warp=tw,temporal_selected=tc))
# Evaluate measured pose samples separately from a blanket envelope prediction.
report={'budget':{'mae':3,'bad_frac':.06,'silhouette_iou':.98,'tilemax':30,'tile95':12,'temporal':4.5},'samples':rows,'summary':{}}
for d in (14,50):
 for kind in ('path','held'):
  subset=[r for r in rows if r['distance']==d and r['type']==kind]
  key=f'{d}_{kind}';report['summary'][key]={'count':len(subset),'naive_pass':sum(x['naive_pass'] for x in subset),'warp_pass':sum(x['warp_pass'] for x in subset),'either_pass':sum(x['choice']!='direct' for x in subset),'warp_mae_mean':float(np.mean([x['warp']['mae'] for x in subset])),'naive_mae_mean':float(np.mean([x['naive']['mae'] for x in subset]))}
  for lim in (.25,.5,1.0):
   pred=[x for x in subset if x['plane_parallax_upper_px']<=lim]
   report['summary'][key][f'bound_{lim}']={'count':len(pred),'pass_warp':sum(x['warp_pass'] for x in pred)}
(p/'audit-game.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report['summary'],indent=2))
for r in rows:
 print(r['label'],r['type'],r['dx'],r['dy'],'naive',round(r['naive']['mae'],3),r['naive_pass'],'warp',round(r['warp']['mae'],3),r['warp_pass'],'selected',r['choice'])
