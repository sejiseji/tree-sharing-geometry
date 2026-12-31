"""Actual source organs + newly generated branch guide, not a plant physiology simulation.
Use the frozen stochastic sample; EASY pays 8 macro-stages. All unpruned mesh data is from source.
"""
import bpy,sys,math,json,struct,importlib.util
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.path.insert(0,str(D/"source"))
import kernel as k
from organ_codec import decode
gpath=D/"source/grow.py";spec=importlib.util.spec_from_file_location("grow",gpath);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
P=json.loads((D/"results/bud_probabilities.json").read_text());M=json.loads((D/"results/source_buds.json").read_text())
scene=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=1152;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB";scene.view_settings.view_transform="AgX"
world=bpy.data.worlds.new("Daylight");scene.world=world;world.use_nodes=True
b=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND");b.inputs[0].default_value=(.71,.78,.92,1);b.inputs[1].default_value=.7
g.palettes()
def light(name,pos,en,color):
    d=bpy.data.lights.new(name,"SUN");d.energy=en;d.angle=math.radians(14);d.color=color
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-V(pos)).to_track_quat("-Z","Y").to_euler()
light("Sun",(-8,-11,18),3.1,(1,.91,.78));light("Fill",(7,9,10),1.4,(.79,.9,1))
ca=bpy.data.cameras.new("Survey");ca.type="ORTHO";cam=bpy.data.objects.new("Survey",ca);scene.collection.objects.link(cam);scene.camera=cam
bpy.ops.mesh.primitive_plane_add(size=1000,location=(0,0,-.025));plane=bpy.context.object
m=bpy.data.materials.new("Ground");m.use_nodes=True;p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(.53,.51,.43,1);p.inputs["Roughness"].default_value=1;plane.data.materials.append(m)
source={role:decode((D/"source"/(role+".tsgo")).read_bytes())for role in ("trunk","branch","leaf","root_flare")}
def object_for(label,v,f,mat,sm,palette):
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
    for m in palette:mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index",mat);mesh.polygons.foreach_set("use_smooth",sm)
    # Read back the actual Blender mesh arrays, not only pre-render buffers.
    assert len(mesh.vertices)==len(v) and len(mesh.polygons)==len(f)
    assert all(struct.pack("<3f",*a.co)==struct.pack("<3f",*b) for a,b in zip(mesh.vertices,v))
    assert all(tuple(a.vertices)==tuple(b) and a.material_index==c and a.use_smooth==d for a,b,c,d in zip(mesh.polygons,f,mat,sm))
    ob=bpy.data.objects.new(label,mesh);scene.collection.objects.link(ob)
    return ob
def clear(obs):
    for ob in obs:
        me=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        if me.users==0:bpy.data.meshes.remove(me)
def snap(name,tree):
    az=M[tree]["az"]+math.pi/2
    height={"broad":4.4,"open":6.1,"lean":4.9}[tree];width={"broad":14.5,"open":15.0,"lean":13.5}[tree]
    target=V((0,0,height));cam.location=target+V((22*math.cos(az),22*math.sin(az),3.4))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();ca.ortho_scale=width
    scene.render.filepath=str(D/"results"/(name+".png"));bpy.ops.render.render(write_still=True)
