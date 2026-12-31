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
        scene.render.filepath=str(D/"results"/(tag+".png"));bpy.ops.render.render(write_still=True)
    else:snap(tag,name)
    clear(new);clear(old)
# Concurrent whole-crown growth, independent candidate from G04.
name="broad";seed=7
allb,_=make(name,seed);m=M[name];rr=k.R[name];w=rr["wood_layout"];dead=set(m["states"]["cut"]["wood_removed"]);oldverts=source["branch"][0];offset=rr["channels"]["branch"]["v0"]-w[9][3]
for a in allb:a["lineage"]="pruned";a["old_parent"]=a["parent"]==0
nextid=max(max(a["id"],a["bud"])for a in allb)+1
def source_rings(i):
    _,_,_,off,N,K=w[i]
    rs=[[V(x) for x in oldverts[offset+off+j*K:offset+off+(j+1)*K]]for j in range(N)]
    return rs,[sum(r,V())/K for r in rs]
def choose_outer(p,n,pts,gen,seed,heading):
    # Strong goal bias toward outside of crown, no need to move retained mesh.
    scale=(.85,.46,.32,.22)[gen-1]
    bank=[tuple(round(x*scale/4)*4 for x in v)for v in k.BANK]
    nn=tuple(round(x*100)for x in n)
    goal=tuple(round(a)for a in (heading.normalized()*230*scale+V((0,0,110*scale))))
    relative=[tuple(round(x*100)for x in (q-p))for q in pts if (q-p).length<4.2]
    ps,sc,_=k.score_kernel(bank,relative,k.LIGHT,goal,3)
    hd=tuple(round(x*100)for x in heading.normalized())
    elig=[k.dot(v,nn)>0 and k.dot(v,hd)>0 and v[2]>0 for v in bank]
    if not any(elig):return None,None
    best=max(s for s,e in zip(sc,elig)if e);ws=[1+max(0,210+s-best)**2 if e else 0 for s,e in zip(sc,elig)]
    i,ticket=k.draw(ws,seed);assert i>=0 and elig[i]
    return V(bank[i])/100,dict(bank=bank,points=relative,light=k.LIGHT,goal=goal,normal=nn,heading=hd,score=sc,pressure=ps,weight=ws,idx=i,ticket=ticket,seed=seed,intent=3)
points=retained_points(name);layer=[];old_hosts=[]
for i,r in enumerate(w):
    if i<9 or r[2]!=1 or i in dead:continue
    rs,cs=source_rings(i);occupied={x[1]for x in w if x[0]==i}
    port=max((j for j in range(1,len(rs)-1)if j not in occupied),default=-1)
    if port<1:continue
    heading=V((cs[port].x,cs[port].y,0))
    # Outward/upward facing vertex on an unoccupied distal ring.
    aim=(heading.normalized()*.4+V((0,0,1))).normalized()
    j=max(range(len(rs[port])),key=lambda j:(rs[port][j]-cs[port]).dot(aim))
    p=rs[port][j];n=(p-cs[port]).normalized()
    vec,choice=choose_outer(p,n,points,1,seed+i,heading)
    if vec is None:continue
    bid,oid=nextid,nextid+1;nextid+=2
    q=branch(name,bid,oid,i,1,port,j,p,n,vec,seed+i);q.update(choice=choice,lineage="retained",old_parent=True)
    layer.append(q);allb.append(q);old_hosts.append(i)
for gen in range(2,5):
    for a in layer:
        L=a["t"].leaves
        points.extend(V(k.centroid(L.v[p:p+15]))for _,_,p in L.ref)
    # Include new pruning lineage leaves already produced at earlier generations.
    for a in allb:
        if a["lineage"]=="pruned" and a["gen"]==gen-1:
            L=a["t"].leaves;points.extend(V(k.centroid(L.v[p:p+15]))for _,_,p in L.ref)
    new=[]
    for par in layer:
        buds=candidates(par,gen,name)
        if gen>=3:buds=buds[:1] # modest crown density, not a fixed factor for all branches
        for slot,j,p,n in buds:
            heading=V((p.x,p.y,0))
            vec,choice=choose_outer(p,n,points,gen,seed+nextid,heading)
            if vec is None:continue
            bid,oid=nextid,nextid+1;nextid+=2
            q=branch(name,bid,oid,par["id"],gen,slot,j,p,n,vec,seed+oid);q.update(choice=choice,lineage="retained",old_parent=False);new.append(q)
    allb+=new;layer=new
