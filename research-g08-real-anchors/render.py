import bpy,sys,math,json,gzip,struct,importlib.util
from pathlib import Path
from mathutils import Vector as Vec
D=Path(__file__).parent;sys.path.insert(0,str(D));sys.path.insert(0,str(D/'source'))
import model as m
from organ_codec import decode
spec=importlib.util.spec_from_file_location('grow',D/'source/grow.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
with gzip.open(D/'histories.json.gz','rt')as f:reports=json.load(f)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT';sc.render.resolution_x=720;sc.render.resolution_y=680;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='AgX'
if hasattr(sc,'eevee') and hasattr(sc.eevee,'taa_render_samples'):sc.eevee.taa_render_samples=16
world=bpy.data.worlds.new('Daylight');sc.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.73,.81,.92,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.65
g.palettes();newb=[g.paint('New wood','8D633B'),g.paint('Cut cap','BD9162')];young=[g.paint('Young leaf '+str(i),c,.16)for i,c in enumerate(['99B947','B0C857','7DA845','B7CE75'])]
def sun(name,p,en,col):
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.rotation_euler=(-Vec(p)).to_track_quat('-Z','Y').to_euler()
sun('Sun',(-8,-10,17),3.1,(1,.94,.8));sun('Fill',(7,9,10),1.3,(.8,.91,1))
cd=bpy.data.cameras.new('Survey');cd.type='ORTHO';cam=bpy.data.objects.new('Survey',cd);sc.collection.objects.link(cam);sc.camera=cam
bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.04));ground=bpy.context.object;ground.data.materials.append(g.paint('Ground','92968B'))
OUT=D/'rendered';OUT.mkdir(exist_ok=True)
check={'rendered':0,'old_vertices':0,'new_vertices':0,'max_readback_anchor_error_m':0.0}
def make(label,v,f,mi,sm,palette):
 me=bpy.data.meshes.new(label);me.from_pydata(v,[],f);me.update()
 for a in palette:me.materials.append(a)
 me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',sm)
 assert len(me.vertices)==len(v)and len(me.polygons)==len(f)
 assert all(struct.pack('<3f',*q.co)==struct.pack('<3f',*p)for q,p in zip(me.vertices,v))
 assert all(tuple(q.vertices)==tuple(a)and q.material_index==b and q.use_smooth==c for q,a,b,c in zip(me.polygons,f,mi,sm))
 ob=bpy.data.objects.new(label,me);sc.collection.objects.link(ob);return ob
def clear(obs):
 for o in obs:
  d=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if isinstance(d,bpy.types.Mesh) and d.users==0:bpy.data.meshes.remove(d)
def source_obj(name,old,stage,diag=False):
 rr=m.R[name];w=rr['wood_layout'];obs=[]
 for role in ('trunk','root_flare','branch','leaf'):
  if diag and role!='trunk':continue
  V,F,MI,SM,_=m.STREAM[role];span=rr['channels'][role];begin=span['v0'];fi=span['f0'];rows=[]
  if role=='leaf':rows=[(i,p,15,9,pa,slot)for i,(pa,slot,p)in enumerate(rr['leaf_layout'])]
  else:
   ids=list(range(1))if role=='trunk' else list(range(1,9))if role=='root_flare' else list(range(9,len(w)))
   off=w[ids[0]][3];rows=[(i,w[i][3]-off,w[i][4]*w[i][5],(w[i][4]-1)*w[i][5]+2,-1,-1)for i in ids]
  vs=[];fs=[];mm=[];ss=[]
  for i,p,n,nf,parent,slot in rows:
   if (stage[parent] if role=='leaf' else stage[i])>=0:
    o=len(vs)
    if role=='leaf':v=V[begin+p:begin+p+n]
    else:v=[m.old_vertex(old,stage,i,j,k)for j in range(old[i]['n'])for k in range(old[i]['k'])]
    if role=='leaf' or stage[i]==0:assert all(struct.pack('<3f',*x)==struct.pack('<3f',*y)for x,y in zip(v,V[begin+p:begin+p+n]))
    vs.extend(v);fs.extend(tuple(a-begin-p+o for a in face)for face in F[fi:fi+nf]);mm+=MI[fi:fi+nf];ss+=SM[fi:fi+nf]
   fi+=nf
  assert fi==span['f0']+span['nf']
  if vs:obs.append(make(name+'/'+role,vs,fs,mm,ss,g.foliage if role=='leaf' else g.bark));check['old_vertices']+=len(vs)
 return obs
