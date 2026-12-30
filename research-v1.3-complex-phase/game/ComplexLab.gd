extends "res://Lab.gd"
var target:String
var phase_mesh:ArrayMesh
var phases:Array[Vector2]=[]
var cached:Array[ShaderMaterial]=[]
var complex_mode:bool=false
var records:Array=[]
var sparse_vertices:int
var source_vertices:int
var setup_usec:int
func _ready():
 super._ready()
 target=OS.get_cmdline_user_args()[2].path_join(species)
 DirAccess.make_dir_recursive_absolute(target)
 var t0=Time.get_ticks_usec()
 phase_mesh=ArrayMesh.new()
 var lookup={}
 var m=meshes["FullAuth"]
 for i in m.get_surface_count():
  var a=m.surface_get_arrays(i)
  var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2]
  assert(uv2.size()==a[Mesh.ARRAY_VERTEX].size() and uv2.size()>0)
  source_vertices+=uv2.size()
  for j in uv2.size():
   var uv=uv2[j]
   if not lookup.has(uv):lookup[uv]=phases.size();phases.append(uv)
   uv2[j]=Vector2(float(lookup[uv]),0.)
  a[Mesh.ARRAY_TEX_UV2]=uv2
  phase_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
  var b=phase_mesh.surface_get_arrays(i)
  assert(b[Mesh.ARRAY_VERTEX]==m.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
  assert(b[Mesh.ARRAY_INDEX]==m.surface_get_arrays(i)[Mesh.ARRAY_INDEX])
  sparse_vertices+=b[Mesh.ARRAY_VERTEX].size()
 assert(phases.size()>0)
 setup_usec=Time.get_ticks_usec()-t0
func build_phase(pos:Vector3)->ShaderMaterial:
 var im=Image.create_empty(phases.size(),1,false,Image.FORMAT_RGBAF)
 for i in phases.size():
  var g=(phases[i]-Vector2(.5,.5))*30.
  var ph=(g.x+pos.x)*.61+(-g.y+pos.z)*.49
  var q=ph*.81+1.2
  im.set_pixel(i,0,Color(sin(ph),cos(ph),sin(q),cos(q)))
 var m=create_mat("res://Complex.gdshader")
 m.set_shader_parameter("phase_atlas",ImageTexture.create_from_image(im))
 m.set_meta("position",pos)
 return m
func build_cache():
 cached.clear()
 for t in trees:cached.append(build_phase(t.node.global_position))
func set_time(v:float):
 super.set_time(v)
 var a=v*2.12;var b=v*(2.12*.81)
 var q=Vector4(sin(a),cos(a),sin(b),cos(b))
 for m in cached:
  m.set_shader_parameter("wind_clock",v)
  m.set_shader_parameter("temporal_phase",q)
func valid_at(i:int)->bool:
 var t=trees[i]
 return cached.size()>i and cached[i].get_meta("position")==t.node.global_position and t.node.global_transform.basis==Basis.IDENTITY and is_finite(time_v) and abs(time_v)<=86400.
func _process(dt):
 if advancing:
  if complex_mode:
   set_time(time_v+dt)
   for i in trees.size():
    if trees[i].solid.mesh==phase_mesh and not valid_at(i):
     trees[i].solid.mesh=meshes["FullAuth"];trees[i].solid.material_override=mats["direct"]
  else:
   super.set_time(time_v+dt)
func use_complex(on:bool):
 complex_mode=on
 for i in trees.size():
  var t=trees[i]
  t.wood.visible=true;t.solid.visible=true;t.cut.visible=false
  # A translated tree invalidates the old phase cache and MUST use direct rendering.
  var valid=on and valid_at(i)
  t.solid.mesh=phase_mesh if valid else meshes["FullAuth"]
  t.solid.material_override=cached[i] if valid else mats["direct"]
func take(n:String):
 await warm(2)
 assert(get_viewport().get_texture().get_image().save_png(target.path_join(n))==OK)
func run():
 for i in trees.size():trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 build_cache()
 for view in range(2):
  camera(27.,.28+float(view)*1.42,-.06)
  for i in range(20):
   set_time(i/15.)
   use_complex(false);await take("direct-%d-%02d.png"%[view,i])
   use_complex(true);await take("complex-%d-%02d.png"%[view,i])
 # Verify changed placement invalidates cached phase texture.
 trees[0].node.position=Vector3(1.4,0.,2.2);set_time(.68);use_complex(true)
 assert(trees[0].solid.mesh==meshes["FullAuth"])
 await take("moved-fallback.png")
 use_complex(false);await take("moved-direct.png")
 # Rotation and out-of-domain clock also reject the cached planar phase transform.
 trees[0].node.position=Vector3.ZERO;trees[0].node.rotation.y=.2;set_time(.68);use_complex(true)
 assert(trees[0].solid.mesh==meshes["FullAuth"]);await take("rotated-fallback.png")
 use_complex(false);await take("rotated-direct.png")
 trees[0].node.rotation=Vector3.ZERO;set_time(86401.);use_complex(true)
 assert(trees[0].solid.mesh==meshes["FullAuth"]);await take("late-fallback.png")
 use_complex(false);await take("late-direct.png")
 # Compare CPU/GPU at 16 trees; position-specific group texture built once per instance.
 for i in range(16):trees[i].node.visible=true;trees[i].node.position=Vector3((i%4-1.5)*5.5,0,(int(i/4)-1.5)*5.5)
 var now=Time.get_ticks_usec();build_cache();var cache_us=Time.get_ticks_usec()-now
 camera(65.,.12,.08)
 var res=[]
 for on in [false,true,true,false]:
  use_complex(on);set_time(.42);advancing=true
  await warm(12)
  var vp=get_viewport().get_viewport_rid();var g=[];var cpu=[];var w=[];var pp=Time.get_ticks_usec()
  for j in range(30):
   await RenderingServer.frame_post_draw
   var at=Time.get_ticks_usec();w.append((at-pp)/1000.);pp=at
   g.append(RenderingServer.viewport_get_measured_render_time_gpu(vp));cpu.append(RenderingServer.viewport_get_measured_render_time_cpu(vp))
  advancing=false
  res.append({"complex":on,"gpu_median_ms":quant(g,.5),"gpu_p95_ms":quant(g,.95),"render_cpu_median_ms":quant(cpu,.5),"wall_median_ms":quant(w,.5)})
 var f=FileAccess.open(target.path_join("gpu.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"mesh_vertex_count":source_vertices,"mesh_index_and_position_equal":true,"phase_groups":phases.size(),"mesh_build_us":setup_usec,"instance_atlas_build_us":cache_us,"atlas_bytes":phases.size()*16*16,"bench":res,"translated_fallback":true,"rotated_fallback":true,"outside_time_fallback":true}));f.close()
 print("PASS complex GPU ",species)
 get_tree().quit()
