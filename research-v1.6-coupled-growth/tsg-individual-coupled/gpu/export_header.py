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
