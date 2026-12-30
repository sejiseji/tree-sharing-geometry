"""Compare actual native source bounds and decoded exported frames. Blender Python."""
import OpenImageIO as oi, numpy as np, json, hashlib, sys
from pathlib import Path
P=Path(sys.argv[1]).resolve();BASE=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
def read(path):
 im=oi.ImageInput.open(str(path));assert im is not None,path
 a=im.read_image(format=oi.UINT8);im.close();return a[:,:,:3]
species=['camphor','pine','ginkgo','cedar']
modes=['FullAuth','FarAuth','MixedAuth','PatchAuth']
report={}
for sp in species:
 folder=P/'render-data'/sp/'patch-native/motion'
 bounds=[];identical=0;old_errors=[]
 for mode in modes:
  for i in range(120):
   name=f'{mode}_{i:04d}.png';a=read(folder/name);assert a.shape==(720,720,3)
   bg=a[0,0].astype(np.int16);fg=np.max(abs(a.astype(np.int16)-bg),axis=2)>8
   y,x=np.nonzero(fg);assert len(y)
   bounds.append([int(y.min()),int(y.max()),int(x.min()),int(x.max())])
   if i<40 and BASE is not None and (BASE/sp/'patch-native/motion'/name).is_file():
    orig=read(BASE/sp/'patch-native/motion'/name);err=np.max(abs(orig.astype(np.int16)-a.astype(np.int16)));old_errors.append(int(err))
    identical+=err==0
 lo=np.min(bounds,axis=0);hi=np.max(bounds,axis=0)
 assert lo[0]>=140 and hi[1]<580 and lo[2]>=140 and hi[3]<580,(sp,lo,hi)
 report[sp]=dict(frames=480,all_bounds=[int(lo[0]),int(hi[1]),int(lo[2]),int(hi[3])],no_subject_clip=True,original_matching_phase_exact_frames=int(identical),original_matching_phase_max_rgb_error=max(old_errors) if old_errors else None)
(P/'capture-audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
