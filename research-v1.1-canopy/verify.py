import json,struct,sys,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
reports={}
assets_only="--assets-only" in sys.argv
for s in ['camphor','pine','ginkgo','cedar']:
 p=root/s
 if assets_only and not (p/'model.json').is_file():continue
 m=json.loads((p/'model.json').read_text());a=m['base'];b=m['authored'];assert len(a)==len(b)
 assert len({x['id'] for x in a})==len(a)
 residual=0.;maxdist=0;changed=0
 for x,y in zip(a,b):
  assert (x['id'],x['group'],x['tip'],x['faces'],x['color'])==(y['id'],y['group'],y['tip'],y['faces'],y['color'])
  v=np.array(x['verts']);w=np.array(y['verts']);assert len(v)==len(w) and np.isfinite(v).all() and np.isfinite(w).all()
  d=w-v;residual=max(residual,float(np.max(np.abs(d-d[0]))));maxdist=max(maxdist,float(np.linalg.norm(d[0])));changed+=int(np.linalg.norm(d[0])>1e-5)
  if x['tip']:assert x==y
  assert all(0<=i<len(v) for f in x['faces'] for i in f)
 assert residual<1e-5,(s,residual)
 glbs={}
 for q in [p/'catalog.glb',p/'patch.glb']:
  raw=q.read_bytes();magic,version,length=struct.unpack_from('<III',raw);assert magic==0x46546c67 and version==2 and length==len(raw)
  n,k=struct.unpack_from('<II',raw,12);assert k==0x4e4f534a
  d=json.loads(raw[20:20+n]);bo=20+n;ln,bt=struct.unpack_from('<II',raw,bo);assert bt==0x004e4942
  buf=memoryview(raw)[bo+8:bo+8+ln]
  dtypes={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}
  count=0
  for mesh in d['meshes']:
   for pr in mesh['primitives']:
    pa=d['accessors'][pr['attributes']['POSITION']];pv=d['bufferViews'][pa['bufferView']];assert pa['type']=='VEC3' and pa['componentType']==5126
    arr=np.ndarray((pa['count'],3),dtype='<f4',buffer=buf,offset=pv.get('byteOffset',0)+pa.get('byteOffset',0),strides=(pv.get('byteStride',12),4));assert np.isfinite(arr).all()
    ia=d['accessors'][pr['indices']];iv=d['bufferViews'][ia['bufferView']];dt=np.dtype(dtypes[ia['componentType']]);idx=np.ndarray((ia['count'],),dtype=dt,buffer=buf,offset=iv.get('byteOffset',0)+ia.get('byteOffset',0),strides=(iv.get('byteStride',dt.itemsize),))
    assert len(idx)%3==0 and int(idx.max())<len(arr);count+=len(idx)//3
  glbs[q.name]={'triangles_all_variants':count,'sha256':hashlib.sha256(raw).hexdigest()}
 if not assets_only:
  assert len(list((p/'native').glob('*.png')))==120
  assert len(list((p/'patch-native').glob('*.png')))==24
  assert len(list((p/'patch-native/motion').glob('*.png')))==200
  assert len(json.loads((p/'native/metrics.json').read_text())['benchmarks'])==32
  assert len(json.loads((p/'patch-native/metrics.json').read_text())['benchmarks'])==28
 reports[s]={'records':len(a),'tip_fixed':sum(x['tip'] for x in a),'moved_records':changed,'max_translation_m':maxdist,'max_nontranslation_residual_m':residual,'glbs':glbs,'rendered_static':None if assets_only else 144,'rendered_paired_motion':None if assets_only else 200,'benchmark_runs':None if assets_only else 60}
 print(s,reports[s],flush=True)
(root/'verification.json').write_text(json.dumps(reports,indent=2));print('PASS records, fixed tips, finite indexed GLBs; render and benchmark counts checked unless assets-only')
