extends SceneTree
func _init():
 var args=OS.get_cmdline_user_args()
 var p=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 var keys=[]
 for e in p:keys.append(JSON.stringify([e.d,e.az,e.tilt,e.fov,e.t,e.shadow,e.pass,e.variant]))
 var f=FileAccess.open(args[1],FileAccess.WRITE);f.store_string(JSON.stringify(keys));f.close()
 quit()
