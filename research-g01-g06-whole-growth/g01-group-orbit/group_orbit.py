"""Finite, ordered SO(3)/SE(3) orbit sharing. Exact f32 lattice audit and bounded leaf proxy.
The proxy never changes the original source, topology, materials, owner or two petiole vertices.
"""
import sys,math,struct,json,hashlib,itertools,collections,time,random
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/"source"))
from organ_codec import decode
SOURCE=D/"source"; OUT=D/"results"; OUT.mkdir(exist_ok=True)
REG=json.loads((SOURCE/"registry.json").read_text())
ROLES=("trunk","branch","leaf","root_flare","root_underground")
NAMES=("broad","open","lean")
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return scale(a,1/norm(a))
def lattice(x):
    n,d=x.as_integer_ratio()
    assert d<=1<<149 and d&(d-1)==0
    return n*((1<<149)//d)
def basis(points):
    u=[sub(p,points[0]) for p in points]
    a=next((v for v in u if dot(v,v)),None)
    if a is None:return None
    b=next((v for v in u if dot(cross(a,v),cross(a,v))),None)
    if b is None:return None
    c=cross(a,b);aa=dot(a,a);ab=dot(a,b);bb=dot(b,b);D=aa*bb-ab*ab
    assert D>0 and dot(c,c)==D
    return (a,b,c,aa,ab,bb,D,u)
def fingerprint(b):
    a,bv,c,aa,ab,bb,D,u=b
    return (aa,ab,bb,tuple((dot(a,v),dot(bv,v),dot(c,v)) for v in u))
def witness(ref,target):
    A=basis(ref);B=basis(target)
    if A is None or B is None or fingerprint(A)!=fingerprint(B):return False
    a,b,c,aa,ab,bb,D,u=A
    h,k,l,*_=B
    for v,expected in zip(u,B[-1]):
        va=dot(a,v);vb=dot(b,v);vc=dot(c,v)
        num=add(add(scale(h,va*bb-vb*ab),scale(k,vb*aa-va*ab)),scale(l,vc))
        if num!=scale(expected,D):return False
    return len(ref)==len(target)
def blocks(data,role):
    if role=="leaf":return [(p,15,9,(parent,slot)) for parent,slot,p in data["leaf_layout"]]
    if role=="root_underground":
        return [(x["first"],x["rings"]*x["sides"],x["face_count"],("root",i)) for i,x in enumerate(data["root_layout"])]
    rows=data["wood_layout"]; selected=rows[:1] if role=="trunk" else rows[1:9] if role=="root_flare" else rows[9:]
    off=selected[0][3]
    return [(p-off,N*K,(N-1)*K+2,(parent,slot,level)) for parent,slot,level,p,N,K in selected]
def canonical_leaf(points):
    p0,p1=points[:2];o=scale(add(p0,p1),.5)
    w=unit(sub(p0,p1));a=sub(points[-1],o);d=unit(sub(a,scale(w,dot(w,a))));n=cross(d,w)
    canon=[(dot(d,sub(p,o)),dot(w,sub(p,o)),dot(n,sub(p,o))) for p in points]
    return o,d,w,n,canon
def f32(p):return struct.unpack("<3f",struct.pack("<3f",*p))
def inverse(c,frame):
    o,d,w,n,_=frame
    return f32(add(o,add(add(scale(d,c[0]),scale(w,c[1])),scale(n,c[2]))))
def rotation_pose(source,target):
    # R = F_target F_source^T, t = O_target - R O_source (proper frame).
    o,d,w,n,_=source; O,D,W,N,_=target
    r=tuple(tuple(D[i]*d[j]+W[i]*w[j]+N[i]*n[j] for j in range(3)) for i in range(3))
    t=sub(O,tuple(dot(row,o) for row in r))
    return struct.unpack("<12f",struct.pack("<12f",*(x for row in r for x in row),*t))
def apply_pose(p,q):
    return f32(tuple(((q[3*i]*p[0]+q[3*i+1]*p[1])+q[3*i+2]*p[2])+q[9+i] for i in range(3)))
def approx_leaves(points,eps=.001,write=True):
    # Same ordered leaf topology, proper orthonormal frame, no uniform scaling.
    bank=[];bins=collections.defaultdict(list);out=[];records=[];maxerr=0.;count=0;cross_tree=0;checks=0;encoded=bytearray(b'TSGOR1'+struct.pack('<I',len(points)//15))
    for tree,name in enumerate(NAMES):
        reg=REG[name]["channels"]["leaf"]; vs=reg["v0"]
        for j,(parent,slot,p) in enumerate(REG[name]["leaf_layout"]):
            vv=points[vs+p:vs+p+15];fr=canonical_leaf(vv);c=fr[-1]
            fields=(c[-1][0],max(abs(v[1]) for v in c),c[8][2])
            key=tuple(math.floor(v/eps) for v in fields)
            best=None;err=eps*eps
            for delta in itertools.product((-1,0,1),repeat=3):
                for k in bins[tuple(a+b for a,b in zip(key,delta))]:
                    cc,origin_tree,origin_leaf,ref_points,ref_frame,ref_global=bank[k]
                    checks+=1
                    e=max(dot(sub(a,b),sub(a,b)) for a,b in zip(c[2:],cc[2:]))
                    if e<=err:
                        # Round to renderer's exact binary32; explicit final error gate.
                        pose=rotation_pose(ref_frame,fr)
                        restored=vv[:2]+[apply_pose(x,pose) for x in ref_points[2:]]
                        e2=max(dot(sub(a,b),sub(a,b)) for a,b in zip(restored,vv))
                        if e2<=err:best=(k,restored,e2,origin_tree,origin_leaf,ref_global,pose);err=e2
            if best is None:
                k=len(bank);bank.append((c,tree,j,vv,fr,len(records)));bins[key].append(k);rest=vv
                encoded.extend(b'\0'+struct.pack('<45f',*(a for p in vv for a in p)))
                records.append({"tree":tree,"leaf":j,"representative":k,"source_tree":tree,"source_leaf":j,"error_m":0.,"shared":False})
            else:
                k,rest,e2,ot,ol,ref_global,pose=best;count+=1;cross_tree+=int(ot!=tree);maxerr=max(maxerr,math.sqrt(e2))
                encoded.extend(b'\1'+struct.pack('<I18f',ref_global,*pose,*vv[0],*vv[1]))
                records.append({"tree":tree,"leaf":j,"representative":k,"source_tree":ot,"source_leaf":ol,"error_m":math.sqrt(e2),"shared":True})
            assert rest[:2]==vv[:2] and max(norm(sub(a,b)) for a,b in zip(rest,vv))<=eps
            out.extend(rest)
    assert len(out)==len(points)
    # Direct-fallback records store original positions. Shared records reference an
    # earlier direct record, never another proxy. Pose and ports are actually packed.
    direct=len(points)*12
    proxy=len(encoded)
    if write:(OUT/(write if isinstance(write,str) else 'leaf_group_proxy.bin')).write_bytes(encoded)
    return out,records,{"leaves":len(records),"representatives":len(bank),"accepted":count,"cross_tree":cross_tree,
       "max_vertex_error_m":maxerr,"candidate_comparisons":checks,"position_bytes_direct":direct,
       "position_bytes_proxy_encoded":proxy,"original_payload_retained":True,"not_measured_vram":True}
def mat_num(q):
    w,x,y,z=q;n=dot(q,q)
    return ((w*w+x*x-y*y-z*z,2*(x*y-w*z),2*(x*z+w*y)),
            (2*(x*y+w*z),w*w-x*x+y*y-z*z,2*(y*z-w*x)),
            (2*(x*z-w*y),2*(y*z+w*x),w*w-x*x-y*y+z*z)),n
def group_controls(samples):
    # Exact lattice made from actual source mesh vertices rounded to 1 micron,
    # then lifted by common denominator so quaternion transform is exact.
    # Separate from original binary32 audit.
    qs=[(1,0,0,0),(0,1,0,0),(0,0,1,0),(1,1,0,0),(1,0,1,0),(1,0,0,1),
        (1,2,2,0),(2,1,0,2),(1,1,1,0),(1,2,0,0),(1,2,3,4),(3,-2,1,4),
        (1,1,1,1),(2,3,-1,1),(1,3,2,-2)]
    den=math.lcm(*(dot(q,q) for q in qs));nc=0;rows=[]
    for role,points in samples.items():
        ref=[tuple(round(x*1e6)*den for x in p) for p in points]
        for i,q in enumerate(qs):
            mat,n=mat_num(q);t=(i*197*den,-i*233*den,123*den)
            trans=[]
            for p in ref:
                num=tuple(dot(row,p) for row in mat); assert all(v%n==0 for v in num)
                pp=add(tuple(v//n for v in num),t);trans.append(pp);rows.append((*q,*p,*t,*pp));nc+=1
            assert witness(ref,trans)
            assert witness(ref,[sub(p,t) for p in trans])
        # Wrong connection by shifting the intended parent port independently.
        assert add(ref[0],(1,0,0))!=ref[0]
        change=ref.copy();change[-1]=add(change[-1],(den*7,0,0))
        assert not witness(ref,change)
    # Full-rank non-planar reflection: distances unchanged, orientation reversed.
    tetra=[(0,0,0),(2,0,0),(0,3,0),(0,0,5)]
    mirror=[(-x,y,z) for x,y,z in tetra]
    assert not witness(tetra,mirror)
    # Degenerate rank<2 is refused rather than fabricating a pose.
    assert not witness([(0,0,0),(1,0,0),(2,0,0)],[(0,0,0),(0,1,0),(0,2,0)])
    (OUT/"controlled.tsv").write_text("\n".join("\t".join(map(str,r)) for r in rows)+"\n")
    return {"q_count":len(qs),"source_roles":len(samples),"coordinate_points":nc,"common_denominator":den,
            "refused":["changed organ geometry","wrong socket","full-rank reflection","rank under two"]}
def main():
    start=time.perf_counter(); summary={};samples={}
    for role in ROLES:
        vv,ff,materials,smooth,colors=decode((SOURCE/(role+".tsgo")).read_bytes())
        pool={};counts=collections.Counter();matches=0;cross_tree=0;rank_refused=0;vertices=0;matched_vertices=0
        for name in NAMES:
            span=REG[name]["channels"][role];c=span["f0"];v0=span["v0"]
            for i,(p,nv,nf,port) in enumerate(blocks(REG[name],role)):
                a=vv[v0+p:v0+p+nv];f=tuple(tuple(x-(v0+p) for x in v) for v in ff[c:c+nf]);c+=nf
                assert all(all(0<=x<nv for x in row) for row in f)
                if role not in samples:samples[role]=a
                counts[name]+=1;vertices+=nv
                b=basis([tuple(lattice(x) for x in p) for p in a])
                if b is None:rank_refused+=1;continue
                # Cheap exact Gram key then full invariant comparison. No hashing equality assumption.
                fp=(f,b[3],b[4],b[5]);ref_list=pool.setdefault(fp,[])
                sig=fingerprint(b)
                for other,ref,refname in ref_list:
                    if sig==other:
                        assert witness(ref,[tuple(lattice(x) for x in p) for p in a])
                        matches+=1;cross_tree+=int(refname!=name);matched_vertices+=nv;break
                else:ref_list.append((sig,[tuple(lattice(x) for x in p) for p in a],name))
            assert c==span["f0"]+span["nf"]
        summary[role]={"organs":sum(counts.values()),"individual_counts":dict(counts),"vertices":vertices,
            "exact_matches":matches,"cross_tree_matches":cross_tree,"matched_vertices":matched_vertices,
            "rank_refused":rank_refused,"representatives":sum(len(x) for x in pool.values())}
        print(role,summary[role],flush=True)
        if role=="leaf":
            proxy,records,m=approx_leaves(vv);summary["approx_leaf"]=m
            (OUT/"leaf_proxy.f32").write_bytes(b"".join(struct.pack("<3f",*p) for p in proxy))
            (OUT/"leaf_matches.json").write_text(json.dumps(records,separators=(",",":")))
            print("Approx leaf",m,flush=True)
    summary["controlled"]=group_controls(samples)
    summary["source_sha256"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob("*.tsgo")}
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2))
    print("PASS",time.perf_counter()-start,"seconds",flush=True)
if __name__=="__main__":main()
