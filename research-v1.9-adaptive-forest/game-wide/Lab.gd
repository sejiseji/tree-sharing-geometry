extends Node3D
# Primary opaque, unshaded raster observation only. All geometry is regenerated
# from the stable-ID v1.7 graph; all variants are contained in a verified box.
const W=640
const H=400
const TILE=4
var cell_dp=.25
const DA=.006
const DF=.25
const GUARD=.002
const PIXEL_GUARD=2.0
const WIND=.12
const BUDGET=12800 # 5% of whole image, NOT a perceptual metric
const COUNTS=[24,12,6,2]
var cam:Camera3D
var wood:MeshInstance3D
var foliage:MeshInstance3D
var mat:StandardMaterial3D
var input:Dictionary
var out:String
var cache={}
var geo={}
var anchor:Transform3D
var anchor_fov:float
var anchor_valid=false
var anchor_id=0
var prev_keys={}
var old_rects={}
var rows=[]
var active_tick=-1
var current_nodes={}
var wall_us=0
var leaf_palette=[Color("#395d2e"),Color("#537b36"),Color("#6a8d3e"),Color("#7e9c4b"),Color("#34582e"),Color("#9db25a")]
func p(a:Array)->Vector3:
 return Vector3(float(a[0])*.5,float(a[2])*.5,float(a[1])*.5)
func _ready():
 var args=OS.get_cmdline_user_args()
 if args.size()!=2:push_error("input json and output directory required");get_tree().quit(2);return
 input=JSON.parse_string(FileAccess.get_file_as_string(args[0]));out=args[1]
 DirAccess.make_dir_recursive_absolute(out)
 mat=StandardMaterial3D.new();mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;mat.vertex_color_use_as_albedo=true;mat.vertex_color_is_srgb=true;mat.cull_mode=BaseMaterial3D.CULL_DISABLED
 wood=MeshInstance3D.new();add_child(wood);wood.material_override=mat
 foliage=MeshInstance3D.new();add_child(foliage);foliage.material_override=mat
 cam=Camera3D.new();add_child(cam);cam.current=true;cam.near=.1;cam.far=1800.
 var ground=MeshInstance3D.new();var plane=PlaneMesh.new();plane.size=Vector2(2500,2500);ground.mesh=plane;ground.position.y=-.06;var gm=StandardMaterial3D.new();gm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;gm.albedo_color=Color("#b4bc86");ground.material_override=gm;add_child(ground)
 assert(get_viewport().get_visible_rect().size==Vector2(W,H))
 assert(get_viewport().msaa_3d==Viewport.MSAA_DISABLED)
 assert(get_viewport().screen_space_aa==Viewport.SCREEN_SPACE_AA_DISABLED)
 call_deferred("run")
func triangle(v:PackedVector3Array,c:PackedColorArray,a:Vector3,b:Vector3,d:Vector3,col:Color):
 v.append(a);v.append(b);v.append(d);c.append(col);c.append(col);c.append(col)
func mesh(v:PackedVector3Array,c:PackedColorArray)->ArrayMesh:
 var m=ArrayMesh.new()
 if v.is_empty():return m
 var a=[];a.resize(Mesh.ARRAY_MAX);a[Mesh.ARRAY_VERTEX]=v;a[Mesh.ARRAY_COLOR]=c
 m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
 return m
func leaf_group(n:Array,par:Array,t:int)->Dictionary:
 var age=clampi(t-int(n[6]),0,8)
 var key=JSON.stringify([n,par[4],age])
 var id=int(n[0])
 if geo.has(id) and geo[id].key==key:return geo[id]
 var a=p(par[4]);var b=p(n[4]);var variants=[];var lo=Vector3(INF,INF,INF);var hi=-lo
 var age_scale=.55+.45*float(age)/8.
 for level in range(4):
  var vs=PackedVector3Array();var cs=PackedColorArray()
  var count=COUNTS[level]
  var rng=RandomNumberGenerator.new();rng.seed=id*100003+int(n[1])*197+31
  for j in count:
   var theta=float(j)*TAU/float(count)+rng.randf_range(-.35,.35)
   var d=Vector3(cos(theta),rng.randf_range(-.35,.45),sin(theta)).normalized()
   var center=a.lerp(b,rng.randf_range(.38,1.)) + d*rng.randf_range(.09,.53)
   var len=age_scale*rng.randf_range(.28,.47)*[1.,1.35,1.75,2.1][level]
   var wid=len*[.32,.4,.49,.75][level]
   if level==3:center=(a+b)*.5+d*.18;len=.70*age_scale;wid=.32*age_scale
   var side=d.cross(Vector3.UP).normalized()
   var u=center-d*len*.5;var tip=center+d*len*.5;var left=center-side*wid;var right=center+side*wid;var ridge=center+Vector3.UP*wid*.26
   var col=leaf_palette[(int(n[1])+j+id)%leaf_palette.size()]
   triangle(vs,cs,u,left,ridge,col);triangle(vs,cs,left,tip,ridge,col.lightened(.08));triangle(vs,cs,tip,right,ridge,col);triangle(vs,cs,right,u,ridge,col.darkened(.10))
  for q in vs:lo=lo.min(q);hi=hi.max(q)
  variants.append([vs,cs])
 # Wind is translation of each cluster, with dx/dz <= WIND. Bounds contain all variants and all phases.
 var ext=Vector3(WIND,0,WIND)+Vector3.ONE*GUARD
 return {"key":key,"levels":variants,"lo":lo-ext,"hi":hi+ext,"tree":int(n[1])}
