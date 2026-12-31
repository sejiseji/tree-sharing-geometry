"""Reconstruct the actual separate organs from included TSGO files; render direct vs group proxy.
Materials come from the originating Canopy palette and root palette. Not the saved .blend's render setup.
"""
import bpy,sys,math,json,struct
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.path.insert(0,str(D/"source"))
from organ_codec import decode
from group_orbit import canonical_leaf
R=json.loads((D/"source/registry.json").read_text()); names=("broad","open","lean")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=1600;scene.render.resolution_y=866;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
scene.view_settings.view_transform="AgX"
world=bpy.data.worlds.new("Daylight");scene.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND");bg.inputs[0].default_value=(.70,.79,.92,1);bg.inputs[1].default_value=.68
def rgb(s):
    f=lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(s[k:k+2],16)/255) for k in (0,2,4))+(1,)
def paint(name,c):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=c
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=c;p.inputs["Roughness"].default_value=.79;p.inputs["Specular IOR Level"].default_value=.17
    return m
bark=[paint("Bark"+str(i),rgb(c)) for i,c in enumerate(["674335","734D39","7E5843","603C32","885D43"])]
leaves=[paint("Leaf"+str(i),rgb(c)) for i,c in enumerate(["245453","236053","2F6E52","3F8150","51954C","70A441","89B445","AABD48","BECC61","C9D45A"])]
roots=[paint("Root"+str(i),(*c,1)) for i,c in enumerate([(.17,.127,.086),(.14,.102,.067),(.215,.170,.124)])]
def light(name,pos,en,col,ang):
    data=bpy.data.lights.new(name,"SUN");data.energy=en;data.angle=math.radians(ang);ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(-V(pos)).to_track_quat("-Z","Y").to_euler()
light("morning",(-9,-11,18),3.05,(1,.91,.78),14);light("fill",(7,10,9),1.75,(.79,.9,1),30)
data=bpy.data.cameras.new("Survey");data.type="ORTHO";cam=bpy.data.objects.new("Survey",data);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.02));plane=bpy.context.object
plane.data.materials.append(paint("Ground",(.53,.51,.43,1)))
def snap(name,target,direction,width):
    target=V(target);cam.location=target+V(direction);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();data.ortho_scale=width
    scene.render.filepath=str(D/"results"/(name+".png"));bpy.ops.render.render(write_still=True)
def object_for(name,pts,faces,mats,palette,smooth,loc=(0,0,0)):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts,[],faces);mesh.update()
    for m in palette:mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index",mats);mesh.polygons.foreach_set("use_smooth",smooth)
    ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob);ob.location=loc
    return ob
objects={};original_leaf={};proxy=list(struct.iter_unpack("<3f",(D/"results/leaf_proxy.f32").read_bytes()))
for role in ("trunk","branch","leaf","root_flare","root_underground"):
    v,f,m,s,c=decode((D/"source"/(role+".tsgo")).read_bytes())
    for name in names:
        r=R[name]["channels"][role];a,b=r["v0"],r["f0"];vs=v[a:a+r["nv"]];fs=[tuple(k-a for k in face) for face in f[b:b+r["nf"]]]
        ob=object_for(name+"/"+role,vs,fs,m[b:b+r["nf"]],leaves if role=="leaf" else roots if role=="root_underground" else bark,s[b:b+r["nf"]],R[name]["transform"])
        objects[name,role]=ob
        if role=="root_underground":ob.hide_render=True
        if role=="leaf":original_leaf[name]=(vs,fs,m[b:b+r["nf"]],s[b:b+r["nf"]])
snap("direct-forest",(0,0,6.2),(0,-38,6.6),30)
for name in names:
    a=R[name]["channels"]["leaf"]["v0"];n=R[name]["channels"]["leaf"]["nv"];ob=objects[name,"leaf"]
    ob.data.vertices.foreach_set("co",[x for p in proxy[a:a+n] for x in p]);ob.data.update()
