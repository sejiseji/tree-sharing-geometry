"""CPU-only actual 3D mesh materialization from finite choices. No GPU benchmark."""
import bpy,numpy as np,json,sys,math,hashlib
import os
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;SRC=Path(os.environ.get('TSG_SOURCE_ROOT',str(P.parent/'tsg-density-crown-trial')))
fixture=json.loads((P/'fixture.json').read_text());results=json.loads((P/'results.json').read_text())
def mesh(name,vs,fs,colors,domain,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
    attr=m.color_attributes.new(name='PlantColor',type='FLOAT_COLOR',domain=domain)
    attr.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel());m.color_attributes.active_color=attr
    m.materials.append(mat)
    return m
def material():
    mat=bpy.data.materials.new('Original colors');mat.use_nodes=True
    n=mat.node_tree.nodes;bs=next(x for x in n if x.type=='BSDF_PRINCIPLED');bs.inputs['Roughness'].default_value=.88
    a=n.new('ShaderNodeVertexColor');a.layer_name='PlantColor';mat.node_tree.links.new(a.outputs['Color'],bs.inputs['Base Color'])
    return mat
def leaves(name,m,rec,sel,t,mat):
    vs=[];fs=[];colors=[];moved=0
    for i,(a,b,r) in enumerate(zip(m['base'],m['authored'],rec,strict=True)):
        assert a['id']==r['id']
        use=bool(sel.get((t,r['group']),0) and r['use_auth'])
        q=b if use else a;moved+=use
        n=len(vs);vs.extend(q['verts']);fs.extend([n+x for x in f]for f in q['faces'])
        colors.extend(q.get('corner_colors',[q['color']]*sum(map(len,q['faces']))))
    assert len(vs)==sum(len(x['verts'])for x in m['base'])
    return mesh(name,vs,fs,colors,'CORNER',mat),moved
def scene_for(spec):
    f=SRC/spec/'model.json';m=json.loads(f.read_text());rec=fixture[spec]['records'];r=results[spec]
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['info']['source_sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=8;sc.cycles.use_denoising=True
    sc.render.resolution_x=1200;sc.render.resolution_y=850;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='AgX'
    W=bpy.data.worlds.new('Sky');sc.world=W;W.use_nodes=True
    n=next(x for x in W.node_tree.nodes if x.type=='BACKGROUND');n.inputs[0].default_value=(.55,.61,.68,1);n.inputs[1].default_value=.65
    for name,pos,en,col in [('Key',(-6,-10,17),2.8,(1,.88,.73)),('Fill',(7,12,8),1.2,(.8,.9,1))]:
        d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(13);d.color=col
        a=bpy.data.objects.new(name,d);sc.collection.objects.link(a);a.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    d=bpy.data.cameras.new('Fixed comparison camera');d.type='ORTHO';d.ortho_scale=19.8
    cam=bpy.data.objects.new('Camera',d);sc.collection.objects.link(cam);sc.camera=cam
    tar=Vector((0,0,4.6));cam.location=tar+Vector((1.5,-23,16));cam.rotation_euler=(tar-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.045));floor=bpy.context.object
    mat=bpy.data.materials.new('Soil');mat.use_nodes=True
    b=next(x for x in mat.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(.43,.38,.29,1);b.inputs['Roughness'].default_value=.96
    floor.data.materials.append(mat)
    plant=material();w=m['wood'];colors=w['colors']
    if w.get('color_domain')=='CORNER':dom='CORNER'
    elif len(colors)==len(w['vertices']):dom='POINT'
    else:assert len(colors)==len(w['faces']);colors=[c for c,f in zip(colors,w['faces'])for i in f];dom='CORNER'
    wood=mesh('Wood common',w['vertices'],w['faces'],colors,dom,plant)
    objs=[]
    for t,p in sorted((int(k),v)for k,v in r['placements']['forest'].items()):
        x,y,a=p
        ob=bpy.data.objects.new(f'T{t}_Wood',wood);sc.collection.objects.link(ob);ob.location=(x,y,0);ob.rotation_euler.z=a
        leaf=bpy.data.objects.new(f'T{t}_Leaves',None);sc.collection.objects.link(leaf);leaf.location=(x,y,0);leaf.rotation_euler.z=a;objs.append((t,leaf))
    metrics=[]
    for mode in ('base','adapted'):
        sel={(t,g):b for t,g,b in r['crowd']['selected']} if mode=='adapted' else {}
        move=0;nverts=0;nfaces=0
        for t,ob in objs:
            old=ob.data;new,n=leaves(f'T{t}_{mode}',m,rec,sel,t,plant)
            # first iteration object type EMPTY cannot accept Mesh; replace it.
            if ob.type=='EMPTY':
                newob=bpy.data.objects.new(ob.name+'_mesh',new);sc.collection.objects.link(newob);newob.location=ob.location;newob.rotation_euler=ob.rotation_euler
                idx=next(i for i,(a,o) in enumerate(objs)if a==t);objs[idx]=(t,newob)
                bpy.data.objects.remove(ob,do_unlink=True)
            else:
                ob.data=new
                if old.users==0:bpy.data.meshes.remove(old)
            move+=n;nverts+=len(new.vertices);nfaces+=len(new.polygons)
        sc.render.filepath=str(P/f'{spec}-{mode}.png');bpy.ops.render.render(write_still=True)
        metrics.append({'species':spec,'mode':mode,'moved_records':move,'leaf_vertices':nverts,'leaf_faces':nfaces,'wood_vertices_per_tree':len(wood.vertices),'wood_faces_per_tree':len(wood.polygons)})
        print('RENDER',metrics[-1],flush=True)
    assert metrics[0]['leaf_vertices']==metrics[1]['leaf_vertices'] and metrics[0]['leaf_faces']==metrics[1]['leaf_faces'] and metrics[1]['moved_records']==r['crowd']['after'][3]
    return metrics
species=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['camphor','ginkgo']
out=[]
for s in species:out.extend(scene_for(s))
(P/'render-metrics.json').write_text(json.dumps(out,indent=2))
