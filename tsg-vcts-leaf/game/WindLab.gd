extends Node3D
const NEAR=0
const MID=1
const FAR=2
var meshes:Array[Mesh]=[]
var bark:Mesh
var wood_instances:Array[MeshInstance3D]=[]
var details:Array[float]=[]
var wind:ShaderMaterial
var wind_clock:float=0.0
var camera:Camera3D
var leaves:Array[MeshInstance3D]=[]
var states:Array[int]=[]
var trees:Array[Node3D]=[]
var adaptive:=false
var radius:float
var center:Vector3
var diameter:float
var last_select_us:int=0
var out_dir:String
func _ready():
 var args=OS.get_cmdline_user_args()
 out_dir=args[0]
 DirAccess.make_dir_recursive_absolute(out_dir)
 var document=GLTFDocument.new()
 var state=GLTFState.new()
 var err=document.append_from_file(args[1],state)
 if err!=OK:
  push_error("GLB loader failed");get_tree().quit(2);return
 var gltf=document.generate_scene(state)
 if gltf==null:
  get_tree().quit(2);return
 for label in ["LeafNear","LeafMid","LeafFar"]:
  var n=gltf.find_child(label,true,false) as MeshInstance3D
  assert(n!=null and n.mesh!=null)
  meshes.append(n.mesh)
 var tree_bark=gltf.find_child("Wood",true,false) as MeshInstance3D
 bark=tree_bark.mesh
 gltf.free()
 wind=ShaderMaterial.new();wind.shader=load("res://Wind.gdshader")
 var box=meshes[0].get_aabb()
 center=box.get_center();radius=box.size.length()/2.0+0.30
 diameter=float(args[2])*1.25
 var env=WorldEnvironment.new()
 env.environment=Environment.new()
 env.environment.background_mode=Environment.BG_COLOR
 env.environment.background_color=Color("#e8e5dc")
 env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 env.environment.ambient_light_color=Color("#d7e4eb")
 env.environment.ambient_light_energy=.56
 add_child(env)
 var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-48,-38,0);sun.light_energy=1.2;sun.shadow_enabled=false;add_child(sun)
 camera=Camera3D.new();camera.near=.1;camera.far=1200;camera.keep_aspect=Camera3D.KEEP_HEIGHT
 add_child(camera);camera.current=true
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
 Engine.max_fps=0
 RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
 for row in range(4):
  for col in range(4):
   var tree=Node3D.new()
   tree.position=Vector3((col-1.5)*10.0,0.0,(row-1.5)*10.0)
   add_child(tree);trees.append(tree)
   var w=MeshInstance3D.new();w.mesh=bark;w.material_override=wind;tree.add_child(w);wood_instances.append(w)
   var l=MeshInstance3D.new();l.mesh=meshes[0];l.material_override=wind;tree.add_child(l);leaves.append(l);states.append(NEAR);details.append(1.0)
 print("start", " tree radius ",radius," leaf diameter ",diameter, " renderer ",RenderingServer.get_current_rendering_method())
 call_deferred("run")
func choose(prev:int,u:float)->int:
 if not is_finite(u) or u<0.0:return NEAR
 if prev==NEAR:
  if u<=1.7:return FAR
  return MID if u<=6.0 else NEAR
 if prev==MID:
  if u>8.0:return NEAR
  return FAR if u<=1.7 else MID
 if u>8.0:return NEAR
 return MID if u>2.5 else FAR
func _process(dt):
 wind_clock+=dt
 if wind!=null:wind.set_shader_parameter("wind_clock",wind_clock)
 if not adaptive or meshes.is_empty():return
 var start=Time.get_ticks_usec()
 var f=get_viewport().get_visible_rect().size.y/(2.0*tan(deg_to_rad(camera.fov)/2.0))
 var inv=camera.global_transform.affine_inverse()
 for i in range(trees.size()):
  var q=inv*(trees[i].global_transform*center);var z=-q.z-radius
  var u=INF
  if z>camera.near:
   u=f*diameter*(1.0/z+(maxf(absf(q.x),absf(q.y))+radius)/(z*z))
  var next=choose(states[i],u)
  var wt=smoothstep(2.5,8.0,u) if is_finite(u) else 1.0
  if absf(wt-details[i])>.001:
   wood_instances[i].set_instance_shader_parameter("wind_detail",wt)
   leaves[i].set_instance_shader_parameter("wind_detail",wt)
   details[i]=wt
  if next!=states[i]:
   leaves[i].mesh=meshes[next];states[i]=next
 last_select_us=Time.get_ticks_usec()-start
