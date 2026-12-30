extends "res://FourStage.gd"
func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 var samples=[]
 var expected=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("runtime.json")))
 for trial in [false,true,true,false]:
  previous=0;pending=-1;pending_count=0;cooldown=0
  draw_mode(0);observation(plan[0]);await warm(8)
  var g=[];var cpu=[];var wall=[];var select_us=[];var tris=[]
  var prev=Time.get_ticks_usec();var vp=get_viewport().get_viewport_rid()
  for i in range(49):
   observation(plan[i])
   var t0=Time.get_ticks_usec()
   var n=0
   if trial:
    n=int(choose(plan[i],projected()).level)
    assert(n==int(expected[i].level))
   if n!=previous:draw_mode(n)
   previous=n
   select_us.append(Time.get_ticks_usec()-t0 if trial else 0)
   await warm(2)
   var now=Time.get_ticks_usec();wall.append((now-prev)/2000.);prev=now
   g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
   cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
   tris.append(RenderingServer.viewport_get_render_info(vp,RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME))
  samples.append({"adaptive":trial,"gpu_median":quant(g.duplicate(),.5),"gpu_p95":quant(g.duplicate(),.95),"gpu_sum_observed":g.reduce(func(a,b):return a+b,0.),"cpu_median":quant(cpu.duplicate(),.5),"wall_median":quant(wall.duplicate(),.5),"selection_and_swap_us_median":quant(select_us.duplicate(),.5),"selection_and_swap_us_max":select_us.max(),"triangles_sum":tris.reduce(func(a,b):return a+b,0),"gpu_samples":g,"triangles_samples":tris})
 var f=FileAccess.open(out.path_join("adaptive-bench.json"),FileAccess.WRITE);f.store_string(JSON.stringify(samples));f.close()
 print("PASS adaptive benchmark ",species)
 get_tree().quit()
