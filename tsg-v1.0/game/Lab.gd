extends Node3D

const SCALE_UNIT := 0.20
var rng := RandomNumberGenerator.new()
var model: Node3D
var camera: Camera3D
var species := "cherry"
var stage := ""
var stage_options: Array[String] = ["", "-grown", "-pruned"]
var buttons := {}
var stages := {}
var show_foliage := true
var capture_mode := false
var status: Label
var count := 0
var bark: StandardMaterial3D
var root_mat: StandardMaterial3D
var leaf_a: StandardMaterial3D
var leaf_b: StandardMaterial3D
var leaf_c: StandardMaterial3D
var leaf_geo: SphereMesh
var snap_seq := ["cherry", "pine", "willow"]
var snapshots := 0

func _ready():
    var args := OS.get_cmdline_user_args()
    capture_mode = "--capture" in args
    if DisplayServer.get_name() == "headless" and capture_mode:
        push_error("Native renderer required")
        get_tree().quit(2)
        return
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("#182128")
    env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.environment.ambient_light_color = Color("#c5d8e8")
    env.environment.ambient_light_energy = 0.44
    add_child(env)
    var sun := DirectionalLight3D.new()
    sun.light_color = Color("#fff1da")
    sun.light_energy = 0.92
    sun.rotation_degrees = Vector3(-51,-30,0)
    sun.shadow_enabled = true
    add_child(sun)
    var fill := DirectionalLight3D.new()
    fill.light_color = Color("#9bcbe8")
    fill.light_energy = 0.46
    fill.rotation_degrees = Vector3(-25,145,0)
    add_child(fill)
    camera = Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.current = true
    add_child(camera)
    bark = mat(Color("#785142"))
    root_mat = mat(Color("#96704f"))
    leaf_geo = SphereMesh.new()
    leaf_geo.radius = 1.0
    leaf_geo.height = 2.0
    leaf_geo.radial_segments = 7
    leaf_geo.rings = 4
    var ui := CanvasLayer.new()
    add_child(ui)
    var box := VBoxContainer.new()
    box.position = Vector2(24,20)
    ui.add_child(box)
    var h := HBoxContainer.new()
    box.add_child(h)
    for n in snap_seq:
        var b := Button.new()
        b.text = n.capitalize()
        b.pressed.connect(func(): load_tree(n))
        h.add_child(b)
        buttons[n] = b
    var b := Button.new()
    b.text = "Foliage / skeleton"
    b.pressed.connect(func(): show_foliage = not show_foliage; load_tree(species))
    h.add_child(b)
    buttons["foliage"] = b
    for i in range(stage_options.size()):
        var sb := Button.new()
        sb.text = ["Profile","Grow ×2","Pruned"][i]
        var value := stage_options[i]
        sb.pressed.connect(func(): stage=value;load_tree(species))
        h.add_child(sb)
        stages[value]=sb
    status = Label.new()
    status.add_theme_font_size_override("font_size",19)
    box.add_child(status)
    load_tree("cherry")
    if capture_mode:
        call_deferred("capture_all")

func mat(color:Color)->StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = color
    m.roughness = 0.92
    return m

func branch(a:Vector3,b:Vector3,r:float,m:Material):
    var length := a.distance_to(b)
    if length < 0.0001:
        return
    var geometry := CylinderMesh.new()
    geometry.bottom_radius = r
    geometry.top_radius = r * 0.70
    geometry.height = length
    geometry.radial_segments = 8
    geometry.rings = 1
    var inst := MeshInstance3D.new()
    inst.mesh = geometry
    inst.material_override = m
    model.add_child(inst)
    var axis := (b-a).normalized()
    var right := Vector3.FORWARD.cross(axis).normalized()
    if right.length_squared() < 0.01:
        right = Vector3.RIGHT.cross(axis).normalized()
    var forward := right.cross(axis).normalized()
    inst.basis = Basis(right,axis,forward)
    inst.position = (a+b)*0.5
    # Joint cap, independent and overlapping; not a manifold union.
    var joint := MeshInstance3D.new()
    joint.mesh = leaf_geo
    joint.material_override = m
    model.add_child(joint)
    joint.position = b
    joint.scale = Vector3.ONE * r * 0.71

func leaf(p:Vector3,s:Vector3,m:Material,angle:float):
    var inst := MeshInstance3D.new()
    inst.mesh = leaf_geo
    inst.material_override = m
    model.add_child(inst)
    inst.position = p
    inst.scale = s
    inst.rotation = Vector3(rng.randf_range(-0.35,0.35),angle,rng.randf_range(-0.25,0.25))

