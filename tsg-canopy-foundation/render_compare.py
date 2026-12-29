"""Same Blender camera+lighting across original and exact shared restoration."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=False)
scene=bpy.context.scene
print("cameras",[(x.name,x.location[:]) for x in scene.objects if x.type=='CAMERA'],flush=True)
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=780
scene.render.resolution_y=860
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.film_transparent=False
if hasattr(scene.eevee,'taa_render_samples'):scene.eevee.taa_render_samples=32
# Use the actual prior studio, but guarantee framing of the original geometry.
objs=[o for o in scene.objects if o.get('role') in ('wood','leaves')]
pts=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
mins=Vector(tuple(min(p[i] for p in pts) for i in range(3)))
maxs=Vector(tuple(max(p[i] for p in pts) for i in range(3)))
center=(mins+maxs)*.5
cam=scene.camera
if cam is None:
    data=bpy.data.cameras.new("TSG comparison camera")
    cam=bpy.data.objects.new("TSG comparison camera",data)
    scene.collection.objects.link(cam);scene.camera=cam
world=bpy.data.worlds.new("TSG comparison world")
scene.world=world;world.use_nodes=True
next(n for n in world.node_tree.nodes if n.type=="BACKGROUND").inputs[0].default_value=(.45,.53,.60,1)
next(n for n in world.node_tree.nodes if n.type=="BACKGROUND").inputs[1].default_value=.65
def light(name,xyz,power,color):
    dat=bpy.data.lights.new(name,"SUN");dat.energy=power;dat.angle=math.radians(16);dat.color=color
    ob=bpy.data.objects.new(name,dat);scene.collection.objects.link(ob);ob.location=Vector(xyz)
    ob.rotation_euler=(center-ob.location).to_track_quat("-Z","Y").to_euler()
light("Key",(-8,-10,15),3.3,(1,.88,.75))
light("Fill",(6,9,11),1.2,(.80,.90,1))
bpy.ops.mesh.primitive_plane_add(size=200,location=(center.x,center.y,mins.z-.03))
floor=bpy.context.object;floor.name="Comparison ground"
mat=bpy.data.materials.new("Warm paper");mat.diffuse_color=(.44,.39,.31,1);mat.use_nodes=True
next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs[0].default_value=(.44,.39,.31,1)
next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs[2].default_value=.95
floor.data.materials.append(mat)
scene.view_settings.view_transform="AgX"
cam.data.type="ORTHO"
cam.data.ortho_scale=max((maxs.z-mins.z)*1.23,(max(maxs.x-mins.x,maxs.y-mins.y))*1.30)
for name,az in [('front',-math.pi/2),('reverse',math.pi/4)]:
    target=center.copy()
    delta=Vector((math.cos(az)*18,math.sin(az)*18,3.2))
    cam.location=target+delta
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('rendered',name,flush=True)
