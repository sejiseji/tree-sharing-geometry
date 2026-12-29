extends Node3D
const SIZE=960
const BAKE_SIZE=2880
const FOV=45.0
var distance:float=14.0
var cut:float
var out_dir:String
var camera:Camera3D
var wood:MeshInstance3D
var direct:MeshInstance3D
var front:MeshInstance3D
var rear:MeshInstance3D
var proxy:MeshInstance3D
var material:ShaderMaterial
var proxy_mat:ShaderMaterial
var depth_material:ShaderMaterial
var warp_mat:ShaderMaterial
var capture_texture:ImageTexture
var capture_depth:ImageTexture
var registry:Dictionary
var registry_dir:String
var tree_base:String
var registry_ok:bool=false
var cache_ok:bool=false
var last_key:String="start"
var last_mode:String="direct"
var sub:SubViewport
var subcam:Camera3D
var subwood:MeshInstance3D
var subrear:MeshInstance3D
var objects:Node3D
var bake_key:Transform3D
var scene_revision:int=0
var baked_revision:int=0
var metrics:Dictionary={}
func attach_mesh(parent:Node,mesh:Mesh)->MeshInstance3D:
 var node=MeshInstance3D.new()
 node.mesh=mesh;node.material_override=material;parent.add_child(node)
 return node
func configure_cam(c:Camera3D):
 c.fov=FOV;c.near=.1;c.far=200.;c.keep_aspect=Camera3D.KEEP_HEIGHT
func original_camera():
 camera.position=Vector3(0,4.6,distance);camera.look_at(Vector3(0,4.6,0))
func configure_background():
 var e=WorldEnvironment.new();e.environment=Environment.new()
 e.environment.background_mode=Environment.BG_COLOR;e.environment.background_color=Color("#e8e5dc")
 add_child(e)
func _ready():
 var args=OS.get_cmdline_user_args();out_dir=args[0];cut=float(args[2]);DirAccess.make_dir_recursive_absolute(out_dir)
 registry_dir=args[3].get_base_dir();tree_base=args[1].get_base_dir().get_base_dir()
 registry=JSON.parse_string(FileAccess.get_file_as_string(args[3]))
 registry_ok=registry["renderer"]==RenderingServer.get_current_rendering_method() and str(Engine.get_version_info()["major"])+"."+str(Engine.get_version_info()["minor"])==registry["engine_version"] and float(registry["cut"])==cut
 for path in registry["input_sha256"]:
  if FileAccess.get_sha256(tree_base.path_join(path))!=registry["input_sha256"][path]:registry_ok=false
 var doc=GLTFDocument.new();var st=GLTFState.new()
 if doc.append_from_file(args[1],st)!=OK:get_tree().quit(2);return
 var asset=doc.generate_scene(st)
 assert(asset!=null)
 material=ShaderMaterial.new();material.shader=load("res://Plain.gdshader")
 var wm=(asset.find_child("Wood",true,false) as MeshInstance3D).mesh
 var rm=(asset.find_child("Rear",true,false) as MeshInstance3D).mesh
 direct=attach_mesh(self,(asset.find_child("Direct",true,false) as MeshInstance3D).mesh)
 front=attach_mesh(self,(asset.find_child("Front",true,false) as MeshInstance3D).mesh)
 rear=attach_mesh(self,rm);wood=attach_mesh(self,wm);asset.free()
 configure_background()
 camera=Camera3D.new();configure_cam(camera);add_child(camera);camera.current=true;original_camera()
 bake_key=camera.global_transform
 sub=SubViewport.new();sub.size=Vector2i(BAKE_SIZE,BAKE_SIZE);sub.own_world_3d=true;sub.transparent_bg=true
 sub.render_target_update_mode=SubViewport.UPDATE_DISABLED;add_child(sub)
 subcam=Camera3D.new();configure_cam(subcam);sub.add_child(subcam);subcam.global_transform=camera.global_transform;subcam.current=true
 subwood=attach_mesh(sub,wm);subrear=attach_mesh(sub,rm)
 proxy=MeshInstance3D.new();proxy_mat=ShaderMaterial.new();proxy_mat.shader=load("res://DepthProxy.gdshader")
 depth_material=ShaderMaterial.new();depth_material.shader=load("res://EncodeDepth.gdshader")
 warp_mat=ShaderMaterial.new();warp_mat.shader=load("res://Reproject.gdshader");proxy.material_override=proxy_mat;add_child(proxy)
 objects=Node3D.new();add_child(objects)
 for j in range(3):
  for i in range(5):
   var o=MeshInstance3D.new();var msh=BoxMesh.new();msh.size=Vector3(.24,.24,.12);o.mesh=msh
   var mat=StandardMaterial3D.new();mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;mat.albedo_color=Color("#f13335");o.material_override=mat
   o.position=Vector3((i-2)*.68,4.4+j*.84,cut-.28);objects.add_child(o)
 objects.visible=false
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED);Engine.max_fps=0
 RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
 call_deferred("run")
