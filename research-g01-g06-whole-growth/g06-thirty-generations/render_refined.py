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
    scene.render.filepath=str(D/"results-refined"/(name+".png"));bpy.ops.render.render(write_still=True)
def source_obj(tree,state):
    rr=k.R[tree];m=M[tree];dead=set(m["states"][state]["wood_removed"]);gone=set(m["states"][state]["leaves_removed"])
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
                offset=len(nv);nv+=v[beg+p:beg+p+n]
                nf.extend(tuple(x-beg-p+offset for x in face)for face in f[fi:fi+fcount]);nm+=mat[fi:fi+fcount];ns+=sm[fi:fi+fcount];kept+=1;stable.append(i)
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
# G04 visual experiment: growth begins only after a preceding branch matured.
from random import Random
import hashlib
def marker(name,point,normal,radius,color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=point)
    ob=bpy.context.object;ob.name=name;ob.scale=(radius,radius,radius*.4);ob.rotation_euler=V(normal).normalized().to_track_quat("Z","Y").to_euler()
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*color,1);ob.data.materials.append(mat);return ob
def rings(t):
    _,_,_,off,N,K=t.wood.ref[0]
    rs=[[V(x) for x in t.wood.v[off+j*K:off+(j+1)*K]]for j in range(N)]
    return rs,[sum(r,V())/K for r in rs]
def retained_points(name):
    rr=k.R[name];v=source["leaf"][0];off=rr["channels"]["leaf"]["v0"];gone=set(M[name]["states"]["cut"]["leaves_removed"])
    return [V(k.centroid(v[off+p:off+p+15])) for i,(_,_,p) in enumerate(rr["leaf_layout"])if i not in gone]
def world_vector(local,az):
    x,y,z=(a/100 for a in local)
    return V((math.cos(az)*x-math.sin(az)*y,math.sin(az)*x+math.cos(az)*y,z))
def branch(name,bid,oid,parent,gen,slot,vertex,anchor,normal,vec,seed):
    opt=json.loads((D/"source"/("recipe-"+str(k.NAMES.index(name))+".json")).read_text())
    opt["leaf_density"]*=.62
    t=g.Tree(opt,seed);start=anchor/t.scale;end=(anchor+vec)/t.scale;v=end-start
    # Initial direction moves out of the retained bark before turning toward selected tip.
    a=start+normal.normalized()*v.length*.18+v*.14;b=end-v*.24
    pts=[start*(1-u)**3+a*(3*(1-u)**2*u)+b*(3*(1-u)*u*u)+end*u**3 for u in (j/12 for j in range(13))]
    radius=(.047,.025,.013,.006)[gen-1];t.limb(pts,radius/t.scale,max(.002,radius*.28)/t.scale,min(gen,4))
    # leaves use original G03 source generator; leaf IDs separately keyed by branch occurrence.
    az=math.atan2(vec.y,vec.x);t.leaf_spray(0,az)
    # Fresh wood is at the given exact retained surface vertex, not a wound.
    rs,cs=rings(t);gap=(cs[0]-anchor).length;assert gap<2e-6
    return dict(t=t,id=oid,bud=bid,parent=parent,gen=gen,slot=slot,vertex=vertex,anchor=anchor,normal=normal,vec=vec,gap=gap,rs=rs,cs=cs,ready=gen*8,seed=seed)
def candidates(parent,gen,name):
    # A new bud can be on a mature preceding branch only. Two distinct internal rings.
    t=parent["t"];rs,cs=parent["rs"],parent["cs"];res=[]
    axis=(cs[-1]-cs[0]).normalized()
    for i,slot in enumerate((6,10)):
        side=V((-axis.y,axis.x,.22)).normalized()*(-1 if i==0 else 1)
        # Prefer opposing sides, with upward influence; use exact source mesh vertex.
        j=max(range(len(rs[slot])),key=lambda j:(rs[slot][j]-cs[slot]).dot(side))
        p=rs[slot][j];n=(p-cs[slot]).normalized()
        res.append((slot,j,p,n))
    return res
