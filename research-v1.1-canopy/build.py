import bpy, numpy as np, math,json,struct,zlib,sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent; name=sys.argv[sys.argv.index('--')+1];path=root/name
model=json.loads((path/'model.json').read_text())
base=model['base'];auth=model['authored'];assert len(base)==len(auth)
for a,b in zip(base,auth):
 assert (a['id'],a['group'],a['tip'],a['faces'],a['color'])==(b['id'],b['group'],b['tip'],b['faces'],b['color'])
 assert len(a['verts'])==len(b['verts'])
 if a['tip']:assert a['verts']==b['verts']
 # Translation or rigidly reoriented leaf allowed; shape edge lengths preserved to float tolerance.
 x=np.array(a['verts']);y=np.array(b['verts'])
 if len(x)>1:assert np.allclose(np.linalg.norm(x-x[0],axis=1),np.linalg.norm(y-y[0],axis=1),rtol=1e-4,atol=1e-5)
groups=defaultdict(list)
for i,l in enumerate(base):groups[l['group']].append(i)
phase={g:np.mean(np.concatenate([np.array(base[i]['verts']) for i in ids]),axis=0) for g,ids in groups.items()}
height=max(v[2] for v in model['wood']['vertices']);height=max(height,max(max(v[2] for v in l['verts']) for l in base))
def phase_key(g):
 return [(phase[g][0]+15)/30,(phase[g][1]+15)/30]
