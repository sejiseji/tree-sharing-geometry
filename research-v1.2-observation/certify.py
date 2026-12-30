"""Pixel-domain certificates for finite, individually measured states only.
Run with Blender's Python/NumPy. No inference for unsampled viewpoints or wind times."""
import sys,json,numpy as np,bpy
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);species=sys.argv[sys.argv.index('--')+2]
p=root/species;plan=json.loads((root/'plan.json').read_text());keys=json.loads((root/'keys.json').read_text())
meta=json.loads((p/'metadata.json').read_text())
def read(path):
 im=bpy.data.images.load(str(path),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
 return np.rint(np.clip(a.reshape(h,w,4)[::-1,:,:3],0,1)*255).astype(np.int16)
def mask(a,bg):return np.max(abs(a-bg),axis=2)>8
# Fixed thresholds, no general perceived quality claim: relative silhouette + absolute pixel change,
# background gap and mean RGB change over the union of the foliage masks.
floors=[1.,.78,.72,.46]; diff_caps=[0.,.010,.008,.003]
sky_caps=[0.,.08,.14,.20]; rgb_caps=[0.,.14,.15,.18]
rows={};stats=[]
for i,obs in enumerate(plan):
 if not obs['certify']:continue
 a=[read(p/f'c-{i:03d}-{j}.png') for j in range(4)];w=read(p/f'c-{i:03d}-w.png')
 bg=a[0][0,0];wood=mask(w,bg);r=mask(a[0],bg)&~wood
 ys,xs=np.nonzero(r);assert len(ys)>0,(species,i)
 roi=np.zeros_like(r);roi[max(0,ys.min()-4):min(len(r),ys.max()+5),max(0,xs.min()-4):min(r.shape[1],xs.max()+5)]=True
 roi&=~wood;sky=roi&~r
 ok=[True];metrics=[{'iou':1.,'screen_diff':0.,'sky_lost':0.,'rgb_union':0.}]
 for j in range(1,4):
  m=mask(a[j],bg)&~wood;union=r|m
  iou=float((r&m).sum()/max(1,union.sum()))
  diff=float((np.max(abs(a[0]-a[j]),axis=2)>20).mean())
  lost=float((sky&m).sum()/max(1,sky.sum()))
  rgb=float(abs(a[0]-a[j])[union].mean()/255) if union.any() else 0.
  metrics.append(dict(iou=iou,screen_diff=diff,sky_lost=lost,rgb_union=rgb))
  ok.append(bool(iou>=floors[j] and diff<=diff_caps[j] and lost<=sky_caps[j] and rgb<=rgb_caps[j]))
 transition=[];trans_diff=[]
 for old in range(4):
  diffs=[float((np.max(abs(a[old]-a[j]),axis=2)>20).mean()) for j in range(4)]
  trans_diff.append(diffs);transition.append([bool(d<=.008) for d in diffs])
 assert keys[i] not in rows
 rows[keys[i]]={'ok':ok,'transition':transition,'metrics':metrics,'transition_diff':trans_diff,'idx':i}
 stats.append(ok)
data={'context':meta['context'],'policy':{'iou_floor':floors,'screen_delta_max':diff_caps,'sky_lost_max':sky_caps,'rgb_union_max':rgb_caps,'transition_screen_max':.008},'rows':rows}
(p/'cert.json').write_text(json.dumps(data, separators=(',',':')))
print(species,'finite observations',len(rows),'accepted by level',np.array(stats).sum(axis=0).tolist())