func foliage(a:Vector3,b:Vector3, terminal:bool, radius:int):
    if not show_foliage:
        return
    var options: Array[Material] = [leaf_a,leaf_b,leaf_c]
    match species:
        "cherry":
            if not terminal:return
            for i in range(9):
                var p := b+Vector3(rng.randf_range(-0.42,0.42),rng.randf_range(-0.26,0.38),rng.randf_range(-0.42,0.42))
                var t := rng.randf_range(0.25,0.44)
                leaf(p,Vector3(t,t*0.70,t),options[i%3],rng.randf()*TAU)
        "pine":
            if not terminal:return
            for i in range(8):
                var p := b+Vector3(rng.randf_range(-0.41,0.41),rng.randf_range(-0.12,0.18),rng.randf_range(-0.41,0.41))
                leaf(p,Vector3(0.33,0.18,0.25),options[i%3],rng.randf()*TAU)
        "willow":
            if radius>1:return
            for i in range(9):
                var p := a.lerp(b,(float(i)+0.5)/9.0)+Vector3(rng.randf_range(-0.19,0.19),0,rng.randf_range(-0.19,0.19))
                leaf(p,Vector3(0.08,0.29,0.045),options[i%3],rng.randf()*TAU)

func load_tree(name:String):
    if is_instance_valid(model):
        remove_child(model)
        model.queue_free()
    model = Node3D.new()
    add_child(model)
    species = name
    rng.seed = 1991
    if name=="cherry":
        leaf_a=mat(Color("#efa3b6")); leaf_b=mat(Color("#f7ced4")); leaf_c=mat(Color("#cd7893"))
    elif name=="pine":
        leaf_a=mat(Color("#54765d")); leaf_b=mat(Color("#78945f")); leaf_c=mat(Color("#355b4a"))
    else:
        leaf_a=mat(Color("#9ab861")); leaf_b=mat(Color("#6f9c62")); leaf_c=mat(Color("#c0c980"))
    var file := FileAccess.open("res://generated/"+name+stage+".csv",FileAccess.READ)
    assert(file != null)
    file.get_line()
    var min_p := Vector3.ZERO
    var max_p := Vector3.ZERO
    count = 0
    while not file.eof_reached():
        var row := file.get_csv_line()
        if row.size()<10:continue
        var a := Vector3(float(row[2]),float(row[3]),float(row[4]))*SCALE_UNIT
        var b := Vector3(float(row[5]),float(row[6]),float(row[7]))*SCALE_UNIT
        var radius := int(row[8])
        var is_root := row[1]=="root"
        branch(a,b,float(radius)*0.052,root_mat if is_root else bark)
        if not is_root:foliage(a,b,row[9]=="1",radius)
        min_p=min_p.min(a).min(b)
        max_p=max_p.max(a).max(b)
        count+=1
    var center := (min_p+max_p)*0.5
    var ext := max_p-min_p
    camera.position = center+Vector3(14,6,19)
    camera.look_at(center)
    camera.size = max(ext.y*1.44+2.0,max(ext.x,ext.z)*1.10+2.0)
    status.text = "%s%s  |  %d sections  |  crown / roots" % [name.capitalize(),stage,count]
    print("loaded ",name,stage," sections=",count," foliage=",show_foliage)
    # Four collar-plane corner markers instead of a solid ground hiding roots.
    var half := maxf(absf(min_p.x),absf(max_p.x))+0.5
    var half_z := maxf(absf(min_p.z),absf(max_p.z))+0.5
    var guide := mat(Color("#42535a"))
    for q in [Vector3(half,0,half_z),Vector3(-half,0,half_z),Vector3(-half,0,-half_z),Vector3(half,0,-half_z)]:
        var x_sign := signf(q.x)
        var z_sign := signf(q.z)
        branch(q,q-Vector3(x_sign*0.7,0,0),0.014,guide)
        branch(q,q-Vector3(0,0,z_sign*0.7),0.014,guide)

func capture_all():
    for n in snap_seq:
        stages[""].pressed.emit()
        buttons[n].pressed.emit()
        if species!=n or stage!="" or count<=0:
            push_error("species button failed");get_tree().quit(2);return
        for f in [true,false]:
            if show_foliage!=f:
                buttons["foliage"].pressed.emit()
            await capture_one(n+("-foliage" if f else "-skeleton"))
        # Exercise real stage buttons and ensure stage-specific section counts.
        var profile_count := count
        stages["-grown"].pressed.emit()
        if count<=profile_count or stage!="-grown":
            push_error("growth button failed");get_tree().quit(2);return
        await capture_one(n+"-grown")
        stages["-pruned"].pressed.emit()
        if count>=profile_count or stage!="-pruned":
            push_error("prune button failed");get_tree().quit(2);return
        await capture_one(n+"-pruned")
    print("CAPTURE PASS ",snapshots)
    get_tree().quit()

func capture_one(name:String):
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    var path: String = "res://captures/"+name+".png"
    var picture := get_viewport().get_texture().get_image()
    if picture.save_png(path)!=OK:
        push_error("capture failed");get_tree().quit(2);return
    snapshots+=1