def tri(f):
 return [(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
def mesh(name,vertices,faces,colors,uv=None,uv2=None,corner=False):
 if not faces:return None,0
 m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
 attr=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER' if corner else 'POINT')
 attr.data.foreach_set('color',np.asarray(colors,dtype=np.float32).reshape(-1));m.color_attributes.active_color=attr;m.color_attributes.render_color_index=0
 for key,vals in [('UVMap',uv),('GroupPhase',uv2)]:
  if vals is None:continue
  layer=m.uv_layers.new(name=key);layer.data.foreach_set('uv',np.asarray(vals,dtype=np.float32)[np.array([q.vertex_index for q in m.loops])].ravel())
 o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);o.select_set(True);m.calc_loop_triangles()
 return o,len(m.loop_triangles)
def png(path,a):
 h,w,_=a.shape
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=b''.join(b'\x00'+row.tobytes() for row in a)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
class Acc:
 def __init__(self):self.v=[];self.f=[];self.c=[];self.uv=[];self.phase=[]
 def add(self,p,f,c,g,uv=None):
  n=len(self.v);self.v.extend(np.asarray(p).tolist());self.f.extend([[n+x for x in q] for q in f])
  # color is face-corner data: preserve full reference where provided.
  if len(c)==4 and isinstance(c[0],(float,int)):self.c.extend([c]*sum(map(len,f)))
  else:
   assert len(c)==sum(map(len,f));self.c.extend(c)
  self.uv.extend(uv if uv is not None else [[0,0]]*len(p));self.phase.extend([phase_key(g)]*len(p))
 def write(self,name):
  return mesh(name,self.v,self.f,self.c,self.uv,self.phase,corner=True)[1]
def lod(l):
 if 'lod_verts' in l:return np.array(l['lod_verts']),l['lod_faces']
 return np.array(l['verts']),l['faces'] # conservative: never invent generic shape for unfamiliar needle/fan
def append_leaf(a,l,far=False):
 p,f=lod(l) if far else (np.array(l['verts']),l['faces'])
 c=l['color'] if far else l.get('corner_colors',l['color'])
 d=np.linalg.norm(p-p[0],axis=1);flex=d/max(.0001,d.max());a.add(p,f,c,l['group'],[[0,float(x)] for x in flex])
def shape(points):
 center=points.mean(0);_,basis=np.linalg.eigh(np.cov((points-center).T))
 if np.linalg.det(basis)<0:basis[:,0]*=-1
 loc=(points-center)@basis;radius=np.maximum(.025,np.quantile(abs(loc),.94,axis=0))
 radius*=np.quantile(np.linalg.norm(loc/radius,axis=1),.8)*.92
 return center,basis,radius
# Actual group triangle projection probes; calibration only (not a continuous-view certificate).
directions=[]
for azi,el in [(0,0),(60,0),(120,0),(20,35),(100,-25),(170,45)]:
 a,e=np.deg2rad([azi,el]);d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
 u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(d,u);directions.append(np.stack([u,w],axis=1))
probe=np.array([[0,0]]+[[r*math.cos(a),r*math.sin(a)] for r in (.42,.82,.98) for a in np.linspace(0,2*math.pi,12,endpoint=False)])
def projected_cover(tris,center,basis,radius):
 cover=[]
 for P in directions:
  q=(tris-center)@P;cov=(basis*radius)@((basis*radius).T);A=P.T@cov@P
  _,u=np.linalg.eigh(A);val=np.maximum(0,np.linalg.eigvalsh(A));points=probe@(u@np.diag(np.sqrt(val))).T
  a=q[:,0];b=q[:,1]-a;c=q[:,2]-a;d=points[None,:,:]-a[:,None,:]
  den=b[:,0]*c[:,1]-b[:,1]*c[:,0];valid=abs(den)>1e-13;den=np.where(valid,den,1.)
  x=(d[:,:,0]*c[:,None,1]-d[:,:,1]*c[:,None,0])/den[:,None];y=(b[:,None,0]*d[:,:,1]-b[:,None,1]*d[:,:,0])/den[:,None]
  ok=(x>=-1e-6)&(y>=-1e-6)&(x+y<=1.000001)&valid[:,None]
  cover.append(float(np.mean(np.any(ok,axis=0))))
  if cover[-1]<.89:return min(cover)
 return min(cover)
def ellipsoid(acc,c,b,r,g,color,tile=None,width=1,height=1,lat=5,lon=10):
 p=[];f=[];uv=[]
 for aa in range(lat+1):
  v=aa/lat;phi=math.pi*(v-.5)
  for bb in range(lon+1):
   u=bb/lon;theta=2*math.pi*(u-.5);q=np.array([math.cos(phi)*math.cos(theta),math.cos(phi)*math.sin(theta),math.sin(phi)])
   p.append(c+b@(r*q))
   if tile is None:uv.append([0,0])
   else:
    tx,ty,T,pad=tile;uv.append([(tx+pad+.5+u*(T-1))/width,1-(ty+pad+.5+(1-v)*(T-1))/height])
 for a in range(lat):
  for b in range(lon):
   i=a*(lon+1)+b
   if a>0:f.append([i,i+1,i+lon+2])
   if a<lat-1:f.append([i,i+lon+2,i+lon+1])
 acc.add(p,f,color,g,uv)
def stamp(tile,q,shade):
 u=np.column_stack((np.arctan2(q[:,1],q[:,0])/(2*np.pi)+.5,np.arcsin(np.clip(q[:,2],-1,1))/np.pi+.5));u0=u[0,0];u[:,0]=u0+(u[:,0]-u0+.5)%1-.5
 p=u*(tile.shape[0]-1);xmin=int(np.floor(p[:,0].min()));xmax=int(np.ceil(p[:,0].max()));ymin=max(0,int(np.floor(p[:,1].min())));ymax=min(tile.shape[0]-1,int(np.ceil(p[:,1].max())))
 if ymin>ymax:return
 xx,yy=np.meshgrid(np.arange(xmin,xmax+1)+.5,np.arange(ymin,ymax+1)+.5)
 a,b,c=p
 def cross(p,q):return (q[0]-p[0])*(yy-p[1])-(q[1]-p[1])*(xx-p[0])
 x,y,z=cross(a,b),cross(b,c),cross(c,a);inside=((x>=0)&(y>=0)&(z>=0))|((x<=0)&(y<=0)&(z<=0))
 iy,ix=np.where(inside);tile[tile.shape[0]-1-(iy+ymin),(ix+xmin)%tile.shape[1]]=[shade,shade,shade,255]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
w=model['wood'];colors=w['colors'];domain=w.get('color_domain')
if domain=='CORNER':corner=True
elif len(colors)==len(w['vertices']):corner=False
elif len(colors)==len(w['faces']):colors=[c for c,f in zip(colors,w['faces']) for _ in f];corner=True
else:raise ValueError('wood colors domain')
wood_obj,wood_tris=mesh('Wood',w['vertices'],w['faces'],colors,corner=corner)
stats={'species':name,'height':height,'wood_triangles':wood_tris,'leaves':len(base),'groups':len(groups),'tip_leaves':sum(l['tip'] for l in base),'variants':{}}
for label,leaves in [('Base',base),('Auth',auth)]:
 full=Acc();far=Acc();solid=Acc();cut=Acc();core_only=Acc();core_mix=Acc()
 T=96;pad=2;step=T+2*pad;cols=math.ceil(math.sqrt(len(groups)));H=math.ceil(len(groups)/cols)*step;Wd=cols*step
 atlas=np.zeros((H,Wd,4),np.uint8);atlas[:,:,:3]=255
 for l in leaves:append_leaf(full,l);append_leaf(far,l,True)
 details=[]
 for j,(g,ids) in enumerate(groups.items()):
  ls=[leaves[i] for i in ids];p=np.concatenate([np.array(l['verts']) for l in ls]);c,b,r=shape(p);col=np.mean([l['color'] for l in ls],axis=0).tolist()
  # Fitted ellipsoid, choose smaller core from a fixed ladder. Drop only leaves fully within it.
  tri3=np.concatenate([np.array(l['verts'])[np.array([t for f in l['faces'] for t in tri(f)])] for l in ls])
  core=None;chosen=[];coverage=0.;cost=80
  for sc in (.66,.52,.40,.29):
   rr=r*sc
   contained=[l for l in ls if not l['tip'] and np.max(np.linalg.norm((np.array(l['verts'])-c)@b/rr,axis=1))<=1.]
   saved=sum(sum(len(f)-2 for f in lod(l)[1]) for l in contained)
   if saved<=cost+12:continue
   cov=projected_cover(tri3,c,b,rr);coverage=max(coverage,cov)
   if cov>=.91:core=rr;chosen=contained;break
  deleted={l['id'] for l in chosen}
  if core is not None:
   ellipsoid(solid,c,b,core,g,col);ellipsoid(core_mix,c,b,core,g,col);ellipsoid(core_only,c,b,core,g,col)
  # Keep tip leaves, actual peripheral leaves (outermost 20%), and non-core leftovers.
  remain=[l for l in ls if l['id'] not in deleted]
  for l in remain:append_leaf(core_mix,l,True)
  ranks=sorted(remain,key=lambda l: -np.linalg.norm((np.mean(l['verts'],axis=0)-c)@b/r))
  keep={l['id'] for l in ranks[:max(1,len(ranks)//5)]}|{l['id'] for l in remain if l['tip']}
  candidates=[l for l in remain if l['id'] not in keep]
  nsave=sum(sum(len(f)-2 for f in lod(l)[1]) for l in candidates)
  # Porous shell is optional even in mixed candidate. Match triangle-cost rule across generators.
  tile=np.zeros((T,T,4),np.uint8);tile[:,:,:3]=255
  if nsave>100 and len(candidates)>=15:
   for l in candidates:
    lp,lf=lod(l);q=(lp-c)@b/r;q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-10)
    for f in lf:
     for t in tri(f):stamp(tile,q[list(t)],225)
  density=float(np.mean(tile[:,:,3]>0))
  porous=nsave>100 and .08<=density<=.76 and len(candidates)>=15
  if porous:
   tx=(j%cols)*step;ty=(j//cols)*step
   atlas[ty:ty+step,tx:tx+step]=np.pad(tile,((pad,pad),(pad,pad),(0,0)),mode='edge')
   ellipsoid(cut,c,b,r,g,col,(tx,ty,T,pad),Wd,H)
   for l in remain:
    if l['id'] in keep:append_leaf(solid,l,True)
  else:
   for l in remain:append_leaf(solid,l,True)
  details.append({'group':g,'leaves':len(ls),'opaque_core':core is not None,'core_dropped':len(chosen),'core_support_best':coverage,'porous':porous,'alpha_coverage':density,'porous_replaced':len(candidates) if porous else 0})
 counts={}
 for acc,key in [(full,'Full'),(far,'Far'),(solid,'Solid'),(cut,'Cut'),(core_only,'CoreOnly'),(core_mix,'CoreMix')]:
  counts[key]=acc.write(key+label)
 png(path/('atlas-'+label+'.png'),atlas)
 stats['variants'][label]={'triangles':counts,'opaque_cores':sum(x['opaque_core'] for x in details),'opaque_replaced':sum(x['core_dropped'] for x in details),'porous_shells':sum(x['porous'] for x in details),'porous_replaced':sum(x['porous_replaced'] for x in details),'groups':details}
 print(label,counts,'core',stats['variants'][label]['opaque_cores'],'porous',stats['variants'][label]['porous_shells'],flush=True)
bpy.ops.export_scene.gltf(filepath=str(path/'catalog.glb'),export_format='GLB',use_selection=True,export_animations=False)
(path/'build.json').write_text(json.dumps(stats,indent=2))
print('PASS',name,flush=True)
