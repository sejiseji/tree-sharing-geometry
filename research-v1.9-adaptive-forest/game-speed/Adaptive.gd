extends "res://Lab.gd"
# Direct and adaptive share identical GPU wind/material, mesh chunking and input.
# One live leaf mesh per tree; never retain a second GPU plan for the same tree.
var leaf_mat:ShaderMaterial
var chunks={}
var active_policy=""
var last_plan={}
var last_tick=-1
var report=[]
var strategy=""
var calib={}
var memory_limit=67108864 # 64 MiB logical unindexed leaf vertex payload, not GPU allocation
func _ready():
 super._ready()
 foliage.visible=false
 leaf_mat=ShaderMaterial.new()
 leaf_mat.shader=load("res://Wind.gdshader")
 strategy=out.get_file()
 if strategy=="auto-fast":memory_limit=134217728
 RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
 if strategy in ["auto","auto-fast"]:
  calib=JSON.parse_string(FileAccess.get_file_as_string(out.get_base_dir().path_join("calibration").path_join("report.json")))
func clear_plan():
 for id in chunks:
  chunks[id].node.mesh=null
  chunks[id].node.queue_free()
 chunks={};cache={};prev_keys={};old_rects={};anchor_valid=false;last_plan={};last_tick=-1;active_policy=""
func rect_plan(d:Dictionary)->Dictionary:
 if not last_plan.is_empty() and active_tick==last_tick and in_cell() and not d.unsupported:return last_plan
 last_plan=choose(d);last_tick=active_tick
 assert(last_plan.bound<=BUDGET)
 return last_plan
func build_chunks(modes:Dictionary)->Dictionary:
 var groups={}
 for id in geo:
  var g=geo[id]
  if not groups.has(g.tree):groups[g.tree]=[]
  groups[g.tree].append([id,g.key,int(modes.get(id,0))])
 var rebuilt=0;var reused=0;var vertices=0;var rebuilt_vertices=0
 var remaining={}
 for j in groups:
  var group=groups[j];var rec=chunks.get(j,{})
  if not rec.is_empty() and rec.key==group:
   reused+=1;vertices+=rec.vertices;remaining[j]=rec;continue
  var ob:MeshInstance3D
  if rec.is_empty():
   ob=MeshInstance3D.new();add_child(ob)
   ob.material_override=leaf_mat;ob.extra_cull_margin=.20
  else:ob=rec.node;ob.mesh=null
  var v=PackedVector3Array();var c=PackedColorArray();var uv=PackedVector2Array()
  for k in group:
   var variant=geo[k[0]].levels[k[2]]
   var n=variant[0].size()
   v.append_array(variant[0]);c.append_array(variant[1])
   var a=PackedVector2Array();a.resize(n);a.fill(Vector2(float(k[0])*.17,float(k[0])*.13));uv.append_array(a)
  var m=ArrayMesh.new();var aa=[];aa.resize(Mesh.ARRAY_MAX);aa[Mesh.ARRAY_VERTEX]=v;aa[Mesh.ARRAY_COLOR]=c;aa[Mesh.ARRAY_TEX_UV]=uv
  if not v.is_empty():m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,aa)
  ob.mesh=m;remaining[j]={"node":ob,"key":group,"vertices":v.size()}
  vertices+=v.size();rebuilt_vertices+=v.size();rebuilt+=1
 for j in chunks:
  if not remaining.has(j):chunks[j].node.mesh=null;chunks[j].node.queue_free()
 chunks=remaining
 return {"rebuilt_trees":rebuilt,"reused_trees":reused,"vertices":vertices,"rebuilt_vertices":rebuilt_vertices,"logical_bytes":vertices*36}
func memory()->Dictionary:
 var a=[];var rss=-1
 var exit=OS.execute("/bin/ps",["-o","rss=","-p",str(OS.get_process_id())],a,true)
 if exit==0 and not a.is_empty():rss=int(str(a[0]).strip_edges())*1024
 return {"rss":rss,"static":int(Performance.get_monitor(Performance.MEMORY_STATIC)),"video":int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)),"buffers":int(Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED)),"textures":int(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED))}
func quant(v:Array,p:float):
 var a=v.duplicate();a.sort();return a[int((a.size()-1)*p)]
