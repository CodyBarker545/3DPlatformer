extends SceneTree
# How much the picture flickers while he runs along the wharf, for the sake of players' eyes.
#   Godot --fixed-fps 60 --path Game --script ../Tools/measure_flicker.gd -- [scene] [x|z] [folder for pictures] [style number, for StyleTest] [water number, for StyleTest]
# Prints the average change in brightness (0 to 100) of the lower screen between frames, and its share in slow flashing.
func _initialize() -> void: go.call_deferred()
func go() -> void:
	var a := OS.get_cmdline_user_args()
	var scene: String = a[0] if a.size() > 0 else "res://Scenes/Levels/WharfLevel.tscn"
	var along := a.size() < 2 or a[1] == "x"
	root.size = Vector2i(640, 360)
	var level = load(scene).instantiate()
	root.add_child(level)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	level.get_node("HUD").visible = false
	var cam := Camera3D.new()
	level.add_child(cam)
	cam.fov = 75
	cam.make_current()
	if a.size() > 3: level.get_node("StyleSwitcher").Show(int(a[3]))
	if a.size() > 4: level.get_node("StyleSwitcher").ShowWater(int(a[4]))
	for i in 20: await process_frame
	var frames: Array[PackedByteArray] = []
	for i in 90:
		var went := i / 6.0  # Ten metres a second.
		cam.global_position = Vector3(14 + went, 2.8, 73) if along else Vector3(12, 2.8, 78 - went)
		cam.look_at(cam.global_position + (Vector3(10, -2.6, 0) if along else Vector3(0, -2.6, -10)))
		await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		if i == 45 and a.size() > 2: picture.save_png(a[2] + "/flicker.png")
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
	print("FLICKER %s step %.2f swing %.1f" % ["x" if along else "z", step / count / 2.55, swing / count / 2.55])
	level.free()
	quit()
