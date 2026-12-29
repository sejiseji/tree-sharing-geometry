"""Split triangles at a fixed tree-local plane, interpolating corner color.
Only the isolated static camera contract; preserve original tree mesh and all attributes."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
leaf=next(o for o in bpy.context.scene.objects if o.get('role')=='leaves');wood=next(o for o in bpy.context.scene.objects if o.get('role')=='wood')
orig=leaf.data;old_hash=exact_hash(rows(orig));orig.calc_loop_triangles()
layout=json.loads(leaf['layout'])
centers=sorted(sum(orig.vertices[i+j].co.y for j in range(15))/15 for _,_,i in layout)
cut=centers[int(len(centers)*.30)]
# Camera along +Y in Blender; GLTF conversion maps +Y to -Z.
def interpolate(a,b):
 x=(cut-a[0][1])/(b[0][1]-a[0][1])
 v=[a[0][j]+x*(b[0][j]-a[0][j]) for j in range(3)];v[1]=cut
 # Calculate consistently from sorted endpoint keys; the two sides share the same cut positions.
 col=[a[1][j]+x*(b[1][j]-a[1][j]) for j in range(4)]
 return tuple(v),tuple(col)
def clip(poly,front):
 out=[]
 inside=lambda a:a[0][1]<=cut if front else a[0][1]>=cut
 for a,b in zip(poly,poly[1:]+poly[:1]):
  u,v=inside(a),inside(b)
  if u:out.append(a)
  if u!=v:
   # fixed order in intersection, independent of winding
   q,r=sorted([a,b]);out.append(interpolate(q,r))
 return out
class Buffer:
 def __init__(self):self.points=[];self.faces=[];self.colors=[];self.ids={}
 def add(self,p):
  if len(p)<3:return
  for j in range(1,len(p)-1):
   tri=[p[0],p[j],p[j+1]]
   if (V(tri[1][0])-V(tri[0][0])).cross(V(tri[2][0])-V(tri[0][0])).length<1e-12:continue
   row=[]
   for co,c in tri:
    if co not in self.ids:self.ids[co]=len(self.points);self.points.append(co)
    row.append(self.ids[co]);self.colors.append(c)
   self.faces.append(tuple(row))
 def emit(self,name):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.points,[],self.faces);mesh.update()
  mesh.materials.append(orig.materials[0])
  attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[v for c in self.colors for v in c]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0
  ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob);ob.matrix_world=leaf.matrix_world.copy();return ob
front=Buffer();rear=Buffer();cross=0
for t in orig.loop_triangles:
 poly=[(tuple(orig.vertices[i].co),tuple(orig.color_attributes['CanopyColor'].data[li].color)) for i,li in zip(t.vertices,t.loops)]
 if min(v[0][1] for v in poly)<cut<max(v[0][1] for v in poly):cross+=1
 front.add(clip(poly,True));rear.add(clip(poly,False))
f=front.emit('Front');r=rear.emit('Rear')
assert max(v.co.y for v in f.data.vertices)<=cut+2e-6
assert min(v.co.y for v in r.data.vertices)>=cut-2e-6
assert exact_hash(rows(orig))==old_hash
# Export only tree mesh and derived variants; original .blend remains untouched.
bpy.ops.object.select_all(action='DESELECT');leaf.name='Direct';wood.name='Wood'
for ob in (leaf,wood,f,r):ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(base/'results/catalog.glb'),export_format='GLB',use_selection=True,export_animations=False)
report=dict(cut_y=cut,cut_godot_z=-cut,full_triangles=len(orig.loop_triangles),front_triangles=len(front.faces),rear_triangles=len(rear.faces),split_triangles=cross,front_vertices=len(front.points),rear_vertices=len(rear.points),old_leaf_sha=old_hash)
(base/'results/split.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
