import bpy,sys,math,json,hashlib,time
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base));sys.path.insert(0,str(base.parent/'tsg-canopy-foundation'))
from selector import bound,select,NEAR,MID,FAR
from share_blender import rows,exact_hash
scene=bpy.context.scene
old=next(o for o in scene.objects if o.get('role')=='leaves');wood=next(o for o in scene.objects if o.get('role')=='wood')
original=old.data;data=rows(original);oldhash=exact_hash(data);woodhash=exact_hash(rows(wood.data))
layout=json.loads(old['layout']);points=[V(a) for a in data[0]];groups={}
# Groups use old twig identity. Each group's sphere encloses all original leaf vertices;
# max leaf diameter uses local bbox diagonal, a conservative bound on any vertex pair.
for idx,(twig,slot,start) in enumerate(layout):
 assert start==idx*15
 groups.setdefault(twig,[]).append(idx)
meta=[]
for twig,ids in groups.items():
 ps=[p for i in ids for p in points[i*15:(i+1)*15]]
 lo=V([min(p[k] for p in ps) for k in range(3)]);hi=V([max(p[k] for p in ps) for k in range(3)])
 center=(lo+hi)*.5;radius=(hi-lo).length*.5
 diam=max((V([max(p[k] for p in points[i*15:(i+1)*15]) for k in range(3)])-V([min(p[k] for p in points[i*15:(i+1)*15]) for k in range(3)])).length for i in ids)
 meta.append({'twig':twig,'leaves':ids,'center':list(center),'radius':radius,'diameter':diam})
(base/'results-v2/catalog.json').write_text(json.dumps(meta,separators=(',',':')))
# Precompute per-leaf variants. Exact near block keeps original faces, attributes, corner colors.
color_offsets=[0]
for f in data[1]:color_offsets.append(color_offsets[-1]+len(f))
variants=[]
for i in range(len(layout)):
 start=15*i;fs=9*i
 vs=points[start:start+15];ff=[tuple(j-start for j in f) for f in data[1][fs:fs+9]]
 mm=data[2][fs:fs+9];ss=data[3][fs:fs+9];cc=data[4][color_offsets[fs]:color_offsets[fs+9]]
 near=(data[0][start:start+15],ff,mm,ss,cc)
 # Area-weighted color; old material slot remains unchanged.
 weighted=[0.,0.,0.,0.];area=0.;cursor=0
 for f in ff:
  p0=vs[f[0]];a=sum((vs[f[j]]-p0).cross(vs[f[j+1]]-p0).length*.5 for j in range(1,len(f)-1))
  for q in range(4):weighted[q]+=a*sum(cc[cursor+j][q] for j in range(len(f)))/len(f)
  area+=a;cursor+=len(f)
 col=tuple(v/area for v in weighted)
 def simplify(vs,ff,m=mm[0]):
  return ([tuple(v) for v in vs],ff,[m]*len(ff),[False]*len(ff),[col]*sum(map(len,ff)))
 # Preserve two blade width sections with central folds and original petiole/tip;
 # face count reduces from 9 to 5, triangulated primitive count from 17 to 9.
 ids=[0,1,5,6,7,8,9,10,14];mid=simplify([vs[j] for j in ids],[(0,1,4,3,2),(2,3,6,5),(3,4,7,6),(5,6,8),(6,7,8)])
 # Diamond uses four original silhouette landmarks (root midpoint, wide row edges, tip).
 # Area is approximate, not a conservative coverage or shading claim.
 far=simplify([(vs[0]+vs[1])*.5,vs[10],vs[14],vs[8]],[(0,1,2),(0,2,3)])
 variants.append([near,mid,far])
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=960;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('VCTS lighting');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('VCTS camera');cam=bpy.data.objects.new('VCTS camera',c);scene.collection.objects.link(cam);scene.camera=cam;c.type='PERSP';c.clip_start=.1;c.clip_end=2000;c.sensor_fit='HORIZONTAL'
target=V((0,0,4.6))
def view(dist,angle,az):
 c.angle=math.radians(angle);cam.location=target+V((math.cos(az)*dist,math.sin(az)*dist,dist*.06));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