def source_obj(tree,state,cut=None):
    rr=k.R[tree];m=M[tree];dead=set(m["states"][state]["wood_removed"]);gone=set(m["states"][state]["leaves_removed"])
    if cut is not None:dead=set(cut["removed"]);gone=set(cut["leaf_removed"])
    obs=[]
    for role in ("trunk","branch","root_flare","leaf"):
        v,f,mat,sm,_=source[role];span=rr["channels"][role];beg=span["v0"];fi=span["f0"]
        if role=="leaf":rows=[(i,p,15,9)for i,(_,_,p)in enumerate(rr["leaf_layout"])]
        else:
            w=rr["wood_layout"]; ids=range(1) if role=="trunk" else range(1,9) if role=="root_flare" else range(9,len(w))
            ids=list(ids);off=w[ids[0]][3]
            rows=[(i,w[i][3]-off,w[i][4]*w[i][5],(w[i][4]-1)*w[i][5]+2)for i in ids]
        nv=[];nf=[];nm=[];ns=[];kept=0;stable=[]
        for i,p,n,fcount in rows:
            if i not in (gone if role=="leaf" else dead):
                offset=len(nv)
                if cut is not None and role!="leaf" and i==cut["organ"]:
                    K=w[i][5];rings=cut["ring"]+1;nv+=v[beg+p:beg+p+rings*K];fc=(rings-1)*K+1
                    nf.extend(tuple(x-beg-p+offset for x in face)for face in f[fi:fi+fc]);nm+=mat[fi:fi+fc];ns+=sm[fi:fi+fc]
                    nf.append(tuple(range(offset+(rings-1)*K,offset+rings*K)));nm.append(4);ns.append(False)
                else:
                    nv+=v[beg+p:beg+p+n];nf.extend(tuple(x-beg-p+offset for x in face)for face in f[fi:fi+fcount]);nm+=mat[fi:fi+fcount];ns+=sm[fi:fi+fcount]
                kept+=1;stable.append(i)
            fi+=fcount
        assert fi==span["f0"]+span["nf"]
        ob=object_for(tree+"/"+role,nv,nf,nm,ns,g.foliage if role=="leaf" else g.bark);ob["stable_ids"]=json.dumps(stable);obs.append(ob)
    return obs
def host_rings(name):
    r=k.R[name]["channels"]["trunk"];a=r["v0"];w=k.R[name]["wood_layout"][0];N,K=w[4:6]
    v=source["trunk"][0][a:a+N*K]
    centers=[sum((V(x)for x in v[i*K:(i+1)*K]),V())/K for i in range(N)]
    radii=[sum((V(x)-centers[i]).length for x in v[i*K:(i+1)*K])/K for i in range(N)]
    return centers,radii
def make_branch(name,goal,intent,seed):
    f=next(z for z in P if z["tree"]==name and z["goal"]==goal and z["intent"]==intent)
    ri,ticket=k.draw([r[5] for r in f["rows"]],seed);bid,idx,*_=f["rows"][ri];endpoint=k.BANK[idx];m=M[name];bud=next(b for b in m["buds"] if b["id"]==bid);theta=m["az"]
    dx,dy,dz=(x/100 for x in endpoint);world=V((math.cos(theta)*dx-math.sin(theta)*dy,math.sin(theta)*dx+math.cos(theta)*dy,dz))
    theta=math.atan2(world.y,world.x)
    opts=json.loads((D/"source"/("recipe-"+str(k.NAMES.index(name))+".json")).read_text())
    opts["leaf_density"]*=.82;opts["laterals"]=4
    t=g.Tree(opts,20261231+seed)
    centers,radii=host_rings(name);t.paths=[[p/t.scale for p in centers]];t.radii=[[r/t.scale for r in radii]]
    slot=bud["slot"];anchor=V(bud["world"]);t.paths[0][slot]=anchor/t.scale;start=t.paths[0][slot];end=start+world/t.scale;vec=end-start
    # Smooth exactly anchored guide; endpoint sampled by finite kernel.
    az=V((math.cos(theta),math.sin(theta),0));side=V((-az.y,az.x,0))
    a=start+vec*.32+side*.06; b=end-vec*.26-side*.06
    pts=[start*(1-u)**3+a*(3*(1-u)**2*u)+b*(3*(1-u)*u*u)+end*u**3 for u in (j/12 for j in range(13))]
    primary=t.limb(pts,min(t.radii[0][slot]*.24,.045),.012,1,0,slot)
    assert primary==1
    t.sidearms(primary,theta,.32)
    # Check mature primary actual rings and every newly generated socket.
    checks=[];W=t.wood;L=t.leaves;anchor_slot=slot
    def ring(i,j):
        if i==0:return anchor if j==anchor_slot else centers[j]
        r=W.ref[i-1];p=r[3]+j*r[5];K=r[5]
        return sum((V(v) for v in W.v[p:p+K]),V())/K
    for i,r in enumerate(W.ref,1):
        par,socket,level,off,N,K=r;checks.append((ring(i,0)-ring(par,socket)).length)
    for par,socket,p in L.ref:checks.append(((V(L.v[p])+V(L.v[p+1]))/2-ring(par,socket)).length)
    pe=(ring(1,12)-(anchor+world)).length
    assert max(checks)<1e-5 and pe<1e-5
    t.fresh_wood=m["wood_count"]+len(m["buds"]);t.fresh_leaf=m["leaf_count"];t.host=m["host"];return t,{"tree":name,"goal":goal,"intent":intent,"seed":seed,"candidate":idx,"ticket":ticket,"target_cm":k.GOALS[goal],"chosen_endpoint_cm":endpoint,"end_error_m":pe,"max_socket_m":max(checks),"new_wood":len(W.ref),"new_leaves":len(L.ref),"fresh_wood_id_start":t.fresh_wood,"bud_id":bid,"bud_slot":anchor_slot,"wound_slot":m["slot"],"anchor_world":list(anchor),"wound_world":m["wound"]["world"],"fresh_leaf_id_start":m["leaf_count"]}
