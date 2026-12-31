"""Exact organ connectivity sharing (OCTS), restricted to finite generated mesh buffers.
No quantization; position values are original IEEE-754 binary32, local face indices exact.
Not a general Blender asset format."""
from dataclasses import dataclass
import struct, zlib
MAGIC=b"TSGO02"
@dataclass(frozen=True)
class Template:
    vertices:int
    faces:tuple
def face_bytes(faces):
    result=bytearray()
    for f in faces:
        if not 3<=len(f)<=255:raise ValueError("face arity")
        result+=struct.pack("<B",len(f))+struct.pack("<"+"I"*len(f),*f)
    return bytes(result)
def encode(vertices,faces,materials,smooth,blocks,colors=None):
    if len(faces)!=len(materials) or len(faces)!=len(smooth):raise ValueError("face attrs")
    if len(vertices)>2_000_000 or len(faces)>2_000_000:raise ValueError("budget")
    templates=[];keys={};ids=[];v=f=0
    for first,nv,nf in blocks:
        if first!=v or nv<3 or nf<1 or v+nv>len(vertices) or f+nf>len(faces):raise ValueError("block coverage")
        local=tuple(tuple(i-v for i in row) for row in faces[f:f+nf])
        if any(any(i<0 or i>=nv for i in row) for row in local):raise ValueError("cross-organ connection")
        t=Template(nv,local)
        if t not in keys:keys[t]=len(templates);templates.append(t)
        ids.append(keys[t]);v+=nv;f+=nf
    if v!=len(vertices) or f!=len(faces):raise ValueError("not covered")
    if len(templates)>65535 or len(ids)>1_000_000:raise ValueError("template budget")
    pos=b"".join(struct.pack("<3f",*p) for p in vertices)
    attrs=b"".join(struct.pack("<BB",m,int(s)) for m,s in zip(materials,smooth))
    raw_topology=face_bytes(faces)
    if colors is not None and len(colors)!=sum(map(len,faces)):raise ValueError("corner color coverage")
    color_blob=b"" if colors is None else b"".join(struct.pack("<4f",*c) for c in colors)
    raw=pos+raw_topology+attrs+color_blob
    header=MAGIC+struct.pack("<IIIIB",len(templates),len(ids),v,f,int(colors is not None))
    tp=b"".join(struct.pack("<II",t.vertices,len(t.faces))+face_bytes(t.faces) for t in templates)
    occ=struct.pack("<"+"H"*len(ids),*ids)
    packed=header+tp+occ+pos+attrs+color_blob
    metric=dict(vertices=v,faces=f,occurrences=len(ids),templates=len(templates),
        raw_topology_bytes=len(raw_topology),shared_topology_bytes=len(header)+len(tp)+len(occ),
        raw_arrays_bytes=len(raw),shared_arrays_bytes=len(packed),
        raw_zlib_bytes=len(zlib.compress(raw,9)),shared_zlib_bytes=len(zlib.compress(packed,9)))
    return packed,metric
def decode(blob):
    mv=memoryview(blob);cursor=0
    def read(n):
        nonlocal cursor
        if n<0 or cursor+n>len(mv):raise ValueError("truncated")
        b=mv[cursor:cursor+n];cursor+=n;return b
    def unpack(fmt):
        return struct.unpack(fmt,read(struct.calcsize(fmt)))
    if bytes(read(len(MAGIC)))!=MAGIC:raise ValueError("magic")
    nt,nb,nv,nf,has_color=unpack("<IIIIB")
    if has_color not in (0,1):raise ValueError("color flag")
    if not 1<=nt<=65535 or not 1<=nb<=1_000_000 or nv>2_000_000 or nf>2_000_000:raise ValueError("bounds")
    templates=[];total_template_faces=0
    for _ in range(nt):
        count,fc=unpack("<II")
        if count<3 or count>nv or not 1<=fc<=nf:raise ValueError("template bounds")
        total_template_faces+=fc
        if total_template_faces>nf:raise ValueError("template face budget")
        local=[]
        for _ in range(fc):
            k,=unpack("<B")
            if k<3:raise ValueError("arity")
            row=unpack("<"+"I"*k)
            if any(x>=count for x in row):raise ValueError("index")
            local.append(row)
        templates.append(Template(count,tuple(local)))
    ids=unpack("<"+"H"*nb)
    v=f=0;faces=[];used=set()
    for i in ids:
        if i>=len(templates):raise ValueError("template reference")
        used.add(i)
        t=templates[i]
        if v+t.vertices>nv or f+len(t.faces)>nf:raise ValueError("coverage")
        faces.extend(tuple(x+v for x in row) for row in t.faces);v+=t.vertices;f+=len(t.faces)
    if v!=nv or f!=nf or len(used)!=nt:raise ValueError("coverage or unused template")
    vertices=list(struct.iter_unpack("<3f",read(12*nv)))
    attrs=list(struct.iter_unpack("<BB",read(2*nf)))
    if any(s>1 for _,s in attrs):raise ValueError("smooth flag")
    colors=list(struct.iter_unpack("<4f",read(16*sum(map(len,faces))))) if has_color else None
    if cursor!=len(mv):raise ValueError("trailing bytes")
    return vertices,faces,[x[0] for x in attrs],[bool(x[1]) for x in attrs],colors
