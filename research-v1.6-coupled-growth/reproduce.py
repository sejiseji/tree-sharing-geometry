"""Fresh extraction; optional --render (Blender figures), --video (macOS), --gpu (native Godot window)."""
import os,sys,subprocess,shutil
from pathlib import Path
B=Path(__file__).resolve().parent;D=B/'tsg-individual-coupled'
BL=os.environ.get('BLENDER','blender');GODOT=os.environ.get('GODOT','godot');LEAN=os.environ.get('LEAN','lean')
for folder in (D/'results',D/'media',D/'video/frames',D/'gpu/assets',D/'gpu/results'):folder.mkdir(parents=True,exist_ok=True)
def run(a,cwd=D):subprocess.run([str(x)for x in a],cwd=cwd,check=True)
def blend(script):run([BL,'-b','-t','6','--python-exit-code','2','--python',script])
blend(D/'prune/build.py');blend(D/'prune/verify.py')
for name in ['run.py','independent.py','counterexamples.py']:run([sys.executable,D/name])
if shutil.which(LEAN):run([LEAN,D/'Coupled.lean'])
else:print('Lean not installed; recorded proofs not rerun.')
if '--render' in sys.argv:
 blend(D/'render.py');blend(D/'render_isolated.py')
 if sys.platform=='darwin':
  run(['swift',D/'MakePanels.swift',D]);run(['swift',D/'MakePanelsEn.swift',D])
if '--video' in sys.argv:
 blend(D/'render_video.py')
 if sys.platform=='darwin':
  run(['swift',D/'video/Encode.swift',D/'video']);run(['swift',D/'video/MakePreview.swift',D/'video'])
 else:print('Actual frames generated; MP4 encoder requires macOS.')
if '--gpu' in sys.argv:
 blend(D/'export_gpu.py')
 def godot(extra=[]):run([GODOT,'--path',D/'gpu/game','--resolution','900x600','--rendering-method','mobile','--rendering-driver','metal','--','--test',D/'gpu/results',*extra])
 godot()
 if sys.platform=='darwin':
  run(['swift',D/'gpu/AuditImages.swift',D/'gpu/results']);run([sys.executable,D/'gpu/make_certificates.py']);godot(['--certificate']);run(['swift',D/'gpu/AuditCertificate.swift',D/'gpu/results'])
