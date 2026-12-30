"""Produce a compact JSON for the bilingual measurement figures."""
from pathlib import Path
import json
D=Path(__file__).parent
out={}
for root in ('results','final','wide'):
 out[root]={}
 for case in ('stress','scale-48'):
  a=json.loads((D/root/case/'audit.json').read_text());out[root][case]=a
out['short']={'scale-48':json.loads((D/'short'/'scale-48'/'audit.json').read_text())}
(D/'media'/'summary.json').write_text(json.dumps(out,indent=2))
for root in out:
 for case in out[root]:
  c=out[root][case]['counts'];print(root,case,{k:round(c[k+'_score'],1)for k in ('direct','cert','auto','auto-fast')if k+'_score'in c})
