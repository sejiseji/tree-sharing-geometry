"""Recover original audit JSON bytes from the release. Never overwrite a file."""
from pathlib import Path
import gzip,hashlib
D=Path(__file__).resolve().parent
hashes={p.split('  ',1)[1]:p.split('  ',1)[0] for p in (D/'results/EVIDENCE.sha256').read_text().splitlines()}
for name,h in hashes.items():
 p=D/name;gz=p.with_suffix(p.suffix+'.gz')
 data=gzip.decompress(gz.read_bytes()) if gz.exists() else p.read_bytes()
 assert hashlib.sha256(data).hexdigest()==h,name
 if p.exists():assert p.read_bytes()==data,name
 else:
  with p.open('xb')as f:f.write(data)
 print(name,h)