def snap(name):
 scene.render.filepath=str(base/'results-v2'/(name+'.png'));bpy.ops.render.render(write_still=True)
def choose(prev):
 inv=cam.matrix_world.inverted();f=960/(2*math.tan(c.angle_x/2))
 new=[];bounds=[]
 for p,entry in zip(prev,meta):
  v=inv@(old.matrix_world@V(entry['center']));u=bound((v.x,v.y,-v.z),entry['radius'],entry['diameter'],f,c.clip_start)
  new.append(select(p,u));bounds.append(u)
 return new,bounds
def assemble(levels):
 leaf_levels=[NEAR]*len(layout)
 for level,g in zip(levels,meta):
  for i in g['leaves']:leaf_levels[i]=level
 if all(x==NEAR for x in leaf_levels):return original,leaf_levels
 v=[];f=[];m=[];s=[];colors=[]
 for i,level in enumerate(leaf_levels):
  vv,ff,mm,ss,cc=variants[i][level];off=len(v);v.extend(vv);f.extend(tuple(x+off for x in p) for p in ff);m.extend(mm);s.extend(ss);colors.extend(cc)
 mesh=bpy.data.meshes.new('VCTS selected')
 mesh.from_pydata(v,[],f)
 for mat in original.materials:mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',m);mesh.polygons.foreach_set('use_smooth',s)
 attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[x for p in colors for x in p]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0;mesh.update()
 return mesh,leaf_levels
prev=[NEAR]*len(meta);results=[]
cases=[('near',14,45,-math.pi/2),('mid',110,45,-math.pi/2),('far',350,45,-math.pi/2),('telephoto',350,5,-math.pi/2),('far_reverse',350,45,math.pi*.25),('near_return',14,45,-math.pi/2)]
for name,dist,angle,az in cases:
 old.data=original;view(dist,angle,az);snap(name+'-direct')
 t=time.perf_counter();levels,bounds=choose(prev);ms=(time.perf_counter()-t)*1000
 t=time.perf_counter();mesh,leaf_level=assemble(levels);build_ms=(time.perf_counter()-t)*1000;old.data=mesh
 mesh.calc_loop_triangles();tri=len(mesh.loop_triangles);verts=len(mesh.vertices)
 snap(name+'-adaptive')
 results.append(dict(name=name,distance=dist,fov=angle,levels=[levels.count(i) for i in range(3)],leaf_levels=[leaf_level.count(i) for i in range(3)],max_px=max(bounds),min_px=min(bounds),triangles=tri,vertices=verts,select_ms=ms,assemble_ms=build_ms))
 prev=levels
 old.data=original
 if mesh!=original:bpy.data.meshes.remove(mesh)
 assert exact_hash(rows(original))==oldhash and exact_hash(rows(wood.data))==woodhash
original.calc_loop_triangles()
report={'groups':len(meta),'leaves':len(layout),'full_triangles':len(original.loop_triangles),'full_vertices':len(original.vertices),'original_hash':oldhash,'cases':results}
assert all(results[-1]['leaf_levels'][i]==0 for i in (1,2))
(base/'results-v2/metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)

# Export existing full/cached leaf mesh variants for a native game-side selection test.
bpy.ops.object.select_all(action='DESELECT')
wood.name='Wood';wood.select_set(True);old.name='LeafNear';old.select_set(True)
lods={}
for label,level in [('LeafMid',MID),('LeafFar',FAR)]:
 mesh,_=assemble([level]*len(meta));ob=bpy.data.objects.new(label,mesh);scene.collection.objects.link(ob)
 ob.matrix_world=old.matrix_world.copy();ob.select_set(True);lods[label]=ob
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(base/'results-v2/catalog.glb'),export_format='GLB',use_selection=True,export_animations=False)
