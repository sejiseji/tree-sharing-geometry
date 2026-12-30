import bpy,math,random,json,sys
from pathlib import Path
from mathutils import Vector as V
P=Path(__file__).resolve().parent
rng=random.Random(174621)
tau=math.tau; golden=2.399963229728653
W,F,C=[],[],[]
base=[];authored=[]
def addwood(path,rad,k=7,wood=True):
 f0=len(W)
 for j,(v,r) in enumerate(zip(path,rad)):
  a=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).normalized()
  b=a.cross(V((0,0,1)))
  if b.length<.001:b=a.cross(V((0,1,0)))
  b.normalize();c=a.cross(b).normalized()
  for h in range(k):
   u=tau*h/k
   bark=r*(1+.045*math.sin(3*u)+.035*math.cos(5*u))
   W.append(tuple(v+b*(bark*math.cos(u))+c*(bark*math.sin(u))))
 for j in range(len(path)-1):
  for h in range(k):
   ni=(h+1)%k
   F.append((f0+j*k+h,f0+j*k+ni,f0+(j+1)*k+ni,f0+(j+1)*k+h))
   # striping follows longitudinal rings, not alternating horizontal noise
   a=.78+.14*math.sin(h*1.4)+rng.uniform(-.025,.025)
   C.append((.19*a,.091*a,.045*a,1))
 for fi in (0,len(path)-1):
  F.append(tuple(f0+fi*k+h for h in (range(k-1,-1,-1) if fi==0 else range(k))))
  C.append((.11,.052,.031,1))
def center(z):
 return V((.10*math.sin(z*.63)+.022*z,.072*math.sin(z*.81),z))
H=10.6
path=[center(H*i/40) for i in range(41)]
rad=[.255*(1-i/40)**.84+.012 for i in range(41)]
rad[0]*=1.28;rad[1]*=1.12
addwood(path,rad,14)
# small exposed root flares, irregular
for i in range(7):
 a=i*tau/7+rng.uniform(-.2,.2);d=V((math.cos(a),math.sin(a),0))
 l=rng.uniform(.48,.85)
 addwood([center(.3),center(.07)+d*l*.5,V((0,0,-.01))+d*l],[.13,.087,.012],7)
def basis(axis):
 a=axis.normalized();v=a.cross(V((0,0,1)))
 if v.length<.001:v=a.cross(V((0,1,0)))
 v.normalize(); return a,v,a.cross(v).normalized()
def sprig(pos,axis,size,color):
 # Actual curved subulate leaf wedges around ultimate shoot and six secondary shoots.
 # Geometry record represents a sprig, not an individual needle.
 vs=[];fs=[]
 a,b,c=basis(axis)
 def needle(pt,shoot_axis,theta,L):
  j,k,m=basis(shoot_axis)
  radial=k*math.cos(theta)+m*math.sin(theta)
  tang=radial.cross(j).normalized()
  bend=pt+radial*(L*.68)+j*(L*.26)
  tip=pt+radial*(L*.85)+j*(L*.7)
  o=len(vs);ww=L*.235
  vs.extend([tuple(pt+tang*ww),tuple(pt-tang*ww),tuple(bend+radial*L*.105),tuple(tip)])
  fs.extend([(o,o+1,o+2),(o,o+2,o+3),(o+1,o+3,o+2)])
 def axial_segment(p,d,l):
  aa,bb,cc=basis(d);o=len(vs);r=.0045*size/.36
  for z in (0,l):
   for h in range(4):
    u=tau*h/4;vs.append(tuple(p+aa*z+bb*(math.cos(u)*r)+cc*(math.sin(u)*r)))
  for h in range(4):fs.append((o+h,o+(h+1)%4,o+4+(h+1)%4,o+4+h))
 # single central shoot, six lateral sprays, foliage spiral
 axial_segment(pos,a,size)
 for k in range(14):
  t=(k+.4)/14
  needle(pos+a*(size*t),a,k*golden,size*.165*(1-.28*t))
 for j in range(6):
  t=.17+.115*j;theta=j*golden
  # outward and slightly forward, with drooping near ends
  off=b*math.cos(theta)+c*math.sin(theta)
  start=pos+a*size*t
  d=(a*.48+off*.89+V((0,0,-.08))).normalized();l=size*(.53-.14*t)
  axial_segment(start,d,l)
  for k in range(7):
   f=(k+.3)/7
   needle(start+d*l*f,d,k*golden+theta,size*.165*(1-.22*f))
 return vs,fs
