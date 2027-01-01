extends SceneTree
# Pictures and frame times of the harbour west cliff. Opens a window; not headless.
#   Godot --path Game --resolution 1280x720 --disable-vsync --script ../Tools/art/harbour_cliff_review.gd -- OUTFOLDER [only=top,corner] [paint] [bench]
# Cameras are x east, height, z south. "play" shots go through the player's own camera: where he stands and which way he looks.
const FREE := {"c_road": [Vector3(-12.9, 6.0, -11.0), Vector3(-11.4, 3.9, -14.4)], "c_turf": [Vector3(-14.5, 11.2, -31.5), Vector3(-15.8, 8.3, -28.2)], "c_beach": [Vector3(-3.5, 2.8, 1.8), Vector3(-4.4, 0.2, -1.2)], "c_water": [Vector3(-4.5, 2.6, 0.2), Vector3(-5.0, -0.3, 3.4)], "c_bank": [Vector3(-12.6, 6.2, -5.0), Vector3(-9.3, 3.0, -4.2)], "c_rock": [Vector3(-11.9, 12.2, -37.4), Vector3(-15.0, 10.6, -39.6)], "gull": [Vector3(-13.0, 12.5, -36), Vector3(-15.8, 10.6, -39.2)], "scree": [Vector3(-16.2, 8.2, -12.5), Vector3(-18.9, 6.6, -16.9)], "shelf": [Vector3(-3.5, 2.6, 0.6), Vector3(-7.5, 0.3, 2.4)], "sound": [Vector3(-3.0, 2.2, 3.2), Vector3(0.6, 0.2, -0.6)], "lipa": [Vector3(3.5, 7.6, -18.3), Vector3(3.5, 5.9, -23)], "lipb": [Vector3(-10.5, 6.5, -12.0), Vector3(-15.0, 5.0, -15)], "lipc": [Vector3(-16.5, 5.0, 1.5), Vector3(-21.5, 3.4, -4)], "startbank": [Vector3(-10.5, 4.6, 1.5), Vector3(-9.0, 2.6, -5)], "startup": [Vector3(-12, 30, 12), Vector3(-13, 2, -12)], "whole": [Vector3(-12, 25, -8), Vector3(-39, 20, -60)], "top": [Vector3(-42, 120, -62), Vector3(-42, 0, -62.01)], "pair": [Vector3(-26, 17, -35), Vector3(-32.5, 20, -55)], "join": [Vector3(-27, 15, -45), Vector3(-31.5, 18, -54)], "corner": [Vector3(-9.5, 17, -44.5), Vector3(-22, 20, -53)], "headon": [Vector3(-22, 17, -30), Vector3(-29, 20, -51)], "angle": [Vector3(4, 31, -6), Vector3(-39, 17, -60)], "near4": [Vector3(-12.5, 13.2, -39.5), Vector3(-15.6, 10.9, -42)], "near10": [Vector3(-11, 15.5, -35), Vector3(-16, 11, -43)], "near40": [Vector3(3, 24, -10), Vector3(-16, 11, -43)], "stones": [Vector3(-5, 2.6, 1.2), Vector3(-7, 0.3, -1.6)], "shallows": [Vector3(-3, 3.0, 0.5), Vector3(-6, -0.2, 5)], "bank": [Vector3(-12, 7, -26), Vector3(-17, 6.5, -29)], "sea": [Vector3(-92, 24, -14), Vector3(-44, 16, -62)]}
const PLAY := {"foot": [Vector2(-18.5, 45.5), 30.0], "ten": [Vector2(-30.5, 46), 0.0], "road": [Vector2(-14.5, 36), 25.0], "start": [Vector2(-14.9, 8), 0.0], "beach": [Vector2(-3.5, 2.6), -40.0]}

func _initialize() -> void: go.call_deferred()

