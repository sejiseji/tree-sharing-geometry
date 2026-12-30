extends "res://PatchLab.gd"
# Independent free-view absolute screen-support profile. Not v1.2's pixel quality certificate.
const DP=0.65
const DA=0.012
const DF=0.45
const GUARD_M=0.002
const GUARD_PX=2.0
const TILE=4
const CAPS=[1.,.010,.008,.003]
var modes=["FullAuth","FarAuth","PatchAuth","SparseAuth"]
var bounds:Dictionary
var costs:Array=[]
var out:String
var anchor:Transform3D
var anchor_fov:float
var anchor_valid=false
var cached:Array=[]
var cached_reason=""
var context:String
var cell_id=0
var cell_build_us=0
var rows:Array=[]
var vwidth:int
var vheight:int
func _ready():
 super._ready()
 var args=OS.get_cmdline_user_args()
 out=args[2].path_join(species);DirAccess.make_dir_recursive_absolute(out)
 bounds=JSON.parse_string(FileAccess.get_file_as_string(args[2].path_join("bounds-"+species+".json")))
 assert(bounds.schema=="TSG-free-view-support/1" and bounds.species==species)
 var folder=root.path_join(species)
 for f in bounds.source_sha256:
  assert(FileAccess.get_sha256(folder.path_join(f))==bounds.source_sha256[f])
 var doc=GLTFDocument.new();var state=GLTFState.new()
 assert(doc.append_from_file(folder.path_join("sparse.glb"),state)==OK)
 var scene=doc.generate_scene(state);meshes["SparseAuth"]=(scene.find_child("SparseAuth",true,false) as MeshInstance3D).mesh;scene.free()
 mats["sparse"]=create_mat("res://Direct.gdshader")
 mats["sparse"].set_shader_parameter("group_motion",0.)
 mats["sparse"].set_shader_parameter("leaf_detail",0.)
 # Context pins assets, shaders, project, viewport and the source envelope. Same single tree at identity only.
 var hs=[species,RenderingServer.get_current_rendering_method(),str(get_viewport().get_visible_rect().size)]
 for f in ["res://FreeView.gd","res://Lab.gd","res://PatchLab.gd","res://Direct.gdshader","res://Cut.gdshader","res://project.godot"]:
  hs.append(FileAccess.get_sha256(f))
 hs.append(FileAccess.get_sha256(args[2].path_join("bounds-"+species+".json")))
 context=JSON.stringify(hs).sha256_text()
 costs=[triangles(meshes["FullAuth"]),triangles(meshes["FarAuth"]),triangles(meshes["CombinedAuth"])+(triangles(meshes["PatchCutAuth"]) if meshes.has("PatchCutAuth") else 0),triangles(meshes["SparseAuth"])]
 var size=get_viewport().get_visible_rect().size
 vwidth=int(size.x);vheight=int(size.y)
 assert(vwidth==vheight and vwidth%TILE==0)
 cam.far=1500.
 assert(cam.keep_aspect==Camera3D.KEEP_HEIGHT)
 # No multisample/temporal/screen-space effects allowed in this contract.
 assert(get_viewport().msaa_3d==Viewport.MSAA_DISABLED)
 assert(get_viewport().screen_space_aa==Viewport.SCREEN_SPACE_AA_DISABLED)
 # No fog/glow/SSAO/screen-space reflection are enabled by the frozen Lab environment.
func triangles(m:Mesh)->int:
 var n=0
 for i in m.get_surface_count():
  var a=m.surface_get_arrays(i)
  n+=int((a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX]!=null and not a[Mesh.ARRAY_INDEX].is_empty() else a[Mesh.ARRAY_VERTEX].size())/3)
 return n
func draw_mode(n:int):
 if n==3:
  for t in trees:
   t.wood.visible=true;t.solid.mesh=meshes["SparseAuth"];t.solid.material_override=mats["sparse"];t.solid.visible=true;t.cut.visible=false
 else:
  for t in trees:t.solid.material_override=mats["direct"]
  mode(modes[n])
func endpoints(a:float,b:float,zlo:float,zhi:float,fmin:float,fmax:float)->Vector2:
 var xlo=minf(minf(a/zlo,a/zhi),minf(b/zlo,b/zhi))
 var xhi=maxf(maxf(a/zlo,a/zhi),maxf(b/zlo,b/zhi))
 return Vector2(minf(minf(xlo*fmin,xlo*fmax),minf(xhi*fmin,xhi*fmax)),maxf(maxf(xlo*fmin,xlo*fmax),maxf(xhi*fmin,xhi*fmax)))
