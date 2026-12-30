extends "res://Lab.gd"
func merge(a:ArrayMesh,b:ArrayMesh)->ArrayMesh:
 assert(a.get_surface_count()==1 and b.get_surface_count()==1)
 var aa=a.surface_get_arrays(0);var bb=b.surface_get_arrays(0)
 var offset=aa[Mesh.ARRAY_VERTEX].size()
 for i in range(Mesh.ARRAY_MAX):
  if aa[i]==null and bb[i]==null:continue
  assert(aa[i]!=null and bb[i]!=null, "attribute mismatch "+str(i))
  if i==Mesh.ARRAY_INDEX:
   var idx=bb[i].duplicate()
   for j in range(idx.size()):idx[j]+=offset
   aa[i].append_array(idx)
  else:aa[i].append_array(bb[i])
 var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,aa)
 return m
func _ready():
 super._ready()
 var folder=root.path_join(species)
 results=folder.path_join("patch-native");DirAccess.make_dir_recursive_absolute(results)
 var doc=GLTFDocument.new();var state=GLTFState.new()
 assert(doc.append_from_file(folder.path_join("patch.glb"),state)==OK)
 var scene=doc.generate_scene(state)
 for v in ["Base","Auth"]:
  for key in ["PatchSolid","PatchCut"]:
   var n=scene.find_child(key+v,true,false) as MeshInstance3D
   if n!=null:meshes[key+v]=n.mesh
  meshes["Combined"+v]=merge(meshes["Solid"+v],meshes["PatchSolid"+v]) if meshes.has("PatchSolid"+v) else meshes["Solid"+v]
 scene.free()
func mode(n:String):
 if not n.begins_with("Patch"):
  super.mode(n);return
 var v="Auth" if n.ends_with("Auth") else "Base"
 for t in trees:
  t.wood.visible=true
  t.solid.visible=true;t.solid.mesh=meshes["Combined"+v]
  t.cut.visible=meshes.has("PatchCut"+v)
  if t.cut.visible:t.cut.mesh=meshes["PatchCut"+v];t.cut.material_override=mats["cut"+v]
func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 for dist in [28.,65.]:
  for view in range(3):
   var az=.28+float(view)*2.094;var tilt=[-.06,.09,.18][view]
   for phase in [0.,2.1]:
    for n in ["PatchBase","PatchAuth"]:
     await capture(dist,az,tilt,phase,n,view)
 # Same fixed camera, same world position and exactly matched wind phases for all modes.
 var folder=results.path_join("motion");DirAccess.make_dir_recursive_absolute(folder)
 camera(27.,.28,-.06)
 for i in range(40):
  set_time(i/20.)
  for n in ["FullAuth","FarAuth","MixedAuth","PatchAuth","WoodBase"]:
   mode(n);await warm(1)
   assert(get_viewport().get_texture().get_image().save_png(folder.path_join("%s_%04d.png"%[n,i]))==OK)
 for i in range(16):
  trees[i].node.visible=true;trees[i].node.position=Vector3((i%4-1.5)*5.5,0,(int(i/4)-1.5)*5.5)
 var modes=["FarBase","MixedBase","PatchBase","FarAuth","MixedAuth","PatchAuth","BlendAuth"]
 for shadow in [false,true]:
  for repeat in range(2):
   var seq=modes.duplicate()
   if repeat==1:seq.reverse()
   for n in seq:await bench(n,shadow,repeat)
 var f=FileAccess.open(results.path_join("metrics.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"species":species,"renderer":RenderingServer.get_current_rendering_method(),"benchmarks":metrics,"motion_frames":40,"fps":20}, "  "));f.close()
 print("PASS patch ",species)
 get_tree().quit()
