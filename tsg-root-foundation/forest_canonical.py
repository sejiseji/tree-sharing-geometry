"""Reopened mesh measurements in independent canonical byte order."""
import bpy,json,struct
from pathlib import Path
base=Path(__file__).resolve().parent/'forest'
reg=json.loads((base/'registry.json').read_text())
for name in ['trunk','root_flare','branch','leaf','root_underground']:
 pos=bytearray();faces=bytearray();attrs=bytearray();color=bytearray();off=0
 for tree,r in reg.items():
  role={'trunk':'wood','root_flare':'wood','branch':'wood','leaf':'leaves','root_underground':'root'}[name]
  o=bpy.data.objects[tree+'/'+role];m=o.data;v0=0;f0=0
  if role=='wood':
   layout=r['wood_layout'];i,j={'trunk':(0,1),'root_flare':(1,9),'branch':(9,len(layout))}[name]
   v0=layout[i][3];v1=layout[j][3] if j<len(layout) else len(m.vertices)
   f0=sum((row[4]-1)*row[5]+2 for row in layout[:i]);f1=f0+sum((row[4]-1)*row[5]+2 for row in layout[i:j])
  else:v1=len(m.vertices);f1=len(m.polygons)
  for v in m.vertices[v0:v1]:pos+=struct.pack('<3f',*v.co)
  for p in m.polygons[f0:f1]:
   a=tuple(off+i-v0 for i in p.vertices);faces+=struct.pack('<I',len(a))+struct.pack('<'+'I'*len(a),*a)
   attrs+=struct.pack('<BB',p.material_index,p.use_smooth)
   if 'CanopyColor' in m.color_attributes:
    for i in p.loop_indices:color+=struct.pack('<4f',*m.color_attributes['CanopyColor'].data[i].color)
  off+=v1-v0
 (base/(name+'.direct.bin')).write_bytes(pos+faces+attrs+color)
 print(name,off,len(pos+faces+attrs+color),flush=True)