snap("shared-forest",(0,0,6.2),(0,-38,6.6),30)
# Diagnostic only: orange leaves show which accepted occurrences use proxies.
overlay=paint("Diagnostic accepted leaf",rgb("E59B36"))
matches=json.loads((D/"results/leaf_matches.json").read_text())
for i,name in enumerate(names):
    ob=objects[name,"leaf"];ob.data.materials.append(overlay)
    mat=list(original_leaf[name][2])
    for r in matches:
        if r["tree"]==i and r["shared"]:mat[r["leaf"]*9:r["leaf"]*9+9]=[len(leaves)]*9
    ob.data.polygons.foreach_set("material_index",mat);ob.data.update()
snap("shared-support",(0,0,6.2),(0,-38,6.6),30)
for name in names:
    ob=objects[name,"leaf"];ob.data.polygons.foreach_set("material_index",original_leaf[name][2]);ob.data.update()
# Repeat unchanged direct control to distinguish rendering variation.
for name in names:
    ob=objects[name,"leaf"];ob.data.vertices.foreach_set("co",[x for v in original_leaf[name][0] for x in v]);ob.data.update()
snap("direct-repeat",(0,0,6.2),(0,-38,6.6),30)
for mm in (2,4):
    variant=list(struct.iter_unpack("<3f",(D/"results"/f"leaf_proxy_{mm}mm.f32").read_bytes()))
    for name in names:
        a=R[name]["channels"]["leaf"]["v0"];n=R[name]["channels"]["leaf"]["nv"]
        ob=objects[name,"leaf"];ob.data.vertices.foreach_set("co",[x for p in variant[a:a+n] for x in p]);ob.data.update()
    snap(f"shared-forest-{mm}mm",(0,0,6.2),(0,-38,6.6),30)

for name in names:
    a=R[name]["channels"]["leaf"]["v0"];n=R[name]["channels"]["leaf"]["nv"];ob=objects[name,"leaf"]
    ob.data.vertices.foreach_set("co",[x for p in proxy[a:a+n] for x in p]);ob.data.update()

# A controlled whole-individual group action, all organs of each tree move as one.
for i,name in enumerate(names):
    for role in ("trunk","branch","leaf","root_flare","root_underground"):
        ob=objects[name,role];ob.rotation_euler.z=math.radians((35,-65,100)[i])
        if role=="root_underground":ob.hide_render=False
        if role=="leaf":ob.hide_render=True
plane.location.z=-3.5
snap("rotated-connected-roots",(0,0,4.7),(0,-38,2.5),32)
# Three real organ surfaces, same local viewing orientation. Target and proxy
# use exactly the target's actual petiole coordinates; only display alignment.
for ob in objects.values():ob.hide_render=True
plane.hide_render=True
matches=json.loads((D/"results/leaf_matches.json").read_text())
rec=max((x for x in matches if x["shared"] and x["source_tree"]!=x["tree"]),key=lambda x:x["error_m"])
def take(tree,j,ret=False):
    name=names[tree];r=R[name]["channels"]["leaf"];vv,ff,mm,ss=original_leaf[name]
    i=j*15;b=j*9
    pts=proxy[r["v0"]+i:r["v0"]+i+15] if ret else vv[i:i+15]
    fr=canonical_leaf(vv[i:i+15])
    from group_orbit import sub,dot
    o,d,w,n,_=fr
    # vertical leaf axis for easy visual comparison
    local=[(dot(w,sub(v,o)),dot(n,sub(v,o)),dot(d,sub(v,o))) for v in pts]
    return local,[tuple(k-i for k in face) for face in ff[b:b+9]],mm[b:b+9],ss[b:b+9]
arr=[take(rec["source_tree"],rec["source_leaf"]),take(rec["tree"],rec["leaf"]),take(rec["tree"],rec["leaf"],True)]
h=max(max(p[2] for p in a[0]) for a in arr);w=h*.65
for i,(v,f,m,s) in enumerate(arr):
    object_for("leaf close "+str(i),v,f,m,leaves,s,((i-1)*w,0,0))
scene.render.resolution_x=1200;scene.render.resolution_y=860
snap("leaf-orbit-close",(0,0,h*.52),(0,-4,0.4),w*3.25)
(D/"results/close_case.json").write_text(json.dumps(rec,indent=2))
print("RENDER PASS",rec,flush=True)
