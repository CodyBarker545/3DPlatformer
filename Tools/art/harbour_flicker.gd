extends SceneTree
# measure_flicker.gd for any scene and any way: how much the lower screen flickers at a run of ten metres a second.
#   Godot --fixed-fps 60 --path Game --script ../Tools/art/harbour_flicker.gd -- scene x z way_x way_z [folder for pictures]
# Prints the average change in brightness (0 to 100) of the lower screen between frames, and its share in slow flashing.
func _initialize() -> void: go.call_deferred()
func go() -> void:
	var a := OS.get_cmdline_user_args()
	var scene: String = a[0] if a.size() > 0 else "res://Scenes/Levels/HarbourStudyCliff.tscn"
	var from := Vector2(float(a[1]), float(a[2]))
	var way := Vector2(float(a[3]), float(a[4])).normalized()
	root.size = Vector2i(640, 360)
	var level = load(scene).instantiate()
	root.add_child(level)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	level.get_node("HUD").visible = false
	var cam := Camera3D.new()
	level.add_child(cam)
	cam.fov = 75
	cam.make_current()
	for i in 40: await process_frame
	var high_ := -99.0
	await physics_frame
	var frames: Array[PackedByteArray] = []
	var pictures: Array[Image] = []
	for i in 90:
		var went := i / 6.0  # Ten metres a second.
		var at := from + way * went
		var hit := root.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(at.x, 60, at.y), Vector3(at.x, -5, at.y), 1))
		high_ = lerpf(high_, hit.position.y, 0.1) if high_ > -90 else hit.position.y
		cam.global_position = Vector3(at.x, high_ + 2.4, at.y)
		cam.look_at(cam.global_position + Vector3(way.x * 10, -2.6, way.y * 10))
		await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		if a.size() > 5: pictures.append(picture.duplicate())
		picture.convert(Image.FORMAT_L8)
		frames.append(picture.get_region(Rect2i(0, 150, 640, 210)).get_data())
	# Every ninth pixel: steps from frame to frame, and how far each pixel swings over a third of a second.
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
	# Popping: how much one patch of the picture (32 by 30 points) changes from one frame to the next. A plant that jumps in stands far above the usual.
	var jumps := []
	for f in range(1, 90):
		var most := 0.0
		for by in 7:
			for bx in 20:
				var d := 0.0
				for y in range(by * 30, by * 30 + 30, 3):
					for x in range(bx * 32, bx * 32 + 32, 3): d += frames[f][y * 640 + x] - frames[f - 1][y * 640 + x]
				most = maxf(most, absf(d) / 110 / 2.55)
		jumps.append(most)
	if a.size() > 5: # The two frames around the largest jump.
		var at: int = jumps.find(jumps.max())
		for k in 2: pictures[at + k].save_png(a[5] + "/sudden%d.png" % k)
	var sorted := jumps.duplicate(); sorted.sort()
	print("SUDDEN usual %.1f, largest %.1f at frame %d" % [sorted[44], sorted[88], jumps.find(sorted[88]) + 1])
	print("FLICKER %s step %.2f swing %.1f" % ["%.0f,%.0f" % [from.x, from.y], step / count / 2.55, swing / count / 2.55])
	level.free()
	quit()