func go() -> void:
	var words := OS.get_cmdline_user_args()
	var out := words[0]
	var views := {}
	var only := PackedStringArray()
	for w in words:
		if w.begins_with("only="): only = w.trim_prefix("only=").split(",")
	var level: Node = load("res://Scenes/Levels/HarbourStudyCliff.tscn").instantiate()
	root.add_child(level)
	current_scene = level
	await physics_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	level.get_node("HUD").visible = false
	var land := level.get_node("Land")
	level.get_node("WestCliff").show_bare("paint" not in words)
	for w in words: # detail=0.5 calm=0.5: the two style values.
		if w.begins_with("detail="): level.get_node("Surfaces").small_detail = float(w.trim_prefix("detail="))
		if w.begins_with("calm="): level.get_node("Surfaces").color_calm = float(w.trim_prefix("calm="))
	for w in words: # try=split2,house,ground,kit: what one saving is worth, without changing the scene.
		if not w.begins_with("try="): continue
		for what in w.trim_prefix("try=").split(","):
			var air: Environment = level.get_node("WorldEnvironment").environment
			if what == "ssil": air.ssil_enabled = false
			if what == "ssao": air.ssao_enabled = false
			if what == "glow": air.glow_enabled = false
			if what == "msaa": level.get_viewport().msaa_3d = Viewport.MSAA_DISABLED
			if what == "nosea": for w2 in ["NearSea", "FarSeaN", "FarSeaS", "FarSeaW", "FarSeaE"]: level.get_node(w2).hide()
			if what == "noplants": land.plants.hide()
			if what == "nohouses": level.get_node("Houses").hide()
			if what == "nofill": level.get_node("FrogFill").hide()
			if what == "noland": land.get_node("Ground").hide(); land.get_node("Cliffs").hide()
			if what == "split2": level.get_node("Sun").directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
			for thing: GeometryInstance3D in {"house": level.get_node("Houses"), "ground": land.get_node("Ground"), "cliff": land.get_node("Cliffs"), "kit": land.plants}.get(what, Node3D.new()).find_children("*", "GeometryInstance3D", true, false):
				thing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var player: CharacterBody3D = level.get_node("Player")
	var own: Camera3D = player.get_node("CameraPivot/SpringArm3D/Camera3D")
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.fov = 60
	cam.far = 2000
	for i in 30: await process_frame
	for shot in FREE.keys() + PLAY.keys():
		if only and shot not in only: continue
		if shot in FREE:
			cam.look_at_from_position(FREE[shot][0], FREE[shot][1], Vector3.UP if shot != "top" else Vector3.FORWARD)
			cam.projection = Camera3D.PROJECTION_ORTHOGONAL if shot == "top" else Camera3D.PROJECTION_PERSPECTIVE
			if shot == "top": cam.size = 150
			cam.make_current()
		else:
			var p: Vector2 = PLAY[shot][0]
			var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 60, -p.y), Vector3(p.x, -5, -p.y), 1, [player.get_rid()]))
			if shot != "spawn": # "spawn" is exactly what he sees when the level opens.
				player.global_position = hit.position + Vector3.UP * 0.1
				player.velocity = Vector3.ZERO
				player.get_node("CameraPivot").global_rotation.y = deg_to_rad(PLAY[shot][1])
			own.make_current()
		for i in 50: await physics_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out + "/" + shot + ".png")
		var eye := root.get_camera_3d()
		var ahead := eye.global_position - eye.global_basis.z * 10.0
		views[shot] = {"at": [eye.global_position.x, eye.global_position.y, eye.global_position.z], "to": [ahead.x, ahead.y, ahead.z], "fov": eye.fov}
		var drawn := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		var shade := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		var calls := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
		if "outline" in words and shot == "angle": # The shape alone: the cliff black on white.
			var ink := StandardMaterial3D.new(); ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ink.albedo_color = Color.BLACK; ink.disable_fog = true
			for thing in level.find_children("*", "GeometryInstance3D", true, false): thing.visible = level.get_node("WestCliff").is_ancestor_of(thing); thing.material_override = ink
			var sky := Environment.new(); sky.background_mode = Environment.BG_COLOR; sky.background_color = Color.WHITE; level.get_node("WorldEnvironment").environment = sky
			for i in 10: await process_frame
			root.get_texture().get_image().save_png(out + "/outline.png")
		if "bench" in words: # The view turns slowly while it is timed.
			RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)
			var times := []; var gpu := []
			var now := Time.get_ticks_usec()
			var pivot: Node3D = player.get_node("CameraPivot")
			for i in 240:
				if shot in PLAY: pivot.rotate_y(0.004 if i % 120 < 60 else -0.004)
				else: cam.translate(Vector3(0.02 if i < 120 else -0.02, 0, 0))
				await process_frame
				var next := Time.get_ticks_usec()
				times.append((next - now) * 0.001); gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid())); now = next
			times.sort(); gpu.sort()
			print("FRAME %-7s median %.2f ms, 95%% %.2f ms, graphics %.2f ms, triangles %d and %d in shadows, %d draws" % [shot, times[120], times[228], gpu[120], drawn, shade, calls])
		else:
			print("SHOT %-7s triangles %d and %d in shadows, %d draws" % [shot, drawn, shade, calls])
	FileAccess.open(out + "/views.json", FileAccess.WRITE).store_string(JSON.stringify(views)) # For harbour_cliff_match.py.
	level.free()
	quit()