func input_distance(d:Dictionary)->int:
 if d.dist<65.:return 35
 if d.dist<190.:return 105
 return 300
func forecast(d:Dictionary)->Dictionary:
 if d.unsupported:return {"mode":"direct","reason":"unsupported","predicted_direct":-1,"predicted_cert":-1}
 if d.get("roam",false):return {"mode":"direct","reason":"uncertain_pose_horizon","predicted_direct":-1,"predicted_cert":-1}
 var bucket=input_distance(d);var pair={}
 var samples={"direct":[],"cert":[]}
 for r in calib.rows:
  if int(r.bucket)==bucket:samples[r.mode].append(r)
 for mode in samples:
  assert(samples[mode].size()==2)
  var x=samples[mode][0];var y=samples[mode][1]
  pair[mode]={"groups":x.groups,"setup_ms":(float(x.setup_ms)+float(y.setup_ms))*.5,"render_score":(float(x.render_score)+float(y.render_score))*.5,"logical_bytes":x.logical_bytes}
 assert(pair.has("direct") and pair.has("cert"))
 var ratio=float(geo.size())/maxf(1,float(pair.direct.groups))
 # Cold setup from calibration, scaled by currently visible organ count; known episode length.
 # Render measurement is a conservative additive resource score, not a wall-time prediction.
 var ds=float(pair.direct.setup_ms)*ratio
 var cs=float(pair.cert.setup_ms)*ratio
 var dr=float(pair.direct.render_score)
 var cr=float(pair.cert.render_score)
 var n=int(d.frames)
 var logical_direct=geo.size()*COUNTS[0]*4*3*36
 var logical_cert=int(float(pair.cert.logical_bytes)*ratio)
 var span=float(n-1)
 var displacement=span*(.0002+float(d.dist)*.000003)
 var exits=maxi(0,ceili(maxf(displacement/(cell_dp-GUARD),maxf(span*.000003/(DA-.0001),span*.00008/(DF-.001))))-1)
 var pd=ds+n*dr;var pc=cs*(1+exits)+n*cr
 # Stable current plan requires no setup; no forecast is allowed to bypass the observation check.
 if active_policy=="direct" and last_tick==active_tick:pd=n*dr
 if active_policy=="cert" and last_tick==active_tick and in_cell():pc=cs*exits+n*cr
 # Logical limit is preference: if neither plan fits, do not deny safe direct rendering.
 if logical_direct>memory_limit and logical_cert<=memory_limit:
  return {"mode":"cert","reason":"logical_memory","predicted_direct":pd,"predicted_cert":pc,"logical_d":logical_direct,"logical_c":logical_cert,"bucket":bucket,"predicted_exits":exits}
 if logical_cert>memory_limit:
  return {"mode":"direct","reason":"cert_memory_estimate","predicted_direct":pd,"predicted_cert":pc,"logical_d":logical_direct,"logical_c":logical_cert,"bucket":bucket,"predicted_exits":exits}
 # Require margin to prefer approximation. A tie remains direct.
 return {"mode":"cert" if pc<.95*pd else "direct","reason":"amortized_score","predicted_direct":pd,"predicted_cert":pc,"logical_d":logical_direct,"logical_c":logical_cert,"bucket":bucket,"predicted_exits":exits}
func setup(d:Dictionary,mode:String)->Dictionary:
 var start=Time.get_ticks_usec();var plan={}
 var projection_ms=0.
 if mode=="cert" and not d.unsupported:
  var a=Time.get_ticks_usec();plan=rect_plan(d);projection_ms=(Time.get_ticks_usec()-a)/1000.
 else:
  mode="direct";cache={};prev_keys={};old_rects={};anchor_valid=false;last_plan={};last_tick=active_tick
 var before=Time.get_ticks_usec();var m=build_chunks(plan.get("modes",{}));var mesh_ms=(Time.get_ticks_usec()-before)/1000.
 active_policy=mode
 return {"mode":mode,"plan":plan,"projection_ms":projection_ms,"mesh_ms":mesh_ms,"setup_ms":(Time.get_ticks_usec()-start)/1000.,"build":m}
