"""Actual Blender mesh materialization of exact finite prefixes and paid radial factors."""
import bpy,sys,math,json,struct,hashlib
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent;E=D.parent/'tsg-individual-environment';out=D/'media'
C=json.loads((D/'results/extended-catalog.json').read_text());S=json.loads((D/'results/summary.json').read_text());N=S['base_organs'];spec=json.loads((E/'specimens.json').read_text());patch=json.loads((D/'prune/integration.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
parts={};mats={};full_source={};regrown={};by={}
def read(path,j,new=False):
 with bpy.data.libraries.load(str(path),link=False) as (src,dst):dst.objects=list(src.objects)
 for ob in dst.objects:
  if ob.get('role') not in ('wood','root','leaves'):continue
  role='leaf' if ob.get('role')=='leaves' else ob.get('role')
  if new and role=='root':continue
  m=ob.data;key=(j,role)
  axis=json.loads(ob['layout']);ids=json.loads(ob['stable_ids']) if 'stable_ids' in ob else list(range(len(axis)))
  data={}
  if not new:mats[key]=list(m.materials)
  else:assert [tuple(x.diffuse_color)for x in m.materials]==[tuple(x.diffuse_color)for x in mats[key]]
  face0=0
  for rid,r in zip(ids,axis):
   if role=='wood':p,s,lev,start,n,k=r;nf=(n-1)*k+2
   elif role=='root':start=r['first'];n=r['rings'];k=r['sides'];nf=r['face_count']
   else:_,_,start=r;n=4;k=15;nf=9
   nv=15 if role=='leaf' else n*k
   verts=[tuple(m.vertices[i].co)for i in range(start,start+nv)]
   fs=[tuple(x-start for x in f.vertices)for f in m.polygons[face0:face0+nf]]
   ms=[f.material_index for f in m.polygons[face0:face0+nf]];sm=[f.use_smooth for f in m.polygons[face0:face0+nf]]
   data[rid]=(verts,fs,ms,sm,n,k);face0+=nf
  assert face0==len(m.polygons)
  if not new:full_source[key]=data
  else:regrown[key]=data
for j in range(3):read(E/'results'/f'responsive-{j}'/'shared.blend',j)
read(D/'prune/regrown.blend',1,True)
for o in C:
 key=o['tree'],o['role'];src=regrown if o.get('new') else full_source;parts[o['id']]=src[key][o['local']]
 by.setdefault(key,[]).append(o['id'])
for key,data in regrown.items():
 for k,v in data.items():
  if k in full_source[key]:assert v==full_source[key][k]
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def center(v):return tuple(math.fsum(p[a]for p in v)/len(v)for a in range(3))
def payload(i,e,q):
 if not e:return None
 o=C[i];v,f,m,s,n,k=parts[i]
 if o['role']=='leaf':
  if e==4:return v,f,m,s
  pet=center(v[:2]);return [tuple(f32(pet[a]+e/4*(p[a]-pet[a]))for a in range(3))for p in v],f,m,s
 if e<2:return None
 vs=v[:e*k]
 if q<1024:
  vv=[]
  for j in range(e):
   rr=vs[j*k:(j+1)*k];c=center(rr)
   vv.extend(tuple(f32(c[a]+q/1024*(p[a]-c[a]))for a in range(3))for p in rr)
  vs=vv
 if e==n:return vs,f,m,s
 nside=(e-1)*k+1
 return vs,f[:nside]+[tuple(range((e-1)*k,e*k))],m[:nside]+[m[-1]],s[:nside]+[s[-1]]
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Grove camera');d.type='ORTHO';d.ortho_scale=24.5;cam=bpy.data.objects.new('Grove camera',d);scene.collection.objects.link(cam);scene.camera=cam
target=V((0,0,4.9));cam.location=target+V((0,-22,3.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-3.2));plane=bpy.context.object;mat=bpy.data.materials.new('Soil backdrop');mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.41,.35,.26,1);p.inputs['Roughness'].default_value=1;plane.data.materials.append(mat)
objs={}
for key in by:
 j,r=key;m=bpy.data.meshes.new(f'{j}-{r}');ob=bpy.data.objects.new(f'T{j}_{r}',m);scene.collection.objects.link(ob);ob.location=spec[j]['origin'];objs[key]=ob
cache={};prev={}
def assemble(e,rad):
 qs=[650+(1024-650)*v//60 for v in rad];loc={};changed=0;exact=0;ng=0;maxgap=0;seams=0;sockets=0
 for i,o in enumerate(C):
  k=(e[i],1024 if o['role']=='leaf' else qs[o['tree']])
  if prev.get(i)!=k:cache[i]=payload(i,*k);prev[i]=k;changed+=1
 # uncached comparison for all visible payloads
 for i,k in prev.items():assert cache[i]==payload(i,*k)
 for key,ids in by.items():
  v=[];f=[];m=[];sm=[]
  for i in ids:
   g=cache[i]
   if g is None:continue
   vv,ff,mm,ss=g;offset=len(v);loc[i]=(key,offset,len(vv));v+=vv;f.extend(tuple(offset+a for a in row)for row in ff);m+=mm;sm+=ss
  ob=objs[key];old=ob.data;mesh=bpy.data.meshes.new(ob.name+'-mesh');mesh.from_pydata(v,[],f);mesh.update()
  for mat in mats[key]:mesh.materials.append(mat)
  mesh.polygons.foreach_set('material_index',m);mesh.polygons.foreach_set('use_smooth',sm);ob.data=mesh
  if old.users==0:bpy.data.meshes.remove(old)
  # independent from materialization lists: compare saved Blender coordinate and index buffers
  assert [tuple(x.co)for x in mesh.vertices]==v and [tuple(x.vertices)for x in mesh.polygons]==f
  assert [x.material_index for x in mesh.polygons]==m and [x.use_smooth for x in mesh.polygons]==sm
 for i,(key,offset,nv) in loc.items():
  o=C[i];p=o['parent']
  if p<0:continue
  assert p in loc and e[p]>=max(2,o['slot']+1)
  pkey,po,_=loc[p];pk=parts[p][-1];k=parts[i][-1]
  pm=objs[pkey].data;im=objs[key].data
  ring=[tuple(pm.vertices[po+o['slot']*pk+x].co)for x in range(pk)]
  sub=[tuple(im.vertices[offset+x].co)for x in range(2 if o['role']=='leaf' else k)]
  dist=math.dist(center(ring),center(sub));maxgap=max(maxgap,dist);sockets+=1;assert dist<3e-6,(i,dist)
  if o['role']=='root' and C[p]['role']=='wood':
   assert sorted(ring)==sorted(sub),(i,ring,sub);seams+=1
 return {'visible':len(loc),'changed_payloads':changed,'max_socket_gap_m':maxgap,'sockets':sockets,'exact_external_seams':seams,'radial_q':qs,'vertices':sum(len(o.data.vertices)for o in objs.values()),'faces':sum(len(o.data.polygons)for o in objs.values())}
def final_verify(e):
 for key,ids in by.items():
  expected=regrown[key] if key in regrown else full_source[key]
  active=[i for i in ids if e[i]>0]
  assert set(C[i]['local'] for i in active)==set(expected),key
  for i in active:assert e[i]==C[i]['n'] and cache[i]==tuple(expected[C[i]['local']][:4]),i
 return True
# Appended to tested materialization code, which supplies assemble() and objs.
import hashlib
from mathutils import Matrix
G=D/'gpu';A=G/'assets'
def mat(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=False
 n=m.node_tree.nodes;p=next(a for a in n if a.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.91
 attr=n.new('ShaderNodeVertexColor');attr.layer_name='Color';m.node_tree.links.new(attr.outputs['Color'],p.inputs['Base Color']);return m
bark=mat('Wood');fol=mat('Foliage')
def build(name,v,f,col,mat,transform,smooth=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.materials.append(mat)
 if smooth is not None:mesh.polygons.foreach_set('use_smooth',smooth)
 mesh.update();attr=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER');attr.data.foreach_set('color',[x for cc in col for x in cc]);mesh.color_attributes.active_color=attr;mesh.color_attributes.render_color_index=0
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);ob.matrix_world=transform.copy();return ob
def export_variants(name):
 clones=[];counts={}
 for key,ob in objs.items():
  j,role=key;mesh=ob.data;v=[tuple(x.co)for x in mesh.vertices];f=[tuple(x.vertices)for x in mesh.polygons];m=[x.material_index for x in mesh.polygons];s=[x.use_smooth for x in mesh.polygons]
  if not f:continue
  c=[tuple(mesh.materials[m[i]].diffuse_color)for i,row in enumerate(f)for _ in row]
  mat_=fol if role=='leaf' else bark;nm=f'T{j}_'+({'leaf':'Near','wood':'Wood','root':'Root'}[role])
  clones.append(build(nm,v,f,c,mat_,Matrix.Translation(V(spec[j]['origin'])),s));counts[nm]=sum(len(x)-2 for x in f)
  if role!='leaf':continue
  offc=0;vv=[[],[]];ff=[[],[]];cc=[[],[]]
  assert len(v)%15==0 and len(f)%9==0
  for i in range(len(v)//15):
   points=[V(x)for x in v[i*15:i*15+15]];ncorner=sum(len(x)for x in f[i*9:i*9+9]);colors=c[offc:offc+ncorner];offc+=ncorner
   color=tuple(math.fsum(x[k]for x in colors)/len(colors)for k in range(4))
   for a,ids in enumerate(([0,1,5,6,7,8,9,10,14],None)):
    if a==0:vs=[points[x]for x in ids];faces=[(0,1,4,3,2),(2,3,6,5),(3,4,7,6),(5,6,8),(6,7,8)]
    else:vs=[(points[0]+points[1])*.5,points[10],points[14],points[8]];faces=[(0,1,2),(0,2,3)]
    offset=len(vv[a]);vv[a].extend(tuple(k)for k in vs);ff[a].extend(tuple(k+offset for k in row)for row in faces);cc[a].extend([color]*sum(map(len,faces)))
  for a,label in enumerate(('Mid','Far')):
   nm=f'T{j}_{label}';clones.append(build(nm,vv[a],ff[a],cc[a],fol,Matrix.Translation(V(spec[j]['origin']))));counts[nm]=sum(len(x)-2 for x in ff[a])
 bpy.context.view_layer.update()
 bpy.ops.object.select_all(action='DESELECT')
 for ob in clones:ob.select_set(True)
 file=A/(name+'.glb');bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_animations=False)
 for ob in clones:
  mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
  if mesh.users==0:bpy.data.meshes.remove(mesh)
 return {'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'triangles':counts}
manifest={}
for t in (96,205,235,317):
 snaps=json.loads((D/'results/stress.json').read_text())['snapshots'];st=snaps[str(t)]
 audit=assemble(st['e'],st['radial']);name=f'stress-{t}'
 manifest[name]=export_variants(name);manifest[name]['geometry_revision']=hashlib.sha256(bytes(st['e'])+bytes(st['radial'])).hexdigest();manifest[name]['audit']=audit
(A/'manifest.json').write_text(json.dumps(manifest,indent=2))
