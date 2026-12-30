"""Reproduce scalar complex sharing and optional Godot shader experiment."""
from pathlib import Path
import argparse,os,subprocess,sys,shutil
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,required=True,help='v1.1 generated asset directory');p.add_argument('--work',type=Path,required=True);p.add_argument('--gpu',action='store_true');a=p.parse_args()
root=a.work.resolve();src=a.assets.resolve()
if root.exists():raise SystemExit('Choose a new work folder.')
root.mkdir(parents=True);(root/'results').mkdir()
def run(*v):subprocess.run([str(x) for x in v],check=True,cwd=root)
run(sys.executable,here/'extract_groups.py',src,root/'results/groups.csv')
assert (root/'results/groups.csv').read_bytes()==(here/'evidence/groups.csv').read_bytes()
run('swiftc','-O','-module-cache-path',root/'swift-cache',here/'PhaseSharing.swift','-o',root/'phase-sharing')
run(root/'phase-sharing',root/'results/groups.csv',root/'results/phase-results.json')
run(sys.executable,here/'phase_contract.py',root/'results/groups.csv',root/'results/independent.json')
if a.gpu:
 shutil.copytree(here/'game',root/'game');(root/'assets').mkdir();(root/'render').mkdir()
 for sp in ['cedar','camphor']:
  d=root/'assets'/sp;d.mkdir()
  for f in ['catalog.glb','atlas-Auth.png','atlas-Base.png','build.json']:(d/f).symlink_to(src/sp/f)
  run(os.environ.get('GODOT','godot'),'--path',root/'game','--rendering-method','mobile','--rendering-driver','metal','res://ComplexLab.tscn','--',root/'assets',sp,root/'render')
 run(os.environ.get('BLENDER','blender'),'-b','--python-exit-code','1','--python',here/'verify_gpu.py','--',root/'render')
print('PASS fresh complex-phase reproduction')