func position_camera(dist:float,fov:float):
 camera.fov=fov;camera.position=Vector3(0,4.6,dist);camera.look_at(Vector3(0,4.6,0))
func reset_full():
 adaptive=false
 for i in range(leaves.size()):
  leaves[i].mesh=meshes[NEAR];states[i]=NEAR
  wood_instances[i].set_instance_shader_parameter("wind_detail",1.0);leaves[i].set_instance_shader_parameter("wind_detail",1.0);details[i]=1.0
func count_levels()->Array:
 return [states.count(NEAR),states.count(MID),states.count(FAR)]
func quantile(v:Array,f:float)->float:
 v.sort();return float(v[int((v.size()-1)*f)])
func probe(label:String,use_adaptive:bool)->Dictionary:
 reset_full();adaptive=use_adaptive
 for i in range(18):await RenderingServer.frame_post_draw
 var ts:Array=[];var g:Array=[];var cc:Array=[];var selections:Array=[]
 var vp=get_viewport().get_viewport_rid()
 var prev=Time.get_ticks_usec()
 for i in range(48):
  await RenderingServer.frame_post_draw
  var now=Time.get_ticks_usec()
  ts.append((now-prev)/1000.0);prev=now
  g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
  cc.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
  selections.append(last_select_us if use_adaptive else 0)
 var p={"mode":label,"levels":count_levels(),"wall_median_ms":quantile(ts,.5),"wall_p95_ms":quantile(ts,.95),"gpu_median_ms":quantile(g,.5),"gpu_p95_ms":quantile(g,.95),"render_cpu_median_ms":quantile(cc,.5),"select_median_us":quantile(selections,.5),"triangles":RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)}
 print(p)
 return p
func run():
 # Same scene and camera for all four runs. Static wind off, shadows off.
 position_camera(500.,45.)
 var measure:Array=[]
 for mode in ["full-1","adaptive-1","adaptive-2","full-2"]:
  measure.append(await probe(mode,mode.begins_with("adaptive")))
 # Exercise automatic switching using one tree (not the benchmark copies).
 for i in range(trees.size()):
  trees[i].visible=(i==0)
 trees[0].position=Vector3.ZERO
 var transitions=[]
 for item in [["near",14.,45.],["mid",150.,45.],["far",500.,45.],["zoom",500.,3.5],["return",14.,45.]]:
  adaptive=true
  position_camera(item[1],item[2])
  for i in range(8):await RenderingServer.frame_post_draw
  var level=states[0]
  transitions.append({"label":item[0],"level":level,"near_resource":leaves[0].mesh==meshes[NEAR],"wind_time":wind_clock,"wind_detail":details[0]})
  print("switch",item[0]," ",level)
  get_viewport().get_texture().get_image().save_png(out_dir.path_join(str(item[0])+".png"))
 position_camera(14.,45.)
 for i in range(20):await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png(out_dir.path_join("near_phase_a.png"))
 for i in range(45):await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png(out_dir.path_join("near_phase_b.png"))
 var result={"renderer":RenderingServer.get_current_rendering_method(),"runs":measure,"transitions":transitions}
 var file=FileAccess.open(out_dir.path_join("godot-metrics.json"),FileAccess.WRITE)
 file.store_string(JSON.stringify(result,"  "));file.close()
 if transitions[0]["level"]!=0 or transitions[2]["level"]!=2 or transitions[3]["level"]!=0 or transitions[4]["level"]!=0:
  push_error("transition failed");get_tree().quit(3);return
 get_tree().quit()
