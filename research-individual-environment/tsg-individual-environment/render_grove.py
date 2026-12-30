import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;mode=sys.argv[sys.argv.index('--')+1];out=base/'results'/('grove-'+mode);out.mkdir(exist_ok=True)
specs=json.loads((base/'specimens.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
for s in specs:
 with bpy.data.libraries.load(str(base/'results'/f"{mode}-{s['id']}"/'shared.blend'),link=False) as (source,dst):dst.objects=list(source.objects)
 for ob in dst.objects:
  if ob.get('role') in ('wood','leaves','root'):
   bpy.context.scene.collection.objects.link(ob);ob.location+=V(s['origin']);ob.name=f"tree{s['id']}/{ob.get('role')}"
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Grove camera');d.type='ORTHO';cam=bpy.data.objects.new('Grove camera',d);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002));plane=bpy.context.object;mat=bpy.data.materials.new('Warm soil');mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.41,.35,.26,1);p.inputs['Roughness'].default_value=1;plane.data.materials.append(mat)
def snap(label,az,center,scale,elev):
 target=V(center);cam.location=target+V((math.cos(az)*22,math.sin(az)*22,elev));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
snap('grove-front',-math.pi/2,(0,0,6.0),22.5,2.6)
snap('grove-reverse',math.pi*.48,(0,0,6.0),22.5,3.9)
plane.location.z=-3.2
snap('grove-cutaway',-math.pi/2,(0,0,4.9),24.5,3.2)
scene.render.resolution_x=1800;scene.render.resolution_y=790
snap('root-close',-math.pi/2,(0,0,-.6),22.5,5.5)
plane.location.z=-.002
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Grove.blend'),compress=True)
