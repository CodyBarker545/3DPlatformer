extends SceneTree
# A copy of prop_bench.gd for robots: PROP is Clocker.tscn=LOOKFOLDER=POSE (mope or rush), LOOKFOLDER old for what he wears now.
# Shows props beside the frog in the village's own light, in sun and in shade, and saves a contact sheet. Opens a window for some seconds.
#   Godot --fixed-fps 60 --path Game --script ../Tools/art/prop_bench.gd -- out=FOLDER PROP [PROP ...]
# PROP: MODEL[@LOOK][@SIZE], or several with + between them, which stand in the same place (wood+iron). MODEL and LOOK are res:// paths, or files anywhere on disk.
#   A model on disk is read straight from the file, so nothing has to be imported first. LOOK is a .tres and SIZE is 1.2 or 2.2,0.95,1.4.
#   A look on disk must name its shader and pictures by res:// path.
# turn=25 turns the props. name=sheet names the pictures. It writes only in FOLDER, so give each run its own.
# Writes FOLDER/NAME_PROP_close.png, FOLDER/NAME.png (two rows for each prop: 10 m in sun, in shade, in grey; then 4 m in sun, in shade, and close in sun), FOLDER/NAME_all.png (all in one row from 10 m)
# and prints for each prop its size, triangles and how bright it is beside the frog (0 to 255, as the eye sees it).
const CELL := Vector2i(640, 400)
const SHOTS := [["10m sun", 10.0, false], ["10m shade", 10.0, true], ["4m sun", 4.0, false], ["4m shade", 4.0, true], ["close sun", 2.4, false]]
const PLACES := [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1)]
var bench: Node3D
var player: CharacterBody3D
var camera: Camera3D
var wall: StaticBody3D
var things: Array[Node3D] = []
var names: PackedStringArray = []

func _initialize() -> void: go.call_deferred()

func stop(why: String) -> void:
	printerr("BENCH FAILED: ", why)
	quit(1)

func get_model(path: String) -> Node3D:
	if path.begins_with("res://"):
		return (load(path) as PackedScene).instantiate() if ResourceLoader.exists(path) else null
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK: return null
	var model := document.generate_scene(state) as Node3D
	for node: Node in model.find_children("*col*", "", true, false): # Solid shapes, which only an import turns into bodies.
		if node.name.contains("colonly"): node.free()
	return model

func picture_of(path: String, bumps := false) -> Texture2D:
	var image := Image.load_from_file(path)
	image.generate_mipmaps(bumps)
	return ImageTexture.create_from_image(image)

# Reads a finished look whose pictures are not in the project yet: takes them from the folder by file name.
func look_from(path: String, folder: String) -> Material:
	var text := FileAccess.get_file_as_string(path)
	var pictures := {}
	var made := PackedStringArray()
	var find := RegEx.create_from_string('Texture2D" path="([^"]+)" id="([^"]+)"')
	var use := RegEx.create_from_string('^(\\S+) = ExtResource\\("([^"]+)"\\)')
	var later := {}
	for line in text.split("\n"):
		var hit := find.search(line)
		if hit:
			pictures[hit.get_string(2)] = folder.path_join(hit.get_string(1).get_file())
			continue
		var used := use.search(line)
		if used and pictures.has(used.get_string(2)):
			later[used.get_string(1)] = pictures[used.get_string(2)]
			continue
		made.append(line)
	var temp := folder.path_join("tmp_" + path.get_file())
	var file := FileAccess.open(temp, FileAccess.WRITE)
	file.store_string("\n".join(made))
	file.close()
	var look := ResourceLoader.load(temp, "", ResourceLoader.CACHE_MODE_IGNORE) as Material
	DirAccess.remove_absolute(temp)
	var seen := {}
	for key: String in later:
		if not seen.has(later[key]): seen[later[key]] = picture_of(later[key], key.contains("normal"))
		look.set(key, seen[later[key]])
	return look