def branch_stage(t,stage):
    if stage==0:return []
    W,L=t.wood,t.leaves;vis={0};nr=1+(W.ref[0][4]-1)*stage//8;nv=[];nf=[];nm=[];ns=[];fi=0;stable=[]
    for i,(par,slot,lev,p,N,K) in enumerate(W.ref,1):
        count=(N-1)*K+2
        admitted=i==1 or (par in vis and (par!=1 or slot<nr))
        if admitted:
            vis.add(i);stable.append([t.fresh_wood+i-1,t.host if par==0 else t.fresh_wood+par-1,slot]);offset=len(nv); rings=nr if i==1 else N
            nv+=W.v[p:p+rings*K];fc=(rings-1)*K+1
            nf.extend(tuple(v-p+offset for v in x)for x in W.f[fi:fi+fc]);nm+=W.mi[fi:fi+fc];ns += [True]*fc
            nf.append(tuple(range(offset+(rings-1)*K,offset+rings*K)));nm.append(1);ns.append(True)
        fi+=count
    assert fi==len(W.f)
    lv=[];lf=[];lm=[];ls=[];fi=0;stable_leaf=[]
    for i,(par,slot,p) in enumerate(L.ref):
        if par in vis and (par!=1 or slot<nr):
            stable_leaf.append([t.fresh_leaf+i,t.fresh_wood+par-1,slot]);offset=len(lv);lv+=L.v[p:p+15];lf.extend(tuple(x-p+offset for x in f)for f in L.f[fi:fi+9]);lm+=L.mi[fi:fi+9];ls += [False]*9
        fi+=9
    ob=object_for("new branch",nv,nf,nm,ns,g.bark);ob["stable_id_parent_socket"]=json.dumps(stable);obs=[ob]
    if lv:
        ob=object_for("new leaves",lv,lf,lm,ls,g.foliage);ob["stable_id_parent_socket"]=json.dumps(stable_leaf);obs.append(ob)
    return obs

def marker(name,point,normal,radius,color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=point)
    ob=bpy.context.object;ob.name=name;ob.scale=(radius,radius,radius*.28)
    ob.rotation_euler=V(normal).normalized().to_track_quat("Z","Y").to_euler()
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);ob.data.materials.append(mat)
    return ob
def close(name,tree,bud):
    m=M[tree];target=(V(m["wound"]["world"])+V(bud["world"]))/2
    a=V(m["wound"]["normal"]).normalized();cam.location=target+a*5+V((0,0,.6))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();ca.ortho_scale=1.7
    scene.render.filepath=str(D/"results"/(name+".png"));bpy.ops.render.render(write_still=True)

import cut_graph as cg
def rings_for(tree,organ):
    rr=k.R[tree];r=rr["wood_layout"][organ];span=rr["channels"]["trunk" if organ==0 else "branch"];off=span["v0"]+r[3]-(0 if organ==0 else rr["wood_layout"][9][3]);N,K=r[4:6]
    v=source["trunk" if organ==0 else "branch"][0]
    rings=[[V(x) for x in v[off+j*K:off+(j+1)*K]]for j in range(N)]
    centers=[sum(x,V())/K for x in rings];return rings,centers