func project_box(box:Array,inv:Transform3D,fmin:float,fmax:float)->Dictionary:
 var l=Vector2(INF,INF);var h=Vector2(-INF,-INF)
 for i in range(8):
  var p=Vector3(box[(i>>0)&1][0],box[(i>>1)&1][1],box[(i>>2)&1][2])
  var q=inv*p
  # Chord length of relative camera rotation <= 2 sin(DA/2) times distance.
  var e=DP+2.*sin(DA/2.)*q.length()+GUARD_M
  var zlo=-q.z-e;var zhi=-q.z+e
  if zlo<=cam.near+GUARD_M or not is_finite(zhi):return {"ok":false}
  var x=endpoints(q.x-e,q.x+e,zlo,zhi,fmin,fmax)
  var y=endpoints(-q.y-e,-q.y+e,zlo,zhi,fmin,fmax)
  l=Vector2(minf(l.x,x.x+vwidth*.5),minf(l.y,y.x+vheight*.5))
  h=Vector2(maxf(h.x,x.y+vwidth*.5),maxf(h.y,y.y+vheight*.5))
 if not l.is_finite() or not h.is_finite():return {"ok":false}
 var lx=clampf(l.x-GUARD_PX,0.,vwidth);var ly=clampf(l.y-GUARD_PX,0.,vheight)
 var hx=clampf(h.x+GUARD_PX,0.,vwidth);var hy=clampf(h.y+GUARD_PX,0.,vheight)
 if lx>=hx or ly>=hy:return {"ok":true,"rect":[]}
 return {"ok":true,"rect":[floori(lx/TILE),floori(ly/TILE),ceili(hx/TILE),ceili(hy/TILE)]}
func envelope(boxes:Array,inv:Transform3D,fmin:float,fmax:float)->Dictionary:
 var w=int(vwidth/TILE);var h=int(vheight/TILE)
 var tiles=PackedByteArray();tiles.resize(w*h)
 var n=0;var rects=[]
 for b in boxes:
  var r=project_box(b,inv,fmin,fmax)
  if not r.ok:return {"ok":false,"pixels":vwidth*vheight,"rects":[]}
  if r.rect.is_empty():continue
  var q:Array=r.rect
  rects.append(q)
  for y in range(q[1],q[3]):
   for x in range(q[0],q[2]):
    var i=y*w+x
    if tiles[i]==0:tiles[i]=1;n+=1
 return {"ok":true,"pixels":n*TILE*TILE,"rects":rects}
func cell_contains()->bool:
 if not anchor_valid:return false
 if absf(cam.fov-anchor_fov)>DF-0.001:return false
 if cam.global_position.distance_to(anchor.origin)>DP-GUARD_M:return false
 return anchor.basis.get_rotation_quaternion().angle_to(cam.global_basis.get_rotation_quaternion())<=DA-0.0001
func cert_context(p:Dictionary)->bool:
 return not bool(p.shadow) and p.pass=="main" and p.variant=="Auth" and cam.fov>DF+1. and cam.fov<170.-DF and get_viewport().get_visible_rect().size==Vector2(vwidth,vheight) and cam.projection==Camera3D.PROJECTION_PERSPECTIVE and trees[0].node.global_transform==Transform3D.IDENTITY and cam.near>=.1-0.000001
func decide(p:Dictionary)->Dictionary:
 var ts=Time.get_ticks_usec();var fresh=false
 var cell_elapsed=0
 if not cert_context(p):
  anchor_valid=false
  return {"level":0,"reason":"outside_profile","cell":-1,"fresh":false,"bound":0,"rects":[],"elapsed_us":Time.get_ticks_usec()-ts,"build_us":0}
 if not cell_contains():
  fresh=true;cell_id+=1;anchor=cam.global_transform;anchor_fov=cam.fov;anchor_valid=true
  var inv=anchor.affine_inverse()
  var fmin=vheight/(2.*tan(deg_to_rad(anchor_fov+DF)/2.))
  var fmax=vheight/(2.*tan(deg_to_rad(anchor_fov-DF)/2.))
  cached=[]
  for b in bounds.levels:
   cached.append(envelope(b,inv,fmin,fmax))
  cell_elapsed=Time.get_ticks_usec()-ts
 var best=0
 for i in range(1,4):
  var b=cached[i-1]
  if b.ok and int(b.pixels)<=floori(CAPS[i]*vwidth*vheight) and costs[i]<costs[best]:best=i
 var selected={"ok":true,"pixels":0,"rects":[]} if best==0 else cached[best-1]
 return {"level":best,"reason":"absolute_support" if best>0 else "direct_support_budget","cell":cell_id,"fresh":fresh,"bound":selected.pixels,"rects":selected.rects,"all_bounds":cached.map(func(x):return {"ok":x.ok,"pixels":x.pixels}),"anchor":encode_transform(anchor),"anchor_fov":anchor_fov,"elapsed_us":Time.get_ticks_usec()-ts,"build_us":cell_elapsed}
