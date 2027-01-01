extends SceneTree
# Pictures and frame times of the harbour land study. Opens a window; not headless.
#   Godot --path Game --resolution 1280x720 --disable-vsync --script ../Tools/art/harbour_review.gd -- OUTFOLDER [only=top,corner] [grey] [bench]
# Cameras are x east, height, z south. "play" shots go through the player's own camera: where he stands and which way he looks.
const FREE := {"top": [Vector3(0, 190, -48), Vector3(0, 0, -48.01)], "bay": [Vector3(29, 30, 84), Vector3(-7, 14, -24)], "high": [Vector3(44, 62, 42), Vector3(-10, 10, -38)],
	"corner": [Vector3(-7.5, 15.5, -37), Vector3(-27, 18.5, -54)], "cliff": [Vector3(-50, 13.5, -24), Vector3(-53, 21, -52)], "east": [Vector3(24, 14, -18), Vector3(27, 20, -52)]}
const PLAY := {"spawn": [Vector2(-14.9, 8), 0.0], "road": [Vector2(-14.5, 36), 25.0], "foot": [Vector2(-18.5, 45.5), 20.0], "ledge": [Vector2(-32, 48.2), -60.0], "crown": [Vector2(-18.6, 64), 190.0], "close": [Vector2(-21, 44.5), 70.0], "start": [Vector2(-14.9, 8), 5.0], "path": [Vector2(-10, 56), 150.0],
	"bend": [Vector2(-10.5, 18), -5.0], "spine": [Vector2(19.2, 1.6), 0.0], "midspine": [Vector2(21, 17.2), 15.0], "beach": [Vector2(-9, 2.5), 10.0], "west": [Vector2(-44, 14), 0.0], "field": [Vector2(10, 13), -60.0], "down": [Vector2(-10.5, 35), 190.0], "gully": [Vector2(4, 30), 190.0]}

func _initialize() -> void: go.call_deferred()

func go() -> void:
	var words := OS.get_cmdline_user_args()
	var out := words[0]
	var only := PackedStringArray()
	for w in words:
		if w.begins_with("only="): only = w.trim_prefix("only=").split(",")
	var level: Node = load("res://Scenes/Levels/HarbourStudy.tscn").instantiate()
	root.add_child(level)
	current_scene = level
	await physics_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	level.get_node("HUD").visible = false
	var land := level.get_node("Land")
	if "grey" in words: land.show_finished(false)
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
		var drawn := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		var shade := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
		var calls := RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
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
	level.free()
	quit()
