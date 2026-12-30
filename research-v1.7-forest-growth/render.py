"""Deterministic Blender materialization of dynamic forest snapshots (no hand-positioned trees)."""
import bpy, json, math, random, sys, os
from pathlib import Path
from collections import defaultdict
from mathutils import Vector as V
D=Path(__file__).parent;out=D/'media';out.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
label=args[0] if args else 'stress';ticks=[int(i)for i in args[1:]]or [45,89,90,139,140,180]
data=json.loads((D/'results'/f'{label}.json').read_text())
focus=os.environ.get('TSG_FOCUS')
selected=list(map(int,focus.split(','))) if focus else list(range(len(data['specs'])))
origins=[data['specs'][j]['origin'] for j in selected]
xs=[o[0]*.5 for o in origins];ys=[o[1]*.5 for o in origins]
cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
scale=max(22 if focus else 30,math.hypot(max(xs)-min(xs),max(ys)-min(ys))+15)
prefix=('focus-'+focus.replace(',','-')+'-' if focus else '')+label
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1500;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('World');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.44,.55,.64,1);bg.inputs[1].default_value=.65
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.8
 return m
bark=mat('Bark',(.19,.105,.052));root=mat('Root',(.28,.155,.08));leafs=[mat('Leaf '+str(i),c)for i,c in enumerate([(.075,.21,.03),(.13,.31,.045),(.18,.38,.06),(.26,.43,.09),(.11,.25,.04),(.32,.45,.10)])]
grass=mat('Forest floor',(.15,.20,.075))
for name,pos,en,col in [('Sun',(-12,-8,18),3,(1,.88,.72)),('Fill',(7,8,12),.65,(.77,.89,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.color=col;d.angle=math.radians(18)
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
camdat=bpy.data.cameras.new('Forest');camdat.type='ORTHO';c=bpy.data.objects.new('Forest',camdat);scene.collection.objects.link(c);scene.camera=c
def camera(target,delta,scale):
 tar=V(target);c.location=tar+V(delta);c.rotation_euler=(tar-c.location).to_track_quat('-Z','Y').to_euler();camdat.ortho_scale=scale
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.035));ground=bpy.context.object;ground.data.materials.append(grass)
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def add(self,v,f,m):
  i=len(self.v);self.v.extend(v);self.f.extend(tuple(i+z for z in x)for x in f);self.m.extend([m]*len(f))
 def tube(self,points,r1,r2,sides=9):
  vs=[];fs=[]
  for j,p in enumerate(points):
   if j==0:w=(points[1]-p).normalized()
   elif j==len(points)-1:w=(p-points[j-1]).normalized()
   else:w=(points[j+1]-points[j-1]).normalized()
   axis=w.cross(V((0,0,1)))
   if axis.length<.01:axis=w.cross(V((0,1,0)))
   axis.normalize();orth=w.cross(axis)
   radius=r1+(r2-r1)*j/(len(points)-1)
   vs.extend(tuple(p+radius*(math.cos(i*math.tau/sides)*axis+math.sin(i*math.tau/sides)*orth))for i in range(sides))
  for j in range(len(points)-1):
   fs.extend((j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)for i in range(sides))
  fs.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(vs)-sides,len(vs)))])
  self.add(vs,fs,0)
 def blade(self,p,d,width,length,m,rng):
  d.normalize();w=d.cross(V((0,0,1)))
  if w.length<.1:w=d.cross(V((0,1,0)))
  w.normalize();w.rotate(__import__('mathutils').Quaternion(d,rng.uniform(-.8,.8)))
  center=p+d*length*.52
  verts=[p,center+w*width,center+V((0,0,width*.26)),p+d*length,center-w*width]
  self.add([tuple(v)for v in verts],[(0,1,2),(0,2,4),(1,3,2),(2,3,4)],m)
 def object(self,name,materials):
  m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update()
  for x in materials:m.materials.append(x)
  m.polygons.foreach_set('material_index',self.m);ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob)
  if name.startswith(('wood','roots')):
   for f in m.polygons:f.use_smooth=True
  return ob
