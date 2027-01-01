extends SceneTree
# -- <kit-directory> <output.png> relief|lane [overview|ledge|shrub|meadow|tide] [view]
const VIEWS := {"overview":"Cliff study", "ledge":"Stone to turf", "shrub":"Crowberry inspection", "meadow":"Upper meadow", "tide":"Tide pools"}

func frame_camera(cam: Camera3D, cameras: Dictionary, key: String) -> void:
	var pose: Dictionary = cameras[VIEWS[key]]
	var m: Array = pose.matrix_world
	var eye := Vector3(m[0][3],m[2][3],-m[1][3])
	var back := Vector3(m[0][2],m[2][2],-m[1][2])
	var up := Vector3(m[0][1],m[2][1],-m[1][1])
	cam.fov = rad_to_deg(2.0*atan(float(pose.sensor_width_mm)/(2.0*pose.lens_mm)))
	cam.look_at_from_position(eye,eye-back,up)

func inspect_scene(cam: Camera3D, cameras: Dictionary) -> void:
	root.title = "Upper lane | WASD move, Q/E rise, Esc exit" if cameras.is_empty() else "Western cliff | 1–5 cameras, WASD move, Q/E rise, Esc exit"
	while not Input.is_key_pressed(KEY_ESCAPE):
		await process_frame
		if not cameras.is_empty():
			for i in VIEWS.size():
				if Input.is_key_pressed(KEY_1+i):
					frame_camera(cam,cameras,VIEWS.keys()[i])
		var move := Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),
			float(Input.is_key_pressed(KEY_E))-float(Input.is_key_pressed(KEY_Q)),
			float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
		cam.translate(move.limit_length() * cam.get_process_delta_time() * 4.0)
	quit()
func _initialize() -> void:
	go.call_deferred()

func go() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		fail("need kit directory and output")
		return
	root.size = Vector2i(1280, 900)
	var world := Node3D.new()
	root.add_child(world)
	var env := WorldEnvironment.new()
	env.environment = load("res://Scenes/Levels/VillageAir.tres")
	world.add_child(env)
	if args.size() >= 3 and args[2] == "coast":
		env.environment = env.environment.duplicate()
		env.environment.ambient_light_energy = 0.52
		env.environment.adjustment_saturation = 1.03
		env.environment.adjustment_contrast = 1.10
	var sun := DirectionalLight3D.new()
	world.add_child(sun)
	# The master WestCut has Y rotation +90 degrees in Godot.
	sun.look_at(-Vector3(-0.41830227, 0.4539905, 0.78671205))
	sun.light_color = Color(1, 0.87, 0.68)
	sun.light_energy = 1.15 if args.size() >= 3 and args[2] == "coast" else 1.95
	sun.light_angular_distance = 0.6
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 120.0
	var relief_material := ShaderMaterial.new()
	var shader := Shader.new()
	shader.code = FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../Tools/art/west_game_relief.gdshader"))
	relief_material.shader = shader
	relief_material.set_shader_parameter("relief", load("res://Assets/Props/OpenHall/WestMineral.png"))
	var lane := args.size() >= 3 and args[2] == "lane"
	relief_material.set_shader_parameter("lane", lane)
	relief_material.set_shader_parameter("coast", args.has("generated") and not lane)
	relief_material.set_shader_parameter("turf_normal", load("res://Assets/Props/VillageArt/GroundTurf_Normal.png"))
	relief_material.set_shader_parameter("dirt_normal", load("res://Assets/Props/VillageArt/GroundDirt_Normal.png"))
	relief_material.set_shader_parameter("ground", load("res://Assets/Props/VillageArt/Ground_Surface.png"))
	for file in ["LaneBase.glb" if lane else "all_visible.glb"]:
		var path := args[0].path_join(file)
		var state := GLTFState.new()
		var doc := GLTFDocument.new()
		var err := doc.append_from_file(path, state)
		if err != OK:
			fail("cannot load %s, error %s" % [path,err])
			return
		var model := doc.generate_scene(state)
		world.add_child(model)
		for mesh_instance in model.find_children("*", "MeshInstance3D", true, false):
			var instance := mesh_instance as MeshInstance3D
			for surface_index in instance.mesh.get_surface_count():
				var material := instance.mesh.surface_get_material(surface_index) as StandardMaterial3D
				if material:
					material.vertex_color_use_as_albedo = true
					material.vertex_color_is_srgb = args.size() >= 3 and args[2] == "srgb"
					if lane:
						material.albedo_color = Color(.74, .76, .74)
						material.roughness = .87
						material.metallic_specular = .18
						if str(instance.name).begins_with("Upper lane"):
							instance.set_surface_override_material(surface_index,relief_material)
					if args.size() >= 3 and args[2] == "relief":
						# This material is shared by glTF nodes. Duplicate it before adjusting foliage and sea.
						material = material.duplicate()
						material.metallic_specular = 0.18
						if ["Bank | bent grass", "Wind grass", "Straw"].has(str(instance.name)):
							material.albedo_color = Color(0.76,0.79,0.72)
							instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
						elif str(instance.name).begins_with("Sea"):
							material.roughness = 0.32
						else:
							material.albedo_color = Color(0.8,0.82,0.8)
						instance.set_surface_override_material(surface_index, material)
				if args.size() >= 3 and args[2] == "relief":
					if ["WestCut", "Bank | outcrops", "Coastal ledges", "Scree and flakes", "Stone chips | slope pockets"].has(str(instance.name)):
						instance.set_surface_override_material(surface_index, relief_material)
		if args.has("generated"):
			batch_plants(model,world)
		print("Imported ",file)
	var cam := Camera3D.new()
	world.add_child(cam)
	cam.size = 30
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = rad_to_deg(2.0 * atan(36.0 / 78.0))
	var cameras := {}
	if lane:
		if not plant_lane(world, args[0]):
			fail("invalid upper lane assets or placement data")
			return
		root.size = Vector2i(1280, 800)
		cam.fov = rad_to_deg(2.0 * atan(36.0 / 64.0))
		cam.look_at_from_position(Vector3(.36,4.55,8.5),Vector3(-.07,.14,1.45))
	else:
		var manifest = JSON.parse_string(FileAccess.get_file_as_string(args[0].path_join("manifest.json")))
		var view := args[3] if args.size() >= 4 else "overview"
		if not manifest is Dictionary or not VIEWS.has(view) or not manifest.cameras.has(VIEWS[view]):
			fail("missing camera in kit manifest")
			return
		cameras = manifest.cameras
		frame_camera(cam,cameras,view)
	cam.make_current()
	if args.has("bench"):
		for i in 60:
			await process_frame
		var start := cam.global_transform
		var times := PackedFloat64Array()
		var triangles := 0
		var calls := 0
		var prev := Time.get_ticks_usec()
		for i in 240:
			var t := 0.5 - 0.5 * cos(TAU*i/240.)
			if lane:
				cam.look_at_from_position(Vector3(.36-2.8*t,4.55-t,8.5-9.*t),Vector3(-.07-5.*t,.14,1.45-9.*t))
			else:
				cam.global_transform = start
				cam.translate(Vector3(4.*t, -1.5*t, -22.*t))
			await process_frame
			var now := Time.get_ticks_usec()
			times.append((now-prev)/1000.)
			prev=now
			triangles += int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
			calls += int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		times.sort()
		print("BENCH ", root.size, " median_ms=",times[120]," p95_ms=",times[227]," p99_ms=",times[237]," mean_primitives=",triangles/240," mean_draws=",calls/240)
		quit()
		return
	if args.has("view"):
		await inspect_scene(cam,cameras)
		return
	for i in 90:
		await process_frame
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	var err := image.save_png(args[1])
	if err != OK:
		fail("save failed %s" % err)
		return
	print("GODOT PREVIEW saved ",args[1])
	quit()