report=[]
for label,org,cr in (("trunk",0,18),("primary",9,7),("lateral",10,6)):
    name="broad";c=cg.cut_at(name,org,cr)
    if not c["buds"]:
        cr=next(j for j in range(2,k.R[name]["wood_layout"][org][4]-1)if cg.cut_at(name,org,j)["buds"]);c=cg.cut_at(name,org,cr)
    b=c["buds"][-1];rings,centers=rings_for(name,org);slot=b["slot"]
    # Actual original surface vertex; prefer a side pointing toward the camera.
    axis=(centers[cr]-centers[slot]).normalized();p=max(rings[slot],key=lambda x:(x-centers[slot]).dot(V((0,-1,.5))));n=(p-centers[slot]).normalized()
    wound=centers[cr];target=(p+wound)/2;side=n.cross(axis).normalized();cam.location=target+side*5+axis*.9+n*.5;cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();ca.ortho_scale=max(.62 if org==10 else 1.6,(wound-p).length*3.5)
    def shot(suffix):
        scene.render.filepath=str(D/"results"/("interior-"+label+"-"+suffix+".png"));bpy.ops.render.render(write_still=True)
    before=source_obj(name,"uncut");shot("before");clear(before)
    obs=source_obj(name,"uncut",c);shot("pruned")
    grow=marker("retained bud",p,n,.025 if org else .06,(.42,.75,.12));obs.append(grow);shot("bud")
    # Local G02 direction proposal, weighted by light/intent and outward-facing constraint.
    bank=k.BANK;_,scores,_=k.score_kernel(bank,[],k.LIGHT,k.GOALS["upright"],2)
    candidates=[(V(v)/100) for v in bank];valid=[v.dot(n)>0 for v in candidates];best=max(s for s,e in zip(scores,valid)if e)
    ws=[1+max(0,210+s-best)**2 if e else 0 for s,e in zip(scores,valid)];i,ticket=k.draw(ws,7);assert valid[i]
    # Scale juvenile growth in each class, maintain exact host surface anchor.
    end=p+candidates[i]*(.28 if org==0 else .16 if org==9 else .08)
    opt=json.loads((D/"source/recipe-0.json").read_text());tree=g.Tree(opt,20012+org)
    pts=[p+(end-p)*(j/8)+V((0,0,.04))*math.sin(math.pi*j/8) for j in range(9)]
    tip=tree.limb([x/tree.scale for x in pts],.025/tree.scale if org==0 else .009/tree.scale,.003/tree.scale,1)
    W=tree.wood;ob=object_for("fresh branch",W.v,W.f,W.mi,[True]*len(W.f),g.bark);obs.append(ob)
    shot("regrown");clear(obs)
    def diagnostic(end_ring,cap):
        K=len(rings[0]);v=[tuple(x) for q in rings[:end_ring+1] for x in q]
        f=[tuple(reversed(range(K)))]+[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(end_ring)for i in range(K)]+[tuple(range(end_ring*K,(end_ring+1)*K))]
        return object_for("isolated actual host",v,f,[1]*(len(f)-1)+[4 if cap else 1],[False]*len(f),g.bark)
    o=diagnostic(len(rings)-1,False);shot("diagnostic-before");clear([o])
    o=diagnostic(cr,True);shot("diagnostic-pruned")
    ob=marker("bud",p,n,.035 if org==0 else .012,(.42,.75,.12));shot("diagnostic-bud")
    br=object_for("fresh branch",W.v,W.f,W.mi,[True]*len(W.f),g.bark);shot("diagnostic-regrown");clear([o,ob,br])
    report.append(dict(organ=org,ring=cr,bud_slot=slot,distinct_distance_m=(wound-p).length,removed_wood=len(c["removed"]),removed_leaf=len(c["leaf_removed"]),candidate=i,scope="local direction demonstration; no occupancy for this interior render"))
(D/"results/interior-render-audit.json").write_text(json.dumps(report,indent=2))
