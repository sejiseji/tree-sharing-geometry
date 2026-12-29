import bpy,sys,math
from pathlib import Path
from mathutils import Vector as V
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_percentage=100
scene.render.resolution_x=1000;scene.render.resolution_y=1080
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Neutral sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
def light(name,pos,en,color):
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(14);d.color=color
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
light('Key',(-7,-9,14),3.2,(1,.89,.74));light('Fill',(6,9,8),1.3,(.76,.88,1))
d=bpy.data.cameras.new('Study camera');cam=bpy.data.objects.new('Study camera',d);scene.collection.objects.link(cam);scene.camera=cam;d.type='ORTHO'
def ground(z,col):
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,z))
 o=bpy.context.object;m=bpy.data.materials.new('Study backdrop');m.use_nodes=True
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=1;o.data.materials.append(m);return o
plane=ground(-.002,(.41,.35,.26))
def snap(name,az,center,scale,elev):
 target=V(center);cam.location=target+V((math.cos(az)*18,math.sin(az)*18,elev))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 print('rendered',name,flush=True)
snap('game-ground',-math.pi/2,(0,0,4.45),12.4,2.8)
plane.location.z=.09
snap('seam-hidden',-math.pi/2,(0,0,4.45),12.4,2.8)
if any(o.get('role')=='root' for o in scene.objects):
 plane.location.z=-2.15
 # Full excavated tree and a close, lower-angle inspection, with same camera for comparison.
 snap('full-front',-math.pi/2,(0,0,3.8),14.2,3.3)
 snap('full-reverse',math.pi*.26,(0,0,3.8),14.2,3.3)
 scene.render.resolution_x=1300;scene.render.resolution_y=780
 snap('root-close',-math.pi/2,(0,0,-.32),7.6,4.2)
 snap('root-reverse',math.pi*.26,(0,0,-.32),7.6,4.2)
