import bpy,numpy as np,hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1])
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;arr=np.empty(w*h*4,np.float32);im.pixels.foreach_get(arr);bpy.data.images.remove(im);return np.rint(arr.reshape(h,w,4)[...,:3]*255).astype(np.int16)
out={}
for sp in ['cedar','camphor']:
 d=root/sp;rows=[]
 for view in range(2):
  for i in range(20):
   a=read(d/f'direct-{view}-{i:02}.png');b=read(d/f'complex-{view}-{i:02}.png')
   diff=abs(a-b);rows.append({'view':view,'frame':i,'mae':float(diff.mean()),'max':int(diff.max()),'changed_pixels':int((diff.max(axis=2)>0).sum()),'over20':int((diff.max(axis=2)>20).sum())})
 for key in ('moved','rotated','late'):
  a=(d/f'{key}-direct.png').read_bytes();b=(d/f'{key}-fallback.png').read_bytes();assert a==b,(sp,key,'fallback mismatch')
 out[sp]={'pairs':len(rows),'changed_pixels_total':sum(x['changed_pixels'] for x in rows),'max_mae_255':max(x['mae'] for x in rows),'max_component_delta_255':max(x['max'] for x in rows),'count_over20':sum(x['over20'] for x in rows),'translation_rotation_time_fallback_exact':True,'per_image':rows,'gpu':json.loads((d/'gpu.json').read_text())}
 print(sp, {k:v for k,v in out[sp].items() if k not in ['per_image']})
(root.parent/'results/gpu-verification.json').write_text(json.dumps(out,indent=2))