def mesh_new(name,rows,diag=False):
 vs=[];fs=[];mm=[];ss=[];lv=[];lf=[];lm=[];anch=[]
 for a in rows:
  if diag and a['lineage'] not in ('pruned','re-pruned'):continue
  rings=a['geometry']['rings'];k=len(rings[0]);n=len(rings);i0=len(vs);vs.extend(p for r in rings for p in r);anch.append((i0,k,a['geometry']['anchor']))
  fs.append(tuple(reversed(range(i0,i0+k))));mm.append(0);ss.append(False)
  for j in range(n-1):
   for h in range(k):
    p=i0+j*k;z=(h+1)%k;fs.append((p+h,p+z,p+k+z,p+k+h));mm.append(0);ss.append(True)
  fs.append(tuple(range(i0+(n-1)*k,i0+n*k)));mm.append(1);ss.append(False)
  if not diag and n>=4:
   opt=json.loads((D/'source'/f'recipe-{m.NAMES.index(name)}.json').read_text());opt['leaf_density']*=.55;opt['leaf_size']*=.86
   t=g.Tree(opt,1000+a['id']);t.paths=[[Vec(c)/t.scale for c in a['geometry']['centers']]]
   t.leaf_spray(0,math.atan2(a['direction'][1],a['direction'][0]));o=len(lv);lv.extend(t.leaves.v);lf.extend(tuple(o+x for x in face)for face in t.leaves.f);lm.extend(i%4 for i in t.leaves.mi)
 obs=[]
 if vs:
  ob=make('new-wood',vs,fs,mm,ss,newb);obs.append(ob);check['new_vertices']+=len(vs)
  for i,k,expected in anch:
   c=sum((ob.data.vertices[j].co for j in range(i,i+k)),Vec())/k
   gap=(c-Vec(expected)).length;check['max_readback_anchor_error_m']=max(check['max_readback_anchor_error_m'],gap);assert gap<2e-6
 if lv:obs.append(make('new-leaves',lv,lf,lm,[False]*len(lf),young))
 return obs
woundmat=g.paint('Original wound marker','AA7150')
def wound(name,old,st):
 w=m.B[name]['wound'];p=Vec(m.old_vertex(old,st,w['host'],w['slot'],w['vertex']));c=Vec(old[w['host']]['cs'][w['slot']]);normal=(p-c).normalized()
 # Explicit diagnostic marker for the old removed subtree, not a newly constructed wound face.
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=1,location=p+normal*.004);o=bpy.context.object;o.scale=(.055,.055,.008);o.rotation_euler=normal.to_track_quat('Z','Y').to_euler();o.data.materials.append(woundmat);return o
def camera(name,old,diag=False,row=None):
 az=m.B[name]['az']+math.pi/2
 if diag:
  ref=Vec(m.B[name]['wound']['world']);e=reports[f'{name}-easy-1']['history'][-1]['new'];a=next(q for q in e if q['lineage']=='pruned')
  p=Vec(a['geometry']['anchor']);v=Vec(a['direction']);az=math.atan2(v.y,v.x)+.88;target=(p+ref)*.5+v*.25+Vec((0,0,.18));cd.ortho_scale=2.05
 else:
  L=m.STREAM['leaf'][0];ch=m.R[name]['channels']['leaf'];pts=L[ch['v0']:ch['v0']+ch['nv']]
  top=max(p[2]for p in pts);rad=max(math.hypot(p[0],p[1])for p in pts);target=Vec((0,0,top*.48));cd.ortho_scale=max(top*1.26,rad*2.35)
 cam.location=target+Vec((20*math.cos(az),20*math.sin(az),2.4 if not diag else 1.8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
def render(name,tag,old,row=None,diag=False):
 st=[0]*len(old)if row is None else row['stages'];obs=source_obj(name,old,st,diag)
 if row is not None:
  obs+=mesh_new(name,row['new'],diag)
  if any(w['kind']=='old' for w in row['wounds']):obs.append(wound(name,old,st))
 camera(name,old,diag,row);ground.hide_render=diag
 sc.render.filepath=str(OUT/f'{name}-{tag}.png');bpy.ops.render.render(write_still=True);check['rendered']+=1;clear(obs)
for name in m.NAMES:
 old=m.source(name);render(name,'initial',old)
 for mode in ('easy','limited'):render(name,mode,old,reports[f'{name}-{mode}-1']['history'][-1])
 for mode in ('easy','limited'):render(name,'detail-'+mode,old,reports[f'{name}-{mode}-1']['history'][-1],True)
# Broad close-up stages show the actual recut, not an animation invented afterward.
old=m.source('broad')
for t in (3,12,13,14,23):
 render('broad',f'cut-{t:02d}',old,reports['broad-easy-1']['history'][t],True)
for t in range(24):
 render('broad',f'time-{t:02d}',old,reports['broad-easy-1']['history'][t],True)
(D/'render-check.json').write_text(json.dumps(check,indent=2))
print('RENDER PASS',check)
