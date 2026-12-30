"""Procedural, game-oriented Ginkgo biloba, no biological growth claim.
Run using Blender Python: blender -b -t 8 --python generate.py
"""
import bpy, math, json, random
from mathutils import Vector as V
from pathlib import Path
from math import cos,sin,pi,tau
R=random.Random(62107)
out=Path(__file__).resolve().parent
U=R.uniform
Z=V((0,0,1))
PHI=pi*(3-math.sqrt(5))
def radial(a): return V((cos(a),sin(a),0))
def col(h):
 def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return [*[lin(int(h[i:i+2],16)/255) for i in (0,2,4)],1.]
bark=[col(c) for c in ['625745','756852','80725e','584c3d','968675']]
# Golden autumn crown: diagnostic Ginkgo color and form.
palette=[col(c) for c in ['9e8735','b59c39','bda43f','c4ad45','d3b84b','ddc354','e6cc60','d3b149','a5a144']]
wood={'vertices':[],'faces':[],'colors':[]}
base=[];authored=[];clusters=[]
def vlist(v):return list(v)
def tube(path,r0,r1,side=7):
 n=len(path)
 idx=len(wood['vertices'])
 axis=None
 for j,p in enumerate(path):
  t=j/(n-1);tan=(path[min(n-1,j+1)]-path[max(0,j-1)]).normalized()
  if axis is None:axis=tan.orthogonal().normalized()
  else:axis=(axis-tan*axis.dot(tan)).normalized()
  b=tan.cross(axis)
  radius=r1+(r0-r1)*(1-t)**.83
  for k in range(side):
   th=tau*k/side+.12*t
   d=radius*(1+.07*sin(k*2.71)+.035*sin(j*1.6+k))
   wood['vertices'].append(vlist(p+d*(cos(th)*axis+sin(th)*b)))
   wood['colors'].append(bark[k%len(bark)])
  i=idx+j*side
  if j==0:wood['faces'].append(list(range(i+side-1,i-1,-1)))
  else:
   for k in range(side):q=(k+1)%side;wood['faces'].append([i-side+k,i-side+q,i+q,i+k])
  if j==n-1:wood['faces'].append(list(range(i,i+side)))
 return path
def path(start,end,bend=V((0,0,0)),n=7):
 # Ascending, angular scaffold, curved gently to imitate long shoots.
 d=end-start
 return [start+d*(j/(n-1))+bend*sin(pi*j/(n-1)) for j in range(n)]
def at(path,t):
 x=t*(len(path)-1);i=min(len(path)-2,int(x));return path[i].lerp(path[i+1],x-i)
def leaf_mesh(p,az,elev,size,color,id,g,tip):
 # Narrow petiole and two-lobed, pleated fan. Fan angles flare
 # outward from base; radial center notch is characteristic.
 d=V((cos(az)*cos(elev),sin(az)*cos(elev),sin(elev)))
 side=Z.cross(d).normalized();normal=d.cross(side).normalized()
 twist=U(-.85,.85);w=(side*cos(twist)+normal*sin(twist)).normalized();n=d.cross(w)
 root=p+d*(size*.25)
 pts=[p-w*size*.012,p+w*size*.012,root+w*size*.021,root-w*size*.021,root]
 count=12
 for j in range(count+1):
  a=-1.25+2.5*j/count
  # Outer perimeter, radial pleats; deep center notch and gentle scallop.
  rho=size*(.80+.16*cos(a))*(1-.17*math.exp(-((a/.18)**2))+.024*cos(j*pi))
  pts.append(root+d*(rho*cos(a))+w*(rho*sin(a)*.78)+n*size*(.11*cos(a)+.025*(-1)**j))
 fs=[[0,1,2,3]]
 fs.extend([4,5+j,6+j] for j in range(count))
 return {'id':id,'group':g,'tip':tip,'verts':[vlist(v) for v in pts],'faces':fs,'color':color}
