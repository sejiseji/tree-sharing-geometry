import bpy, json, hashlib, struct
from pathlib import Path
D=Path(__file__).resolve().parent
names=['broad','open','lean']
def digest(obj):
 m=obj.data;h=hashlib.sha256()
 for v in m.vertices:h.update(struct.pack('<3f',*v.co))
 for p in m.polygons:h.update(struct.pack('<I',p.loop_total)+struct.pack('<'+'I'*p.loop_total,*p.vertices))
 for p in m.polygons:h.update(struct.pack('<BB',p.material_index,p.use_smooth))
 return h.hexdigest()
report={}
for i,n in enumerate(names):
 raw=json.loads((D/'results'/str(i)/'verify.json').read_text())
 expected={'wood':raw['old_wood_sha'],'leaves':raw['old_leaf_sha'],'root':raw['root_sha']}
 actual={r:digest(bpy.data.objects[n+'/'+r]) for r in expected}
 assert actual==expected
 report[n]=actual
for r in ['wood','leaves','root']:assert len(set(x[r] for x in report.values()))==3
(D/'forest'/'independent-reopened.json').write_text(json.dumps(report,indent=2))
print('PASS: all 9 distinct-role mesh arrays match original independent hashes')