func robot(word: String) -> Node3D:
	var bits := word.split("=")
	var whole := Node3D.new()
	var one := (load(bits[0]) as PackedScene).instantiate() as Node3D
	whole.add_child(one)
	if bits[1] != "old":
		one.get_node("Visual").set("Paint", look_from(bits[1].path_join("ClockerPaint.tres"), bits[1]))
		one.get_node("Visual").set("Edge", ResourceLoader.load(bits[1].path_join("ClockerEdge.tres"), "", ResourceLoader.CACHE_MODE_IGNORE))
		for part in ["Dial", "Pupil"]:
			var mesh := one.get_node("Visual/Model/Hull/" + part) as MeshInstance3D
			for i in mesh.mesh.get_surface_count():
				var file: String = bits[1].path_join("Clocker" + mesh.mesh.surface_get_material(i).resource_name + ".tres")
				if FileAccess.file_exists(file): mesh.set_surface_override_material(i, look_from(file, bits[1]))
	one.ready.connect(func() -> void:
		one.set_physics_process(false)
		if bits.size() > 2 and bits[2] == "rush":
			var view := one.get_node("Visual") as Node3D
			view.set_process(false)
			(view.get_node("Model/Hull") as Node3D).rotation_degrees = Vector3(13, 0, 5)
			(view.get_node("Model/Hull/Lid") as Node3D).rotation_degrees = Vector3(-82, 0, 0)
			(view.get_node("Model/Hull/Pupil") as Node3D).scale = Vector3.ONE * 1.25
			(view.get_node("Model/LeftLeg") as Node3D).rotation_degrees = Vector3(24, 0, 0)
			(view.get_node("Model/RightLeg") as Node3D).rotation_degrees = Vector3(-20, 0, 0))
	return whole

func make(word: String) -> Node3D:
	if ".tscn" in word: return robot(word)
	var whole := Node3D.new()
	for one in word.split("+"):
		var bits := one.split("@")
		var model := get_model(bits[0])
		if model == null: return null
		whole.add_child(model)
		for i in range(1, bits.size()):
			if bits[i].ends_with(".tres"):
				var look := ResourceLoader.load(bits[i], "", ResourceLoader.CACHE_MODE_IGNORE) as Material
				if look == null: return null
				for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): mesh.material_override = look
			elif "," in bits[i]:
				var s := bits[i].split(",")
				model.scale = Vector3(float(s[0]), float(s[1]), float(s[2]))
			else:
				model.scale = Vector3.ONE * float(bits[i])
	return whole

func box_of(thing: Node3D) -> AABB:
	var box := AABB()
	for mesh: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh is PlaneMesh: continue # The shade on the floor.
		var own: AABB = thing.global_transform.affine_inverse() * mesh.global_transform * mesh.get_aabb()
		box = own if box.size == Vector3.ZERO else box.merge(own)
	return box

func foot_shade(box: AABB) -> MeshInstance3D: # As VillageDressing.cs lays it under a prop.
	var plane := PlaneMesh.new()
	plane.size = Vector2(box.size.x, box.size.z) + Vector2.ONE * 0.9
	var look := ShaderMaterial.new()
	look.shader = load("res://Assets/Materials/Corner/CornerContact.gdshader")
	look.set_shader_parameter("half_size", Vector2(box.size.x, box.size.z) / 2.0)
	look.set_shader_parameter("reach", 0.42)
	var sheet := MeshInstance3D.new()
	sheet.mesh = plane
	sheet.material_override = look
	sheet.position = Vector3(box.get_center().x, 0.015, box.get_center().z)
	return sheet

func shoot(frames := 3) -> Image:
	for i in frames: await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()

func aim(at: Vector3, far: float) -> void:
	# From the front and a little above, as the play camera mostly is. The sun is to the right and behind.
	camera.global_position = at + Vector3(-0.12, 0.0, 1.0).normalized() * far + Vector3.UP * (0.25 * far + 0.2)
	camera.fov = 70.0 if far > 5.0 else 50.0
	camera.look_at(at + Vector3.UP * 0.75)

func shaded(on: bool, at := Vector3.ZERO) -> void:
	wall.position = Vector3(at.x, 9, at.z) + (bench.get_node("Sun") as Node3D).basis.z * Vector3(9, 0, 9) # Between this prop and the sun.
	wall.visible = on
	(wall.get_child(0) as CollisionShape3D).disabled = not on