# Tall irregular woody leader. A slightly flared basal trunk.
trunk=[V((.13*sin(t*5.4)*t,.19*sin(t*6.4)*t,10.65*t)) for t in [i/40 for i in range(41)]]
tube(trunk,.34,.012,16)
# root collars anchor trunk naturally without dominant exposed roots
for i in range(6):
 a=i*tau/6+U(-.2,.2);tube(path(trunk[1],radial(a)*U(.55,.87)+V((0,0,.005)),n=5),.105,.025,8)
# Group foliage per tertiary cluster with supporting twigs and little spurs.
for bi in range(15):
 f=bi/14; slot=.23+.68*f+U(-.017,.017); pos=at(trunk,slot)
 az=bi*PHI+U(-.20,.20)
 # Broad middle crown, more tapered top. Gingko branch groups rise upright with lateral fans.
 length=(3.55-1.95*f)*(.58+.42*sin(pi*(.18+.73*f)))*U(.91,1.13)
 height=U(.65,1.40)*(1-.40*f)
 end=pos+radial(az)*length+Z*height
 primary=tube(path(pos,end,-Z*U(.05,.25)+radial(az+pi/2)*U(-.14,.14),n=9),(.139-.092*f)*U(.90,1.08),.023,11)
 # Some terminal shoot and four alternate laterals, branching upward like an irregular candelabra.
 for j in range(4):
  t=.24+j*.23+U(-.04,.035); sidestart=at(primary,t)
  th=az+(-1)**j*U(.58,1.16)
  d=U(.79,1.49)*(1-.30*f)
  tip=sidestart+radial(th)*d+Z*U(.42,.96)
  sec=tube(path(sidestart,tip,-Z*.14,n=6),.039*(1-.33*f),.012,7)
  group=len(clusters)
  twigs=[]
  # 7 paired short shoot support routes, organic lengths and directions
  for k in range(7):
   tt=.21+.75*k/6;st=at(sec,tt)
   a=th+(-1)**k*U(.49,1.33)
   if k==6:a=th+U(-.21,.21)
   q=st+radial(a)*U(.28,.70)+Z*U(.08,.46)
   twig=tube(path(st,q,radial(a+pi/2)*U(-.08,.08),n=4),.011,.0028,5)
   twigs.append((twig,a))
  # Selected alternating shoots keep tips but become much denser; other shoots
  # retain tip leaves but lose interior to make designed negative space.
  dense=set(R.sample(range(7),3))
  for k,(twig,a) in enumerate(twigs):
   for li in range(14):
    fixed=li in (12,13)
    t=(.97 if li==12 else .92) if fixed else .13+.76*(li/11)
    p=at(twig,t)
    # 3D leaf fans arranged around short shoots in small overlapping bunches.
    angle=a+li*PHI+U(-.27,.27)
    size=U(.118,.184)
    if fixed:size*=.92
    rec=leaf_mesh(p,angle,U(-.38,.70),size,R.choice(palette),len(base),group,fixed)
    base.append(rec)
    # Reallocate interiors only, to still-existing supporting branches, not floating leaf positions.
    if fixed:
     authored.append(rec);continue
    if k in dense:target=k
    else:target=sorted(dense)[(k+li*3)%len(dense)]
    dest=at(twigs[target][0],.33+.41*((li*7+k*3)%12)/11)
    delta=dest-p
    authored.append({**rec,'verts':[vlist(V(v)+delta) for v in rec['verts']]})
  clusters.append({'group':group,'dense':sorted(dense)})
