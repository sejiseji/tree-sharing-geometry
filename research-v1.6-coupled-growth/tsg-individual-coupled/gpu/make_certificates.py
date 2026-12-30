import json
from pathlib import Path
g=Path(__file__).resolve().parent;audit=json.loads((g/'results/image-audit.json').read_text());manifest=json.loads((g/'assets/manifest.json').read_text());cert={}
for r in audit:
 case=r['case'];s='stress-317' if case=='forest' else case.split('-d')[0]
 if r['accepted'] and (case not in cert or r['mode']>cert[case]['mode']):
  cert[case]={'mode':r['mode'],'revision':manifest[s]['geometry_revision'],'phase':1.25,'fov':45.0,'viewport':[900,600],'asset':manifest[s]['sha256']}
(g/'assets/certificates.json').write_text(json.dumps(cert,indent=2))