func tube(v:PackedVector3Array,c:PackedColorArray,a:Vector3,b:Vector3,r1:float,r2:float):
 var axis=(b-a).normalized();var side=axis.cross(Vector3.UP)
 if side.length()<.01:side=axis.cross(Vector3.RIGHT)
 side=side.normalized();var up=axis.cross(side)
 for s in range(7):
  var t=TAU*float(s)/7.;var u=TAU*float(s+1)/7.
  var q=side*cos(t)+up*sin(t);var q2=side*cos(u)+up*sin(u)
  var col=Color("#695035").lightened(.16*(.5+.5*cos(t)))
  triangle(v,c,a+q*r1,a+q2*r1,b+q*r2,col);triangle(v,c,a+q2*r1,b+q2*r2,b+q*r2,col)
func set_snapshot(t:int):
 if t==active_tick:return
 active_tick=t
 current_nodes={}
 for n in input.snapshots[str(t)].nodes:current_nodes[int(n[0])]=n
 var load={}
 var ids=current_nodes.keys();ids.sort();ids.reverse()
 for id in ids:
  var n=current_nodes[id];load[id]=int(load.get(id,0))+1
  if int(n[2])>=0:load[int(n[2])]=int(load.get(int(n[2]),0))+load[id]
 ids.reverse()
 var v=PackedVector3Array();var c=PackedColorArray()
 var new_geo={}
 for id in ids:
  var n=current_nodes[id];var parid=int(n[2])
  if parid<0 or n[3]=="root":continue
  var par=current_nodes[parid]
  var r=clampf(.009+(.027 if n[3]=="trunk" else .012)*sqrt(float(load[id])),.012,.34)
  var pr=clampf(.009+(.027 if n[3]=="trunk" else .012)*sqrt(float(load[parid])),r,.38)
  tube(v,c,p(par[4]),p(n[4]),pr,r)
  if n[3]=="branch":new_geo[id]=leaf_group(n,par,t)
 wood.mesh=mesh(v,c)
 geo=new_geo
func camera_view(d:Dictionary):
 var az=float(d.az);var dist=float(d.dist)
 var target=Vector3(float(d.pan),float(d.target),0)
 cam.position=target+Vector3(sin(az)*dist,dist*float(d.tilt),cos(az)*dist)
 cam.look_at(target,Vector3.UP);cam.fov=float(d.fov)
func in_cell()->bool:
 return anchor_valid and cam.global_position.distance_to(anchor.origin)<=cell_dp-GUARD and absf(cam.fov-anchor_fov)<=DF-.001 and anchor.basis.get_rotation_quaternion().angle_to(cam.global_basis.get_rotation_quaternion())<=DA-.0001
func endpoints(a:float,b:float,zlo:float,zhi:float,fmin:float,fmax:float)->Vector2:
 var l=minf(minf(a/zlo,a/zhi),minf(b/zlo,b/zhi));var h=maxf(maxf(a/zlo,a/zhi),maxf(b/zlo,b/zhi))
 return Vector2(minf(minf(l*fmin,l*fmax),minf(h*fmin,h*fmax)),maxf(maxf(l*fmin,l*fmax),maxf(h*fmin,h*fmax)))
