extends Node3D
const NEAR=0
const MID=1
const FAR=2
var camera:Camera3D
var ground:MeshInstance3D
var scene_root:Node3D
var cached:Dictionary={}
var trees:Array=[]
var wind:ShaderMaterial
var wind_clock:float=0.0
var wind_enabled=true
var auto_lod=false
var roots_visible=true
var last_select_us:int=0
var orbit:float=0.0
var distance:float=21.0
var title:Label
var test_mode=false
var asset_root:String
var out_dir:String
var current_revision:String=""
var manifest:Dictionary={}
var current_stage:String=""
func _ready():
 var args=OS.get_cmdline_user_args()
 test_mode="--test" in args
 asset_root=ProjectSettings.globalize_path("res://../assets")
 manifest=JSON.parse_string(FileAccess.get_file_as_string(asset_root.path_join("manifest.json")))
 if test_mode:out_dir=args[args.find("--test")+1];DirAccess.make_dir_recursive_absolute(out_dir)
 var env=WorldEnvironment.new();env.environment=Environment.new();env.environment.background_mode=Environment.BG_COLOR
 env.environment.background_color=Color("#e8e5dc");env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color("#d7e4eb");env.environment.ambient_light_energy=.56;add_child(env)
 var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-48,-38,0);sun.light_energy=1.15;sun.shadow_enabled=false;add_child(sun)
 wind=ShaderMaterial.new();wind.shader=load("res://Wind.gdshader")
 ground=MeshInstance3D.new();var pm=PlaneMesh.new();pm.size=Vector2(2000,2000);ground.mesh=pm
 var gm=StandardMaterial3D.new();gm.albedo_color=Color("#c6b69f");gm.roughness=.95;ground.material_override=gm;add_child(ground)
 camera=Camera3D.new();camera.near=.1;camera.far=1600;camera.keep_aspect=Camera3D.KEEP_HEIGHT;camera.fov=45;add_child(camera);camera.current=true
 scene_root=Node3D.new();add_child(scene_root)
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED);Engine.max_fps=0
 RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
 set_roots(true)
 if test_mode:call_deferred("run_cert_test" if "--certificate" in args else "run_test")
 else:
  make_ui()
  set_stage("stress-317")
  force_near()
  frame_camera()
func make_ui():
 var layer=CanvasLayer.new();add_child(layer)
 var bar=VBoxContainer.new();bar.position=Vector2(12,12);layer.add_child(bar)
 title=Label.new();title.text="TSG research lab";bar.add_child(title)
 var row=HBoxContainer.new();bar.add_child(row)
 for stage in ["stress-96","stress-205","stress-235","stress-317"]:
  if not FileAccess.file_exists(asset_root.path_join(stage+".glb")):continue
  var b=Button.new();b.text=stage;b.pressed.connect(func():set_stage(stage);frame_camera());row.add_child(b)
 var r=HBoxContainer.new();bar.add_child(r)
 for action in ["Roots","Wind","Near","Far","Zoom"]:
  var b=Button.new();b.text=action;r.add_child(b);b.pressed.connect(func():button(action))
func button(action:String):
 if action=="Roots":set_roots(not roots_visible)
 elif action=="Wind":wind_enabled=not wind_enabled
 elif action=="Near":distance=21.;camera.fov=45.;frame_camera()
 elif action=="Far":distance=500.;camera.fov=45.;frame_camera()
 elif action=="Zoom":camera.fov=5.;frame_camera()
func _unhandled_input(event):
 if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_RIGHT:
  orbit-=event.relative.x*.006;frame_camera()
 if event is InputEventMouseButton and event.pressed:
  if event.button_index==MOUSE_BUTTON_WHEEL_UP:distance=max(8.,distance*.9);frame_camera()
  elif event.button_index==MOUSE_BUTTON_WHEEL_DOWN:distance=min(800.,distance*1.1);frame_camera()
func frame_camera():
 camera.position=Vector3(sin(orbit)*distance,4.6,cos(orbit)*distance)
 camera.look_at(Vector3(0,5.8,0))
func set_roots(show:bool):
 roots_visible=show;ground.position.y=-2.3 if show else .012
 for t in trees:
  if t["root"]!=null:t["root"].visible=show