func batch_plants(model: Node, world: Node3D) -> void:
	# Chunk by species and position for frustum culling. Preserve full-height flowers.
	var groups := {}
	var count := 0
	for item in model.find_children("*", "MeshInstance3D", true, false):
		var ob := item as MeshInstance3D
		var kind := ""
		for prefix in ["Daisy","Lupin","Crowberry","Juniper"]:
			if str(ob.name).begins_with(prefix):
				kind = prefix
				break
		if kind.is_empty():
			continue
		count += 1
		var key := kind + str((ob.global_position / 10.0).floor())
		if not groups.has(key):
			groups[key] = []
		groups[key].append(ob)
	for group in groups.values():
		var first: MeshInstance3D = group[0]
		var mesh := MultiMesh.new()
		mesh.transform_format = MultiMesh.TRANSFORM_3D
		mesh.mesh = first.mesh
		mesh.instance_count = group.size()
		var node := MultiMeshInstance3D.new()
		node.multimesh = mesh
		node.material_override = first.get_active_material(0)
		if str(first.name).begins_with("Daisy") or str(first.name).begins_with("Lupin"):
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.add_child(node)
		for i in group.size():
			var ob: MeshInstance3D = group[i]
			mesh.set_instance_transform(i,ob.global_transform)
			ob.queue_free()
	print("Plant batches ",groups.size(), " instances ",count)

func plant_lane(world: Node3D, folder: String) -> bool:
	var data = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("LanePlants.json")))
	if not data is Dictionary or data.size() != 6:
		return false
	for key in data:
		var packed := load("res://Assets/Props/VillageArt/%s.glb" % key) as PackedScene
		if not packed:
			return false
		var source := packed.instantiate()
		var parts := source.find_children("*","MeshInstance3D",true,false)
		if parts.size() != 1:
			source.free()
			return false
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_custom_data = true
		batch.mesh = parts[0].mesh
		source.free()
		batch.instance_count = data[key].size()
		var grass := str(key).begins_with("Clump")
		var kind := "Grass" if grass else str(key)
		var node := MultiMeshInstance3D.new()
		node.name = key
		node.multimesh = batch
		node.material_override = load("res://Assets/Materials/VillageArt/Village%sNatural.tres" % kind)
		if not node.material_override:
			return false
		if grass:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in batch.instance_count:
			var p: Array = data[key][i]
			var basis := Basis(Vector3.UP, p[3]).scaled(Vector3.ONE * p[4])
			batch.set_instance_transform(i, Transform3D(basis, Vector3(p[0], p[1], p[2])))
			batch.set_instance_custom_data(i, Color(fposmod(i*.618,1.),clampf((p[5]-.9)*5.,0.,1.),60,80))
		world.add_child(node)
		print(key," ",batch.instance_count)
	return true

func fail(message: String) -> void:
	printerr("GODOT PREVIEW FAILED ",message)
	quit(1)