func set_mode(mode:String):
 direct.visible=mode=="direct";front.visible=mode!="direct";rear.visible=mode=="split";proxy.visible=mode=="proxy";wood.visible=true
func valid_cache()->bool:
 return camera.global_transform==bake_key and camera.fov==FOV and get_viewport().get_visible_rect().size==Vector2(SIZE,SIZE) and scene_revision==baked_revision
func select_auto()->String:
 return "proxy" if valid_cache() else "direct"
func snap(label:String):
 for i in range(5):await RenderingServer.frame_post_draw
 var e=get_viewport().get_texture().get_image().save_png(out_dir.path_join(label+".png"))
 assert(e==OK)
func bake(include_wood:bool,tag:String)->Dictionary:
 var start=Time.get_ticks_usec()
 subwood.visible=false
 subcam.global_transform=bake_key
 sub.render_target_update_mode=SubViewport.UPDATE_ONCE
 await RenderingServer.frame_post_draw
 var image=sub.get_texture().get_image()
 if image==null or image.is_empty():
  push_error("No baked texture");get_tree().quit(4);return {}
 # All source geometry is opaque and MSAA disabled. Cut only visible pixels; alpha binary by design, verify later.
 var rect=image.get_used_rect()
 assert(rect.size.x>0 and rect.size.y>0)
 var crop=image.get_region(rect)
 crop.save_png(out_dir.path_join(tag+"-bake.png"))
 capture_texture=ImageTexture.create_from_image(crop);proxy_mat.set_shader_parameter("baked_color",capture_texture);warp_mat.set_shader_parameter("baked_color",capture_texture)
 subrear.material_override=depth_material
 sub.render_target_update_mode=SubViewport.UPDATE_ONCE
 await RenderingServer.frame_post_draw
 var dimage=sub.get_texture().get_image()
 var depth_crop=dimage.get_region(rect)
 depth_crop.save_png(out_dir.path_join(tag+"-depth.png"))
 capture_depth=ImageTexture.create_from_image(depth_crop);proxy_mat.set_shader_parameter("baked_depth",capture_depth);warp_mat.set_shader_parameter("baked_depth",capture_depth)
 subrear.material_override=material
 var view_size=2.0*(distance-cut)*tan(deg_to_rad(FOV*.5))
 var uv=(Vector2(rect.position)+Vector2(rect.size)*.5)/float(BAKE_SIZE)-Vector2(.5,.5)
 var q=QuadMesh.new();q.size=Vector2(rect.size)*view_size/float(BAKE_SIZE);proxy.mesh=q
 proxy.position=Vector3(uv.x*view_size,4.6-uv.y*view_size,cut)
 proxy_mat.set_shader_parameter("capture_z",distance)
 warp_mat.set_shader_parameter("capture_z",distance);warp_mat.set_shader_parameter("plane_z",cut);warp_mat.set_shader_parameter("plane_size",q.size)
 var ms=(Time.get_ticks_usec()-start)/1000.0
 sub.render_target_update_mode=SubViewport.UPDATE_DISABLED
 return {"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"crop_bytes":crop.get_data_size()+depth_crop.get_data_size(),"prepare_ms_wall":ms}
func quant(v:Array,f:float)->float:
 v.sort();return float(v[int((v.size()-1)*f)])
func probe(mode:String,label:String)->Dictionary:
 set_mode(mode)
 for i in range(20):await RenderingServer.frame_post_draw
 var v:Array=[];var g:Array=[];var c:Array=[]
 var vp=get_viewport().get_viewport_rid();var prev=Time.get_ticks_usec()
 for i in range(48):
  await RenderingServer.frame_post_draw
  var now=Time.get_ticks_usec();v.append((now-prev)/1000.0);prev=now
  g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp));c.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
 return {"name":label,"gpu_median_ms":quant(g,.5),"gpu_p95_ms":quant(g,.95),"wall_median_ms":quant(v,.5),"wall_p95_ms":quant(v,.95),"cpu_median_ms":quant(c,.5),"triangles":RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)}
func calibrate_depth()->Array:
 subwood.visible=false;subrear.visible=false
 var q=QuadMesh.new();q.size=Vector2(1,1)
 var node=attach_mesh(sub,q);node.material_override=depth_material
 var samples=[]
 for z in [-5.25,-2.5,-0.2,0.0,0.568,1.25,4.0]:
  node.position=Vector3(0,4.6,z)
  sub.render_target_update_mode=SubViewport.UPDATE_ONCE
  await RenderingServer.frame_post_draw
  var im=sub.get_texture().get_image();var c=im.get_pixel(SIZE/2,SIZE/2)
  var code=round(c.r*255.0)*256.0+round(c.g*255.0)
  var decoded=16.0*code/65535.0-8.0
  samples.append({"z":z,"decoded":decoded,"err":absf(z-decoded)})
  if absf(z-decoded)>0.001:push_error("depth calibration failure")
 node.queue_free();subrear.visible=true
 await get_tree().process_frame
 return samples

