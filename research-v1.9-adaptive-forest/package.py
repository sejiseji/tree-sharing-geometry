from pathlib import Path
import zipfile,hashlib
p=Path(__file__).resolve().parent
names=['README.md','README.ja.md','LICENSE','Adaptive.lean','numeric.py','verify.py','verify18.py','unpack_calibration.py','compress.py','compression.log','summarize.py','panels.swift','package.py']
files=[p/x for x in names]
for folder in ['game','game-fast','game-wide','game-speed','game-short']:
 files += [x for x in (p/folder).iterdir() if x.is_file() and x.suffix in ('.gd','.gdshader','.tscn','.godot')]
for folder in ['inputs','media','results','final','wide','short']:
 files += [x for x in (p/folder).rglob('*') if x.is_file() and x.name!='report.json' and x.suffix in ('.log','.json','.xz','.png')]
files=sorted(set(files));(p/'SHA256SUMS').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+str(x.relative_to(p))+'\n' for x in files))
z=p.parent/'TSG-v1.9-adaptive-forest-candidate.zip'
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7)as a:
 for x in files+[p/'SHA256SUMS']:a.write(x,str(x.relative_to(p)))
with zipfile.ZipFile(z)as a:
 for row in a.read('SHA256SUMS').decode().splitlines():
  h,f=row.split('  ',1);assert hashlib.sha256(a.read(f)).hexdigest()==h
print(z.name,z.stat().st_size,hashlib.sha256(z.read_bytes()).hexdigest(),len(files))
