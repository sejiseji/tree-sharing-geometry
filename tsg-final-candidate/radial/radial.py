import bpy, json, math, hashlib, sys
from pathlib import Path
from mathutils import Vector as V
HERE=Path(__file__).resolve().parent; BASE=HERE.parent.parent; NES=BASE/'tsg-nes'
sys.path.insert(0,str(BASE/'tsg-canopy-foundation'))
from share_blender import rows,exact_hash
Q=1024
specs=json.loads((NES/'specimens.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
objects={}; originals={}; profiles={}; layouts={}; seam_maps={}; hashes={}
def center(r):return tuple(math.fsum(p[i] for p in r)/len(r) for i in range(3))
def ring(v,f,n,k,j):return v[f+j*k:f+(j+1)*k]
for s in specs:
 i=s['id']
 with bpy.data.libraries.load(str(NES/'results'/f'responsive-{i}'/'shared.blend'),link=False) as (source,dst):dst.objects=list(source.objects)
 for ob in dst.objects:
  role=ob.get('role')
  if role not in ('wood','root','leaves'):continue
  bpy.context.scene.collection.objects.link(ob);ob.location+=V(s['origin']);ob.name=f'tree{i}/{role}'
  key=i,role;objects[key]=ob; data=rows(ob.data);originals[key]=data[0];hashes[key]=exact_hash(data)
  if role=='leaves':continue
  recs=json.loads(ob['layout'])
  layouts[key]=[dict(id=j,parent=p,slot=slot,level=l,first=f,rings=n,sides=k,old_seam=None) for j,(p,slot,l,f,n,k) in enumerate(recs)] if role=='wood' else recs
for s in specs:
 i=s['id']
 for role in ('wood','root'):
  key=i,role; pp=[]
  profiles[key]=pp
  for rec in layouts[key]:
   p,slot,n=rec['parent'],rec['slot'],rec['rings']
   if p>=0: b=max(440,pp[p][slot]-12)
   elif role=='wood':b=650-i*31
   else:
    oid=rec['old_seam']; old=layouts[i,'wood'][oid]; j=0 if oid==0 else old['rings']-1
    b=profiles[i,'wood'][oid][j]
    rr=ring(originals[key],rec['first'],n,rec['sides'],0)
    ww=ring(originals[i,'wood'],old['first'],old['rings'],old['sides'],j)
    assert sorted(rr)==sorted(ww)
    seam_maps[i,rec['id']]=[old['first']+j*old['sides']+ww.index(v) for v in rr]
   # Nonincreasing factor along each original guide. Keep enough thickness for visual plausibility.
   pp.append([max(440,b-(j*28)//(n-1)) for j in range(n)])
def factor(b,t):return b+(Q-b)*t//200
def transform(t):
 out={}
 for key,ob in objects.items():
  i,role=key
  if role=='leaves':continue
  v=originals[key]; coords=list(v)
  if t!=200:
   for rec,bases in zip(layouts[key],profiles[key]):
    f,n,k=rec['first'],rec['rings'],rec['sides']
    for j,b in enumerate(bases):
     rr=ring(v,f,n,k,j); c=center(rr); q=factor(b,t)/Q
     coords[f+j*k:f+(j+1)*k]=[tuple(c[a]+q*(p[a]-c[a]) for a in range(3)) for p in rr]
    if role=='root' and rec['parent']==-1:
     ids=seam_maps[i,rec['id']]
     coords[f:f+k]=[out[i,'wood'][j] for j in ids]
  out[key]=coords
  ob.data.vertices.foreach_set('co',[x for p in coords for x in p]);ob.data.update()
 return out
# Correct tree/wood-before-root order even when linked object order is different.
objects=dict(sorted(objects.items(),key=lambda x:(x[0][0],{'wood':0,'root':1,'leaves':2}[x[0][1]])))
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT';scene.render.resolution_x=1600;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Grove camera');d.type='ORTHO';cam=bpy.data.objects.new('Grove camera',d);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-2.3));plane=bpy.context.object;mat=bpy.data.materials.new('Soil backdrop');mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.41,.35,.26,1);p.inputs['Roughness'].default_value=1;plane.data.materials.append(mat)
def snap(label,target,scale,elev):
 target=V(target);cam.location=target+V((0,-22,elev));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=scale
 scene.render.filepath=str(HERE/(label+'.png'));bpy.ops.render.render(write_still=True)
for t in (0,100,200):
 transform(t)
 if t==200:
  assert all(exact_hash(rows(ob.data))==hashes[key] for key,ob in objects.items())
 for key,ob in objects.items():ob['radial_tick']=t
 bpy.ops.wm.save_as_mainfile(filepath=str(HERE/f'radial-{t}.blend'),compress=True)
 if t!=100:
  snap(f'radial-{t}-grove',(0,0,3.2),21.3,3.2)
  snap(f'radial-{t}-root',(0,.6,-.15),8.7,4)
  snap(f'radial-{t}-branch',(0,.6,3.5),7,2.5)
report={'definition':'TSG-U04 Radial Growth Sharing','denominator':Q,'ticks':200,'q_formula':'base + floor((Q-base)*tick/200)','conditions':['original positive radii and taper','original parent socket centers coincide','exact external seams with matching canonical vertex correspondence','integer factors nonincreasing along organ and no larger than parent socket factor','leaves and centerline unchanged','immutable mature reference'], 'trees':[]}
for s in specs:
 i=s['id'];item={'tree':i,'origin':s['origin'],'organs':[]}
 for role in ('wood','root'):
  for rec,b in zip(layouts[i,role],profiles[i,role]):
   item['organs'].append({'role':role,'local':rec['id'],'base':b,'parent':rec['parent'],'slot':rec['slot'],'old_seam':rec['old_seam'],'ring_ids':list(range(len(b)))})
 report['trees'].append(item)
(HERE/'radial-profile.json').write_text(json.dumps(report,separators=(',',':')))
print('RADIAL_PROFILE_OK',sum(len(t['organs']) for t in report['trees']),flush=True)
