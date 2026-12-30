"""Independently read decoded sample images, comparing composition and timing samples."""
import OpenImageIO as oi,numpy as np,json,hashlib,sys
from pathlib import Path
P=Path(sys.argv[1]).resolve()
def read(path):
 im=oi.ImageInput.open(str(path));assert im is not None,path
 a=im.read_image(format=oi.UINT8);im.close();return a[:,:,:3]
reports={}
for lang in ['en','ja','clean']:
 d=P/('audit-'+lang);samples=[]
 for f in sorted(d.glob('source_*.png')):
  a=read(f);b=read(d/f.name.replace('source_','decoded_'))
  assert a.shape==b.shape==(1440,1080,3)
  err=abs(a.astype(np.float32)-b.astype(np.float32));mae=float(np.mean(err))
  psnr=float(10*np.log10(255**2/np.mean(err**2)))
  panels=[]
  for x,y in [(42,205),(554,205),(42,750),(554,750)]:
   r=err[y:y+484,x:x+484]
   panels.append(float(np.mean(r)))
  assert mae<8 and max(panels)<9 and psnr>25
  samples.append(dict(frame=int(f.stem.split('_')[-1]),mae=mae,psnr=psnr,panel_mae=panels))
 assert len(samples)==12
 video=P/f'TSG-canopy-comparison-{lang}.mp4'
 reports[lang]=dict(video=video.name,sha256=hashlib.sha256(video.read_bytes()).hexdigest(),bytes=video.stat().st_size,decoded_samples=samples)
(P/'video-audit.json').write_text(json.dumps(reports,indent=2))
for k,v in reports.items(): print(k,'samples',len(v['decoded_samples']),'max MAE',max(r['mae'] for r in v['decoded_samples']),'min PSNR',min(r['psnr'] for r in v['decoded_samples']))
