import bpy, json, sys, math, collections, hashlib, importlib.util, time
from pathlib import Path
from mathutils import Vector as V
from math import tau,atan2,cos,sin,pi
out=Path(__file__).resolve().parent; base=out.parents[1]
sys.path.insert(0,str(out)); from model import transaction, descendants
source=base/'tsg-individual-environment/results/responsive-1/shared.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
objects={o.get('role'):o for o in bpy.context.scene.objects if o.get('role')}
wood=objects['wood']; leaf=objects['leaves']; root=objects['root']
# Existing per-face palette is authoritative. Bake it into a separate copy for the old U05 checker.
for ob in (wood,leaf):
 mesh=ob.data
 if 'CanopyColor' not in mesh.color_attributes:
  a=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER')
  for f in mesh.polygons:
   for j in f.loop_indices:a.data[j].color=mesh.materials[f.material_index].diffuse_color
  mesh.color_attributes.active_color=a;mesh.color_attributes.render_color_index=0
source=out/'source.blend';bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)

def extract(ob,role):
    mesh=ob.data; refs=json.loads(ob['layout']); colors=mesh.color_attributes['CanopyColor'].data
    result={}; fi=0
    for i,r in enumerate(refs):
        first=r[3] if role=='wood' else r[2]
        count=r[4]*r[5] if role=='wood' else 15
        fc=(r[4]-1)*r[5]+2 if role=='wood' else 9
        vs=[tuple(mesh.vertices[j].co) for j in range(first,first+count)]
        fs=[]; ms=[]; sm=[]; cc=[]
        for j in range(fi,fi+fc):
            p=mesh.polygons[j]; fs.append(tuple(k-first for k in p.vertices));ms.append(p.material_index);sm.append(p.use_smooth)
            cc.append([tuple(colors[k].color) for k in p.loop_indices])
        result[i]=(tuple(r),vs,fs,ms,sm,cc);fi+=fc
    assert fi==len(mesh.polygons)
    return result
W=extract(wood,'wood'); L=extract(leaf,'leaves')
def centers(rec):
    r,v,*_=rec;n,k=r[4:6];return [sum((V(p) for p in v[j*k:(j+1)*k]),V())/k for j in range(n)]
def radii(rec):
    r,v,*_=rec;n,k=r[4:6];cs=centers(rec);return [sum((V(p)-cs[j]).length for p in v[j*k:(j+1)*k])/k for j in range(n)]
R={i:(d[0][0],d[0][1],d[0][2],d[0][4]) for i,d in W.items()}
# Choose a substantial peripheral primary limb with greatest horizontal reach.
cut=max((i for i,r in R.items() if r[2]==1),key=lambda i:(centers(W[i])[-1]-centers(W[i])[0]).xy.length)
gone=descendants(R,cut); lg={i for i,r in L.items() if r[0][0] in gone}
host,slot,*_=R[cut]; start=centers(W[host])[slot]
old=centers(W[cut]); oldaz=atan2((old[-1]-old[0]).y,(old[-1]-old[0]).x)
# Query surviving leaf centroid voxel occupancy in rays; competing nearby sockets penalized.
vox=collections.Counter()
for i,d in L.items():
    if i in lg: continue
    p=sum((V(x) for x in d[1]),V())/len(d[1]);vox[tuple(math.floor(k/.35) for k in p)]+=1
scores=[]
oldlen=(old[-1]-old[0]).xy.length; olddz=old[-1].z-old[0].z
for a in range(16):
    az=tau*a/16
    for length in (.69,.83,.96):
        dist=oldlen*length;dz=max(.55,olddz*.83)
        sample=[start+V((cos(az)*dist*t,sin(az)*dist*t,dz*t)) for t in (.3,.5,.7,.9,1.0,1.25)]
        pressure=0
        for p in sample:
            q=tuple(math.floor(k/.35) for k in p)
            pressure+=sum(vox[(q[0]+x,q[1]+y,q[2]+z)] for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1))
        penalty=sum(max(0,1.2-(centers(W[i])[0]-start).length)*max(0,cos(az-atan2((centers(W[i])[-1]-start).y,(centers(W[i])[-1]-start).x))) for i,r in R.items() if i not in gone and r[0]==host and r[2]==1)
        # Outer-facing preference and positive length, but do not clone old shape.
        cost=pressure*.018+penalty*2+.4*(1-cos(az-oldaz))+.8*(1-length)
        scores.append((cost,az,dist,dz,pressure,penalty))