# How bright one thing is in the picture: its own pixels are found by painting it pink for one frame.
func brightness(picture: Image, meshes: Array) -> float:
	var pink := StandardMaterial3D.new()
	pink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pink.disable_fog = true
	pink.albedo_color = Color(1, 0, 1)
	var before := []
	for mesh: MeshInstance3D in meshes:
		before.append([mesh.material_override, mesh.material_overlay])
		mesh.material_override = pink
		mesh.material_overlay = null
	var mask := await shoot(2)
	for i in meshes.size():
		meshes[i].material_override = before[i][0]
		meshes[i].material_overlay = before[i][1]
	var sum := 0.0
	var count := 0
	for y in range(0, mask.get_height(), 2):
		for x in range(0, mask.get_width(), 2):
			var c := mask.get_pixel(x, y)
			if c.g < 0.25 and c.r > 0.7 and c.b > 0.7:
				var p := picture.get_pixel(x, y)
				sum += p.r * 0.299 + p.g * 0.587 + p.b * 0.114
				count += 1
	return 255.0 * sum / maxi(count, 1)

func go() -> void:
	var out := ""
	var title := "sheet"
	var turn := 25.0
	var words := PackedStringArray()
	for word in OS.get_cmdline_user_args():
		if word.begins_with("out="): out = word.substr(4)
		elif word.begins_with("name="): title = word.substr(5)
		elif word.begins_with("turn="): turn = float(word.substr(5))
		else: words.append(word)
	if out == "" or words.is_empty(): return stop("needs out=FOLDER and at least one prop")
	DirAccess.make_dir_recursive_absolute(out)
	root.size = Vector2i(1280, 800)
	bench = Node3D.new()
	root.add_child(bench)
	current_scene = bench
	var air := WorldEnvironment.new()
	air.environment = load("res://Scenes/Levels/VillageAir.tres")
	bench.add_child(air)
	var sun := DirectionalLight3D.new() # As in Village.tscn.
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-27, 62, 0)
	sun.light_color = Color(1, 0.95, 0.86)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 120.0
	bench.add_child(sun)
	var floor_body := StaticBody3D.new()
	var floor_shape := CollisionShape3D.new()
	floor_shape.shape = WorldBoundaryShape3D.new()
	floor_body.add_child(floor_shape)
	bench.add_child(floor_body)
	# The village's own deck to stand on.
	for i in range(-2, 2 + ceili(words.size() * 9.0 / 7.56)):
		for j in 3:
			var deck := (load("res://Assets/Props/Corner/CornerDeck.glb") as PackedScene).instantiate() as Node3D
			deck.position = Vector3(i * 7.56 - 6.0, 0, j * 7.0 - 12.0)
			deck.scale = Vector3(0.945, 1, 0.9)
			for mesh: MeshInstance3D in deck.find_children("*", "MeshInstance3D", true, false): mesh.material_override = load("res://Assets/Materials/VillageArt/VillageDeck.tres")
			bench.add_child(deck)
	wall = StaticBody3D.new() # Throws the shade. Never seen.
	var wall_shape := CollisionShape3D.new()
	wall_shape.shape = BoxShape3D.new()
	wall_shape.shape.size = Vector3(80, 20, 0.5)
	wall.add_child(wall_shape)
	var wall_mesh := MeshInstance3D.new()
	wall_mesh.mesh = BoxMesh.new()
	wall_mesh.mesh.size = Vector3(80, 20, 0.5)
	wall_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	wall.add_child(wall_mesh)
	wall.rotation_degrees.y = 62
	player = (load("res://Scenes/Player/PlayerController.tscn") as PackedScene).instantiate()
	player.name = "Player"
	player.position = Vector3(0, 0.1, 0)
	bench.add_child(player)
	bench.add_child(wall)
	var edge := 1.2 # Where the next prop may begin.
	for i in words.size():
		var thing := make(words[i])
		if thing == null: return stop("cannot read " + words[i])
		bench.add_child(thing)
		var box := box_of(thing)
		var half := maxf(1.1, Vector2(box.size.x, box.size.z).length() / 2.0)
		thing.position = Vector3(edge + half, 0.01, 0)
		edge += 2.0 * half + 2.4
		thing.add_child(foot_shade(box))
		thing.rotation_degrees.y = turn
		things.append(thing)
		names.append(str(i) + "_" + words[i].get_slice("=", 1).get_file())
	var ground := Node3D.new()
	ground.name = "Ground"
	bench.add_child(ground)
	var fill := OmniLight3D.new() # His own light, as in VillageGround.tscn.
	fill.light_color = Color(1, 0.96, 0.9)
	fill.light_specular = 0.3
	fill.omni_range = 7.0
	fill.omni_attenuation = 0.6
	fill.set_script(load("res://Scripts/Effects/FrogFill.cs"))
	ground.add_child(fill)
	camera = Camera3D.new()
	bench.add_child(camera)
	await physics_frame
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	for layer: Node in root.find_children("*", "CanvasLayer", true, false): layer.set("visible", false)
	var skin: Array = player.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return m.is_visible_in_tree())
	camera.make_current()
	var sheet := Image.create(CELL.x * 3, CELL.y * words.size() * 2, false, Image.FORMAT_RGB8)
	for i in things.size():
		var half := maxf(1.1, Vector2(box_of(things[i]).size.x, box_of(things[i]).size.z).length() / 2.0)
		var middle := things[i].position + Vector3(-half, 0, 0)
		for other in things: other.visible = other == things[i]
		player.global_position = things[i].position + Vector3(-half - 0.8, 0.05, 0.35)
		player.velocity = Vector3.ZERO
		var note := ""
		for column in SHOTS.size():
			shaded(SHOTS[column][2], middle)
			aim(middle + Vector3(0.7 if column == 4 else 0.0, 0, 0), SHOTS[column][1] + half - 1.1)
			for k in 40: await physics_frame
			for mesh: MeshInstance3D in skin: # The soft rim the village gives him, in place of the old one.
				if mesh.material_overlay and mesh.material_overlay.resource_path.ends_with("EdgeLight.tres"): mesh.material_overlay = load("res://Assets/Materials/Corner/CornerRim.tres")
			var picture := await shoot()
			if column < 2:
				var own := things[i].find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return not m.mesh is PlaneMesh)
				note += "  %s: it %.0f, frog %.0f" % [SHOTS[column][0], await brightness(picture, own), await brightness(picture, skin)]
			picture.convert(Image.FORMAT_RGB8)
			if column == 4: picture.save_png(out.path_join("%s_%s_close.png" % [title, names[i]]))
			if column < 2: picture = picture.get_region(Rect2i(320, 200, 640, 400)) # From 10 m, cut out at full sharpness.
			else: picture.resize(CELL.x, CELL.y, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, CELL), Vector2i(PLACES[column].x * CELL.x, (i * 2 + PLACES[column].y) * CELL.y))
			if column == 0:
				var grey := picture.duplicate() as Image
				grey.convert(Image.FORMAT_L8)
				grey.convert(Image.FORMAT_RGB8)
				sheet.blit_rect(grey, Rect2i(Vector2i.ZERO, CELL), Vector2i(2 * CELL.x, i * 2 * CELL.y))
		var triangles := 0
		var surfaces := 0
		for mesh: MeshInstance3D in things[i].find_children("*", "MeshInstance3D", true, false):
			if mesh.mesh is PlaneMesh: continue
			surfaces += mesh.mesh.get_surface_count()
			triangles += mesh.mesh.get_faces().size() / 3
		var size := box_of(things[i])
		print("BENCH %s  %.2f x %.2f high x %.2f m, foot at %.2f  triangles %d  draws %d%s" % [names[i], size.size.x, size.size.y, size.size.z, size.position.y, triangles, surfaces, note])
	sheet.save_png(out.path_join(title + ".png"))
	# Everything in one row, him in front of the middle.
	shaded(false)
	for thing in things: thing.visible = true
	var span := edge - 2.4 # From him to the far side of the last one.
	player.global_position = Vector3(0.2, 0.05, 0.6)
	aim(Vector3(span / 2, 0, 0), maxf(10.0, span * 0.55 + 3))
	for k in 40: await physics_frame
	(await shoot()).save_png(out.path_join(title + "_all.png"))
	print("BENCH saved ", out.path_join(title + ".png"))
	bench.free()
	quit()
