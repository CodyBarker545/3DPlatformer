extends SceneTree
# Step 1 of the shore map: a straight-down picture of the village, sea in magenta, 0.5 m a pixel, 300 m across. Needs a window.
#   Godot --path Game --script ../Tools/art/shore_map.gd -- PICTURE.png   then   python Tools/art/shore_map.py PICTURE.png
# For another level, change the scene and the names of its land and sea nodes.
func _initialize() -> void: go.call_deferred()
func go() -> void:
	root.size = Vector2i(600, 600); root.msaa_3d = Viewport.MSAA_DISABLED
	var level: Node = load("res://Scenes/Levels/Village.tscn").instantiate(); root.add_child(level); current_scene = level
	for i in 60: await physics_frame
	for l in root.find_children("*", "CanvasLayer", true, false): l.visible = false
	var g: Node = level.get_node("Ground")
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(1, 0, 1); m.disable_fog = true
	for n in ["Sea", "FarSea"]: g.get_node(n).material_override = m
	for n in level.get_children():
		if n is Node3D and not n.name in ["Ground", "Lighthouse", "Rocks"]: n.visible = false
	level.get_node("WorldEnvironment").environment = Environment.new()
	var cam := Camera3D.new(); level.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 300; cam.far = 400
	cam.global_position = Vector3(0, 200, 0); cam.rotation_degrees = Vector3(-90, 0, 0); cam.current = true
	for i in 20: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0]); quit()
