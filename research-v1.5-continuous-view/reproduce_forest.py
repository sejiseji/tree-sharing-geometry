"""Run the four-tree forest trial from v1.2-generated assets in a new work directory."""
from pathlib import Path
import argparse,os,shutil,subprocess,sys
h=Path(__file__).resolve().parent;f=h/'integration/forest'
p=argparse.ArgumentParser();p.add_argument('--assets',required=True,type=Path);p.add_argument('--work',required=True,type=Path);a=p.parse_args()
src=a.assets.resolve();w=a.work.resolve()
if w.exists():raise SystemExit('Choose new work folder')
w.mkdir(parents=True);shutil.copytree(f/'game',w/'game');(w/'assets/cedar').mkdir(parents=True);(w/'results').mkdir()
for file in ['catalog.glb','patch.glb','sparse.glb','build.json','atlas-Auth.png','atlas-Base.png']:
 x=src/'cedar'/file;assert x.is_file(),x;(w/'assets/cedar'/file).symlink_to(x)
shutil.copyfile(h/'extract_bounds.py',w/'extract_bounds.py')
subprocess.run([sys.executable,str(w/'extract_bounds.py'),str(src)],check=True)
subprocess.run([os.environ.get('GODOT','godot'),'--path',str(w/'game'),'--rendering-method','mobile','--rendering-driver','metal','res://ForestBudget.tscn','--',str(w/'assets'),'cedar',str(w/'results')],check=True)
subprocess.run([os.environ.get('BLENDER','blender'),'-b','--python-exit-code','1','--python',str(f/'verify_forest.py'),'--',str(w/'results')],check=True)
