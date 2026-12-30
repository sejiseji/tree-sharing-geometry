"""Excavation-inspired finite geometry; preserve the existing canopy mesh and seam.
Run Blender on the preserved Canopy.blend; output a new study, never overwrite the source."""
import bpy,sys,json,math,random,hashlib,struct
from pathlib import Path
from mathutils import Vector as V
BASE=Path(__file__).resolve().parent
root_profiles = [(1.28,.72,.25),(0.78,1.5,1.7),(1.05,1.05,3.8)]
profile = root_profiles[int(sys.argv[sys.argv.index("--")+2])] if False else None
sys.path.insert(0,str(BASE))
sys.path.insert(0,str(BASE.parent.parent/'tsg-canopy-foundation'))
from organ_codec import encode,decode
from share_blender import rows,exact_hash
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
R=random.Random(int(args[1]) if len(args)>1 else 8137)
U=R.uniform
Z=V((0,0,1))
out=BASE/(args[0] if args else 'results-v2');out.mkdir(parents=True,exist_ok=True)
ctx=None
width,depth_scale,bias=root_profiles[int(Path(args[0]).name)]
if len(args)>2:
 from response import Field
 spec=json.loads((BASE/'specimens.json').read_text())[int(args[2])]
 ctx=Field(BASE/'results/field.json',int(args[2]),spec['origin'])
