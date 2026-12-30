import bpy,json,sys
from pathlib import Path
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base.parent.parent/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
for i in range(3):
 r=json.loads((base.parent/'tsg-individual-environment'/'results'/f'responsive-{i}'/'metrics.json').read_text())
 expected=dict(r['original_canopy'],root=r['hash'])
 for role,h in expected.items():
  ob=bpy.data.objects[f'tree{i}/{role}']
  assert exact_hash(rows(ob.data))==h,(i,role)
 print('PASS mature original hashes tree',i,flush=True)
