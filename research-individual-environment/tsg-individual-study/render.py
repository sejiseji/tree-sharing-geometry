import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent;out=D/'forest'
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=2400;scene.render.resolution_y=1230
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Daylight');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.70,.79,.92,1);bg.inputs[1].default_value=.68
def light(name,pos,en,col,ang):
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(ang);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
light('morning',(-9,-11,18),3.05,(1,.91,.78),14);light('fill',(7,10,9),1.75,(.79,.90,1),30)
d=bpy.data.cameras.new('Survey');d.type='ORTHO';cam=bpy.data.objects.new('Survey',d);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02));plane=bpy.context.object
m=bpy.data.materials.new('Ivory floor');m.use_nodes=True;next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.53,.51,.43,1);next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=1;plane.data.materials.append(m)
def snap(label,target,vec,width):
 target=V(target);cam.location=target+V(vec);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=width
 scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
objects=[o for o in scene.objects if o.get('role') in ('wood','leaves','root')]
for o in objects:
 if o.get('role')=='root':o.hide_render=True
snap('individual-canopies',(0,0,6.2),(0,-38,6.6),30)
plane.location.z=-3.5
for o in objects:
 if o.get('role')=='leaves':o.hide_render=True
 if o.get('role')=='root':o.hide_render=False
snap('individual-skeletons',(0,0,4.9),(0,-38,2.5),32)
# Root closeup, oblique view from above: hide all aboveground objects.
for o in objects:
 if o.get('role')=='wood':o.hide_render=True
scene.render.resolution_y=960
snap('individual-roots',(0,0,-1), (0,-24,20),29.8)
# Natural arrangement with individual bounds unchanged. Move each full tree together; retain actual leaf positions.
for o in objects:
 if o.get('role')=='root':o.hide_render=True
 else:o.hide_render=False
 if o.name.startswith('broad/'):o.location+=V((3.1,-1.7,0))
 elif o.name.startswith('open/'):o.location+=V((1.0,3.7,0))
 elif o.name.startswith('lean/'):o.location+=V((-2.0,-.7,0))
plane.location.z=-.02
scene.render.resolution_x=1800;scene.render.resolution_y=1100
snap('mixed-grove',(0,0,6.0),(2,-30,7.2),25.7)
