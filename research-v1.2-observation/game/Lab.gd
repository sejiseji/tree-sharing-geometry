extends Node3D
var cam:Camera3D
var sun:DirectionalLight3D
var trees:Array=[]
var meshes:Dictionary={}
var mats:Dictionary={}
var root:String
var species:String
var results:String
var metrics:Array=[]
var height:float=10.
var time_v:float=0.
var advancing:bool=false
func create_mat(shader:String,texture_path:String="",wood:bool=false,cut:bool=false)->ShaderMaterial:
 var m=ShaderMaterial.new()
 m.shader=load(shader)
 m.set_shader_parameter("height",height)
 if wood:
  m.set_shader_parameter("group_motion",0.)
 if wood or cut:
  m.set_shader_parameter("leaf_detail",0.)
 if not texture_path.is_empty():
  var im=Image.load_from_file(texture_path)
  assert(im!=null and not im.is_empty())
  im.generate_mipmaps()
  m.set_shader_parameter("mask_atlas",ImageTexture.create_from_image(im))
 return m
func _ready():
 var args=OS.get_cmdline_user_args()
 root=args[0]
 species=args[1]
 var folder=root.path_join(species)
 results=folder.path_join("native")
 DirAccess.make_dir_recursive_absolute(results)
 var meta=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("build.json")))
 height=float(meta.height)
 var doc=GLTFDocument.new();var state=GLTFState.new()
 assert(doc.append_from_file(folder.path_join("catalog.glb"),state)==OK)
 var scene=doc.generate_scene(state)
 assert(scene!=null)
 for label in ["Wood","FullBase","FarBase","SolidBase","CutBase","CoreOnlyBase","CoreMixBase","FullAuth","FarAuth","SolidAuth","CutAuth","CoreOnlyAuth","CoreMixAuth"]:
  var n=scene.find_child(label,true,false) as MeshInstance3D
  if n!=null:meshes[label]=n.mesh
 assert(meshes.has("Wood") and meshes.has("FullBase") and meshes.has("FullAuth"))
 scene.free()
 mats["wood"]=create_mat("res://Direct.gdshader","",true)
 mats["direct"]=create_mat("res://Direct.gdshader")
 for label in ["Base","Auth"]:
  mats["cut"+label]=create_mat("res://Cut.gdshader",folder.path_join("atlas-"+label+".png"),false,true)
  mats["blend"+label]=create_mat("res://Blend.gdshader",folder.path_join("atlas-"+label+".png"),false,true)
 var env=WorldEnvironment.new();env.environment=Environment.new()
 env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color("#a3c4e8")
 env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color("#d7e4eb");env.environment.ambient_light_energy=.75;add_child(env)
 sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-48,-38,0);sun.light_energy=1.2;sun.shadow_enabled=false;add_child(sun)
 cam=Camera3D.new();cam.near=.1;cam.far=500;cam.current=true;add_child(cam)
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED);Engine.max_fps=0
 RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
 for i in range(16):
  var t=Node3D.new();add_child(t)
  var w=MeshInstance3D.new();w.mesh=meshes["Wood"];w.material_override=mats["wood"];t.add_child(w)
  var a=MeshInstance3D.new();a.material_override=mats["direct"];t.add_child(a)
  var b=MeshInstance3D.new();t.add_child(b)
  trees.append({"node":t,"wood":w,"solid":a,"cut":b})
 call_deferred("run")
func set_time(v:float):
 time_v=v
 for m in mats.values():m.set_shader_parameter("wind_clock",v)
func _process(dt):
 if advancing:set_time(time_v+dt)
func camera(dist:float,az:float,tilt:float=0.):
 cam.fov=45.
 var target=Vector3(0,height*.50,0);cam.position=target+Vector3(sin(az)*dist,dist*tilt,cos(az)*dist);cam.look_at(target)
func mode(n:String):
 var variant="Auth" if n.ends_with("Auth") else "Base"
 var method=n.trim_suffix(variant)
 for t in trees:
  t.wood.visible=true
  var a=t.solid as MeshInstance3D;var b=t.cut as MeshInstance3D
  a.visible=false;b.visible=false
  if method=="Wood":continue
  if method=="CoreOnly":t.wood.visible=false
  var k=("Solid" if method in ["Mixed","Blend"] else method)+variant
  if meshes.has(k):
   a.mesh=meshes[k];a.visible=true
  if method in ["Mixed","Blend"] and meshes.has("Cut"+variant):
   b.mesh=meshes["Cut"+variant];b.material_override=mats[("cut" if method=="Mixed" else "blend")+variant];b.visible=true
