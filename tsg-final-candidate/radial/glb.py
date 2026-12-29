import bpy,struct,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
report=[]
for t in (0,100):
 bpy.ops.wm.open_mainfile(filepath=str(HERE/f'radial-{t}.blend'))
 bpy.ops.object.select_all(action='DESELECT')
 expected={}
 for i in range(3):
  for role,name in [('wood','Wood'),('leaves','Near'),('root','Root')]:
   o=bpy.data.objects[f'tree{i}/{role}'];o.name=f'T{i}_{name}';o.select_set(True); expected[o.name]=list(o.location)
 path=HERE/f'radial-{t}.glb'
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_materials='EXPORT',export_yup=True)
 with path.open('rb') as f:
  header=f.read(12);n,kind=struct.unpack('<II',f.read(8));doc=json.loads(f.read(n))
 got={node['name']:node.get('translation',[0,0,0]) for node in doc['nodes']}
 assert set(got)==set(expected),(got.keys(),expected.keys())
 for name,(x,y,z) in expected.items():
  assert all(abs(a-b)<1e-6 for a,b in zip(got[name],(x,z,-y))),(name,got[name],(x,z,-y))
 report.append(dict(tick=t,path=path.name,nodes=got))
(HERE/'glb-audit.json').write_text(json.dumps(report,indent=2))
