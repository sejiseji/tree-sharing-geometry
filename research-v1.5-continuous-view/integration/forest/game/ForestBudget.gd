extends "res://FreeView.gd"
# One primary viewport; sum is not used for overlapping screen support.
const COUNT=4
const GLOBAL_CAP=.010
var forest_transforms:Array=[]
var forest_rows:Array=[]
var forest_cache:Array=[]
var forest_poses:Array=[]
func draw_tree(i:int,n:int):
 var t=trees[i];t.wood.visible=true;t.solid.visible=true;t.cut.visible=false
 t.solid.material_override=mats["sparse"] if n==3 else mats["direct"]
 match n:
  0:t.solid.mesh=meshes["FullAuth"]
  1:t.solid.mesh=meshes["FarAuth"]
  2:
   t.solid.mesh=meshes["CombinedAuth"]
   if meshes.has("PatchCutAuth"):
    t.cut.visible=true;t.cut.mesh=meshes["PatchCutAuth"];t.cut.material_override=mats["cutAuth"]
  3:t.solid.mesh=meshes["SparseAuth"]
func scene_poses()->Array:
 var p=[]
 for i in range(COUNT):p.append(trees[i].node.global_transform)
 return p
func tile_indices(rects:Array)->PackedInt32Array:
 var w=int(vwidth/TILE);var h=int(vheight/TILE)
 var used=PackedByteArray();used.resize(w*h);var out=PackedInt32Array()
 for r in rects:
  for y in range(r[1],r[3]):
   for x in range(r[0],r[2]):
    var idx=y*w+x
    if used[idx]==0:used[idx]=1;out.append(idx)
 return out
func decide_forest(p:Dictionary)->Dictionary:
 var started=Time.get_ticks_usec();var new_cell=false
 var levels=[0,0,0,0];var poses=scene_poses()
 if p.shadow or p.pass!="main" or p.variant!="Auth" or cam.projection!=Camera3D.PROJECTION_PERSPECTIVE or get_viewport().get_visible_rect().size!=Vector2(vwidth,vheight) or cam.fov<=DF+1. or cam.fov>=170.-DF:
  anchor_valid=false
  return {"levels":levels,"bound":0,"rects":[],"reason":"unsupported","fresh":false,"cell":-1,"selection_us":Time.get_ticks_usec()-started,"triangle_cost":COUNT*costs[0]}
 if not cell_contains() or poses!=forest_poses:
  new_cell=true;cell_id+=1;anchor=cam.global_transform;anchor_fov=cam.fov;anchor_valid=true;forest_poses=poses
  var fmin=vheight/(2.*tan(deg_to_rad(anchor_fov+DF)/2.))
  var fmax=vheight/(2.*tan(deg_to_rad(anchor_fov-DF)/2.))
  forest_cache=[]
  for i in range(COUNT):
   for n in range(1,4):
    var local_to_camera=anchor.affine_inverse()*poses[i]
    var b=envelope(bounds.levels[n-1],local_to_camera,fmin,fmax)
    if b.ok and int(b.pixels)<=floori(CAPS[n]*vwidth*vheight) and costs[n]<costs[0]:
     var ix=tile_indices(b.rects)
     assert(ix.size()*TILE*TILE==b.pixels)
     forest_cache.append({"tree":i,"level":n,"rects":b.rects,"tiles":ix,"pixels":b.pixels,"gain":costs[0]-costs[n]})
 var tile_count=0
 var max_tiles=floori(GLOBAL_CAP*vwidth*vheight/(TILE*TILE))
 var used=PackedByteArray();used.resize(int(vwidth/TILE)*int(vheight/TILE))
 var selected_rects=[];var selected_parts=[];var total_candidate_px=0
 while true:
  var best=-1;var best_added=0;var best_ratio=-1.
  for j in range(forest_cache.size()):
   var c=forest_cache[j]
   if levels[c.tree]!=0:continue
   var added=0
   for k in c.tiles:
    if used[k]==0:added+=1
   if tile_count+added>max_tiles:continue
   var ratio=float(c.gain)/maxi(1,added)
   if ratio>best_ratio:best_ratio=ratio;best=j;best_added=added
  if best<0:break
  var c=forest_cache[best];levels[c.tree]=c.level;tile_count+=best_added;total_candidate_px+=c.pixels
  selected_rects.append_array(c.rects)
  for k in c.tiles:used[k]=1
  selected_parts.append({"tree":c.tree,"level":c.level,"candidate_px":c.pixels,"new_px":best_added*TILE*TILE})
 var tri=0
 for n in levels:tri+=costs[n]
 assert(tile_count*TILE*TILE<=floori(GLOBAL_CAP*vwidth*vheight) and tri<=COUNT*costs[0])
 return {"levels":levels,"bound":tile_count*TILE*TILE,"sum_part_bounds":total_candidate_px,"rects":selected_rects,"parts":selected_parts,"fresh":new_cell,"cell":cell_id,"reason":"forest_union","triangle_cost":tri,"selection_us":Time.get_ticks_usec()-started}