objs=[]
audit=[]
for tick in ticks:
 for o in objs:
  m=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(m)
 objs=[];n={o['id']:o for o in data['snapshots'][str(tick)]['nodes']};load=defaultdict(lambda:1)
 for o in reversed(list(n.values())):
  if o['parent']>=0:load[o['parent']]+=load[o['id']]
 stats=[];children=defaultdict(list)
 for o in n.values():children[o['parent']].append(o)
 def tangent(o,a,b,at_end):
  direction=(b-a).normalized()
  if at_end:
   candidates=[(V(ch['pos'])*.5-b).normalized()for ch in children[o['id']]if ch['kind']==o['kind'] and ch['order']==o['order']]
   d=(direction+sum(candidates,V((0,0,0)))*.45).normalized()if candidates else direction
  else:
   par=n[o['parent']]
   if par['parent']>=0:
    prev=(a-V(n[par['parent']]['pos'])*.5).normalized()
    d=(direction+prev*.38).normalized()
   else:d=direction
  return d*(b-a).length*.72
 def curve(o,a,b,t):
  u=t*t;v=u*t
  return (2*v-3*u+1)*a+(v-2*u+t)*tangent(o,a,b,False)+(-2*v+3*u)*b+(v-u)*tangent(o,a,b,True)
 for j in selected:
  wood=Mesh();roots=Mesh();leaf=Mesh();jn=[o for o in n.values()if o['tree']==j]
  for o in jn:
   if o['parent']<0:continue
   parent=n[o['parent']];a=V(parent['pos'])*.5;b=V(o['pos'])*.5
   # Radii for visual materialization only; not a mechanical stress or resource theorem.
   typ=o['kind'];age=max(0,tick-o['born']);fac=(.70+.30*min(1.,age/18))
   coef=.027 if typ=='trunk' else .011 if typ=='root' else .010
   r2=fac*min(.34,.007+coef*math.sqrt(load[o['id']]))
   parent_age=max(0,tick-parent['born']);parent_fac=(.70+.30*min(1.,parent_age/18))
   r1=parent_fac*min(.34,.007+coef*math.sqrt(load[parent['id']])) if parent['kind']==typ or typ=='trunk' else min(.42,max(r2*1.15,.013))
   mesh=roots if typ=='root' else wood
   mesh.tube([curve(o,a,b,seg/5)for seg in range(6)],r1,r2)
   if typ!='branch':continue
   rng=random.Random(j*100003+o['id']*197)
   # Each living foliage-bearing organ carries a stable procedural leaf cluster.
   # Placement interpolates along its actual local axis; no extra growing branches.
   d=(b-a).normalized()
   for q in range(24 if o['order']>1 else 15):
    theta=q*2.399963+rng.uniform(-.6,.6);rr=rng.uniform(.08,.47)
    direction=V((math.cos(theta),math.sin(theta),rng.uniform(-.65,.45)))
    pos=curve(o,a,b,rng.uniform(.27,1.0))+direction*rr
    length=rng.uniform(.23,.40)*(0.5+0.5*min(1.,age/8));width=length*rng.uniform(.27,.41)
    leaf.blade(pos,direction,width,length,(j+q+rng.randrange(3))%len(leafs),rng)
  objs.extend([wood.object('wood'+str(j),[bark]),roots.object('roots'+str(j),[root]),leaf.object('leaves'+str(j),leafs)])
  stats.append((j,len(jn),len(wood.f),len(roots.f),len(leaf.f)))
 ground.hide_render=False
 for ob in objs:ob.hide_render=ob.name.startswith('roots')
 camera((cx,cy,4.8 if focus else 4),(0,-22,4)if focus else (19,-27,21),scale)
 scene.render.filepath=str(out/f'{prefix}-{tick}.png');bpy.ops.render.render(write_still=True)
 if tick==ticks[-1]:
  ground.hide_render=True
  for ob in objs:ob.hide_render=False
  camera((cx,cy,2),(0,-22,6)if focus else (19,-27,16),scale+1)
  scene.render.filepath=str(out/f'{prefix}-{tick}-roots.png');bpy.ops.render.render(write_still=True)
  ground.hide_render=False
  for ob in objs:ob.hide_render=ob.name.startswith('roots')
  camera((cx,cy,4.8 if focus else 4),(0,-22,4)if focus else (19,-27,21),scale)
  bpy.ops.wm.save_as_mainfile(filepath=str(out/f'{prefix}-{tick}.blend'),compress=True)
 audit.append({'tick':tick,'trees':stats,'nodes':len(n),'verts':sum(len(x.data.vertices)for x in objs),'faces':sum(len(x.data.polygons)for x in objs)})
 print('MATERIALIZED',label,tick,audit[-1],flush=True)
(D/'results'/f'render-{prefix}.json').write_text(json.dumps(audit,indent=2))
