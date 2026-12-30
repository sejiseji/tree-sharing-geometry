"""Exact source polygon membership / coordinates; deterministic triangulated render view.
Only the render mesh triangulates original faces and assigns UV key indices."""
import json,struct,math,array,hashlib,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,"source")
from organ_codec import decode
src=Path("source"); game=Path("game"); results=Path("results")
reg=json.loads((src/"registry.json").read_text())
names=["broad","open","lean"]; channels=["trunk","root_flare","branch","leaf"]
keys=[]; key_index={}; pointkeys=bytearray(); pointids=array.array("H")
pointpos=array.array("f");pos=array.array("f"); normal=array.array("f"); uv_ids=array.array("I"); idx=array.array("I")
counts=Counter(); support=Counter(); geometry_hash=hashlib.sha256()
def vec_sub(a,b): return tuple(x-y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(x):
    l=math.sqrt(sum(v*v for v in x))
    return tuple(v/l for v in x) if l>1e-20 else (0.,1.,0.)
def transform(p,t): return (p[0]+t[0],p[2]+t[2],-p[1]-t[1])
def region(p):
    # Horizontal shared strips in fixed world metres, height bands.
    return min(7,max(0,math.floor((p[0]+20)/5)))*4+min(3,max(0,math.floor(p[1]/4)))
for channel in channels:
    v0,faces,mats,smooth,colors=decode((src/(channel+".tsgo")).read_bytes())
    leaf=channel=="leaf"
    for ti,name in enumerate(names):
        r=reg[name]; span=r["channels"][channel]; t=r["transform"]
        vv=[transform(v,t) for v in v0[span["v0"]:span["v0"]+span["nv"]]]
        localfaces=[tuple(k-span["v0"] for k in f) for f in faces[span["f0"]:span["f0"]+span["nf"]]]
        fm=mats[span["f0"]:span["f0"]+span["nf"]]
        assert all(all(0<=k<len(vv) for k in f) for f in localfaces)
        # Smooth wood normals from area-weighted polygon normals; flat leaves.
        normals=[(0.,0.,0.) for _ in vv]
        if not leaf:
            for f in localfaces:
                n=cross(vec_sub(vv[f[1]],vv[f[0]]),vec_sub(vv[f[2]],vv[f[0]]))
                for k in f: normals[k]=tuple(a+b for a,b in zip(normals[k],n))
            normals=[norm(n) for n in normals]
        for fi,(f,m) in enumerate(zip(localfaces,fm)):
            if leaf:
                lf=fi//9; inds=range(lf*15,lf*15+15)
                assert all(k in inds for k in f)
                rp=tuple(sum(vv[k][j] for k in inds)/15 for j in range(3))
            else: rp=tuple(sum(vv[k][j] for k in f)/len(f) for j in range(3))
            patch=region(rp)
            key=(int(leaf),m,ti if leaf else 0,patch)
            if key not in key_index:
                key_index[key]=len(keys); keys.append(key)
            kid=key_index[key]
            pointkeys.extend(bytes(key)); pointids.append(kid);pointpos.extend(rp)
            counts[(name,channel)]+=1;support[patch]+=1
            geometry_hash.update(struct.pack("<BIB",ti,fi,len(f)))
            geometry_hash.update(struct.pack("<"+"I"*len(f),*f))
            # Fan triangulation of existing face. New render vertex splits carry UV/color class only.
            off=len(pos)//3
            n=norm(cross(vec_sub(vv[f[1]],vv[f[0]]),vec_sub(vv[f[2]],vv[f[0]])))
            for k in f:
                p=vv[k]; pos.extend(p); normal.extend(n if leaf else normals[k]); uv_ids.append(kid)
                geometry_hash.update(struct.pack("<fff",*p))
            for j in range(1,len(f)-1): idx.extend([off,off+j,off+j+1])
assert len(keys)<65536
uv=array.array("f")
for k in uv_ids: uv.extend(((k+.5)/len(keys),.5))
assert sys.byteorder=="little"
# GLB, one render surface and one reusable texture. No per-state positions, views or material arrays.
chunks=[pos.tobytes(),normal.tobytes(),uv.tobytes(),idx.tobytes()]
blob=bytearray(); views=[]
for data in chunks:
    pad=(-len(blob))%4;blob.extend(b"\x00"*pad)
    views.append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)));blob.extend(data)
views[-1]["target"]=34963
for j in range(3): views[j]["target"]=34962
minp=[min(pos[i::3]) for i in range(3)];maxp=[max(pos[i::3]) for i in range(3)]
doc=dict(asset={"version":"2.0","generator":"TSG-ATG finite face-support proof"},scene=0,scenes=[{"nodes":[0]}],
 nodes=[{"name":"TSG_fixed_forest","mesh":0}],meshes=[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"indices":3,"material":0}]}],
 materials=[{"name":"Shared_palette","doubleSided":True,"pbrMetallicRoughness":{"metallicFactor":0,"roughnessFactor":.9}}],
 buffers=[{"byteLength":len(blob)}],bufferViews=views,accessors=[
 {"bufferView":0,"componentType":5126,"count":len(pos)//3,"type":"VEC3","min":minp,"max":maxp},
 {"bufferView":1,"componentType":5126,"count":len(normal)//3,"type":"VEC3"},
 {"bufferView":2,"componentType":5126,"count":len(uv)//2,"type":"VEC2"},
 {"bufferView":3,"componentType":5125,"count":len(idx),"type":"SCALAR"}])
j=json.dumps(doc,separators=(",",":")).encode();j+=b" "*((-len(j))%4);blob+=b"\x00"*((-len(blob))%4)
out=game/"forest.glb"
with out.open("wb") as f:
    f.write(struct.pack("<4sII",b"glTF",2,12+8+len(j)+8+len(blob)))
    f.write(struct.pack("<I4s",len(j),b"JSON"));f.write(j)
    f.write(struct.pack("<I4s",len(blob),b"BIN\0"));f.write(blob)
(results/"pointpos.bin").write_bytes(pointpos.tobytes());(results/"keys.bin").write_bytes(bytes(x for k in keys for x in k))
(results/"facekeys.bin").write_bytes(pointkeys);(results/"faceclasses.bin").write_bytes(pointids.tobytes())
metadata={"source_faces":sum(counts.values()),"leaf_organs":sum(len(reg[n]["leaf_layout"]) for n in names),
"keys":len(keys),"vertices_render":len(pos)//3,"triangles":len(idx)//3,"fixed_geometry_hash":geometry_hash.hexdigest(),
"glb_hash":hashlib.sha256(out.read_bytes()).hexdigest(),"counts":{"/".join(k):n for k,n in counts.items()},
"region_counts":dict(support),"bounds":[minp,maxp],"key_list":keys,
"inputs_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in src.glob("*.tsgo")}}
(results/"geometry.json").write_text(json.dumps(metadata,indent=2));print(json.dumps({k:v for k,v in metadata.items() if k!="key_list"},indent=2))