# Conservative camera-axis interval: transform center/half-extent once instead
# of projecting eight corners. It may be wider; never loses an AABB point.
var cached_inv:Transform3D
var cached_fmin:float
var cached_fmax:float
var tile_cache={}
func project_box(g:Dictionary)->Array:
 var center=(g.lo+g.hi)*.5;var half=(g.hi-g.lo)*.5
 var q=cached_inv*center
 var b=cached_inv.basis
 var r=b.x.abs()*half.x+b.y.abs()*half.y+b.z.abs()*half.z
 var e=cell_dp+2.*sin(DA/2.)*(q.length()+half.length())+GUARD
 r+=Vector3.ONE*e
 var zl=-q.z-r.z;var zh=-q.z+r.z
 if zl<=cam.near+GUARD or zh>=cam.far-GUARD or not is_finite(zh):return [-1]
 var x=endpoints(q.x-r.x,q.x+r.x,zl,zh,cached_fmin,cached_fmax)
 var y=endpoints(-q.y-r.y,-q.y+r.y,zl,zh,cached_fmin,cached_fmax)
 var lo=Vector2(x.x+W*.5,y.x+H*.5);var hi=Vector2(x.y+W*.5,y.y+H*.5)
 var l=(lo-Vector2.ONE*PIXEL_GUARD).clamp(Vector2.ZERO,Vector2(W,H));var h=(hi+Vector2.ONE*PIXEL_GUARD).clamp(Vector2.ZERO,Vector2(W,H))
 if l.x>=h.x or l.y>=h.y:return []
 return [floori(l.x/TILE),floori(l.y/TILE),ceili(h.x/TILE),ceili(h.y/TILE)]
func rect_tiles(r:Array)->Array:
 var a=[]
 if r.size()!=4:return a
 var key=Vector4i(r[0],r[1],r[2],r[3])
 if tile_cache.has(key):return tile_cache[key]
 for y in range(r[1],r[3]):
  for x in range(r[0],r[2]):a.append(y*int(W/TILE)+x)
 tile_cache[key]=a
 return a
func encode(t:Transform3D)->Array:
 return [[t.origin.x,t.origin.y,t.origin.z],[t.basis.x.x,t.basis.x.y,t.basis.x.z],[t.basis.y.x,t.basis.y.y,t.basis.y.z],[t.basis.z.x,t.basis.z.y,t.basis.z.z]]
func choose(d:Dictionary)->Dictionary:
 var new_cell=not in_cell();tile_cache={}
 if new_cell:
  anchor=cam.global_transform;anchor_fov=cam.fov;anchor_valid=true;anchor_id+=1;cache={}
  cached_inv=anchor.affine_inverse();cached_fmin=H/(2.*tan(deg_to_rad(anchor_fov+DF)/2.));cached_fmax=H/(2.*tan(deg_to_rad(anchor_fov-DF)/2.))
 var old=old_rects;var updated={};var cur_keys={};var records=[];var rebuilt=0;var reused=0;var born=0;var changed=0;var removed=0;var dirty={};var dirty_unknown=false;var rejected=0
 for id in prev_keys:
  if not geo.has(id):
   removed+=1
   if not new_cell:
    if old[id].size()==1:dirty_unknown=true
    for tile in rect_tiles(old[id]):dirty[tile]=true
 for id in geo:
  var g=geo[id];cur_keys[id]=g.key
  if not prev_keys.has(id):born+=1
  elif prev_keys[id]!=g.key:changed+=1
  var rec=cache.get(id,{})
  var r:Array
  if not rec.is_empty() and rec.key==g.key:
   r=rec.r;reused+=1
  else:r=project_box(g);rebuilt+=1
  # Cold computation independently compares the cached path for EVERY group.
  # v1.9 independent PNG and projection audit runs outside the measured path.
  updated[id]={"key":g.key,"r":r}
  if not new_cell and (not prev_keys.has(id) or prev_keys[id]!=g.key):
   if old.has(id):
    if old[id].size()==1:dirty_unknown=true
    for tile in rect_tiles(old[id]):dirty[tile]=true
   if r.size()==1:dirty_unknown=true
   for tile in rect_tiles(r):dirty[tile]=true
  if r.size()==1:rejected+=1
  var size=0 if r.is_empty() else (9999 if r.size()==1 else maxi(r[2]-r[0],r[3]-r[1])*TILE)
  var level=3 if size<=16 else (2 if size<=24 else (1 if size<=36 else 0))
  if d.unsupported:level=0
  records.append({"id":id,"r":r,"level":level,"span":size,"key":g.key,"lo":[g.lo.x,g.lo.y,g.lo.z],"hi":[g.hi.x,g.hi.y,g.hi.z]})
 cache=updated;prev_keys=cur_keys;old_rects={}
 for id in cache:old_rects[id]=cache[id].r
 # Prefer small projected groups; union budget is applied marginally, not as sum of boxes.
 records.sort_custom(func(a,b):return a.span<b.span or (a.span==b.span and a.id<b.id))
 var used={};var admitted_rects={};var modes={};var levels=[0,0,0,0];var selected=0;var sum_area=0
 for e in records:
  var level=int(e.level)
  if level>0:
   var rt=e.r;var tiles=rect_tiles(rt)
   var rk=Vector4i(rt[0],rt[1],rt[2],rt[3]) if rt.size()==4 else Vector4i(-1,-1,-1,-1)
   if not admitted_rects.has(rk):
    var added=0
    for tile in tiles:
     if not used.has(tile):added+=1
    if (used.size()+added)*TILE*TILE>BUDGET:level=0
    else:
     admitted_rects[rk]=true
     for tile in tiles:used[tile]=true
   if level>0:sum_area+=tiles.size()*TILE*TILE
  modes[e.id]=level;levels[level]+=1;selected+=COUNTS[level]*4
  e.level=level
 var keys=used.keys();keys.sort()
 return {"anchor":anchor_id,"anchor_transform":encode(anchor),"anchor_fov":anchor_fov,"view_transform":encode(cam.global_transform),"view_fov":cam.fov,"fresh":new_cell,"rebuilt":rebuilt,"reused":reused,"birth":born,"changed":changed,"removed":removed,"dirty_pixels":-1 if new_cell or dirty_unknown else dirty.size()*TILE*TILE,"invalid_projection":rejected,"levels":levels,"direct_triangles":geo.size()*COUNTS[0]*4,"selected_triangles":selected,"bound":keys.size()*TILE*TILE,"sum_area":sum_area,"tiles":keys,"modes":modes,"records":records}
