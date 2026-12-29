"""Re-run the finite numerical research in an expendable checkout."""
from pathlib import Path
import os, subprocess, sys, tempfile, shutil, hashlib
root=Path(__file__).resolve().parent
def run(cmd, cwd=root, env=None):
 print("RUN", cwd.relative_to(root), *map(str,cmd), flush=True)
 subprocess.run(list(map(str,cmd)), cwd=cwd, env=env, check=True)
for tool in ('cargo','rustc','lean'):
 if not shutil.which(tool): raise SystemExit(f"Install {tool} and add it to PATH.")
 run([tool,'--version'])
with tempfile.TemporaryDirectory(prefix='tsg-core-') as td:
 for p in sorted(root.rglob('Cargo.toml')):
  env=dict(os.environ,CARGO_TARGET_DIR=td+'/'+str(p.relative_to(root)).replace('/','_'))
  for mode in ([],['--release']):run(['cargo','test','--offline',*mode],p.parent,env)
 for p in sorted(root.rglob('*.lean')):
  run(['lean',p.name],p.parent)
 for d,s in [('tsg-canopy-foundation','tests_codec.py'),('tsg-v1.0','reproduce.py'),('tsg-nes','audit.py'),('tsg-nes','transition.py'),('tsg-nes','compare_control.py'),('tsg-growth-history','simulate.py'),('tsg-growth-history','verify_growth.py'),('tsg-final-candidate/forest_dynamic','forest_dynamic.py'),('tsg-final-candidate/forest_dynamic','verify.py')]:
  run([sys.executable,s],root/d)
with tempfile.TemporaryDirectory(prefix='tsg-ref-') as td:
 env=dict(os.environ,CARGO_TARGET_DIR=td+'/target')
 run(['cargo','run','--offline','--release','--','../results/field.csv','../results/field-responsive.csv'],root/'tsg-nes/rust',env)
 run(['cargo','run','--offline','--release'],root/'tsg-growth-history/rust',env)
 run(['cargo','run','--offline','--release'],root/'tsg-dlfs/rust',env)
 for d in ('shared-broad','shared-open'):
  for role in ('wood','leaves'):
   source=root/'tsg-canopy-foundation'/d
   dest=Path(td)/(d+'-'+role+'.bin')
   run(['cargo','run','--offline','--release','--',source/(role+'.tsgo'),dest],root/'tsg-canopy-foundation/rust',env)
   assert dest.read_bytes()==(source/(role+'.canonical.bin')).read_bytes()
 for role in ('trunk','branch','leaf','root_flare','root_underground'):
  source=root/'tsg-root-foundation/forest'
  if not (source/(role+'.tsgo')).exists():continue
  dest=Path(td)/(role+'.bin')
  run(['cargo','run','--offline','--release','--',source/(role+'.tsgo'),dest],root/'tsg-canopy-foundation/rust',env)
  assert dest.read_bytes()==(source/(role+'.direct.bin')).read_bytes()
run([sys.executable,'audit.py'],root/'tsg-vcts-leaf')
run(['bash','reproduce.sh'],root/'tsg-final-candidate/transport')
run([sys.executable,'coupled.py'],root/'tsg-final-candidate/integration')
print('CORE PASS')
