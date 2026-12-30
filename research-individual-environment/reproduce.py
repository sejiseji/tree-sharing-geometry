"""Run in a fresh checkout. Blender 4.3.2, Python 3, optionally Cargo and macOS Swift."""
import os,sys,subprocess,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent
S=P/'tsg-individual-study';E=P/'tsg-individual-environment';G=P/'tsg-individual-growth'
BL=os.environ.get('BLENDER','blender')
for folder in (S/'results',S/'forest',E/'results',G/'results'):
 if folder.exists():raise SystemExit('Use a fresh copy: output already exists')
 folder.mkdir()
def run(args,cwd=P):subprocess.run([str(a) for a in args],cwd=cwd,check=True)
def blend(script,*args,source=None):
 run([BL,'-b',*([source] if source else []),'-t','6','--python-exit-code','2','--python',script,'--',*args])
for i in range(3):
 blend(S/'build.py',i);o=S/'results'/str(i)
 blend(S/'root_build.py',f'results/{i}',i*113+743,source=o/'Canopy.blend')
 blend(R/'tsg-root-foundation/verify_roots.py',o/'verify',source=o/'shared.blend')
 dst=E/'results'/f'baseline-{i}';dst.mkdir();shutil.copy2(o/'shared.blend',dst/'shared.blend')
blend(S/'forest_pool.py');blend(S/'verify_pool.py',source=S/'forest/decoded-forest.blend');blend(S/'render.py',source=S/'forest/decoded-forest.blend')
blend(E/'sample_environment.py','baseline')
for i in range(3):
 blend(E/'build.py',i);o=E/'results'/f'responsive-{i}'
 blend(E/'root_build.py',f'results/responsive-{i}',i*113+743,i,source=o/'Canopy.blend')
 blend(R/'tsg-root-foundation/verify_roots.py',o/'verify',source=o/'shared.blend')
blend(E/'sample_environment.py','responsive');run([sys.executable,E/'compare_control.py'],E);run([sys.executable,E/'verify_environment.py'],E)
for mode in ('baseline','responsive'):blend(E/'render_grove.py',mode)
blend(G/'catalog.py');run([sys.executable,G/'simulate.py'],G);run([sys.executable,G/'counterfactual.py'],G)
if shutil.which('cargo'):run(['cargo','run','--release','--offline'],G/'rust')
else:print('Cargo unavailable; independent Rust replay not run.')
blend(G/'render_growth.py');blend(G/'render_growth_wet.py')
for name in ('Mature.blend','Mature-wet.blend'):blend(G/'verify_mature.py',source=G/'results'/name)
if sys.platform=='darwin' and shutil.which('swift'):
 for folder,name in [(S,'MakePanels.swift'),(S,'MakePanelsEn.swift'),(E,'MakeEnvironmentPanels.swift')]:run(['swift',folder/name,folder])
else:print('AppKit figure composition requires macOS; rendered PNGs are available.')
