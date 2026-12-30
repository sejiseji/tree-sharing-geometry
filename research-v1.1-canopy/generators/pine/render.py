import bpy, json, math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
m=json.loads((P/'model.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
def paint(name,verts,faces,colors):
    geo=bpy.data.meshes.new(name);geo.from_pydata(verts,[],faces);geo.update()
    ob=bpy.data.objects.new(name,geo);bpy.context.scene.collection.objects.link(ob)
    attr=geo.color_attributes.new(name='PlantColor',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',[x for c in colors for x in c]);geo.color_attributes.active_color=attr
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.92
    vc=mat.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='PlantColor';mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    geo.materials.append(mat)
    return ob
wood=m['wood'];paint('Bark',wood['vertices'],wood['faces'],wood['colors'])
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1400;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.50,.55,.61,1);bg.inputs[1].default_value=.72
for name,pos,en,col in [('Key',(-8,-10,15),3.7,(1,.91,.79)),('Fill',(6,9,11),1.9,(.82,.92,1))]:
    d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(18);d.color=col
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Camera');d.type='ORTHO';d.ortho_scale=15.2;o=bpy.data.objects.new('Camera',d);scene.collection.objects.link(o);scene.camera=o
target=Vector((0,0,5.1));o.location=target+Vector((10,-20,2.2));o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025));plane=bpy.context.object;mat=bpy.data.materials.new('Soil');mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.46,.42,.35,1);bs.inputs['Roughness'].default_value=.99;plane.data.materials.append(mat)
for kind in ['base','authored']:
    v=[];f=[];c=[]
    for rec in m[kind]:
        off=len(v);v+=rec['verts'];f += [[q+off for q in f0]for f0 in rec['faces']];c += [rec['color']]*len(rec['verts'])
    ob=paint(kind,v,f,c);scene.render.filepath=str(P/f'{kind}.png');bpy.ops.render.render(write_still=True)
    print('rendered',kind,len(v),len(f),flush=True)
    bpy.data.objects.remove(ob,do_unlink=True)
