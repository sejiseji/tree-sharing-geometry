extends "res://PatchLab.gd"

const ENTER=[INF,650.,250.,95.]
const RETAIN=[INF,750.,300.,115.]
var modes=["FullAuth","FarAuth","PatchAuth","SparseAuth"]
var out:String
var job:String
var plan:Array
var cert:Dictionary={}
var context:String
var radius:float
var center:Vector3
var triangle_cost:Array=[]
var previous:int=0
var pending:int=-1
var pending_count:int=0
var cooldown:int=0
var selected_rows:Array=[]

func _ready():
 super._ready()
 var args=OS.get_cmdline_user_args()
 job=args[2];out=args[3].path_join(species);DirAccess.make_dir_recursive_absolute(out)
 plan=JSON.parse_string(FileAccess.get_file_as_string(args[3].path_join("plan.json")))
 var sp=root.path_join(species)
 var doc=GLTFDocument.new();var state=GLTFState.new()
 assert(doc.append_from_file(sp.path_join("sparse.glb"),state)==OK)
 var scene=doc.generate_scene(state)
 meshes["SparseAuth"]=(scene.find_child("SparseAuth",true,false) as MeshInstance3D).mesh
 scene.free()
 mats["sparse"]=create_mat("res://Direct.gdshader")
 mats["sparse"].set_shader_parameter("group_motion",0.)
 mats["sparse"].set_shader_parameter("leaf_detail",0.)
 # Bounds include all four actual representation meshes, plus shader displacement.
 var box:AABB=meshes["Wood"].get_aabb()
 for k in ["FullAuth","FarAuth","CombinedAuth","PatchCutAuth","SparseAuth"]:
  if meshes.has(k):box=box.merge(meshes[k].get_aabb())
 center=box.get_center();radius=box.size.length()/2.+.75
 triangle_cost=[triangles(meshes["FullAuth"]),triangles(meshes["FarAuth"]),triangles(meshes["CombinedAuth"])+(triangles(meshes["PatchCutAuth"]) if meshes.has("PatchCutAuth") else 0),triangles(meshes["SparseAuth"])]
 # Certificate scope: exact input plan, scene, species assets, shaders, viewport and renderer.
 var hashes=[species,RenderingServer.get_current_rendering_method(),str(get_viewport().get_visible_rect().size),str(sun.shadow_enabled)]
 for f in ["catalog.glb","patch.glb","sparse.glb","atlas-Auth.png","atlas-Base.png","build.json"]:
  hashes.append(FileAccess.get_sha256(sp.path_join(f)))
 for f in ["res://FourStage.gd","res://PatchLab.gd","res://Lab.gd","res://Direct.gdshader","res://Cut.gdshader","res://project.godot"]:
  hashes.append(FileAccess.get_sha256(f))
 context=JSON.stringify(hashes).sha256_text()
 if job=="runtime":
  cert=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("cert.json")))
  assert(cert.context==context)

func triangles(m:Mesh)->int:
 var n=0
 for i in m.get_surface_count():
  var a=m.surface_get_arrays(i)
  n+=int((a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX]!=null and not a[Mesh.ARRAY_INDEX].is_empty() else a[Mesh.ARRAY_VERTEX].size())/3)
 return n

func draw_mode(n:int):
 if n==3:
  for t in trees:
   t.wood.visible=true
   t.solid.mesh=meshes["SparseAuth"];t.solid.material_override=mats["sparse"];t.solid.visible=true
   t.cut.visible=false
 else:
  for t in trees:t.solid.material_override=mats["direct"]
  mode(modes[n])

func observation(p:Dictionary):
 camera(float(p.d),float(p.az),float(p.tilt))
 cam.fov=float(p.fov)
 set_time(float(p.t))
 sun.shadow_enabled=bool(p.shadow)

func key(p:Dictionary)->String:
 # Canonical finite input key. Actual matrices are deterministically constructed from these.
 return JSON.stringify([p.d,p.az,p.tilt,p.fov,p.t,p.shadow,p.pass,p.variant])

func projected()->float:
 var c=cam.to_local(center)
 var z=-c.z
 var zmin=z-radius
 if zmin<=cam.near:return INF
 var viewport=get_viewport().get_visible_rect().size
 var f=viewport.y/(2.*tan(deg_to_rad(cam.fov)/2.))
 var m=max(abs(c.x),abs(c.y))+radius
 return f*2.*radius*(1./zmin+m/(zmin*zmin))