# Unified whole-tree resource pool across both lineages (EASY, abundance chosen per number of live requests).
states={a["id"]:0 for a in allb};ledger=[];stocks=[0,0];income=[0,0];spent=[0,0];byid={a["id"]:a for a in allb}
for tick in range(32):
    active=[a for a in allb if a["gen"]==tick//8+1];n=len(active);water_in=n;carbon_in=2*n
    stocks[0]+=water_in;stocks[1]+=carbon_in;income[0]+=water_in;income[1]+=carbon_in
    # Interleave lineages deterministically, a single resource store.
    active=sorted(active,key=lambda a:a["id"]);active=active[tick%n:]+active[:tick%n]
    for a in active:
        if not a["old_parent"]:assert states[a["parent"]]==8
        else:assert a["parent"] not in dead
        assert stocks[0]>=1 and stocks[1]>=2
        old=states[a["id"]];stocks[0]-=1;stocks[1]-=2;spent[0]+=1;spent[1]+=2;states[a["id"]]+=1
        ledger.append([tick,a["id"],a["lineage"],a["parent"],old,states[a["id"]],water_in,carbon_in,*stocks])
        water_in=carbon_in=0
    assert stocks==[0,0]
assert all(v==8 for v in states.values()) and income==spent
ids=[x for a in allb for x in (a["id"],a["bud"])];assert len(ids)==len(set(ids)) and all(x>=m["wood_count"] for x in ids)
for a in allb:
    if a["old_parent"]:
        if a["parent"]==0:assert a["slot"]!=m["wound"]["slot"]
        else:
            rs,_=source_rings(a["parent"]);assert (rs[a["slot"]][a["vertex"]]-a["anchor"]).length==0
    else:
        par=byid[a["parent"]];assert par["gen"]+1==a["gen"] and (par["rs"][a["slot"]][a["vertex"]]-a["anchor"]).length==0
# New leaves are distinguishable young spring foliage (same geometry; not arbitrary recoloring of the old tree).
young=[g.paint("Young leaves "+str(i),c,.15)for i,c in enumerate(["8DBB48","A1C952","B2D76A","C5DE77"])]
def render_whole(tick):
    old=source_obj(name,"cut");scar=marker("closed wound",m["wound"]["world"],m["wound"]["normal"],.105,(.31,.12,.06));old.append(scar)
    new=[]
    for a in allb:
        stage=max(0,min(8,tick-(a["gen"]-1)*8))
        if stage>0:
            obs=render_branch(a,stage)
            for o in obs:
                if o.name.startswith("leaves"):
                    for i,mat in enumerate(list(o.data.materials)):
                        o.data.materials[i]=young[i%4]
            new+=obs
        elif tick==(a["gen"]-1)*8:
            new.append(marker("bud/"+str(a["bud"]),a["anchor"],a["normal"],(.045,.025,.016,.012)[a["gen"]-1],(.55,.84,.20)))
    # Fixed camera for all ticks. Full source canopy and root flare always visible.
    az=m["az"]+math.pi/2;target=V((0,0,4.7));cam.location=target+V((22*math.cos(az),22*math.sin(az),3.4))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();ca.ortho_scale=16
    scene.render.filepath=str(D/"results"/("close-%02d.png"%tick));bpy.ops.render.render(write_still=True)
    clear(new);clear(old)
# Preview endpoints first for review, then every actual tick.
for tick in (0,32,8,16,24,*[i for i in range(33)if i not in (0,32,8,16,24)]):
    if (D/"results"/("close-%02d.png"%tick)).exists():continue
    render_whole(tick)
out=[]
for a in allb:
    q={x:a[x]for x in ("id","bud","parent","gen","slot","vertex","gap","ready","seed","choice","lineage","old_parent")}
    q.update(anchor=list(a["anchor"]),normal=list(a["normal"]),tip=list(a["cs"][-1]),child_first_ring=[list(p)for p in a["rs"][0]],rings=[[list(p)for p in r]for r in a["rs"]])
    out.append(q)
counts={l:[sum(a["lineage"]==l and a["gen"]==gen for a in allb)for gen in range(1,5)]for l in ("pruned","retained")}
(D/"results/concurrent.json").write_text(json.dumps(dict(tree=name,wound=m["wound"],old_hosts=old_hosts,old_wood_count=m["wood_count"],branches=out,counts=counts,ledger=ledger,income=income,spent=spent,leaves={l:sum(len(a["t"].leaves.ref)for a in allb if a["lineage"]==l)for l in counts}),separators=(",",":")))
print("PASS",counts,"hosts",old_hosts,"grants",len(ledger),"supply",income,flush=True)
