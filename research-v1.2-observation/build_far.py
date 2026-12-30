"""Generate a fourth, sparse foliage representation using the frozen v1.1 authored records.
All original state stays in the original model snapshot; this selects only render records.
Run with Blender 4.3+: blender -b --python build_far.py -- ASSETS SPECIES
"""
import bpy, numpy as np, json, hashlib, sys, collections, math
from pathlib import Path
root=Path(sys.argv[sys.argv.index('--')+1]);species=sys.argv[sys.argv.index('--')+2];root=root/species
md=json.loads((root/'model.json').read_text()); groups=collections.defaultdict(list); base=collections.defaultdict(list)
for l in md['authored']:groups[l['group']].append(l)
for l in md['base']:base[l['group']].append(np.asarray(l['verts']))
def rank(l):return hashlib.sha256(str(l['id']).encode()).digest()
verts=[];faces=[];colors=[];uv=[];phase=[];selected=[]
for group,ls in sorted(groups.items(),key=lambda x:str(x[0])):
 c=np.concatenate(base[group]).mean(0);g=[(c[0]+15)/30,(c[1]+15)/30]
 tips=sorted((l for l in ls if l['tip']),key=rank);inside=sorted((l for l in ls if not l['tip']),key=rank)
 chosen=tips[:max(1,(len(tips)+1)//2)] + inside[:max(1,(len(inside)+5)//6)]
 scale=min(2.05,math.sqrt(len(ls)/len(chosen)))
 for l in chosen:
  p=np.asarray(l.get('lod_verts',l['verts']));f=l.get('lod_faces',l['faces']);n=len(verts)
  c0=p.mean(0);p=c0+(p-c0)*scale
  verts.extend(p.tolist());faces.extend([[n+j for j in q] for q in f]);colors.extend([l['color']]*len(p));phase.extend([g]*len(p));uv.extend([[0,0]]*len(p));selected.append(l['id'])
assert len(selected)==len(set(selected)) and len(selected)<len(md['authored'])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
m=bpy.data.meshes.new('SparseAuth');m.from_pydata(verts,[],faces);m.update()
a=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT');a.data.foreach_set('color',np.asarray(colors,np.float32).ravel());m.color_attributes.active_color=a;m.color_attributes.render_color_index=0
for key,vals in [('UVMap',uv),('GroupPhase',phase)]:
 layer=m.uv_layers.new(name=key);layer.data.foreach_set('uv',np.asarray(vals,np.float32)[np.array([q.vertex_index for q in m.loops])].ravel())
o=bpy.data.objects.new('SparseAuth',m);bpy.context.scene.collection.objects.link(o);o.select_set(True);m.calc_loop_triangles()
bpy.ops.export_scene.gltf(filepath=str(root/'sparse.glb'),export_format='GLB',use_selection=True,export_animations=False)
(root/'sparse.json').write_text(json.dumps({'species':species,'original_leaf_records':len(md['authored']),'approximation':'group-count area compensation around retained leaf centers (scale capped at 2.05)','selected_records':len(selected),'groups':len(groups),'triangles':len(m.loop_triangles),'selected_ids':selected},indent=2))
print('SPARSE',species,len(selected),len(m.loop_triangles),flush=True)