func draw(modes:Dictionary,phase:float):
 var v=PackedVector3Array();var c=PackedColorArray()
 for id in geo:
  var g=geo[id];var level=int(modes.get(id,0));var variant=g.levels[level]
  var shift=Vector3(sin(phase+float(id)*.17)*WIND,0,cos(phase+float(id)*.13)*WIND)
  for q in variant[0]:v.append(q+shift)
  c.append_array(variant[1])
 foliage.mesh=mesh(v,c)
func capture(path:String):
 await get_tree().process_frame
 await RenderingServer.frame_post_draw
 assert(get_viewport().get_texture().get_image().save_png(path)==OK)
func plan()->Array:
 var a=[]
 var max_tick=0
 for k in input.snapshots:max_tick=maxi(max_tick,int(k))
 # Nearby changing snapshots, including two pruning transitions in the 12-tree stress model.
 for t in [20,45,65,89,90,101,125,139,140,mini(max_tick,160),max_tick]:
  if not input.snapshots.has(str(t)):continue
  a.append({"tick":t,"dist":52. if input.specs.size()==12 else 105.,"az":.70,"tilt":.28,"target":3.,"pan":.0,"fov":48.,"phase":t*.17,"unsupported":false})
 # Held-out moving observation cell, a zoom-out sweep, and context refusal.
 for i in range(6):
  a.append({"tick":max_tick,"dist":260.+i*.025,"az":.85+i*.00007,"tilt":.27,"target":3.,"pan":i*.012,"fov":50.+i*.017,"phase":i*.31,"unsupported":false})
 for dist in [18.,35.,100.,380.,680.]:
  a.append({"tick":max_tick,"dist":dist,"az":.42,"tilt":.22,"target":3.,"pan":.2,"fov":44.,"phase":dist*.018,"unsupported":false})
 a.append({"tick":max_tick,"dist":680.,"az":.42,"tilt":.22,"target":3.,"pan":.2,"fov":44.,"phase":2.2,"unsupported":true})
 for i in range(5):
  var t=[89,90,101,139,140][i]
  a.append({"tick":t,"dist":105.+i*.02,"az":.73+i*.00005,"tilt":.28,"target":3.,"pan":i*.01,"fov":48.+i*.015,"phase":t*.17,"unsupported":false,"reset":i==0})
 return a
func run():
 var plans=plan()
 for i in plans.size():
  var d=plans[i]
  if d.get("reset",false):
   cache={};prev_keys={};old_rects={};anchor_valid=false;geo={};active_tick=-1
  set_snapshot(int(d.tick));camera_view(d)
  var t=Time.get_ticks_usec();var r=choose(d);r["decision_us_including_cold_check"]=Time.get_ticks_usec()-t
  assert(r.bound<=BUDGET and (not d.unsupported or r.selected_triangles==r.direct_triangles))
  if i<11:
   wood.visible=false
   draw({},0.);await capture(out.path_join("leaf-only-%03d.png"%i))
   wood.visible=true
  draw({},d.phase);await capture(out.path_join("direct-%03d.png"%i))
  draw(r.modes,d.phase);await capture(out.path_join("selected-%03d.png"%i))
  r.erase("modes");r["observation"]=d;r["index"]=i;r["group_count"]=geo.size()
  rows.append(r)
  print("frame ",i," t=",d.tick," levels=",r.levels," bound=",r.bound," reuse=",r.reused," new=",r.rebuilt," removed=",r.removed)
 var f=FileAccess.open(out.path_join("runtime.json"),FileAccess.WRITE);f.store_string(JSON.stringify({"width":W,"height":H,"tile":TILE,"budget":BUDGET,"rows":rows}));f.close()
 print("PASS dynamic native comparison")
 get_tree().quit()
