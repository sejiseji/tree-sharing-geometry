"""Run inside Blender on a copy of the original Canopy blend."""
import bpy, sys, json, hashlib, time, struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from organ_codec import encode, decode
def rows(mesh):
    return ([tuple(v.co) for v in mesh.vertices],
        [tuple(p.vertices) for p in mesh.polygons],
        [p.material_index for p in mesh.polygons],
        [p.use_smooth for p in mesh.polygons],
        [tuple(c.color) for c in mesh.color_attributes["CanopyColor"].data] if "CanopyColor" in mesh.color_attributes else None)
def exact_hash(data):
    v,f,m,s,colors=data
    h=hashlib.sha256()
    for a in v:h.update(struct.pack("<3f",*a))
    for a in f:h.update(struct.pack("<I",len(a)));h.update(struct.pack("<"+"I"*len(a),*a))
    for a,b in zip(m,s):h.update(struct.pack("<BB",a,int(b)))
    if colors is not None:
        for c in colors:h.update(struct.pack("<4f",*c))
    return h.hexdigest()
def main():
    out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    out.mkdir(parents=True,exist_ok=False)
    metric=[]
    for ob in sorted(bpy.context.scene.objects,key=lambda x:x.name):
        role=ob.get("role")
        if role not in ("wood","leaves"):continue
        mesh=ob.data
        if ob.type!="MESH" or ob.modifiers or mesh.shape_keys or mesh.uv_layers or mesh.has_custom_normals :
            raise ValueError("unsupported mesh features")
        # The original Canopy mesh contains generated topology/position plus face materials/smooth flags.
        # Reject extra user-authored named attributes that would be lost.
        attrs={a.name for a in mesh.attributes}
        allowed={"CanopyColor","position","material_index","sharp_face",".edge_verts",".corner_vert",".corner_edge",".select_vert",".select_edge",".select_poly"}
        if attrs-allowed:raise ValueError(f"unsupported attributes {attrs-allowed}")
        if mesh.color_attributes:
            c=mesh.color_attributes.get("CanopyColor")
            if len(mesh.color_attributes)!=1 or c is None or c.domain!="CORNER" or c.data_type!="FLOAT_COLOR":
                raise ValueError("unsupported color attributes")
        blocks=[]
        for r in json.loads(ob["layout"]):
            if role=="wood":
                parent,slot,level,first,n,k=r
                blocks.append((first,n*k,(n-1)*k+2))
            else:
                twig,slot,first=r
                blocks.append((first,15,9))
        baseline=rows(mesh)
        start=time.perf_counter()
        packed,stats=encode(*baseline[:4],blocks,colors=baseline[4])
        stats["encode_ms"]=(time.perf_counter()-start)*1000
        path=out/(role+".tsgo")
        path.write_bytes(packed)
        start=time.perf_counter()
        decoded=decode(path.read_bytes())
        stats["decode_ms"]=(time.perf_counter()-start)*1000
        if decoded!=baseline:raise ValueError("decoded arrays differ")
        old_hash=exact_hash(baseline)
        new=bpy.data.meshes.new(mesh.name+" • OCTS")
        new.from_pydata(decoded[0],[],decoded[1])
        for mat in mesh.materials:new.materials.append(mat)
        new.polygons.foreach_set("material_index",decoded[2])
        new.polygons.foreach_set("use_smooth",decoded[3])
        if decoded[4] is not None:
            attr=new.color_attributes.new(name="CanopyColor",type="FLOAT_COLOR",domain="CORNER")
            attr.data.foreach_set("color",[x for rgba in decoded[4] for x in rgba])
            new.color_attributes.active_color=attr
            new.color_attributes.render_color_index=0
        new.update()
        if exact_hash(rows(new))!=old_hash or rows(new)!=baseline:raise ValueError("mesh reassembly differs")
        ob.data=new
        stats.update(role=role,sha256=old_hash,edge_count_before=len(mesh.edges),edge_count_after=len(new.edges),attributes=sorted(attrs))
        metric.append(stats)
        # Leave original object transformations and materials in place, omit unused old data.
    if len(metric)!=2:raise ValueError("expected wood and leaves")
    (out/"metrics.json").write_text(json.dumps(metric,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"decoded.blend"),compress=True)
    print("OCTS exact vertex, face, material and smoothing arrays",flush=True)
if __name__=="__main__":main()
