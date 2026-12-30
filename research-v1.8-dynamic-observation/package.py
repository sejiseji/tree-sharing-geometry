from pathlib import Path
import zipfile,hashlib
p=Path(__file__).resolve().parent
names=['README.md','README.ja.md','LICENSE','Dynamic.lean','extract_input.py','verify.py','visual.py','panels.swift','package.py','game/Lab.gd','game/Lab.tscn','game/project.godot','results/input-provenance.log','results/lean.log','results/stress.log','results/scale-48.log','results/verify-final.log']
if (p/'results/clean-reproduction.log').exists():names.append('results/clean-reproduction.log')
files=[p/x for x in names]
for f in ['inputs','media','results/stress','results/scale-48']:
 files.extend(x for x in (p/f).iterdir() if x.is_file() and x.name!='runtime.json')
files=sorted(set(files));(p/'SHA256SUMS').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+str(x.relative_to(p))+'\n' for x in files))
z=p.parent/'TSG-v1.8-dynamic-observation-candidate.zip'
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7)as a:
 for x in files+[p/'SHA256SUMS']:a.write(x,str(x.relative_to(p)))
with zipfile.ZipFile(z)as a:assert a.testzip() is None
print(z.name,z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest(),len(files))
