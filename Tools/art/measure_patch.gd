extends SceneTree
# How calm and how heavy the village ground is.
#   Godot --fixed-fps 60 --path Game --script ../Tools/art/measure_patch.gd -- flicker [scene] [parts to hide]    as Tools/measure_flicker.gd, at the red house
#   Godot --disable-vsync --path Game --script ../Tools/art/measure_patch.gd -- load [scene]       graphics time and memory at 1920 x 1080, turning once round
# flicker: average change in brightness (0 to 100) of the lower screen between frames, and its share in slow flashing.
# "standing still" has no movement but the wind and the water. "super" in the list draws four times the pixels: what then goes away was shimmer.
const RUNS := {"standing still": [Vector3(-18.0, 6.8, -9.0), Vector3.ZERO], "along the lane": [Vector3(-34, 6.8, 0.4), Vector3(1, 0, 0)], "across the lane": [Vector3(-22.4, 6.8, -10), Vector3(0, 0, 1)], "under the step": [Vector3(-16, 2.8, 3.6), Vector3(-0.8, 0, 0.6)]}
func _initialize() -> void: go.call_deferred()
func go() -> void:
	var a := OS.get_cmdline_user_args()
	var art = load(a[1] if a.size() > 1 else "res://Scenes/Levels/Village.tscn").instantiate()
	root.size = Vector2i(640, 360) if a[0] == "flicker" else Vector2i(1920, 1080)
	root.add_child(art)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if "super" in a: root.scaling_3d_scale = 2.0
	for one in Array(a.slice(2)).filter(func(n): return n != "super"): art.get_node("Ground/Land/" + one).visible = false # To see what each part adds, such as Growth.
	for layer in art.find_children("*", "CanvasLayer", true, false): layer.visible = false
	var cam := Camera3D.new()
	art.add_child(cam)
	cam.fov = 75
	cam.make_current()
	if a[0] == "flicker":
		for run in RUNS: await flicker(cam, run, RUNS[run][0], RUNS[run][1])
	else:
		await load_of(cam)
	art.free()
	quit()

func flicker(cam: Camera3D, title: String, from: Vector3, way: Vector3) -> void:
	cam.global_position = from
	for i in 20: await process_frame
	var frames: Array[PackedByteArray] = []
	for i in 90:
		cam.global_position = from + way * (i / 6.0) # Ten metres a second.
		cam.look_at(cam.global_position + (way if way else Vector3(-0.47, 0, 0.88)) * 10.0 + Vector3.DOWN * 2.6)
		await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_L8)
		frames.append(picture.get_region(Rect2i(0, 150, 640, 210)).get_data())
	var step := 0.0
	var swing := 0.0
	var count := 0
	for p in range(0, frames[0].size(), 9):
		count += 1
		for f in range(1, 90): step += absf(frames[f][p] - frames[f - 1][p]) / 89.0
		for w in range(0, 90, 18):
			var low := 255
			var high := 0
			for f in range(w, w + 18):
				low = mini(low, frames[f][p]); high = maxi(high, frames[f][p])
			swing += (high - low) / 5.0
	print("FLICKER %s: step %.2f swing %.1f" % [title, step / count / 2.55, swing / count / 2.55])

func load_of(cam: Camera3D) -> void:
	var view := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	cam.global_position = Vector3(-18.0, 7.9, -11.2)
	for i in 120: await process_frame
	var times: Array[float] = []
	var worst := 0.0
	var most := 0
	var began := Time.get_ticks_usec()
	for i in 720:
		cam.rotation = Vector3(-0.25, i / 720.0 * TAU, 0)
		var t := Time.get_ticks_usec()
		await process_frame
		worst = maxf(worst, (Time.get_ticks_usec() - t) / 1000.0)
		most = maxi(most, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		times.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
	var took := (Time.get_ticks_usec() - began) / 1e6
	times.sort()
	print("LOAD %.0f fps on average, slowest frame %.1f ms; graphics %.2f ms in the middle, %.2f ms at the 99th percent" % [720 / took, worst, times[360], times[712]])
	print("LOAD textures %.1f MB, buffers %.1f MB, %d draw calls, %d triangles at most, shadows included" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		most])
