extends SceneTree
# What makes a level slow: the heaviest meshes, then graphics time and triangles while the camera glides through it.
#   Godot --path Game --script ../Tools/measure_level.gd -- res://Scenes/Levels/Village.tscn 5,14,0 75,17,2 -10,-2.5,-12
# Arguments: scene, camera start, camera end, which way it looks. Needs a window. Close the game and the editor for true times.
const FRAMES := 300
func _initialize() -> void: go.call_deferred()

func place(text: String) -> Vector3:
	var n := text.split_floats(",")
	return Vector3(n[0], n[1], n[2])

func size_of(mesh: Mesh) -> Array: # Triangles, and whether it has simpler versions for far away.
	var count := 0
	var simpler := false
	for s in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(s)
		count += (arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX] else arrays[Mesh.ARRAY_VERTEX].size()) / 3
		if mesh is ArrayMesh and RenderingServer.mesh_get_surface(mesh.get_rid(), s).get("lods", []).size() > 0: simpler = true
	return [count, simpler]

func go() -> void:
	var a := OS.get_cmdline_user_args()
	root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var level: Node = load(a[0]).instantiate()
	root.add_child(level)
	current_scene = level
	for i in 60: await physics_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var rows := {}
	var total := 0
	for thing in level.find_children("*", "GeometryInstance3D", true, false):
		if not thing.is_visible_in_tree(): continue
		var mesh: Mesh = thing.mesh if thing is MeshInstance3D else (thing.multimesh.mesh if thing is MultiMeshInstance3D and thing.multimesh else null)
		if mesh == null: continue
		var many: int = 1 if thing is MeshInstance3D else thing.multimesh.instance_count
		var key := mesh.resource_path.get_file() if mesh.resource_path else str(level.get_path_to(thing)).rstrip("0123456789")
		if not rows.has(key): rows[key] = [0, 0] + size_of(mesh)
		rows[key][0] += rows[key][2] * many
		rows[key][1] += many
		total += rows[key][2] * many
	var names := rows.keys()
	names.sort_custom(func(p, q): return rows[p][0] > rows[q][0])
	print("LEVEL %.1f million triangles placed" % (total / 1e6))
	for n in names.slice(0, 15): print("LEVEL %4.1f%%  %6d x %6d triangles, simpler far away: %s  %s" % [100.0 * rows[n][0] / total, rows[n][1], rows[n][2], "yes" if rows[n][3] else "NO", n])
	if a.size() < 4: quit(); return
	var cam := Camera3D.new()
	level.add_child(cam)
	cam.current = true
	var view := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var times: Array[float] = []
	var drawn := 0
	for i in FRAMES:
		var at := place(a[1]).lerp(place(a[2]), float(i) / FRAMES)
		cam.look_at_from_position(at, at + place(a[3]))
		await process_frame
		if i < 20: continue
		times.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
		drawn = maxi(drawn, RenderingServer.viewport_get_render_info(view, 0, 1))
	times.sort()
	print("LEVEL graphics time %.1f ms, slow frames %.1f ms (60 fps allows 16.7), at most %.1f million triangles in view" % [times[times.size() / 2], times[int(times.size() * .98)], drawn / 1e6])
	quit()