cost,az,dist,dz,*_=min(scores)
spec=importlib.util.spec_from_file_location('grow',base/'tsg-canopy-foundation/source/grow.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
opts=json.loads((base/'tsg-individual-environment/specimens.json').read_text())[1];opts['leaf_density']*=.82;opts['laterals']=4
g.foliage=list(leaf.data.materials);g.bark=list(wood.data.materials)
t=g.Tree(opts,223019);t.paths=[ [p/t.scale for p in centers(W[host])] ];t.radii=[[r/t.scale for r in radii(W[host])]]
primary=t.shoot(0,slot,az,dist/t.scale,dz/t.scale,.08,1,min(t.radii[0][slot]*.49,.105),.012,.19)
t.sidearms(primary,az,.32)
def new_records(buf,role,offset):
    result={};fi=0
    obs=wood if role=='wood' else leaf; mats=obs.data.materials
    for k,r in enumerate(buf.ref):
        r=list(r);first=r[3] if role=='wood' else r[2]; count=r[4]*r[5] if role=='wood' else 15
        fc=(r[4]-1)*r[5]+2 if role=='wood' else 9
        # Tree.paths has an existing host at local path 0, buffer starts at local path 1.
        r[0]=host if role=='wood' and r[0]==0 else len(W)+r[0]-1
        vs=buf.v[first:first+count];fs=[tuple(j-first for j in p) for p in buf.f[fi:fi+fc]]
        ms=buf.mi[fi:fi+fc];sm=[role=='wood']*fc;cc=[[tuple(mats[m].diffuse_color)]*len(p) for p,m in zip(fs,ms)]
        result[offset+k]=(tuple(r),vs,fs,ms,sm,cc);fi+=fc
    assert fi==len(buf.f)
    return result
NW=new_records(t.wood,'wood',len(W));NL=new_records(t.leaves,'leaves',len(L))
updated,removed=transaction(R,cut,{i:(d[0][0],d[0][1],d[0][2],d[0][4]) for i,d in NW.items()},len(W))
assert removed==gone
for i,d in NL.items():assert d[0][0] in NW and d[0][1]<NW[d[0][0]][0][4]
def mesh_of(ob,records,role,woodids):
    mesh=bpy.data.meshes.new('TSG-'+role); vs=[];fs=[];ms=[];sm=[];cc=[];refs=[];ids=sorted(records);wmap={i:j for j,i in enumerate(woodids)}
    for i in ids:
        rr,v,f,m,s,c=records[i];r=list(rr);first=len(vs)
        if r[0]>=0:r[0]=wmap[r[0]]
        r[3 if role=='wood' else 2]=first;refs.append(r)
        vs+=v;fs.extend(tuple(first+k for k in p) for p in f);ms+=m;sm+=s;cc+=c
    mesh.from_pydata(vs,[],fs);mesh.update()
    for m in ob.data.materials:mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',ms);mesh.polygons.foreach_set('use_smooth',sm)
    attr=mesh.color_attributes.new(name='CanopyColor',type='FLOAT_COLOR',domain='CORNER')
    attr.data.foreach_set('color',[val for p in cc for col in p for val in col]);mesh.color_attributes.render_color_index=0
    ob.data=mesh;ob['layout']=json.dumps(refs,separators=(',',':'));ob['stable_ids']=json.dumps(ids)
# neutral scene: use same camera/lighting for all three states
scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE_NEXT'
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.43,.50,.58,1);bg.inputs[1].default_value=.62
for name,pos,en,col in [('Key',(-8,-10,15),3.3,(1,.88,.75)),('Fill',(6,9,11),1.2,(.8,.9,1))]:
 d=bpy.data.lights.new(name,'SUN');d.energy=en;d.angle=math.radians(16);d.color=col
 ob=bpy.data.objects.new(name,d);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
d=bpy.data.cameras.new('Pruning camera');d.type='ORTHO';cam=bpy.data.objects.new('Pruning camera',d);scene.collection.objects.link(cam);scene.camera=cam
target=V((0,0,6.1)); ang=oldaz+pi/2
cam.location=target+V((cos(ang)*22,sin(ang)*22,2.7));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();d.ortho_scale=15.4
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002));plane=bpy.context.object;mat=bpy.data.materials.new('Warm soil');mat.use_nodes=True
p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.41,.35,.26,1);p.inputs['Roughness'].default_value=1;plane.data.materials.append(mat)
def snap(label):
    scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
def persist(label,w,l):
    mesh_of(wood,w,'wood',sorted(w));mesh_of(leaf,l,'leaves',sorted(w))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(label+'.blend')),compress=True)
    snap(label)
beforeW={i:d for i,d in W.items() if i not in gone};beforeL={i:d for i,d in L.items() if i not in lg}
snap('before');persist('pruned',beforeW,beforeL);persist('regrown',beforeW|NW,beforeL|NL)
def catalog(records,role):
    return [{'id':i,'parent':d[0][0],'socket':d[0][1],'geometry':d[0][2:],'vertices':d[1],'faces':d[2]} for i,d in records.items()]
report={'source':str(source),'cut':cut,'host':host,'socket':slot,'removed_wood':sorted(gone),'removed_leaves':sorted(lg),'new_wood':catalog(NW,'wood'),'new_leaves':catalog(NL,'leaf'),'observed_candidates':scores,'selected':min(scores),'old_az':oldaz,'source_counts':[len(W),len(L)],'survivors':[len(beforeW),len(beforeL)],'inserted':[len(NW),len(NL)],'history':[{'tick':0,'operation':'mature'},{'tick':1,'operation':'prune','wood_id':cut},{'tick':2,'operation':'regrow','first_new_wood':len(W),'first_new_leaf':len(L),'parent':host,'socket':slot}], 'root_untouched':True}
(out/'integration.json').write_text(json.dumps(report,separators=(',',':')))
print('PRUNE RESULT', {k:report[k] for k in ['cut','host','socket','source_counts','survivors','inserted','selected']},flush=True)