wood=next(o for o in bpy.context.scene.objects if o.get('role')=='wood')
leaf=next(o for o in bpy.context.scene.objects if o.get('role')=='leaves')
old={o.get('role'):exact_hash(rows(o.data)) for o in (wood,leaf)}
layout=json.loads(wood['layout'])
assert layout[0][2]==0
_,_,_,first,n,k=layout[0]
seam=[wood.matrix_world@wood.data.vertices[first+i].co for i in range(k)]
c=sum(seam,V())/k
print('seam',tuple(c),[min(p.z for p in seam),max(p.z for p in seam)],flush=True)
verts=[];faces=[];mat=[];blocks=[];organs=[];paths=[];rad=[]
def polar(a):return V((math.cos(a),math.sin(a),0))
def curve(ctrl,steps):
    pts=[V(p) for p in ctrl]
    result=[]
    ns=len(pts)-1
    for j in range(steps+1):
        x=j*ns/steps;i=min(ns-1,int(x)); t=x-i
        a,b=pts[i],pts[i+1]
        m=(pts[i+1]-pts[max(0,i-1)])*.5
        n=(pts[min(ns,i+2)]-pts[i])*.5
        result.append((2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m+(-2*t**3+3*t*t)*b+(t**3-t*t)*n)
    return result
def tube(pts,r0,r1,k,kind,parent=-1,slot=-1,first_ring=None,old_seam=None):
    # Independent organ, ordered face blocks; caps at junction remain internal.
    assert len(pts)>=2 and r0>=r1>0
    idx=len(organs);off=len(verts);f0=len(faces)
    centers=[];rs=[]
    if first_ring:
        # Old trunk ring uses the opposite axial direction. Reverse order to keep new side normals outward.
        fr=list(reversed(first_ring)) if kind=='stock' else list(first_ring)
        offv=fr[0]-pts[0]
    else:offv=None
    phase=U(0,math.tau)
    shade=[R.choices([0,1,2],[6,3,1])[0] for _ in range(k)]
    for i,p in enumerate(pts):
        t=i/(len(pts)-1)
        tangent=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
        if i==0:
            a=(offv-tangent*offv.dot(tangent)).normalized() if offv is not None else tangent.orthogonal().normalized()
        else:a=(a-tangent*a.dot(tangent)).normalized()
        b=tangent.cross(a).normalized()
        radius=r1+(r0-r1)*(1-t)**(1.20 if kind=='stock' else (1.66 if kind=='coarse' else .93))
        if first_ring and i==0:ring=fr
        else:
            ring=[p+radius*(a*math.cos(math.tau*j/k+(0 if offv is not None else phase))+b*math.sin(math.tau*j/k+(0 if offv is not None else phase)))*(1+.035*math.sin(3*math.tau*j/k+idx*.77)*math.sin(math.pi*t)) for j in range(k)]
        I=len(verts);verts.extend(tuple(v) for v in ring)
        if i==0:faces.append(tuple(reversed(range(I,I+k))));mat.append(0)
        else:
            for j in range(k):
                q=(j+1)%k;faces.append((I-k+j,I-k+q,I+q,I+j));mat.append(shade[j])
        if i==len(pts)-1:faces.append(tuple(range(I,I+k)));mat.append(0)
        ctr=sum(ring,V())/k;centers.append(ctr)
        rs.append(sum((v-ctr).length for v in ring)/k)
    blocks.append((off,len(verts)-off,len(faces)-f0));paths.append(centers);rad.append(rs)
    organs.append(dict(id=idx,parent=parent,slot=slot,kind=kind,old_seam=old_seam,first=off,rings=len(pts),sides=k,face_first=f0,face_count=len(faces)-f0))
    return idx
def attach(parent,slot,ctrl,r0,r1,k,steps,kind):
    start=paths[parent][slot]; assert r0<=rad[parent][slot]
    return tube(curve([start,*ctrl],steps),r0,min(r1,r0*.48),k,kind,parent,slot)
# Rootstock with exact trunk-ring seam; rapidly broadens into the coarse basal system, then tapers.
stock=tube(curve([c,c+V((.025,-.03,-.19)),c+V((.045,.00,-.43)),c+V((.08,.06,-.63)),c+V((.03,.09,-.86))],16),sum((p-c).length for p in seam)/k,.019,k,'stock',first_ring=seam,old_seam=0)
def shallow(parent,slot,az,length,r0,depth,kind='lateral',steps=16):
    start=paths[parent][slot]
    if ctx:az,length=ctx.steer_root(tuple(start),az,length,depth[-1])
    length *= width*(1+.33*math.cos(az-bias))
    depth=tuple(max(-2.1,z*depth_scale) for z in depth) if kind=="coarse" else depth
    d=polar(az);b=polar(az+math.pi/2);bend=U(-.28,.28)*length
    points=[start+d*length*.24+b*bend*.18,start+d*length*.58+b*bend,start+d*length+b*bend*.60]
    for i,p in enumerate(points):p.z=depth[i]
    return attach(parent,slot,points,min(r0,rad[parent][slot]*.88),max(.0012,r0*.105),12 if kind=='coarse' else 8,steps,kind)
def sink(parent,slot,az,distance,depth,r0,steps=16):
    depth*=depth_scale; distance*=width
    start=paths[parent][slot];d=polar(az)
    return attach(parent,slot,[V((start.x+d.x*distance*.45,start.y+d.y*distance*.45,start.z-(depth+start.z)*.24)),V((start.x+d.x*distance*.74,start.y+d.y*distance*.74,-depth*.72)),V((start.x+d.x*distance,start.y+d.y*distance,-depth))],min(r0,rad[parent][slot]*.83),.006,10,steps,'descending')
# A handful of unequal horizontal roots, with most forks near the stock.
major=[]
for slot,a,length,r,depth in [(5,.15,2.8,.138,(-.24,-.28,-.33)),(6,2.53,2.34,.112,(-.29,-.34,-.35)),(7,4.56,2.9,.105,(-.34,-.39,-.44)),(6,5.50,1.78,.076,(-.24,-.27,-.25)),(8,1.45,1.90,.063,(-.40,-.41,-.28))]:
    major.append((shallow(stock,slot,a,length,r,depth,'coarse'),a))
laterals=[]
for i,(p,a) in enumerate(major):
    for j,(slot,sign) in enumerate([(3,1),(5,-1),(9,1),(13,-1)] if i<3 else [(4,-1),(9,1),(13,-1)]):
        # Branch length and angle are intentionally unequal; no periodic radial motif.
        az=a+sign*U(.38,1.24);length=U(.68,1.48)*(1.05 if j==0 else (.55 if j==3 else .81))
        start=paths[p][slot];z=max(-.53,min(-.16,start.z+U(-.13,.09)))
        child=shallow(p,slot,az,length,rad[p][slot]*U(.50,.73),(z,z+U(-.06,.04),z+U(-.06,.05)),steps=12)
        laterals.append((child,az))
# Continue all existing visible flare roots at their actual terminal rings.
# Retain the old flare exactly; the new small axes curve into soil and split.
for oldid in range(1,9):
    _,_,_,f,N,K=layout[oldid]
    ring=[wood.matrix_world@wood.data.vertices[f+(N-1)*K+i].co for i in range(K)]
    prev=[wood.matrix_world@wood.data.vertices[f+(N-2)*K+i].co for i in range(K)]
    st=sum(ring,V())/K;pr=sum(prev,V())/K;d=(st-pr).normalized()
    a=math.atan2(d.y,d.x);dir=polar(a+U(-.32,.32));side=polar(a+math.pi/2)
    length=U(.28,.78);bend=U(-.13,.13)
    p1=st+dir*length*.24+side*bend*.2;p1.z=min(st.z-.035,-.12)
    p2=st+dir*length*.65+side*bend;p2.z=p1.z-U(.03,.12)
    p3=st+dir*length+side*bend*.64;p3.z=p2.z+U(-.07,.045)
    r0=sum((x-st).length for x in ring)/K
    new=tube(curve([st,p1,p2,p3],12),r0,.003,K,'flare_extension',first_ring=ring,old_seam=oldid)
    laterals.append((new,a))
# Smaller continuation beyond two longest tips, avoiding coarse tapered spike silhouettes.
for p,a in major:
    st=paths[p][-1]
    z=st.z+U(-.07,.035)
    t=shallow(p,len(paths[p])-1,a+U(-.3,.3),U(.28,.55),rad[p][-1]*.85,(st.z-.035,z,z-.03),kind='fine',steps=8)
    laterals.append((t,a))
# Some pendulous roots arise from the laterals rather than the stock.
down=[]
for p,slot,az,dist,dep,r in [(stock,8,1.34,.33,1.26,.074),(stock,11,4.35,.42,1.12,.058),(major[0][0],7,-.08,.57,1.75,.051),(major[1][0],5,2.0,.48,1.33,.046),(major[2][0],8,4.7,.38,1.04,.039),(major[3][0],9,5.4,.29,.82,.027)]:
    down.append((sink(p,slot,az,dist,dep,r),az))
# Fine shallow branching; deep coarse roots have relatively simple branching.
fine=[]
for p,a in major+laterals:
    for j in range(R.randint(3,5)):
        slot=R.randint(5,len(paths[p])-2)
        az=a+(-1)**j*U(.45,1.78);length=U(.25,.65)
        start=paths[p][slot];z=max(-.60,min(-.11,start.z+U(-.10,.07)))
        child=shallow(p,slot,az,length,min(.024,rad[p][slot]*.55),(z,z+U(-.035,.035),z+U(-.055,.05)),kind='fine',steps=8)
        fine.append((child,az))
for p,a in down:
    for j in range(R.randint(1,2)):
        slot=R.randint(7,len(paths[p])-2)
        start=paths[p][slot];az=a+(-1)**j*U(.5,2.0);z=start.z-U(.03,.17)
        child=shallow(p,slot,az,U(.2,.42),min(.018,rad[p][slot]*.54),(z,z-.04,z-.09),kind='fine',steps=8)
        fine.append((child,az))
for p,a in fine:
    for j in range(R.randint(1,3)):
        slot=R.randint(3,7);start=paths[p][slot];az=a+(-1)**j*U(.45,1.7);z=min(-.065,start.z+U(-.07,.06))
        shallow(p,slot,az,U(.09,.25),min(.009,rad[p][slot]*.58),(z,z+U(-.025,.02),min(-.035,z+U(-.03,.04))),kind='rootlet',steps=6)
# Mesh creation, colors: underground root surfaces are gray-brown as suggested by report.
def paint(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
    p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED");p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=.86
    return m
mats=[paint("Root bark",(.17,.127,.086)),paint("Root bark shadow",(.14,.102,.067)),paint("Root bark light",(.215,.170,.124))]
def mesh(name,v,f,m,s):
    x=bpy.data.meshes.new(name);x.from_pydata(v,[],f)
    for a in mats:x.materials.append(a)
    x.polygons.foreach_set('material_index',m);x.polygons.foreach_set('use_smooth',s);x.update()
    return x
obj=bpy.data.objects.new("Underground roots",mesh("Root organs",verts,faces,mat,[True]*len(faces)))
bpy.context.scene.collection.objects.link(obj)
obj['role']='root';obj['layout']=json.dumps(organs,separators=(',',':'))
assert old=={o.get('role'):exact_hash(rows(o.data)) for o in (wood,leaf)}
# Measure from actual float32 vertices, then exact topology-sharing round trip.
data=rows(obj.data)
raw,metrics=encode(*data[:4],blocks,colors=None)
(out/'roots.tsgo').write_bytes(raw)
decoded=decode(raw);assert decoded==data
metrics['hash']=exact_hash(data);metrics['original_canopy']=old
(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'direct.blend'),compress=True)
obj.data=mesh("Root organs OCTS",*decoded[:4])
assert rows(obj.data)==data and exact_hash(rows(obj.data))==metrics['hash']
bpy.ops.wm.save_as_mainfile(filepath=str(out/'shared.blend'),compress=True)
print('OCTS root',json.dumps(metrics),flush=True)