func warm(n:int):
 for k in range(n):await RenderingServer.frame_post_draw
func quant(a:Array,p:float)->float:
 a.sort();return float(a[int((a.size()-1)*p)])
func capture(dist:float,az:float,tilt:float,phase:float,n:String,v:int):
 mode(n);camera(dist,az,tilt);set_time(phase);await warm(2)
 var file="%d-%d-%d-%s.png"%[int(dist),v,int(phase*10),n]
 assert(get_viewport().get_texture().get_image().save_png(results.path_join(file))==OK)
func bench(n:String,shadow:bool,repeat:int):
 sun.shadow_enabled=shadow;mode(n);camera(65.,.12,.08);set_time(.42);advancing=true
 await warm(12)
 var g:Array=[];var cpu:Array=[];var wall:Array=[];var prev=Time.get_ticks_usec();var vp=get_viewport().get_viewport_rid()
 for i in range(30):
  await RenderingServer.frame_post_draw
  var now=Time.get_ticks_usec();wall.append((now-prev)/1000.);prev=now
  g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp));cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
 advancing=false
 var d={"mode":n,"shadow":shadow,"repeat":repeat,"gpu_ms":quant(g,.5),"gpu_p95":quant(g,.95),"frame_ms":quant(wall,.5),"cpu_ms":quant(cpu,.5),"triangles":RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),"draws":RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)}
 metrics.append(d);print(species," ",d)
func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 for dist in [28.,65.]:
  for view in range(3):
   var az=.28+float(view)*2.094;var tilt=[-.06,.09,.18][view]
   for phase in [0.,2.1]:
    for n in ["WoodBase","FullBase","FullAuth","FarBase","FarAuth","MixedBase","MixedAuth","CoreMixAuth","CoreOnlyBase","CoreOnlyAuth"]:
     await capture(dist,az,tilt,phase,n,view)
 for i in range(16):
  trees[i].node.visible=true;trees[i].node.position=Vector3((i%4-1.5)*5.5,0,(int(i/4)-1.5)*5.5)
 var modes=["FullBase","FarBase","MixedBase","FullAuth","FarAuth","CoreMixAuth","MixedAuth","BlendAuth"]
 for shadow in [false,true]:
  for repeat in range(2):
   var seq=modes.duplicate()
   if repeat==1:seq.reverse()
   for n in seq:await bench(n,shadow,repeat)
 # Continuous 2-second side-by-side matched wind phase on 3 trees (full, far, mixed),
 # all export prior to any published/default change.
 sun.shadow_enabled=false;advancing=false
 for i in range(16):
  trees[i].node.visible=i<3
  if i<3:trees[i].node.position=Vector3((i-1)*height*.90,0,0)
 var md=["FullAuth","FarAuth","MixedAuth"]
 for i in range(3):
  var t=trees[i];var a=t.solid as MeshInstance3D;var b=t.cut as MeshInstance3D
  a.mesh=meshes[("Solid" if i==2 else md[i].trim_suffix("Auth"))+"Auth"];a.visible=true;t.wood.visible=true
  b.visible=false
  if i==2 and meshes.has("CutAuth"):b.mesh=meshes["CutAuth"];b.material_override=mats["cutAuth"];b.visible=true
 cam.fov=58.;camera(height*2.45,.0,-.025);cam.fov=66.
 var folder=results.path_join("motion");DirAccess.make_dir_recursive_absolute(folder)
 for i in range(40):
  set_time(i/20.);await warm(1)
  assert(get_viewport().get_texture().get_image().save_png(folder.path_join("frame_%04d.png"%i))==OK)
 var f=FileAccess.open(results.path_join("metrics.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"species":species,"renderer":RenderingServer.get_current_rendering_method(),"benchmarks":metrics,"motion_frames":40,"fps":20}, "  "));f.close()
 print("PASS ",species)
 get_tree().quit()