def choose(p,n,pts,gen,seed):
    scale=(.58,.38,.25,.16)[gen-1]
    bank=[tuple(round(x*scale/4)*4 for x in v)for v in k.BANK]
    # World axes: choose upward/outward; local goal follows actual surface normal.
    nn=tuple(round(x*100)for x in n);goal=tuple(round(a)for a in (n*100*scale+V((0,0,160*scale))))
    relative=[tuple(round(x*100)for x in (q-p))for q in pts if (q-p).length<4.2]
    ps,sc,_=k.score_kernel(bank,relative,k.LIGHT,goal,2)
    elig=[k.dot(v,nn)>0 and v[2]>0 for v in bank];best=max(s for s,e in zip(sc,elig)if e)
    ws=[1+max(0,210+s-best)**2 if e else 0 for s,e in zip(sc,elig)]
    i,ticket=k.draw(ws,seed)
    assert i>=0 and elig[i]
    return V(bank[i])/100,dict(bank=bank,points=relative,light=k.LIGHT,goal=goal,normal=nn,score=sc,pressure=ps,weight=ws,idx=i,ticket=ticket,seed=seed)
def make(name,seed):
    m=M[name];f=next(z for z in P if z["tree"]==name and z["goal"]=="wide" and z["intent"]==2)
    idx,ticket=k.draw([r[5]for r in f["rows"]],seed);bid,i,*_=f["rows"][idx];b=next(x for x in m["buds"] if x["id"]==bid)
    anchor=V(b["world"]);n=world_vector(b["normal"],m["az"]).normalized();assert (anchor-V(m["wound"]["world"])).length>=.12
    root=branch(name,bid,m["wood_count"]+len(m["buds"]),0,1,b["slot"],b["vertex"],anchor,n,world_vector(k.BANK[i],m["az"])*.62,seed)
    root["choice"]=dict(g03_index=idx,g03_direction=i,ticket=ticket)
    allb=[root];layer=[root];pts=retained_points(name);nextid=root["id"]+1
    for gen in range(2,5):
        for a in layer:
            L=a["t"].leaves
            pts.extend(V(k.centroid(L.v[p:p+15])) for _,_,p in L.ref)
        new=[]
        for a in layer:
            for slot,j,p,n in candidates(a,gen,name):
                bud=nextid;oid=nextid+1;nextid+=2
                assert slot>0 and slot<len(a["rs"])-1 and (p-a["rs"][slot][j]).length==0
                vec,choice=choose(p,n,pts,gen,seed+oid)
                q=branch(name,bud,oid,a["id"],gen,slot,j,p,n,vec,seed+oid);q["choice"]=choice;new.append(q)
        layer=new;allb+=new
    # All new IDs unique including original G03 bud, parent links to strictly earlier generation.
    ids=[z for a in allb for z in (a["id"],a["bud"])]
    assert len(set(ids))==len(ids) and all(x>=m["wood_count"] for x in ids)
    by={a["id"]:a for a in allb}
    for a in allb[1:]:
        par=by[a["parent"]];assert par["gen"]+1==a["gen"] and par["ready"]==(a["gen"]-1)*8
        assert (a["anchor"]-par["rs"][a["slot"]][a["vertex"]]).length==0
    # Resource ledger. Allocate to active generation only; previous layer fully paid before next starts.
    states={a["id"]:0 for a in allb};ledger=[];water=carbon=0
    for tick in range(32):
        active=[a for a in allb if a["gen"]==tick//8+1]
        n=len(active);water+=n;carbon+=2*n
        for a in active:
            if a["parent"]!=0:assert states[a["parent"]]==8
            assert water>=1 and carbon>=2
            old=states[a["id"]];water-=1;carbon-=2;states[a["id"]]+=1
            ledger.append([tick,a["id"],a["parent"],old,states[a["id"]],water,carbon])
        assert water==carbon==0
    assert set(states.values())=={8}
    # Zero supply, empty bud list: no grant or new occurrence.
    assert k.allocate(n=len(allb),zero=True)[0]==[0]*len(allb)
    assert k.draw([],1)==(-1,-1)
    return allb,ledger
def render_branch(a,stage,leaves=True):
    t=a["t"];W=t.wood;L=t.leaves;_,_,_,off,N,K=W.ref[0]
    if stage<=0:return []
    nr=1+(N-1)*stage//8
    if nr<2:return []
    v=W.v[:nr*K];fc=(nr-1)*K+1;f=W.f[:fc]+[tuple(range((nr-1)*K,nr*K))]
    ob=object_for("wood/"+str(a["id"]),v,f,W.mi[:fc]+[1],[True]*fc+[False],g.bark);ob["parent_bud"]=json.dumps([a["parent"],a["bud"],a["slot"],a["vertex"]])
    out=[ob]
    if leaves:
        lv=[];lf=[];lm=[];fi=0
        for i,(_,slot,p) in enumerate(L.ref):
            if slot<nr and stage>=4:
                offset=len(lv);lv+=L.v[p:p+15];lf.extend(tuple(x-p+offset for x in f)for f in L.f[fi:fi+9]);lm+=L.mi[fi:fi+9]
            fi+=9
        if lv:out.append(object_for("leaves/"+str(a["id"]),lv,lf,lm,[False]*len(lf),g.foliage))
    return out
def render_at(tag,name,allb,tick,diagnostic=False):
    m=M[name];old=source_obj(name,"cut");scar=marker("closed wound",m["wound"]["world"],m["wound"]["normal"],.105,(.31,.12,.06));old.append(scar)
    # Diagnostic only: original trunk and its unchanged wound remain, old canopy hidden.
    if diagnostic:
        for ob in old:
            if ob.name!=name+"/trunk" and ob!=scar:ob.hide_render=True
    new=[]
    for a in allb:
        stage=max(0,min(8,tick-(a["gen"]-1)*8))
        if stage>0:new+=render_branch(a,stage)
        elif tick==(a["gen"]-1)*8 and (a["parent"]==0 or tick>0):
            new.append(marker("bud/"+str(a["bud"]),a["anchor"],a["normal"],(.055,.035,.022,.014)[a["gen"]-1],(.55,.84,.20)))
    if diagnostic:
        a=allb[0];pts=[a["anchor"]]+[q["cs"][-1]for q in allb];mn=V(tuple(min(p[i]for p in pts)for i in range(3)));mx=V(tuple(max(p[i]for p in pts)for i in range(3)))
        target=(mn+mx)/2;az=m["az"]+math.pi*.46;cam.location=target+V((18*math.cos(az),18*math.sin(az),4));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();ca.ortho_scale=max(3.8,(mx-mn).length*1.35)
        scene.render.filepath=str(D/"results-refined"/(tag+".png"));bpy.ops.render.render(write_still=True)
    else:snap(tag,name)
    clear(new);clear(old)
# Long, bounded renewal sequences: 30 generations of actual parent-child shoots.
# Comparison seed per individual, no claim of plant biology.
GEN=30
young=[g.paint("Young leaf "+str(i),c,.15)for i,c in enumerate(["84B942","97C952","A8D36A","BADB79"])]
def old_rings(name,i):
    rr=k.R[name];w=rr["wood_layout"];_,_,_,p,N,K=w[i]
    role="trunk" if i==0 else "branch";o=rr["channels"][role]["v0"]+p-(0 if i==0 else w[9][3])
    v=source[role][0];rs=[[V(x)for x in v[o+j*K:o+(j+1)*K]]for j in range(N)]
    return rs,[sum(r,V())/K for r in rs]
def limits(name):
    pts=retained_points(name)
    return max((p.x*p.x+p.y*p.y)**.5 for p in pts)+1.35,max(p.z for p in pts)+1.55
def inside(p,lim):
    return math.hypot(p.x,p.y)<=lim[0] and p.z<=lim[1] and p.z>=.3
def select_port(rs,cs,slot,desired):
    j=max(range(len(rs[slot])),key=lambda j:(rs[slot][j]-cs[slot]).dot(desired))
    p=rs[slot][j];n=(p-cs[slot]).normalized();return j,p,n
def pick(p,n,pts,gen,seed,desired,lim,side=False):
    # Finite, scaled G02 bank with hard support envelope and bud normal eligibility.
    scale=(.32 if gen==1 else .052 if gen<=6 else .041 if gen<=15 else .029) if not side else .16
    # Slow renewal modules maintain a bounded distance budget rather than unbounded exponential mass.
    if math.hypot(p.x,p.y)>lim[0]-.65 or p.z>lim[1]-.45:scale=min(scale,.035 if not side else .085)
    bank=[tuple(round(x*scale/4)*4 for x in v)for v in k.BANK]
    rel=[tuple(round(x*100)for x in(q-p))for q in pts if (q-p).length<=1.3]
    nn=tuple(round(x*1000)for x in n);goal=tuple(round(x*100*scale*300/100)for x in desired.normalized())
    hd=tuple(round(x*1000)for x in desired.normalized())
    pressures,scores,_=k.score_kernel(bank,rel,k.LIGHT,goal,18)
    valid=[k.dot(v,nn)>0 and k.dot(v,hd)>0 and V(v).length>0 and inside(p+V(v)/100,lim) for v in bank]
    best=max((s for s,e in zip(scores,valid)if e),default=0);ws=[1+max(0,210+s-best)**2 if e else 0 for s,e in zip(scores,valid)]
    i,ticket=k.draw(ws,seed)
    if i<0:return None,None
    vec=V(bank[i])/100
    return vec,dict(bank=bank,points=rel,normal=nn,heading=hd,goal=goal,pressure=pressures,score=scores,weight=ws,valid=valid,idx=i,ticket=ticket,seed=seed,limit=lim,intent=18)
def build(name,id,bud,parent,gen,slot,vertex,p,n,vec,seed,kind,lineage,old_parent,choice):
    opt=json.loads((D/"source"/("recipe-"+str(k.NAMES.index(name))+".json")).read_text());opt["leaf_density"]*=.33;opt["leaf_size"]*=.68 if gen>1 else .95
    t=g.Tree(opt,seed);start=p/t.scale;end=(p+vec)/t.scale;v=end-start
    # Short actual curved shoot module. Continuous taper but never reset to original trunk diameter.
    radius=(.032 if gen==1 else max(.0045,.016*math.exp(-.047*(gen-2))))*(.62 if kind=="side" else 1)
    a=start+n.normalized()*v.length*.11+v*.16;b=end-v*.28
    N=6
    ps=[start*(1-u)**3+a*(3*(1-u)**2*u)+b*(3*(1-u)*u*u)+end*u**3 for u in (j/N for j in range(N+1))]
    t.limb(ps,min(radius,vec.length*.11)/t.scale,max(.0018,min(radius,vec.length*.11)*.70)/t.scale,2 if gen<6 else 3 if gen<16 else 4)
    t.leaf_spray(0,math.atan2(vec.y,vec.x))
    rs,cs=rings(t);gap=(cs[0]-p).length;assert gap<3e-6
    return dict(id=id,bud=bud,parent=parent,gen=gen,slot=slot,vertex=vertex,anchor=p,normal=n,vec=vec,kind=kind,lineage=lineage,old_parent=old_parent,choice=choice,t=t,rs=rs,cs=cs,gap=gap)
def solve(name,seed):
    m=M[name];rr=k.R[name];w=rr["wood_layout"];dead=set(m["states"]["cut"]["wood_removed"]);pts=retained_points(name);lim=limits(name)
    nextid=m["wood_count"]+len(m["buds"]);dormant=[];allb=[];leaders=[]
    f=next(z for z in P if z["tree"]==name and z["goal"]=="wide" and z["intent"]==2)
    ix,ticket=k.draw([r[5]for r in f["rows"]],seed);bid,i,*_=f["rows"][ix];b=next(x for x in m["buds"]if x["id"]==bid)
    p=V(b["world"]);n=world_vector(b["normal"],m["az"]).normalized();vec=world_vector(k.BANK[i],m["az"])*.35
    q=build(name,nextid,bid,0,1,b["slot"],b["vertex"],p,n,vec,seed,"leader","pruned",True,dict(g03_index=ix,g03_direction=i,ticket=ticket))
    assert math.dist(p,m["wound"]["world"])>=.12;nextid+=1;leaders.append(q);allb.append(q)
    prim=[i for i,r in enumerate(w)if i>=9 and r[2]==1 and i not in dead]
    # A maximum of eight continuing sectors plus the separate pruning lineage. No new leaders once admitted.
    if len(prim)>8:prim=[prim[round(i*(len(prim)-1)/7)]for i in range(8)]
    for i in prim:
        rs,cs=old_rings(name,i);used={r[1]for r in w if r[0]==i};slot=max((j for j in range(1,len(rs)-1)if j not in used),default=-1)
        if slot<1:continue
        desired=(V((cs[slot].x,cs[slot].y,0)).normalized()+V((0,0,.6))).normalized();j,p,n=select_port(rs,cs,slot,desired)
        vec,choice=pick(p,n,pts,1,seed+i,desired,lim)
        if vec is None:dormant.append(dict(parent=i,gen=1,reason="no eligible bank direction"));continue
        bid,id=nextid,nextid+1;nextid+=2
        q=build(name,id,bid,i,1,slot,j,p,n,vec,seed+i,"leader","retained",True,choice)
        leaders.append(q);allb.append(q)
    for gen in range(2,GEN+1):
        # Occupancy grows only from earlier mature cohorts; same shared time for all lineages.
        for a in allb:
            if a["gen"]==gen-1:
                L=a["t"].leaves;pts.extend(V(k.centroid(L.v[p:p+15]))for _,_,p in L.ref)
        new=[]
        for parent in leaders:
            rs,cs=parent["rs"],parent["cs"];v=parent["vec"].normalized();p0=cs[-1]
            radial=V((p0.x,p0.y,0));radial=radial.normalized() if radial.length>.001 else V((1,0,0))
            # Steer along established axis, lightly outward/upward; when envelope is near, turn tangentially.
            if math.hypot(p0.x,p0.y)>lim[0]-.8:
                tang=V((-radial.y,radial.x,.24));tang*=1 if tang.dot(v)>=0 else -1;tang.z=.3
                head=(v*.35+tang.normalized()*.7-radial*.25+V((0,0,.27))).normalized()
            else:head=(v*.42+radial*.33+V((0,0,.20))).normalized()
            # A single continuation bud near distal end. Optional lateral renewal sites every third generation;
            # side shoots never create offspring, ensuring finite mass.
            tasks=[("leader",5,head)]
            if gen%2==0 and gen<=28:
                side=V((-head.y,head.x,.2))*(-1 if (gen//2+parent["id"])%2 else 1);side.z=.22
                tasks.append(("side",3,(head*.28+side.normalized()*.82).normalized()))
            for kind,slot,desired in tasks:
                j,p,n=select_port(rs,cs,slot,desired);bid,id=nextid,nextid+1;nextid+=2
                vec,choice=pick(p,n,pts,gen,seed+id,desired,lim,kind=="side")
                if vec is None:dormant.append(dict(parent=parent["id"],gen=gen,slot=slot,kind=kind,reason="no eligible normal/heading/envelope direction"));continue
                q=build(name,id,bid,parent["id"],gen,slot,j,p,n,vec,seed+id,kind,parent["lineage"],False,choice)
                allb.append(q)
                if kind=="leader":new.append(q)
        leaders=new
    # No leader duplication: actual chain depth follows admitted parent identity.
    ids={a["id"]:a for a in allb};depth={};seen=set();states={i:0 for i in ids};ledger=[];stocks=[0,0];income=[0,0]
    for a in allb:
        assert a["id"] not in seen and a["bud"] not in seen;seen.update((a["id"],a["bud"]))
        if a["old_parent"]:
            depth[a["id"]]=1;assert a["parent"] not in dead
        else:
            parent=ids[a["parent"]];assert parent["kind"]=="leader" and parent["gen"]+1==a["gen"]
            assert (parent["rs"][a["slot"]][a["vertex"]]-a["anchor"]).length==0
            depth[a["id"]]=depth[parent["id"]]+1
        assert depth[a["id"]]==a["gen"]
    for tick in range(GEN*4):
        active=[a for a in allb if a["gen"]==tick//4+1];n=len(active);stocks[0]+=n;stocks[1]+=2*n;income[0]+=n;income[1]+=2*n;iw,ic=n,2*n
        for a in active:
            if not a["old_parent"]:assert states[a["parent"]]==4
            st=states[a["id"]];stocks[0]-=1;stocks[1]-=2;states[a["id"]]+=1
            assert min(stocks)>=0
            ledger.append([tick,a["id"],a["parent"],a["lineage"],st,st+1,iw,ic,*stocks]);iw=ic=0
        assert stocks==[0,0]
    assert all(v==4 for v in states.values())
    return allb,ledger,dormant,lim,income
def mesh_batch(allb,gen):
    vv=[];ff=[];mm=[];ss=[];lv=[];lf=[];lm=[];ls=[]
    for a in allb:
        if a["gen"]>gen:continue
        W=a["t"].wood;L=a["t"].leaves;o=len(vv);vv.extend(W.v);ff.extend(tuple(x+o for x in f)for f in W.f);mm.extend(W.mi);ss.extend([True]*len(W.f))
        o=len(lv);lv.extend(L.v);lf.extend(tuple(x+o for x in f)for f in L.f);age=gen-a["gen"]
        # New growth is lighter, then darkens as cohort ages; old source mesh colors never changed.
        lm.extend((i%4 if age<6 else 4+i)for i in L.mi);ls.extend([False]*len(L.f))
    obs=[]
    if vv:obs.append(object_for("new-wood",vv,ff,mm,ss,g.bark))
    if lv:obs.append(object_for("new-foliage",lv,lf,lm,ls,young+g.foliage))
    return obs
def render_tree(name,allb,lim):
    m=M[name];old=source_obj(name,"cut");old.append(marker("closed wound",m["wound"]["world"],m["wound"]["normal"],.105,(.31,.12,.06)))
    # Actual existing canopy plus future cohort vertices set fixed framing, not a moving zoom.
    existing=retained_points(name);new=[V(p)for a in allb for p in a["t"].wood.v+a["t"].leaves.v];pts=existing+new+[V((0,0,0))]
    az=m["az"]+math.pi/2;target=V((0,0,max(p.z for p in pts)*.49));cam.location=target+V((25*math.cos(az),25*math.sin(az),4))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    inv=cam.rotation_euler.to_matrix().transposed();ds=[inv@(p-target)for p in pts];x=max(abs(p.x)for p in ds);y=max(abs(p.y)for p in ds)
    ca.ortho_scale=max(x*2,y*2*1152/1000)*1.15
    for gen in (0,30,10,20,*[i for i in range(GEN+1)if i not in (0,30,10,20)]):
        path=D/"results-refined"/(name+"-%02d.png"%gen)
        if path.exists():continue
        obs=mesh_batch(allb,gen)
        # Mature parent buds for the subsequent generation shown only in current cohort.
        for a in allb:
            if a["gen"]==gen+1:
                obs.append(marker("bud/"+str(a["bud"]),a["anchor"],a["normal"],.022 if gen==0 else .012,(.55,.84,.20)))
        scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);clear(obs)
    clear(old)
report=[]
for name,seed in (("broad",7),("open",17),("lean",42)):
    allb,ledger,dormant,lim,income=solve(name,seed)
    out=[]
    for a in allb:
        q={x:a[x]for x in ("id","bud","parent","gen","slot","vertex","gap","choice","lineage","old_parent","kind")}
        q.update(anchor=list(a["anchor"]),tip=list(a["cs"][-1]),child_first_ring=[list(p)for p in a["rs"][0]],rings=[[list(p)for p in r]for r in a["rs"]]);out.append(q)
    counts={l:[sum(a["lineage"]==l and a["gen"]==j for a in allb)for j in range(1,GEN+1)]for l in ("pruned","retained")}
    depths={l:max((a["gen"]for a in allb if a["lineage"]==l),default=0)for l in counts}
    r=dict(tree=name,old_wood_count=M[name]["wood_count"],wound=M[name]["wound"],limit=lim,counts=counts,depths=depths,branches=out,ledger=ledger,dormant=dormant,income=income,leaves=sum(len(a["t"].leaves.ref)for a in allb))
    report.append(r)
    (D/"results-refined"/(name+"-growth.json")).write_text(json.dumps(r,separators=(",",":")))
    print("MODEL PASS",name,"depths",depths,"branches",len(allb),"leaves",r["leaves"],"dormant",len(dormant),"income",income,flush=True)
    render_tree(name,allb,lim)
summary=[{k:r[k]for k in ("tree","counts","depths","limit","income","leaves")} | {"branches":len(r["branches"]),"dormant":len(r["dormant"]),"max_gap":max(a["gap"]for a in r["branches"])}for r in report]
(D/"results/summary.json").write_text(json.dumps(summary,indent=2));print("PASS",summary,flush=True)
