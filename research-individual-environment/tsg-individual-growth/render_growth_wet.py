import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector as V
base=Path(__file__).resolve().parent;nes=base.parent/'tsg-individual-environment';sys.path.insert(0,str(base.parent.parent/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
C=json.loads((base/'results/catalog.json').read_text());states=json.loads((base/'results/snapshots-wet.json').read_text())['snapshots']
specs=json.loads((nes/'specimens.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sources={};objects={};blocks={};orig_hash={}
for s in specs:
 with bpy.data.libraries.load(str(nes/'results'/f"responsive-{s['id']}"/'shared.blend'),link=False) as (source,dst):dst.objects=list(source.objects)
 for ob in dst.objects:
  role=ob.get('role')
  if role not in ('wood','leaves','root'):continue
  key=(s['id'],'leaf' if role=='leaves' else role);bpy.context.scene.collection.objects.link(ob);ob.location+=V(s['origin']);ob.name=f"tree{s['id']}/{role}"
  objects[key]=ob;data=rows(ob.data);sources[key]=(data,list(ob.data.materials))
  orig_hash[key]=exact_hash(data)
  records=json.loads(ob['layout']);b=[];f0=0
  for rec in records:
   if key[1]=='wood':_,_,_,start,n,k=rec;nf=(n-1)*k+2
   elif key[1]=='root':start,n,k,nf=rec['first'],rec['rings'],rec['sides'],rec['face_count']
   else:_,_,start=rec;n,k,nf=4,15,9
   b.append((start,n,k,f0,nf));f0+=nf
  assert f0==len(data[1]);color_offsets=[0]
  for f in data[1]:color_offsets.append(color_offsets[-1]+len(f))
  blocks[key]=(b,color_offsets)
def payload(o,e):
 if e==0:return None
 key=o['tree'],o['role'];data,_=sources[key];b,color_offsets=blocks[key];start,n,k,f0,nf=b[o['local']]
 v,f,m,s,c=data
 if o['role']=='leaf':
  if e==4:vs=v[start:start+15]
  else:
   pet=(V(v[start])+V(v[start+1]))*.5
   vs=[tuple(pet+(V(p)-pet)*(e/4)) for p in v[start:start+15]]
  return (vs,[tuple(j-start for j in row) for row in f[f0:f0+nf]],m[f0:f0+nf],s[f0:f0+nf],None if c is None else c[color_offsets[f0]:color_offsets[f0+nf]])
 # One ring is a zero-length visible seed, no surface until a second ring exists.
 if e<2:return None
 nside=(e-1)*k+1;nc=nside+1 if e==n else nside
 vs=v[start:start+e*k];fs=[tuple(j-start for j in row) for row in f[f0:f0+nc]]
 ms=m[f0:f0+nc];ss=s[f0:f0+nc];cs=None if c is None else c[color_offsets[f0]:color_offsets[f0+nc]]
 if e<n:
  # Temporary endcap uses the mature endcap's attribute arity, preserving existing side surfaces.
  fs.append(tuple(range((e-1)*k,e*k)));ms=ms+[m[f0+nf-1]];ss=ss+[s[f0+nf-1]]
  if cs is not None:cs=cs+c[color_offsets[f0+nf-1]:color_offsets[f0+nf]]
 assert all(0<=i<len(vs) for row in fs for i in row)
 return vs,fs,ms,ss,cs
by_key={}
for o in C:by_key.setdefault((o['tree'],o['role']),[]).append(o)
cache={};prior=[-1]*len(C);metrics=[]
def assemble(stage):
 changed=0
 for o in C:
  i=o['id'];e=stage[i]
  if prior[i]!=e:
   cache[i]=payload(o,e);prior[i]=e;changed+=1
 # Independent direct materialization from immutable source for each visible organ.
 assert all(cache[o['id']]==payload(o,stage[o['id']]) for o in C)
 result={}
 for key,os in by_key.items():
  data,mats=sources[key];v=[];f=[];m=[];s=[];c=[] if data[4] is not None else None
  for o in os:
   q=cache[o['id']]
   if q is None:continue
   vv,ff,mm,ss,cc=q;off=len(v);v+=vv;f.extend(tuple(j+off for j in row) for row in ff);m+=mm;s+=ss
   if c is not None:c+=cc
  old=objects[key].data;mesh=bpy.data.meshes.new(objects[key].name+' • Growth')
  mesh.from_pydata(v,[],f);mesh.update()
  for mat in mats:mesh.materials.append(mat)
  mesh.polygons.foreach_set('material_index',m);mesh.polygons.foreach_set('use_smooth',s)
  if c is not None and f:
   attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[x for col in c for x in col]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0
  objects[key].data=mesh
  if old.users==0:bpy.data.meshes.remove(old)
  if all(stage[o['id']]==o['n'] for o in os):
   assert rows(mesh)==data and exact_hash(rows(mesh))==orig_hash[key],key
  result[str(key)]={'vertices':len(v),'faces':len(f)}
 return changed,result
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Grove camera');d.type='ORTHO';cam=bpy.data.objects.new('Grove camera',d);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-3.2));plane=bpy.context.object;mat=bpy.data.materials.new('Soil backdrop');mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.41,.35,.26,1);p.inputs['Roughness'].default_value=1;plane.data.materials.append(mat)
def snap(label):
 target=V((0,0,4.9));cam.location=target+V((0,-22,3.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=24.5
 scene.render.filepath=str(base/'results'/('normal-growth-'+label+'.png'));bpy.ops.render.render(write_still=True)
for t in sorted(set([36,52,72,96]+[int(max(states,key=lambda k:int(k)))])):
 if str(t) not in states:continue
 e=states[str(t)];changed,res=assemble(e)
 metrics.append({'tick':t,'changed_payloads':changed,'all_organs':len(C),'meshes':res})
 snap(str(t))
 print('rendered',t,'changed',changed,flush=True)
json.dump(metrics,open(base/'results/render-metrics-wet.json','w'),indent=2)
plane.location.z=-.002
bpy.ops.wm.save_as_mainfile(filepath=str(base/'results/Mature-wet.blend'),compress=True)
