"""Extract only the geometric payload from the pinned v1.7 archive results.
Usage: python3 extract_input.py /path/to/v1.7/results
Accepts uncompressed or .json.gz evidence.
"""
import gzip,json,hashlib,sys
from pathlib import Path
SRC=Path(sys.argv[1]);DST=Path(__file__).parent/'inputs';DST.mkdir(exist_ok=True)
HASHES={'stress':'d86d30c3bee4eaf0e81dceb2b50d9cb098643eaf36f129c1312adc738b858aa2','scale-48':'e6708f8a11d8dd9039b1fda43da3a449cc3b96efeba31f73c779f3ff857dad1b'}
for x,h in HASHES.items():
 p=SRC/(x+'.json');b=p.read_bytes()if p.exists()else gzip.decompress((SRC/(x+'.json.gz')).read_bytes())
 assert hashlib.sha256(b).hexdigest()==h
 d=json.loads(b)
 payload={'specs':d['specs'],'snapshots':{k:{'nodes':[[n[a]for a in ('id','tree','parent','kind','pos','order','born')]for n in v['nodes']]}for k,v in d['snapshots'].items()}}
 path=DST/(x+'.json');new=json.dumps(payload,separators=(',',':')).encode()
 if path.exists():assert path.read_bytes()==new
 else:path.write_bytes(new)
 print(x,hashlib.sha256(new).hexdigest())