def coarse_sprig(pos,axis,size):
 a,b,c=basis(axis);vv=[];ff=[]
 # seven compact opaque fusiform foliage-spray silhouettes; 8 triangles each
 def blade(start,dir,l,w):
  u,v,m=basis(dir);o=len(vv);mid=start+u*l*.52
  vv.extend([tuple(start),tuple(start+u*l)]+[tuple(mid+(v*math.cos(tau*k/4)+m*math.sin(tau*k/4))*w) for k in range(4)])
  for k in range(4):ff.extend([(o,o+2+k,o+2+(k+1)%4),(o+1,o+2+(k+1)%4,o+2+k)])
 blade(pos,a,size,.075*size)
 for j in range(6):
  t=.17+.115*j;theta=j*golden;off=b*math.cos(theta)+c*math.sin(theta)
  d=(a*.48+off*.89+V((0,0,-.08))).normalized()
  blade(pos+a*size*t,d,size*(.57-.14*t),.085*size)
 return vv,ff
def emit(group,position,author_position,axis,size,color,tip):
 vv,ff=sprig(position,axis,size,color);i=len(base)
 lv,lf=coarse_sprig(position,axis,size)
 vv=[tuple(round(x,6) for x in p) for p in vv];lv=[tuple(round(x,6) for x in p) for p in lv]
 item=dict(id=i,group=group,tip=bool(tip),verts=vv,faces=ff,color=color,lod_verts=lv,lod_faces=lf)
 base.append(item)
 delta=[round(x,6) for x in author_position-position]
 translate=lambda verts:[tuple(round(p[k]+delta[k],6) for k in range(3)) for p in verts]
 authored.append(dict(item,verts=translate(vv),lod_verts=translate(lv)) if not tip else item.copy())
# groups are primary branches, count ~68; each main branch has ~7 lateral twigs.
group=0
for tier in range(18):
 # continuous irregular stem heights; broaden lower-middle layer, taper upper
 z=1.92+tier*.463+rng.uniform(-.085,.085)
 n=4 if tier<12 else 3
 frac=(z-1.65)/(H-1.65)
 env=(1-frac)**.78*2.24+.15
 if tier==0:env*=.69
 if tier==1:env*=.87
 for j in range(n):
  az=tier*golden+j*tau/n+rng.uniform(-.27,.27)
  d=V((math.cos(az),math.sin(az),0));h=V((-d.y,d.x,0))
  l=env*rng.uniform(.77,1.15);p0=center(z)
  rise=.04+l*.06+rng.uniform(-.12,.12)
  p1=p0+d*l*.31+V((0,0,-.035*l))
  p2=p0+d*l*.68+h*l*rng.uniform(-.11,.11)+V((0,0,-.045*l))
  p3=p0+d*l+h*l*rng.uniform(-.11,.11)+V((0,0,rise))
  bpath=[p0,p1,p2,p3]
  r=.037*l+.009
  addwood(bpath,[r,r*.65,r*.37,.009],7)
  # interpolate straight sections; anchor all branch-local sprays
  def eval_branch(t):
   pos=t*3;idx=min(2,int(pos))
   return bpath[idx].lerp(bpath[idx+1],pos-idx)
  def newtwig(start,end,side_index):
   length=(end-start).length;axis=(end-start).normalized()
   addwood([start,end],[max(.007,min(.023,length*.025)),.0045],5)
   # spacing equals variant by count, move nonterminal sprigs along twig only.
   m=max(3,min(5,round(length/.135)))
   size=max(.22,min(.57,(.41+l*.060)*rng.uniform(.87,1.13)))
   # abrupt partial gaps vary by twig; keep all tip anchor records unchanged
   compress=.28 if (group+side_index)%3!=1 else .72
   toward_tip=(group+side_index)%2==0
   phase=rng.uniform(0,tau)
   for k in range(m):
    f=.12+.88*k/(m-1)
    target=(1-compress)+compress*f if toward_tip else .1+compress*(f-.1)
    tip=k==m-1
    if tip:target=f
    pos=start.lerp(end,f);alt=start.lerp(end,target)
    # individual sprigs droop in arch, their terminal shoot curves upward/outward
    az=phase+k*golden
    u,v,w=basis(axis);off=v*math.cos(az)+w*math.sin(az)
    out=(axis*.75+off*.67+V((0,0,-.12))).normalized()
    if tip:out=(axis+V((0,0,.15))).normalized()
    tint=rng.uniform(.68,1.18)*(1.12 if tip else .97)
    col=(.036*tint,.145*tint,.054*tint,1)
    emit(group,pos,alt,out,size*rng.uniform(.8,1.16),col,tip)
  # lateral twigs start progressively farther along the main limb; uneven length and drooping
  lateral_count=9 if tier<12 else 7
  for e in range(lateral_count):
   t=.28+.65*e/(lateral_count-1)
   start=eval_branch(t)
   sign=1 if e%2==0 else -1
   spread=l*(.32+.07*math.sin(t*math.pi))*rng.uniform(.75,1.15)
   end=start+h*sign*spread+d*l*(.07+.17*(1-t))+V((0,0,-.16*l+rng.uniform(-.13,.13)))
   newtwig(start,end,e)
  # main terminal sprigs on short end sections and leading tip fixed
  newtwig(eval_branch(.80),p3,9)
  group+=1