func forest_plan()->Array:
 var a=[]
 var ds=[30.,65.,105.,155.,200.,250.,300.,350.,400.,450.,500.,600.,800.]
 for i in range(ds.size()):
  a.append({"d":ds[i],"az":.04+.15*sin(i*.3),"tilt":.01,"fov":42.+8.*sin(i*.31),"t":i*.13,"pan":0.,"roll":.015*sin(i*.2),"shadow":false,"pass":"main","variant":"Auth"})
 for i in range(8):
  a.append({"d":375.+i*.07,"az":.14+i*.00035,"tilt":.01,"fov":50.+i*.035,"t":2.+i*.13,"pan":.02*i,"roll":i*.0002,"shadow":false,"pass":"main","variant":"Auth"})
 # identical camera; change pose of one tree to invalidate cached union.
 a.append({"d":375.49,"az":.14245,"tilt":.01,"fov":50.245,"t":3.1,"pan":.14,"roll":.0014,"shadow":false,"pass":"main","variant":"Auth","move_tree":true})
 a.append({"d":375.49,"az":.14245,"tilt":.01,"fov":50.245,"t":3.2,"pan":.14,"roll":.0014,"shadow":true,"pass":"main","variant":"Auth"})
 a.append({"d":375.49,"az":.14245,"tilt":.01,"fov":50.245,"t":3.3,"pan":.14,"roll":.0014,"shadow":false,"pass":"reflected_request","variant":"Auth"})
 return a
func run():
 var pos=[Vector3(-8.,0.,0.),Vector3(5.,0.,-55.),Vector3(0.,0.,-120.),Vector3(8.,0.,-200.)]
 for i in range(16):
  trees[i].node.visible=i<COUNT
  if i<COUNT:
   trees[i].node.position=pos[i];trees[i].node.rotation.y=.19*float(i)
 var ps=forest_plan()
 for i in range(ps.size()):
  var p=ps[i]
  if p.has("move_tree"):trees[2].node.position.x+=1.25
  observe(p);var r=decide_forest(p)
  for k in range(COUNT):draw_tree(k,0)
  await capture_img(out.path_join("forest-direct-%03d.png"%i))
  for k in range(COUNT):draw_tree(k,r.levels[k])
  await capture_img(out.path_join("forest-selected-%03d.png"%i))
  r.index=i;r.observation=p;r.camera=encode_transform(cam.global_transform)
  r.poses=scene_poses().map(func(x):return encode_transform(x))
  forest_rows.append(r)
  print("FOREST ",i," ",r.levels," bound ",r.bound," sum ",r.get("sum_part_bounds",0)," cell ",r.cell," fresh ",r.fresh)
 var f=FileAccess.open(out.path_join("forest-runtime.json"),FileAccess.WRITE)
 f.store_string(JSON.stringify({"width":vwidth,"height":vheight,"tile":TILE,"budget_fraction":GLOBAL_CAP,"costs":costs,"context":context,"rows":forest_rows}));f.close()
 print("PASS forest-union")
 get_tree().quit()