func load_catalog(st:String)->Dictionary:
 var file=asset_root.path_join(st+".glb")
 if not manifest.has(st) or FileAccess.get_sha256(file)!=manifest[st]["sha256"]:return {}
 var doc=GLTFDocument.new();var state=GLTFState.new()
 if doc.append_from_file(file,state)!=OK:return {}
 var asset=doc.generate_scene(state);if asset==null:return {}
 var dict={}
 for i in range(3):
  var wood=asset.find_child("T"+str(i)+"_Wood",true,false) as MeshInstance3D
  if wood==null:continue
  var e={"origin":wood.position,"Wood":wood.mesh}
  for label in ["Near","Mid","Far","Root"]:
   var n=asset.find_child("T"+str(i)+"_"+label,true,false) as MeshInstance3D
   e[label]=n.mesh if n!=null else null
  dict[i]=e
 asset.free()
 return dict
func set_stage(st:String)->bool:
 var t=Time.get_ticks_usec()
 var new=load_catalog(st)
 if new.is_empty():push_error("Cannot load "+st);return false
 for ch in scene_root.get_children():scene_root.remove_child(ch);ch.queue_free()
 cached=new;trees.clear();current_revision=manifest[st]["geometry_revision"];current_stage=st
 instantiate_forest(Vector3.ZERO)
 set_roots(roots_visible)
 if title!=null:title.text=st+" / "+str(trees.size())+" trees"
 print("loaded ",st," us ",Time.get_ticks_usec()-t)
 return true
func mesh_node(parent:Node3D,m:Mesh)->MeshInstance3D:
 if m==null:return null
 var n=MeshInstance3D.new();n.mesh=m;n.material_override=wind;parent.add_child(n)
 return n
func instantiate_forest(offset:Vector3):
 for i in cached:
  var e=cached[i];var troot=Node3D.new();troot.position=offset+e["origin"];scene_root.add_child(troot)
  var w=mesh_node(troot,e["Wood"]);var l=mesh_node(troot,e["Near"]);var r=mesh_node(troot,e["Root"])
  if r!=null:r.visible=roots_visible;r.material_override=null
  var center=Vector3.ZERO;var radius=0.0
  if l!=null:var a=l.mesh.get_aabb();center=a.get_center();radius=a.size.length()/2.+.30
  trees.append({"root_node":troot,"wood":w,"leaves":l,"root":r,"variants":[e["Near"],e["Mid"],e["Far"]],"center":center,"radius":radius,"level":NEAR,"detail":1.0})
func godot_position(mm:Array)->Vector3:
 return Vector3(mm[0],mm[2],-mm[1])*.001
func set_forest_dynamic(tick:int)->int:
 assert(set_stage("coupled-dry-226"))
 var d=JSON.parse_string(FileAccess.get_file_as_string(asset_root.path_join("forest-timeline.json")))
 var current=d["ticks"][tick]
 var active:Array[int]=[]
 for j in current["active_trees"]:active.append(int(j))
 for i in range(trees.size()):trees[i]["root_node"].visible=active.has(i)
 var count=0
 var dm=StandardMaterial3D.new();dm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;dm.albedo_color=Color("#d66e2b")
 for bud in d["buds"]:
  if not active.has(int(bud["tree"])):continue
  for seg in bud["segments"]:
   if int(seg["tick"])>tick:continue
   var a=godot_position(seg["start_mm"]);var b=godot_position(seg["end_mm"]);var delta=b-a
   if delta.length()<.0001:continue
   var c=MeshInstance3D.new();var m=CylinderMesh.new();m.height=delta.length();m.top_radius=.014;m.bottom_radius=.014;m.radial_segments=6;c.mesh=m;c.material_override=dm
   scene_root.add_child(c);c.position=(a+b)*.5
   var y=delta.normalized();var x=y.cross(Vector3.FORWARD)
   if x.length()<.1:x=y.cross(Vector3.RIGHT)
   x=x.normalized();c.basis=Basis(x,y,x.cross(y).normalized())
   count+=1
 if title!=null:title.text="Forest "+str(tick)+" / diagnostic segments "+str(count)
 return count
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
func force_near():
 for t in trees:
  if t["leaves"]!=null:t["leaves"].mesh=t["variants"][NEAR];t["level"]=NEAR
  if t["wood"]!=null:t["wood"].set_instance_shader_parameter("wind_detail",1.0)
  if t["leaves"]!=null:t["leaves"].set_instance_shader_parameter("wind_detail",1.0)
  t["detail"]=1.0
func _process(dt):
 if wind==null:return
 if wind_enabled:wind_clock+=dt
 wind.set_shader_parameter("wind_clock",wind_clock)
 last_select_us=0
func levels()->Array:
 var c=[0,0,0]
 for t in trees:
  if t["leaves"]!=null:c[t["level"]]+=1
 return c
