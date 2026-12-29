"""Actual Blender render, same camera, mature input mesh unchanged.
Diagnostic addition tubes are amber: not final leaf geometry."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
source=HERE.parent.parent/'tsg-growth-history/results/Mature.blend'
timeline=json.loads((HERE/'timeline.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene;scene.render.resolution_x=1350;scene.render.resolution_y=850
scene.render.resolution_percentage=100
# Retain existing camera and lighting, below-ground floor cutaway.
for ob in list(scene.objects):
    if ob.type=='MESH' and not ob.name.startswith('tree'):
        if len(ob.data.vertices)==4:ob.location.z=-2.3
mat=bpy.data.materials.new('Diagnostic new growth amber');mat.diffuse_color=(.9,.39,.035,1);mat.use_nodes=True
next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.9,.39,.035,1)
next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.78
def newgrowth(t):
    old=bpy.data.objects.get('Diagnostic growth')
    if old:bpy.data.objects.remove(old,do_unlink=True)
    active=timeline['ticks'][t]['active_trees']
    verts=[];faces=[]
    for b in timeline['buds']:
        if b['tree'] not in active:continue
        for s in b['segments']:
            if s['tick']>t:continue
            a=Vector([v/1000 for v in s['start_mm']]);z=Vector([v/1000 for v in s['end_mm']]);direction=(z-a).normalized()
            u=direction.cross(Vector((0,0,1))).normalized();v=direction.cross(u)
            start=len(verts);R=.014 if b['role']=='wood' else .021
            for point in (a,z):
                for i in range(6):
                    angle=i*math.tau/6;verts.append(tuple(point+(math.cos(angle)*u+math.sin(angle)*v)*R))
            faces.extend(tuple(start+j for j in (i,(i+1)%6,6+(i+1)%6,6+i))for i in range(6))
            faces.extend([tuple(start+i for i in reversed(range(6))),tuple(start+i for i in range(6,12))])
    mesh=bpy.data.meshes.new('Diagnostic growth');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('Diagnostic growth',mesh);scene.collection.objects.link(ob);mesh.materials.append(mat)
    for ob in scene.objects:
        if ob.name.startswith('tree'):
            t0=int(ob.name[4:].split('/')[0]);ob.hide_render=t0 not in active
    return len(verts),len(faces)
for t in (0,15,31):
    v,f=newgrowth(t);scene.render.filepath=str(HERE/f'forest-{t:02}.png');bpy.ops.render.render(write_still=True)
    print('RENDERED',t,v,f,flush=True)
