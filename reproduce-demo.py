"""Generate the standalone native Godot lab assets in this checkout."""
import os, sys, subprocess, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
b=os.environ.get('BLENDER','blender');g=os.environ.get('GODOT','godot')
base=root/'tsg-final-candidate';lab=base/'integration';assets=lab/'assets';assets.mkdir(exist_ok=True)
def run(cmd,d):
 print('RUN',d.relative_to(root),*map(str,cmd),flush=True)
 subprocess.run(list(map(str,cmd)),cwd=d,check=True)
def blender(d,s):run([b,'-b','-t','8','--python-exit-code','1','--python',s],d)
for s in ('radial.py','verify.py','glb.py'):blender(base/'radial',s)
for s in ('build.py','verify.py','export.py'):blender(base/'prune',s)
for f,d in [('radial-0.glb','radial'),('radial-100.glb','radial'),('pruned.glb','prune'),('regrown.glb','prune'),('timeline.json','forest_dynamic')]:
 shutil.copyfile(base/d/f,assets/('forest-timeline.json' if f=='timeline.json' else f))
blender(lab,'build_coupled_assets.py')
if '--test' in sys.argv:
 run([g,'--path',lab/'game','--rendering-method','mobile','--disable-vsync','--resolution','1280x800','--','--test',lab/'results/native-reproduced'],lab)
print('DEMO ASSETS READY:',lab/'game')
