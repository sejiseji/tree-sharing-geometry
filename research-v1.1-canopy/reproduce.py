"""Recreate canopy proxy research on frozen inputs in an expendable work directory."""
import argparse,gzip,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--work',required=True,type=Path,help='New output directory (must not exist).')
ap.add_argument('--species',choices=['all','camphor','pine','ginkgo','cedar'],default='all')
ap.add_argument('--render',action='store_true',help='Run native rendering and GPU benchmark; requires a real rendering device/window.')
a=ap.parse_args(); work=a.work.expanduser().resolve()
species=['camphor','pine','ginkgo','cedar'] if a.species=='all' else [a.species]
if work.exists():raise SystemExit('Choose a new output directory; will not overwrite existing work.')
def executable(key,default):
 p=os.environ.get(key,default); q=shutil.which(p)
 if q is None:raise SystemExit('Set '+key+' to an installed executable.')
 return q
blender=executable('BLENDER','blender')
godot=executable('GODOT','godot') if a.render else None
def run(*args):
 print('RUN',*map(str,args),flush=True);subprocess.run([str(x) for x in args],check=True,cwd=work)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
work.mkdir(parents=True)
for f in ('build.py','patch.py','analyze.py','verify.py'):shutil.copyfile(HERE/f,work/f)
shutil.copytree(HERE/'game',work/'game')
manifest=json.loads((HERE/'models/manifest.json').read_text())
summary={}
for s in species:
 dest=work/s;dest.mkdir()
 gz=HERE/'models'/f'{s}.json.gz'
 assert sha(gz)==manifest[s]['compressed_sha256'],s
 with gzip.open(gz,'rb') as src,(dest/'model.json').open('wb') as out:shutil.copyfileobj(src,out)
 assert sha(dest/'model.json')==manifest[s]['plain_sha256'],s
 for script in ('build.py','patch.py'):
  run(blender,'-b','-t','4','--python-exit-code','1','--python',work/script,'--',s)
 b=json.loads((dest/'build.json').read_text());p=json.loads((dest/'patch.json').read_text())
 rb=json.loads((HERE/'evidence'/s/'build.json').read_text());rp=json.loads((HERE/'evidence'/s/'patch.json').read_text())
 for k in ('leaves','groups','tip_leaves','wood_triangles'):assert b[k]==rb[k],(s,k)
 for v in ('Base','Auth'):
  for k in ('triangles','opaque_cores','opaque_replaced','porous_shells','porous_replaced'):assert b['variants'][v][k]==rb['variants'][v][k],(s,v,k)
  for k in ('opaque_patches','cutout_patches','discarded_patches','opaque_triangles','cutout_triangles'):assert p[v][k]==rp[v][k],(s,v,k)
 # A GLB byte hash may differ across Blender versions or export metadata. The content counts above must match.
 summary[s]={'frozen_input_sha256':manifest[s]['plain_sha256'],'geometry_and_patch_counts_match':True,'catalog_sha256':sha(dest/'catalog.glb'),'patch_sha256':sha(dest/'patch.glb')}
 if a.render:
  for scene in ('res://Lab.tscn','res://PatchLab.tscn'):
   run(godot,'--path',work/'game',scene,'--rendering-method','mobile','--disable-vsync','--resolution','720x720','--',work,s)
  assert (dest/'native/metrics.json').is_file() and (dest/'patch-native/metrics.json').is_file()
run(blender,'-b','-t','3','--python-exit-code','1','--python',work/'verify.py','--','--assets-only')
if a.render and a.species=='all':
 run(blender,'-b','-t','3','--python-exit-code','1','--python',work/'analyze.py')
 # verify.py uses NumPy. Execute it with Blender's Python runtime rather than requiring a host pip install.
 run(blender,'-b','-t','3','--python-exit-code','1','--python',work/'verify.py')
(work/'asset-reproduction.json').write_text(json.dumps(summary,indent=2)+'\n')
print('PASS frozen-input geometry and patch counts; runtime:', 'rendered' if a.render else 'not rerun')