func encode_transform(t:Transform3D)->Dictionary:
 var b=t.basis
 return {"origin":[t.origin.x,t.origin.y,t.origin.z],"x":[b.x.x,b.x.y,b.x.z],"y":[b.y.x,b.y.y,b.y.z],"z":[b.z.x,b.z.y,b.z.z]}
func plan()->Array:
 var a=[]
 # Arbitrary six-DoF pose: orbit plus vertical target/translation, varying zoom and roll.
 var ds=[18.,35.,48.,65.,85.,105.,125.,155.,180.,210.,250.,300.,350.,430.,550.]
 for i in ds.size():
  a.append({"d":ds[i],"az":.13+i*.137,"tilt":-.08+.16*sin(i*.6),"fov":41.+10.*sin(i*.44),"t":i*.163,"pan":sin(i*.7)*.8,"roll":.06*sin(i*.33),"shadow":false,"pass":"main","variant":"Auth"})
 # Closely spaced non-identical free views spanning 2+ anchor cells, variable wind phase.
 for i in range(18):
  a.append({"d":450.+i*.075,"az":1.77+i*.00042,"tilt":.05+i*.0001,"fov":55.+i*.035,"t":2.9+i*.17,"pan":.03*i,"roll":i*.0008,"shadow":false,"pass":"main","variant":"Auth"})
 # Telephoto, pan off screen, actual near-plane/behind-camera, unsupported pass, shadow.
 for i in range(10):
  a.append({"d":420.-i*39.,"az":2.3+i*.21,"tilt":.02,"fov":8.+i*7.,"t":6.+i*.13,"pan":0.4*sin(i),"roll":-.04*cos(i),"shadow":false,"pass":"main","variant":"Auth"})
 a.append({"d":45.,"az":.3,"tilt":.06,"fov":40.,"t":7.5,"pan":80.,"roll":0.,"shadow":false,"pass":"main","variant":"Auth"})
 a.append({"d":1.,"az":.4,"tilt":0.,"fov":45.,"t":7.6,"pan":0.,"roll":0.,"shadow":false,"pass":"main","variant":"Auth"})
 a.append({"d":450.,"az":1.,"tilt":.05,"fov":55.,"t":7.7,"pan":0.,"roll":0.,"shadow":true,"pass":"main","variant":"Auth"})
 a.append({"d":450.,"az":1.,"tilt":.05,"fov":55.,"t":7.8,"pan":0.,"roll":0.,"shadow":false,"pass":"reflected_request","variant":"Auth"})
 return a
func observe(p:Dictionary):
 camera(p.d,p.az,p.tilt);cam.fov=float(p.fov)
 cam.translate_object_local(Vector3(float(p.pan)*.15,0.,0.))
 cam.rotate_object_local(Vector3.UP,float(p.pan)*.012)
 cam.rotate_object_local(Vector3.FORWARD,float(p.roll))
 set_time(float(p.t));sun.shadow_enabled=bool(p.shadow)
func capture_img(path:String):
 await warm(2)
 assert(get_viewport().get_texture().get_image().save_png(path)==OK)
func run():
 for i in range(16):
  trees[i].node.visible=i==0;trees[i].node.position=Vector3.ZERO
 var plans=plan()
 for i in plans.size():
  var p=plans[i]
  observe(p)
  var r=decide(p)
  draw_mode(0);await capture_img(out.path_join("direct-%03d.png"%i))
  draw_mode(r.level);await capture_img(out.path_join("selected-%03d.png"%i))
  r["index"]=i;r["camera"]=encode_transform(cam.global_transform);r["observation"]=p;r["camera_fov"]=cam.fov;r["near"]=cam.near;r["time"]=time_v
  rows.append(r)
  print(species," ",i," L",r.level," bound=",r.bound," cell=",r.cell," new=",r.fresh," us=",r.elapsed_us)
 var f=FileAccess.open(out.path_join("runtime.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"context":context,"costs":costs,"width":vwidth,"height":vheight,"pos_radius":DP,"rot_radius":DA,"fov_radius":DF,"tile":TILE,"rows":rows}));f.close()
 print("PASS free-view ",species)
 get_tree().quit()
