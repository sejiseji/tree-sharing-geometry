extends Node3D
var materials: Array[ShaderMaterial] = []
var instances: Array[MeshInstance3D] = []
var meshes: Array[Mesh] = []
var texture: ImageTexture
var states := ["summer","early","late","golden","shade","individual"]
var labels := ["SUMMER / base palette","EARLY AUTUMN / group factors","LATE AUTUMN / individual responses","GOLDEN LIGHT / common factor","LOCAL SHADE / world region","INDIVIDUAL / phenology"]
var label: Label
var cap := false
func _ready():
    cap = "--capture" in OS.get_cmdline_user_args()
    var env := WorldEnvironment.new()
    env.environment = Environment.new()
    env.environment.background_mode = Environment.BG_COLOR
    env.environment.background_color = Color("#899ba1")
    env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.environment.ambient_light_color = Color("#f2eee0")
    env.environment.ambient_light_energy = 0.48
    add_child(env)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-46,-32,0)
    sun.light_color = Color("#fff4e0")
    sun.light_energy = 0.97
    sun.shadow_enabled = true
    sun.directional_shadow_max_distance = 45.0
    add_child(sun)
    var fill := DirectionalLight3D.new()
    fill.rotation_degrees = Vector3(-31,142,0)
    fill.light_color = Color("#d4e6ff")
    fill.light_energy = 0.29
    add_child(fill)
    var cam := Camera3D.new()
    cam.projection = Camera3D.PROJECTION_ORTHOGONAL
    cam.size = 18.4
    cam.position = Vector3(5.0,10.8,32.0)
    add_child(cam)
    cam.look_at(Vector3(0,5.2,0))
    cam.current = true
    var ground := MeshInstance3D.new()
    var plane := PlaneMesh.new()
    plane.size = Vector2(180,180)
    ground.mesh = plane
    ground.position.y = -0.2
    var mat := StandardMaterial3D.new()
    mat.albedo_color = Color("#49594d")
    mat.roughness = 1.0
    ground.material_override = mat
    add_child(ground)
    var scene := load("res://forest.glb") as PackedScene
    assert(scene != null)
    var forest := scene.instantiate()
    add_child(forest)
    collect(forest)
    assert(instances.size() == 1)
    var bytes := FileAccess.get_file_as_bytes("res://summer.rgba")
    assert(bytes.size() > 0 and bytes.size()%4 == 0)
    texture = ImageTexture.create_from_image(Image.create_from_data(bytes.size()/4,1,false,Image.FORMAT_RGBA8,bytes))
    for m in instances:
        meshes.append(m.mesh)
        var sm := ShaderMaterial.new()
        sm.shader = load("res://palette.gdshader")
        sm.set_shader_parameter("palette",texture)
        m.material_override = sm
        materials.append(sm)
    var layer := CanvasLayer.new()
    add_child(layer)
    label = Label.new()
    label.position = Vector2(20,18)
    label.add_theme_color_override("font_color",Color.WHITE)
    label.add_theme_color_override("font_shadow_color",Color.BLACK)
    label.add_theme_constant_override("shadow_offset_x",2)
    label.add_theme_constant_override("shadow_offset_y",2)
    label.add_theme_font_size_override("font_size",22)
    layer.add_child(label)
    label.visible = not cap
    choose(0)
    if cap: call_deferred("capture")
func collect(n:Node):
    if n is MeshInstance3D: instances.append(n)
    for c in n.get_children(): collect(c)
func choose(i:int):
    var bytes := FileAccess.get_file_as_bytes("res://"+states[i]+".rgba")
    assert(bytes.size() == texture.get_width()*4)
    texture.update(Image.create_from_data(texture.get_width(),1,false,Image.FORMAT_RGBA8,bytes))
    for j in range(instances.size()):
        assert(instances[j].mesh == meshes[j])
    label.text = labels[i]+"    1–6: change shared colour state"
func _unhandled_key_input(event:InputEvent):
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode >= KEY_1 and event.keycode <= KEY_6: choose(event.keycode-KEY_1)
func capture():
    var out := ProjectSettings.globalize_path("res://../results")
    for i in range(states.size()):
        choose(i)
        for k in range(4): await RenderingServer.frame_post_draw
        var img := get_viewport().get_texture().get_image()
        assert(img.get_width()==1280 and img.get_height()==720)
        assert(img.save_png(out.path_join(states[i]+".png"))==OK)
        print("rendered ",states[i]," fixed resource ",meshes[0].get_instance_id()," palette size ",texture.get_width())
    get_tree().quit()