# Crown apex: five smaller ascending clusters around terminal leader
for j in range(5):
 t=.90+j*.019;start=at(trunk,t);a=j*PHI
 end=start+radial(a)*U(.38,.79)+Z*.55
 sec=tube(path(start,end,n=5),.02,.006,7)
 group=len(clusters);twigs=[]
 for k in range(5):
  tt=.26+.70*k/4; p=at(sec,tt);az=a+(-1)**k*U(.55,1.3)
  q=p+radial(az)*U(.17,.34)+Z*U(.16,.30)
  twigs.append((tube(path(p,q,n=4),.008,.0018,5),az))
 dense=set(R.sample(range(5),2))
 for k,(twig,az) in enumerate(twigs):
  for li in range(10):
   tip=li>=8;t=.93 if tip else .16+.69*li/7;p=at(twig,t)
   rec=leaf_mesh(p,az+li*PHI,U(-.40,.75),U(.109,.153),R.choice(palette),len(base),group,tip)
   base.append(rec)
   if tip:authored.append(rec);continue
   dest=at(twigs[k if k in dense else sorted(dense)[li%len(dense)]][0],.32+.45*(li/7))
   authored.append({**rec,'verts':[vlist(V(v)+dest-p) for v in rec['verts']]})
 clusters.append({'group':group,'dense':sorted(dense)})
for rows in (base,authored):
 for row in rows:
  keep=list(range(5))+[5+j for j in (0,2,4,5,6,7,8,10,12)]
  row['lod_verts']=[row['verts'][k] for k in keep]
  row['lod_faces']=[[0,1,2,3]]+[[4,j,j+1] for j in range(5,len(keep)-1)]
model={'species':'ginkgo','wood':wood,'base':base,'authored':authored}
assert len(base)==len(authored)
assert len(wood['vertices'])==len(wood['colors'])
assert len(clusters)==65
for a,b in zip(base,authored):
 assert all(a[k]==b[k] for k in ('id','group','tip','faces','color'))
 assert len(a['verts'])==len(b['verts'])
 if a['tip']:assert a['verts']==b['verts']
 else:
  diff=V(b['verts'][0])-V(a['verts'][0]);assert max((V(y)-V(x)-diff).length for x,y in zip(a['verts'],b['verts']))<2e-6
(out/'model.json').write_text(json.dumps(model,separators=(',',':')))
print('GINKGO COUNTS',len(base),sum(z['tip'] for z in base),len(wood['vertices']),len(clusters),flush=True)
# Actual Blender render with neutral PBR using linear vertex colors; exact arrays consumed.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Daylight');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.55,.62,.70,1);bg.inputs[1].default_value=.65
for name,pos,energy,color in [('Sun',(-8,-10,15),3.2,(1,.94,.82)),('Fill',(6,9,11),1.1,(.84,.91,1))]:
 light=bpy.data.lights.new(name,'SUN');light.energy=energy;light.angle=.2;light.color=color
 ob=bpy.data.objects.new(name,light);scene.collection.objects.link(ob);ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
def material(name):
 m=bpy.data.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes
 p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.86
 attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Color';m.node_tree.links.new(attr.outputs['Color'],p.inputs['Base Color'])
 return m
def mesh(name,vs,fs,cs):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob);m.materials.append(material(name))
 a=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
 a.data.foreach_set('color',[x for c in cs for x in c])
 return ob
mesh('Ginkgo wood',wood['vertices'],wood['faces'],wood['colors'])
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.01));plane=bpy.context.object
m=bpy.data.materials.new('soil');m.diffuse_color=(.35,.31,.24,1);plane.data.materials.append(m)
d=bpy.data.cameras.new('Camera');d.type='ORTHO';d.ortho_scale=14.0
cam=bpy.data.objects.new('Camera',d);scene.collection.objects.link(cam);scene.camera=cam
target=V((0,0,5.9));cam.location=target+V((14,-22,3));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
for variant in ('base','authored'):
 leaves=model[variant];vs=[];fs=[];cs=[]
 for l in leaves:
  x=len(vs);vs.extend(l['verts']);fs.extend([x+j for j in f] for f in l['faces']);cs.extend([l['color']]*len(l['verts']))
 ob=mesh(variant,vs,fs,cs)
 scene.render.filepath=str(out/(variant+'.png'));bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(ob,do_unlink=True)
print('GINKGO DONE',flush=True)