func frame_wait(n:int):
 for i in range(n):await RenderingServer.frame_post_draw
func capture(label:String):
 await frame_wait(5)
 get_viewport().get_texture().get_image().save_png(out_dir.path_join(label+".png"))
func q(v:Array,p:float)->float:
 v.sort();return v[int((v.size()-1)*p)]
func probe(adaptive:bool)->Dictionary:
 auto_lod=adaptive;force_near()
 await frame_wait(20)
 var gpu:Array=[];var wall:Array=[];var cpu:Array=[];var selects:Array=[]
 var rid=get_viewport().get_viewport_rid();var prev=Time.get_ticks_usec()
 for i in range(48):
  await RenderingServer.frame_post_draw
  var curr=Time.get_ticks_usec();wall.append((curr-prev)/1000.);prev=curr
  gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
  cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(rid))
  selects.append(last_select_us if adaptive else 0)
 return {"adaptive":adaptive,"levels":levels(),"gpu_median_ms":q(gpu,.5),"gpu_p95_ms":q(gpu,.95),"wall_median_ms":q(wall,.5),"wall_p95_ms":q(wall,.95),"render_cpu_median_ms":q(cpu,.5),"select_median_us":q(selects,.5),"triangles":RenderingServer.viewport_get_render_info(rid,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)}
func force_level(level:int,revision:String)->bool:
 if revision!=current_revision:
  force_near()
  return false
 for t in trees:
  if t["leaves"]!=null:
   var m=t["variants"][level]
   t["leaves"].mesh=m if m!=null else t["variants"][0]
   t["level"]=level if m!=null else 0
   t["leaves"].set_instance_shader_parameter("wind_detail",1.0)
  if t["wood"]!=null:t["wood"].set_instance_shader_parameter("wind_detail",1.0)
 return true

func measure_level(level:int)->Dictionary:
 assert(force_level(level,current_revision))
 await frame_wait(10)
 var g:Array=[];var wall:Array=[];var c:Array=[];var rid=get_viewport().get_viewport_rid();var prev=Time.get_ticks_usec()
 for i in range(36):
  await RenderingServer.frame_post_draw
  var curr=Time.get_ticks_usec();wall.append((curr-prev)/1000.);prev=curr
  g.append(RenderingServer.viewport_get_measured_render_time_gpu(rid));c.append(RenderingServer.viewport_get_measured_render_time_cpu(rid))
 return {"mode":level,"gpu_median_ms":q(g,.5),"gpu_p95_ms":q(g,.95),"wall_median_ms":q(wall,.5),"render_cpu_median_ms":q(c,.5),"triangles":RenderingServer.viewport_get_render_info(rid,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)}

func run_test():
 auto_lod=false;wind_enabled=false;wind_clock=1.25;set_roots(false)
 var report={"stages":[],"benchmark":[]}
 var previous=""
 for st in ["stress-96","stress-205","stress-235","stress-317"]:
  assert(set_stage(st));assert(trees.size()==3)
  if previous!="":assert(not force_level(2,previous));assert(levels()==[3,0,0])
  previous=current_revision
  var positions=[]
  for t in trees:positions.append(str(t["root_node"].position))
  var r={"stage":st,"revision":current_revision,"positions":positions,"captures":[]}
  for dist in [24.,80.,160.]:
   distance=dist;camera.fov=45.;frame_camera()
   for mode in [0,1,2]:
    assert(force_level(mode,current_revision));var label=st+"-d"+str(int(dist))+"-m"+str(mode)
    await capture(label);r["captures"].append(label)
  report["stages"].append(r);print("completed ",st)
 assert(set_stage("stress-317"))
 for iz in range(2):
  for ix in range(2):
   if ix==0 and iz==0:continue
   instantiate_forest(Vector3(ix*19,0,-iz*16))
 set_roots(false);camera.position=Vector3(9.5,5.8,105.);camera.look_at(Vector3(9.5,5.8,-8.));camera.fov=45.
 for mode in [0,1,2]:
  assert(force_level(mode,current_revision));await capture("forest-m"+str(mode))
 for mode in [0,1,2,2,1,0]:
  var r=await measure_level(mode);report["benchmark"].append(r);print(r)
 report["forest_count"]=trees.size()
 report["wind_phase"]=wind_clock
 report["revision_guard"]=true
 report["scope"]="fixed views, phase 1.25, freshly generated meshes; no free-view guarantee"
 var file=FileAccess.open(out_dir.path_join("metrics.json"),FileAccess.WRITE);file.store_string(JSON.stringify(report,"  "));file.close()
 print("PASS new individual stage integration");get_tree().quit()