func pose(base:Dictionary,i:int)->Dictionary:
 var d=base.duplicate()
 # Moving camera within one certified cell in most episodes; one large-jump episode.
 d.pan=float(base.pan)+.0002*i
 d.az=float(base.az)+.000003*i
 d.fov=float(base.fov)+.00008*i
 if base.get("roam",false):
  d.pan=float(base.pan)+sin(i*.045)*.85
  d.az=float(base.az)+sin(i*.031)*.035
 return d
func episode(d:Dictionary,mode:String,save:bool)->Dictionary:
 var st=Time.get_ticks_usec();set_snapshot(int(d.tick));var snap=(Time.get_ticks_usec()-st)/1000.
 camera_view(pose(d,0))
 var new_dp=.75 if input_distance(d)==300 and not d.unsupported and not d.get("roam",false) else .25
 if new_dp!=cell_dp:cell_dp=new_dp;anchor_valid=false;last_plan={};cache={}
 var f={"mode":mode,"reason":"forced_baseline","predicted_direct":-1,"predicted_cert":-1}
 if mode=="auto":f=forecast(d)
 if d.unsupported:f.mode="direct";f.reason="unsupported"
 var a=setup(d,f.mode);var actual=a.mode;var setup_ms=float(a.setup_ms);var proj=float(a.projection_ms);var mesh_ms=float(a.mesh_ms)
 var chunk_rebuilt=int(a.build.rebuilt_trees);var chunk_reused=int(a.build.reused_trees);var vertex_rebuilt=int(a.build.rebuilt_vertices)
 var logical=int(a.build.logical_bytes)
 # A measured mesh-size check after plan construction. Never retain an approximation above
 # the explicit logical cache limit when direct is the chosen fallback.
 if strategy in ["auto","auto-fast"] and actual=="cert" and logical>memory_limit:
  var b=setup(d,"direct");actual="direct";a=b;setup_ms+=float(b.setup_ms);mesh_ms+=float(b.mesh_ms);chunk_rebuilt+=int(b.build.rebuilt_trees);chunk_reused+=int(b.build.reused_trees);vertex_rebuilt+=int(b.build.rebuilt_vertices);logical=int(b.build.logical_bytes);f.reason="actual_cert_memory_exceeded"
 var initial_setup_ms=setup_ms
 var rid=get_viewport().get_viewport_rid()
 # Warm only the steady-state GPU measurement; include setup separately.
 for j in range(6):await RenderingServer.frame_post_draw
 var cv=[];var gv=[];var wv=[];var rebuilds=0;var prev=Time.get_ticks_usec()
 var n=int(d.frames)
 var end_pose=d;var certified_frames=0;var direct_frames=0;var max_bound=0
 for i in range(n):
  end_pose=pose(d,i)
  camera_view(end_pose)
  if actual=="cert" and not in_cell():
   var b=setup(d,"cert");a=b;setup_ms+=float(b.setup_ms);proj+=float(b.projection_ms);mesh_ms+=float(b.mesh_ms);chunk_rebuilt+=int(b.build.rebuilt_trees);chunk_reused+=int(b.build.reused_trees);vertex_rebuilt+=int(b.build.rebuilt_vertices);logical=int(b.build.logical_bytes);rebuilds+=1
   if strategy in ["auto","auto-fast"] and logical>memory_limit:
    var c=setup(d,"direct");a=c;actual="direct";setup_ms+=float(c.setup_ms);mesh_ms+=float(c.mesh_ms);chunk_rebuilt+=int(c.build.rebuilt_trees);chunk_reused+=int(c.build.reused_trees);vertex_rebuilt+=int(c.build.rebuilt_vertices);logical=int(c.build.logical_bytes);f.reason="actual_cert_memory_exceeded"
  if actual=="cert":
   assert(in_cell() and not d.unsupported and int(a.plan.bound)<=BUDGET)
   certified_frames+=1;max_bound=maxi(max_bound,int(a.plan.bound))
  else:direct_frames+=1
  leaf_mat.set_shader_parameter("phase",float(d.tick)*.17+i*.12)
  leaf_mat.set_shader_parameter("season",clampf((float(d.tick)-89.)/95.+float(i)/5000.,0.,1.))
  await RenderingServer.frame_post_draw
  var now=Time.get_ticks_usec();wv.append((now-prev)/1000.);prev=now
  cv.append(RenderingServer.viewport_get_measured_render_time_cpu(rid));gv.append(RenderingServer.viewport_get_measured_render_time_gpu(rid))
 # Native capture follows the timed frames, same final pose and phase across strategies.
 if save:await capture(out.path_join("frame-%02d.png"%int(d.index)))
 var plan=a.plan
 var modes=plan.get("levels",[geo.size(),0,0,0])
 var tris=int(a.build.vertices)/3
 var r={"index":d.index,"observation":d,"end_pose":end_pose,"bucket":input_distance(d),"groups":geo.size(),"requested":mode,"mode":actual,"forecast":f,"snapshot_ms":snap,"setup_ms":setup_ms,"certified_frames":certified_frames,"direct_frames":direct_frames,"max_bound":max_bound,"initial_setup_ms":initial_setup_ms,"projection_ms":proj,"mesh_ms":mesh_ms,"rebuild_cells":rebuilds,"rebuilt_trees":chunk_rebuilt,"reused_trees":chunk_reused,"rebuilt_vertices":vertex_rebuilt,"logical_bytes":logical,"triangles":tris,"levels":modes,"bound":int(plan.get("bound",0)),"tiles":plan.get("tiles",[]),"plan_anchor":plan.get("anchor_transform",[]),"plan_fov":plan.get("anchor_fov",0),"cell_dp":cell_dp,"view_transform":encode(cam.global_transform),"view_fov":cam.fov,"memory":memory(),"cpu_median_ms":quant(cv,.5),"gpu_median_ms":quant(gv,.5),"wall_median_ms":quant(wv,.5),"wall_p95_ms":quant(wv,.95),"render_score":quant(cv,.5)+quant(gv,.5),"wall_sum_ms":wv.reduce(func(x,y):return x+y,0.),"samples_cpu":cv,"samples_gpu":gv,"samples_wall":wv}
 if not plan.is_empty():r["records"]=plan.records
 print(strategy," episode ",d.index," ",actual," ticks ",d.tick," n ",n," setup ",snappedf(setup_ms,.01)," gpu ",snappedf(r.gpu_median_ms,.01)," cpu ",snappedf(r.cpu_median_ms,.01)," wall ",snappedf(r.wall_median_ms,.01)," bytes ",logical," bound ",r.bound," cell rebuilds ",rebuilds)
 return r
