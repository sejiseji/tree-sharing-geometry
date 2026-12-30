"""Reproduce V01-B from v1.1 regenerated geometry, in a new isolated directory."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--assets',type=Path,required=True,help='v1.1 reproduce.py output directory')
ap.add_argument('--work',type=Path,required=True);ap.add_argument('--species',choices=['all','camphor','pine','ginkgo','cedar'],default='all');a=ap.parse_args()
root=a.work.expanduser().resolve();src=a.assets.expanduser().resolve()
if root.exists():raise SystemExit('Choose a new output folder.')
blender=os.environ.get('BLENDER','blender');godot=os.environ.get('GODOT','godot')
species=['camphor','cedar','pine','ginkgo'] if a.species=='all' else [a.species]
def run(*args):
 print('RUN',*map(str,args),flush=True);subprocess.run([str(x) for x in args],check=True,cwd=root)
root.mkdir(parents=True);shutil.copytree(here/'game',root/'game');(root/'assets').mkdir();(root/'results').mkdir()
shutil.copyfile(here/'evidence/plan.json',root/'results/plan.json')
for sp in species:
 d=root/'assets'/sp;d.mkdir()
 for f in ['catalog.glb','patch.glb','atlas-Auth.png','atlas-Base.png','build.json','model.json']:
  assert (src/sp/f).is_file(),(sp,f)
  (d/f).symlink_to(src/sp/f)
 run(blender,'-b','-t','4','--python-exit-code','1','--python',here/'build_far.py','--',root/'assets',sp)
 old=json.loads((here/'evidence'/sp/'sparse.json').read_text());new=json.loads((d/'sparse.json').read_text())
 assert old==new,(sp,'sparse records mismatch')
run(godot,'--headless','--path',root/'game','--script','GenerateKeys.gd','--',root/'results/plan.json',root/'results/keys.json')
for sp in species:
 run(godot,'--path',root/'game','--rendering-method','mobile','--rendering-driver','metal','res://FourStage.tscn','--',root/'assets',sp,'calibrate',root/'results')
 run(blender,'-b','-t','4','--python-exit-code','1','--python',here/'certify.py','--',root/'results',sp)
 run(godot,'--path',root/'game','--rendering-method','mobile','--rendering-driver','metal','res://FourStage.tscn','--',root/'assets',sp,'runtime',root/'results')
 run(godot,'--path',root/'game','--rendering-method','mobile','--rendering-driver','metal','res://AdaptiveBench.tscn','--',root/'assets',sp,'runtime',root/'results')
run(sys.executable,here/'verify_runtime.py',root/'results',*species)
print('PASS fresh finite-observation reproduction')