# Only exact observed pose, tree placement, phase, revision and viewport are admitted.
# This fixture has fixed lighting/shaders. Arbitrary views or other scene configurations are not certified.
func select_certified(case_id:String,certs:Dictionary)->int:
 force_near()
 if not certs.has(case_id):return 0
 var c=certs[case_id]
 if c["revision"]!=current_revision or c["asset"]!=manifest[current_stage]["sha256"]:return 0
 if wind_clock!=float(c["phase"]) or camera.fov!=float(c["fov"]) or roots_visible:return 0
 if get_viewport().get_visible_rect().size!=Vector2(float(c["viewport"][0]),float(c["viewport"][1])):return 0
 var is_forest=case_id=="forest"
 if is_forest:
  if current_stage!="stress-317" or trees.size()!=12 or camera.position!=Vector3(9.5,5.8,105.):return 0
  var target=Vector3(9.5,5.8,-8.)
  if not (-camera.global_basis.z).is_equal_approx((target-camera.global_position).normalized()):return 0
 else:
  var prefix=current_stage+"-d"
  if not case_id.begins_with(prefix) or trees.size()!=3:return 0
  var distance=float(case_id.trim_prefix(prefix));if camera.position!=Vector3(0,4.6,distance):return 0
  if not (-camera.global_basis.z).is_equal_approx((Vector3(0,5.8,0)-camera.global_position).normalized()):return 0
 var origins=[Vector3(-4.6,0,0.3),Vector3(0,0,-0.4),Vector3(4.7,0,0.4)]
 for i in range(trees.size()):
  var ix=(i/3)%2;var iz=(i/6)
  # Division is intentionally integer via floor, groups instantiated in order.
  var expected=origins[i%3]+(Vector3(floori(i/3.0)%2*19,0,-floori(i/6.0)*16) if is_forest else Vector3.ZERO)
  if not trees[i]["root_node"].position.is_equal_approx(expected):return 0
  if trees[i]["root_node"].basis!=Basis.IDENTITY:return 0
 assert(force_level(int(c["mode"]),current_revision))
 return int(c["mode"])

func run_cert_test():
 auto_lod=false;wind_enabled=false;wind_clock=1.25;set_roots(false)
 var certs=JSON.parse_string(FileAccess.get_file_as_string(asset_root.path_join("certificates.json")))
 var report={"accepted":0,"rejected":0,"negative":[]}
 for st in ["stress-96","stress-205","stress-235","stress-317"]:
  assert(set_stage(st));set_roots(false)
  for dist in [24.,80.,160.]:
   distance=dist;camera.fov=45.;orbit=0.;frame_camera();await frame_wait(3)
   var case_id=st+"-d"+str(int(dist))
   var chosen=select_certified(case_id,certs)
   if certs.has(case_id):
    assert(chosen==int(certs[case_id]["mode"]));report["accepted"]+=1
   else:assert(chosen==0);report["rejected"]+=1
 # Cert currently belongs to stress-317d160. Reject wrong revision and perturbations.
 var valid="stress-317-d160";assert(select_certified(valid,certs)>0)
 wind_clock=1.26;assert(select_certified(valid,certs)==0);report["negative"].append("phase");wind_clock=1.25
 camera.fov=44.;assert(select_certified(valid,certs)==0);report["negative"].append("fov");camera.fov=45.
 camera.position.x=0.1;assert(select_certified(valid,certs)==0);report["negative"].append("pose");frame_camera()
 trees[0]["root_node"].position.x+=0.3;assert(select_certified(valid,certs)==0);report["negative"].append("individual pose")
 assert(set_stage("stress-235"));assert(select_certified(valid,certs)==0);report["negative"].append("stale revision")
 assert(set_stage("stress-317"));set_roots(false)
 for iz in range(2):
  for ix in range(2):
   if ix==0 and iz==0:continue
   instantiate_forest(Vector3(ix*19,0,-iz*16))
 camera.position=Vector3(9.5,5.8,105.);camera.look_at(Vector3(9.5,5.8,-8.));camera.fov=45.;await frame_wait(5)
 assert(select_certified("forest",certs)==1);await capture("certificate-forest");report["forest_mode"]=1
 var file=FileAccess.open(out_dir.path_join("certificate-test.json"),FileAccess.WRITE);file.store_string(JSON.stringify(report,"  "));file.close()
 print("PASS finite certificate",report);get_tree().quit()