func choose(p:Dictionary,u:float)->Dictionary:
 cooldown=maxi(0,cooldown-1)
 if not is_finite(u) or u<0. or bool(p.shadow) or p.pass!="main" or p.variant!="Auth":
  pending=-1;pending_count=0
  if previous>0:cooldown=4
  return {"level":0,"reason":"unsupported"}
 var k=key(p)
 if not cert.rows.has(k):
  pending=-1;pending_count=0
  if previous>0:cooldown=4
  return {"level":0,"reason":"uncertified observation"}
 var row=cert.rows[k]
 var best=0
 var previous_safe=bool(row.ok[previous]) and (previous==0 or u<=RETAIN[previous])
 for n in range(1,4):
  if not bool(row.ok[n]):continue
  var limit=RETAIN[n] if n<=previous else ENTER[n]
  if u>limit:continue
  if triangle_cost[n]>=triangle_cost[best]:continue
  if previous_safe and n>previous and not bool(row.transition[previous][n]):continue
  best=n
 # Coarsening is delayed only while the retained mode is safe at the current observation.
 if best>previous and previous_safe:
  pending_count=pending_count+1 if pending==best else 1
  pending=best
  if pending_count<2 or cooldown>0:
   return {"level":previous,"reason":"safe dwell"}
  pending=-1;pending_count=0
 else:
  pending=-1;pending_count=0
 if best<previous:cooldown=4
 return {"level":best,"reason":"certified" if best>0 else "direct fallback"}

func capture_png(name:String):
 await warm(2)
 assert(get_viewport().get_texture().get_image().save_png(out.path_join(name))==OK)

func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 var f=FileAccess.open(out.path_join("metadata.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"context":context,"triangles":triangle_cost,"radius":radius,"center":[center.x,center.y,center.z],"renderer":RenderingServer.get_current_rendering_method()}));f.close()
 if job=="calibrate":
  for i in plan.size():
   var p=plan[i];observation(p)
   if not bool(p.certify):continue
   for n in range(4):
    draw_mode(n);await capture_png("c-%03d-%d.png"%[i,n])
   mode("WoodBase");await capture_png("c-%03d-w.png"%i)
   print("CAL ",species," ",i,"/",plan.size()," ",projected())
 else:
  for i in plan.size():
   var p=plan[i];observation(p)
   var u=projected();var dec=choose(p,u);var n=int(dec.level)
   draw_mode(n);await capture_png("r-%03d.png"%i)
   if not bool(p.certify):
    draw_mode(0);await capture_png("unknown-%03d.png"%i)
   var row={"index":i,"key":key(p),"level":n,"previous":previous,"reason":dec.reason,"projected":u if is_finite(u) else -1.,"wind":time_v,"t":p.t,"triangles":triangle_cost[n]}
   selected_rows.append(row);previous=n
   print("SWITCH ",species," ",row)
  var rf=FileAccess.open(out.path_join("runtime.json"),FileAccess.WRITE);rf.store_string(JSON.stringify(selected_rows));rf.close()
  # Fixed scene performance, independent of offline certificates.
  for i in range(16):
   trees[i].node.visible=true;trees[i].node.position=Vector3((i%4-1.5)*5.5,0,(int(i/4)-1.5)*5.5)
  var rows=[]
  for distance in [65.,250.]:
   for rep in range(2):
    var order=[0,1,2,3] if rep==0 else [3,2,1,0]
    for n in order:
     draw_mode(n);camera(distance,.12,.08);sun.shadow_enabled=false;set_time(.42);advancing=true
     await warm(8)
     var g=[];var cpu=[];var wall=[];var prev=Time.get_ticks_usec();var vp=get_viewport().get_viewport_rid()
     for j in range(20):
      await RenderingServer.frame_post_draw
      var now=Time.get_ticks_usec();wall.append((now-prev)/1000.);prev=now
      g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp));cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
     advancing=false
     rows.append({"distance":distance,"repeat":rep,"level":n,"gpu_ms":quant(g,.5),"cpu_ms":quant(cpu,.5),"wall_ms":quant(wall,.5),"triangles":RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)})
  var bf=FileAccess.open(out.path_join("benchmark.json"),FileAccess.WRITE);bf.store_string(JSON.stringify(rows));bf.close()
 print("PASS ",job," ",species)
 get_tree().quit()