func capture_raw(label:String,keep_png:bool=false):
 for i in range(3):await RenderingServer.frame_post_draw
 var img=get_viewport().get_texture().get_image();img.convert(Image.FORMAT_RGB8)
 var f=FileAccess.open(out_dir.path_join(label+".rgb"),FileAccess.WRITE);f.store_buffer(img.get_data());f.close()
 if keep_png:img.save_png(out_dir.path_join(label+".png"))

func load_cached(ident:String)->float:
 var start=Time.get_ticks_usec()
 cache_ok=registry_ok
 var meta=registry["cache"][ident]
 for path in meta["sha256"]:
  if FileAccess.get_sha256(registry_dir.path_join(path))!=meta["sha256"][path]:cache_ok=false
 if not cache_ok:return -1.0
 var c=Image.load_from_file(registry_dir.path_join(ident+"-bake.png"))
 var d=Image.load_from_file(registry_dir.path_join(ident+"-depth.png"))
 if c==null or d==null or c.is_empty() or d.is_empty() or c.get_size()!=d.get_size():cache_ok=false;return -1.0
 capture_texture=ImageTexture.create_from_image(c);capture_depth=ImageTexture.create_from_image(d)
 for mat in [proxy_mat,warp_mat]:
  mat.set_shader_parameter("baked_color",capture_texture);mat.set_shader_parameter("baked_depth",capture_depth);mat.set_shader_parameter("capture_z",distance)
 var a=meta["rect"];var pos=Vector2(a[0],a[1]);var size=Vector2(a[2],a[3])
 var view_size=2.0*(distance-cut)*tan(deg_to_rad(FOV*.5));var uv=(pos+size*.5)/float(BAKE_SIZE)-Vector2(.5,.5)
 var q=QuadMesh.new();q.size=size*view_size/float(BAKE_SIZE);proxy.mesh=q;proxy.position=Vector3(uv.x*view_size,4.6-uv.y*view_size,cut)
 warp_mat.set_shader_parameter("plane_z",cut);warp_mat.set_shader_parameter("plane_size",q.size)
 return (Time.get_ticks_usec()-start)/1000.0
func check_budget(m:Dictionary)->bool:
 return m["mae_milli"]<=3000 and m["high_ppm"]<=60000 and m["iou_ppm"]>=980000 and m["tile_max_milli"]<=30000 and m["tile95_milli"]<=12000 and m["temporal_milli"]<=4500
func approved(key:String)->String:
 if not cache_ok or not registry["entries"].has(key):return "direct"
 var e=registry["entries"][key]
 if e["previous"]!=last_key:return "direct"
 if last_key!="start" and registry["entries"][last_key]["mode"]!=last_mode:return "direct"
 if camera.position!=Vector3(e["dx"],4.6+e["dy"],e["distance"]) or camera.fov!=FOV or camera.global_transform.basis!=bake_key.basis:return "direct"
 if objects.visible or scene_revision!=0 or not check_budget(e["metrics"]):return "direct"
 return e["mode"]
func run():
 var record=[]
 assert(registry_ok)
 for dist in [14.0,50.0]:
  distance=dist;original_camera();bake_key=camera.global_transform;last_key="start";last_mode="direct"
  var id="d"+str(int(dist))
  metrics[id+"_load_wall_ms"]=load_cached(id)
  assert(cache_ok)
  assert(approved(id+"-unknown")=="direct")
  if registry["entries"].has(id+"-1"):
   assert(approved(id+"-1")=="direct") # cannot jump over a predecessor
  for i in range(12):
   var key=id+"-"+str(i);var e=registry["entries"][key];original_camera()
   camera.position.x=e["dx"];camera.position.y=4.6+e["dy"]
   var mode=approved(key)
   if mode=="direct":set_mode("direct")
   else:
    set_mode("proxy");proxy.material_override=warp_mat if mode=="warp" else proxy_mat
    warp_mat.set_shader_parameter("camera_shift",Vector2(e["dx"],e["dy"]))
   record.append({"key":key,"chosen":mode,"expected":e["mode"]})
   assert(mode==e["mode"])
   await capture_raw(key+"-selected",i==4)
   last_key=key;last_mode=mode
  scene_revision+=1;assert(approved(id+"-0")=="direct");scene_revision-=1
 metrics["replay"]=record
 var f=FileAccess.open(out_dir.path_join("metrics.json"),FileAccess.WRITE);f.store_string(JSON.stringify(metrics,"  "));f.close()
 print("Replayed",record.size()," finite certified poses");get_tree().quit()