func spec(i:int,t:int,dist:float,n:int,pan:float=0.,unsupported:bool=false,roam:bool=false)->Dictionary:
 return {"index":i,"tick":t,"dist":dist,"frames":n,"az":.71,"tilt":.28,"target":3.,"pan":pan,"fov":48.,"unsupported":unsupported,"roam":roam}
func run():
 var max_tick=0
 for k in input.snapshots:max_tick=maxi(max_tick,int(k))
 if strategy=="calibration":
  # Distinct calibration snapshots, then cold alternate modes. No held-out results used to choose.
  for i in range(3):
   var d=spec(i,45 if i==0 else 65,[35.,105.,300.][i],36)
   for rep in range(2):
    for mode in (["direct","cert"] if (i+rep)%2==0 else ["cert","direct"]):
     clear_plan();await get_tree().process_frame
     report.append(await episode(d,mode,false))
 else:
  var test=[spec(0,20,42.,24,-.13),spec(1,89,82.,90,.06),spec(2,90,142.,200,.025),spec(3,101,285.,360,-.07),spec(4,139,335.,360,.04),spec(5,140,310.,150,.10),spec(6,max_tick,450.,60,.09,true),spec(7,max_tick,23.,24,-.2),spec(8,max_tick,180.,48,.21,false,true)]
  for d in test:d.az=.92;d.fov=45.;d.tilt=.32
  for d in test:
   report.append(await episode(d,"auto" if strategy=="auto-fast" else strategy,true))
 var f=FileAccess.open(out.path_join("report.json"),FileAccess.WRITE);f.store_string(JSON.stringify({"strategy":strategy,"rows":report,"tree_count":input.specs.size(),"logical_limit":memory_limit}));f.close()
 print("PASS v1.9 ",strategy);get_tree().quit()
