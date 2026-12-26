extends SceneTree
# Saves what the player sees in a level, from the real gameplay camera. Opens a window for a few seconds; not headless.
#   Godot --fixed-fps 60 --path Game --script ../Tools/take_picture.gd -- <scene> <picture.png> [at=x,y,z] [turn=degrees] [run=seconds] [wait=seconds]
# scene: a name in Scenes/Levels such as WharfLevel, or a res:// path. at: where he stands. turn: which way he looks, 0 is north (-z), 90 is west.
# run: he runs forward this long and the picture is taken while he runs. wait: settling time first, 1 by default.
func _initialize() -> void: go.call_deferred()

func go() -> void:
	var words := PackedStringArray()
	var options := {}
	for word in OS.get_cmdline_user_args():
		if word.get_slice("=", 0) in ["at", "turn", "run", "wait"] and "=" in word:
			options[word.get_slice("=", 0)] = word.get_slice("=", 1)
		else:
			words.append(word)
	if words.size() != 2: return stop("needs a scene and a picture file")
	var path := words[0] if words[0].begins_with("res://") else "res://Scenes/Levels/%s.tscn" % words[0]
	if not ResourceLoader.exists(path): return stop("no scene at " + path)
	root.size = Vector2i(1280, 720)
	var level: Node = load(path).instantiate()
	root.add_child(level)
	current_scene = level
	await physics_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE # Leaves the developer's mouse alone. The crosshair hides with it.
	var player := level.get_node_or_null("Player") as CharacterBody3D
	if player == null: return stop("no Player in " + path)
	if "at" in options:
		var at: PackedStringArray = options["at"].split(",")
		if at.size() != 3: return stop("at needs x,y,z")
		player.global_position = Vector3(float(at[0]), float(at[1]), float(at[2]))
		player.velocity = Vector3.ZERO
	if "turn" in options:
		(player.get_node("CameraPivot") as Node3D).global_rotation.y = deg_to_rad(float(options["turn"]))
	for i in roundi(float(options.get("wait", "1")) * 60): await physics_frame
	if "run" in options:
		Input.action_press("move_forward")
		for i in roundi(float(options["run"]) * 60): await physics_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var error := root.get_texture().get_image().save_png(words[1])
	Input.action_release("move_forward")
	if error != OK: return stop("could not save %s (error %d)" % [words[1], error])
	print("PICTURE saved ", words[1], ", he is at ", player.global_position)
	level.free()
	quit()

func stop(why: String) -> void:
	printerr("PICTURE FAILED: ", why)
	quit(1)