# vertical leader: short dense branchlets with spiraled shoots, no blunt top
for k in range(7):
 z=H-.96+k*.13
 p=center(z);theta=k*golden;off=V((math.cos(theta),math.sin(theta),.95))
 l=.29-.018*k;end=p+off.normalized()*l
 addwood([p,end],[.022,.004],5)
 color=(.063,.238,.084,1)
 for j in range(4):
  t=.20+.8*j/3
  target=t if j==3 else .5+.45*t
  emit(group,p.lerp(end,t),p.lerp(end,target),off+V((0,0,.5)),.27,color,j==3)
# all exact schema
model=dict(species='cedar',wood=dict(vertices=W,faces=F,colors=C),base=base,authored=authored)
(P/'model.json').write_text(json.dumps(model,separators=(',',':')))
print('MODEL',len(W),len(F),len(base),len({r['group'] for r in base}),sum(len(o['verts']) for o in base),flush=True)
# render exactly provided model data
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def mesh(name,v,f,colors,per_face=False):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(name,m);scene.collection.objects.link(o)
 mat=bpy.data.materials.get(name) or bpy.data.materials.new(name);mat.use_nodes=True
 shader=mat.node_tree.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.84
 attr=mat.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Color'
 mat.node_tree.links.new(attr.outputs['Color'],shader.inputs['Base Color'])
 m.materials.append(mat)
 data=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
 vals=[]
 for p,color in zip(m.polygons,colors):
  vals.extend(list(color)*p.loop_total)
 data.data.foreach_set('color',vals)
 return o
mesh('Cedar bark',W,F,C)
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.50,.55,.61,1);bg.inputs[1].default_value=.65
for name,pos,en,col in [('key',(-5,-8,11),3.3,(1,.93,.81)),('fill',(6,5,10),1.3,(.85,.92,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=.25;d.color=col;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Camera');d.type='ORTHO';cam=bpy.data.objects.new('Camera',d);scene.collection.objects.link(cam);scene.camera=cam
target=V((0,0,5.25));cam.location=target+V((11,-24,2.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=12.5
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02));plane=bpy.context.object;ground=bpy.data.materials.new('Earth');ground.diffuse_color=(.34,.31,.27,1);plane.data.materials.append(ground)
scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1140;scene.render.resolution_y=1500;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
fol=None
for label,records in [('base',base),('authored',authored)]:
 v=[];f=[];colors=[]
 for record in records:
  start=len(v);v.extend(record['verts']);faces=record['faces'];f.extend(tuple(start+j for j in r) for r in faces);colors.extend([record['color']]*len(faces))
 if fol:bpy.data.objects.remove(fol,do_unlink=True)
 fol=mesh('Cedar spray',v,f,colors)
 scene.render.filepath=str(P/(label+'.png'));bpy.ops.render.render(write_still=True)
 print('RENDER',label,flush=True)
