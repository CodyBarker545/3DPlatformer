extends SceneTree
# Step 6 of the harbour's surfaces: pictures, materials, blades, stones and the node that lays them over HarbourStudyCliff.tscn.
#   Godot --path Game --script ../Tools/art/harbour_surface_bake.gd [-- places looks]
# places: leaves the big pictures as they are. looks: makes the materials and the air anew from the shaders' own values; without it, what was tuned in the .tres files stays.
# Not headless: without a graphics card the stacked pictures save empty.
# All .res, .tres and .scn, so nothing needs an import and an open editor is left alone.
const WORK := "F:/PlatformerScratch/surf/"
const OUT := "res://Assets/Props/HarbourSurfaces/"
const PATCHES := ["Turf", "Meadow", "Dirt", "Cobble", "Shingle", "Bank", "Rock", "Moss"]
var total := 0

func _initialize() -> void:
	bake()
	quit()

func keep(thing: Resource, name_: String) -> Resource:
	var path := OUT + name_
	var bad := ResourceSaver.save(thing, path, ResourceSaver.FLAG_COMPRESS)
	if bad: push_error(path + " " + error_string(bad))
	return ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_REPLACE)

func packed(file: String) -> Image:
	var image := Image.load_from_file(WORK + file)
	image.generate_mipmaps()
	if image.compress(Image.COMPRESS_BPTC): push_error("not packed " + file)
	total += image.get_data_size()
	return image

func stack(end: String) -> Resource:
	var path := "Patches_%s.res" % end
	if "places" in OS.get_cmdline_user_args(): return load(OUT + path)
	var images: Array[Image] = []
	for p in PATCHES: images.append(packed("%s_%s.png" % [p, end]))
	var all := Texture2DArray.new()
	all.create_from_images(images)
	return keep(all, path)

func picture(file: String, name_: String) -> Resource: # Maps are kept exact, without smaller copies.
	var image := Image.load_from_file(WORK + file)
	total += image.get_data_size()
	return keep(ImageTexture.create_from_image(image), name_ + ".res")

func look(shader: String, name_: String, values: Dictionary) -> ShaderMaterial:
	var path := OUT + name_ + ".tres"
	var m: ShaderMaterial = ShaderMaterial.new() if "looks" in OS.get_cmdline_user_args() or not ResourceLoader.exists(path) else load(path)
	m.shader = load(OUT + shader + ".gdshader")
	for key in values: m.set_shader_parameter(key, values[key])
	ResourceSaver.save(m, path)
	return ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_REPLACE)

func clump(count: int, long: Vector2, wide: float, spread: float, lean: float, grain: int, steps: int) -> ArrayMesh: # Blades in a loose fan, each bent over by its own weight.
	var r := RandomNumberGenerator.new()
	r.seed = grain
	var at := PackedVector3Array(); var up := PackedVector3Array(); var paint := PackedColorArray(); var index := PackedInt32Array()
	for b in count:
		var a := r.randf() * TAU
		var d := sqrt(r.randf())
		var foot := Vector3(cos(a), 0, sin(a)) * spread * d
		var way := a + r.randfn(0, 0.6)
		var out := Vector3(cos(way), 0, sin(way)); var side := Vector3(-out.z, 0, out.x)
		var tall := r.randf_range(long.x, long.y); var tip := lean * (0.35 + d) * r.randf_range(0.6, 1.25); var tone := r.randf()
		for s in steps + 1:
			var t := float(s) / steps
			var middle := foot + Vector3.UP * (tall * (t - 0.28 * tip * t * t) - 0.02) + out * tall * tip * t * t * 0.9
			var half := wide * (1.0 - pow(t, 2.2)) * (0.7 + 0.3 * sin(t * PI))
			var face := (out * -1.0 + Vector3.UP * (0.3 + tip * t)).normalized()
			if s < steps:
				at.append(middle - side * half); at.append(middle + side * half)
				for k in 2: up.append(face); paint.append(Color(t, 0, tone))
			else:
				at.append(middle); up.append(face); paint.append(Color(1, 0, tone))
		var first := at.size() - steps * 2 - 1
		for s in steps - 1: index.append_array([first + s * 2, first + s * 2 + 1, first + s * 2 + 2, first + s * 2 + 1, first + s * 2 + 3, first + s * 2 + 2])
		index.append_array([at.size() - 3, at.size() - 2, at.size() - 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up; arrays[Mesh.ARRAY_COLOR] = paint; arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func leafy(stalks: int, tall: Vector2, long: float, wide: float, spread: float, grain: int, out_way: float) -> ArrayMesh: # Clear leaves, each folded along its middle: a cupped fan, or a low bush.
	var r := RandomNumberGenerator.new()
	r.seed = grain
	var at := PackedVector3Array(); var up := PackedVector3Array(); var paint := PackedColorArray(); var index := PackedInt32Array()
	for b in stalks:
		var a := TAU * (b * 0.382 + r.randf() * 0.12); var d := sqrt((b + 0.5) / stalks)
		var out := Vector3(cos(a), 0, sin(a)); var side := Vector3(-out.z, 0, out.x)
		var base := out * spread * d + Vector3.UP * lerpf(tall.y, tall.x, d * d) * r.randf_range(0.8, 1.1)
		var size := long * r.randf_range(0.75, 1.15); var rise := lerpf(0.9, 0.15, d) * out_way + r.randf_range(-0.15, 0.15); var tone := r.randf()
		if out_way < 1.0: # The stalk.
			var first := at.size()
			at.append_array([out * 0.02 - side * 0.008, out * 0.02 + side * 0.008, base])
			for k in 3: up.append(out); paint.append(Color([0.0, 0.0, 0.5][k], 1, tone))
			index.append_array([first, first + 1, first + 2])
		var first := at.size()
		for s in 5: # Five places along the leaf, three across.
			var t := s / 4.0
			var middle := base + (out * (t + 0.05) + Vector3.UP * (rise * t - 0.75 * t * t)) * size
			var half: float = wide * size * [0.10, 0.85, 1.0, 0.68, 0.0][s]
			var way := (Vector3.UP * (1.0 + rise * 0.3) - out * (rise - 1.5 * t) * 0.6).normalized()
			for k in 3:
				at.append(middle + side * half * (k - 1) + Vector3.UP * absf(k - 1) * half * 0.35)
				up.append((way - side * (k - 1) * 0.45).normalized()); paint.append(Color(0.55 + 0.45 * t - (0.18 if k == 1 else 0.0), 1, tone))
		for s in 4:
			for k in 2:
				var q := first + s * 3 + k
				index.append_array([q, q + 1, q + 3, q + 1, q + 4, q + 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up; arrays[Mesh.ARRAY_COLOR] = paint; arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func rocks(node: Node3D, looks: Dictionary) -> void: # Broken rock, boulders, shore shelves and turf lips, each standing in its own place.
	var about: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORK + "rocks.json"))
	var file := FileAccess.open(WORK + "rocks.bin", FileAccess.READ)
	var shapes := {}; var solids := {}
	for kind in about:
		var count := int(about[kind].points)
		var n := file.get_buffer(count * 44).to_float32_array()
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in range(0, n.size(), 11): tool.set_normal(Vector3(n[i + 3], n[i + 4], n[i + 5])); tool.set_uv(Vector2(n[i + 6], n[i + 7])); tool.set_color(Color(n[i + 8], n[i + 9], n[i + 10], 0)); tool.add_vertex(Vector3(n[i], n[i + 1], n[i + 2]))
		tool.index()
		var maker := ImporterMesh.new()
		maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, tool.commit_to_arrays())
		maker.generate_lods(60.0, 60.0, [])
		shapes[kind] = maker.get_mesh()
		if about[kind].solid:
			var points := PackedVector3Array()
			for p in about[kind].solid: points.append(Vector3(p[0], p[1], p[2]))
			solids[kind] = points
	var body := StaticBody3D.new()
	body.name = "Rocks"
	node.add_child(body); body.owner = node
	var number := 0
	for place in JSON.parse_string(FileAccess.get_file_as_string(WORK + "rockplaces.json")):
		var b: Array = place.basis
		var stands := Transform3D(Basis(Vector3(b[0], b[3], b[6]), Vector3(b[1], b[4], b[7]), Vector3(b[2], b[5], b[8])), Vector3(place.at[0], place.at[1], place.at[2]))
		number += 1
		for part in [place.kind, place.kind + "_fibres"]:
			if not shapes.has(part): continue
			var thing := MeshInstance3D.new()
			thing.name = "%s_%d" % [part, number]
			thing.mesh = shapes[part]
			thing.transform = stands
			thing.material_override = looks["fibres" if part != place.kind else place.look]
			if part != place.kind: thing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; thing.visibility_range_end = 30.0
			body.add_child(thing); thing.owner = node
		if place.solid and solids.has(place.kind):
			var hard := CollisionShape3D.new()
			hard.name = "Solid_%d" % number
			if place.kind.left(5) in ["Broke", "Round"]: # Hulls carry their own size: a stretched body is not allowed.
				hard.shape = ConvexPolygonShape3D.new()
				hard.shape.points = stands * solids[place.kind]
			else:
				hard.shape = ConcavePolygonShape3D.new()
				hard.shape.backface_collision = true
				hard.shape.set_faces(stands * solids[place.kind])
			body.add_child(hard); hard.owner = node

func bake() -> void:
	var shared := {"patch_color": stack("a"), "patch_form": stack("b")}
	var place := picture("place.png", "PlaceMap")
	var ground := look("HarbourGround2", "HarbourGround2", shared.merged({"place": place, "join": picture("join.png", "JoinMap"), "facing": picture("slope.png", "FacingMap")}))
	var cracks := load("res://Assets/Props/OpenHall/WestMineral.png")
	var grey := look("HarbourStone", "HarbourStoneGrey", shared.merged({"cracks": cracks, "red": false, "has_marks": true}))
	var red := look("HarbourStone", "HarbourStoneRed", shared.merged({"cracks": cracks, "red": true, "has_marks": true}))
	var mass := look("HarbourStone", "HarbourStoneMass", shared.merged({"cracks": cracks, "red": true, "has_marks": false}))
	var blade := look("HarbourBlade", "HarbourBlade", {"place": place})
	var pebble := look("HarbourPebble", "HarbourPebble", {})
	var sea := look("HarbourSea2", "HarbourSea2", {"shore_map": picture("shore.png", "ShoreFine"), "web": load("res://Assets/Materials/WaterWeb.png"), "height_scale": 0.55})
	var node := Node3D.new()
	node.name = "Surfaces"
	node.set_script(load(OUT + "HarbourSurfaces.gd"))
	var shapes := {
		"Short": [clump(11, Vector2(0.10, 0.19), 0.013, 0.13, 0.8, 1, 2), clump(12, Vector2(0.08, 0.17), 0.014, 0.14, 0.95, 2, 2), clump(10, Vector2(0.12, 0.22), 0.012, 0.12, 0.7, 3, 2)],
		"Wild": [clump(13, Vector2(0.24, 0.46), 0.015, 0.10, 0.75, 4, 3), clump(12, Vector2(0.20, 0.40), 0.016, 0.11, 0.9, 5, 3), clump(14, Vector2(0.26, 0.52), 0.014, 0.10, 0.65, 6, 3)],
		"Leaf": [leafy(9, Vector2(0.10, 0.34), 0.34, 0.36, 0.14, 11, 0.9), leafy(7, Vector2(0.10, 0.28), 0.38, 0.40, 0.12, 12, 0.9)],
		"Heath": [leafy(44, Vector2(0.05, 0.40), 0.13, 0.30, 0.34, 13, 1.1), leafy(38, Vector2(0.05, 0.32), 0.13, 0.32, 0.38, 14, 1.1)]}
	var far := {"Short": clump(5, Vector2(0.11, 0.19), 0.026, 0.10, 0.75, 7, 1), "Wild": clump(6, Vector2(0.26, 0.45), 0.030, 0.10, 0.7, 8, 1)}
	var stones := FileAccess.open(WORK + "pebbles.bin", FileAccess.READ)
	for k in 6:
		var n := stones.get_buffer(80 * 3 * 24).to_float32_array()
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in range(0, n.size(), 6): tool.set_normal(Vector3(n[i + 3], n[i + 4], n[i + 5])); tool.add_vertex(Vector3(n[i], n[i + 1], n[i + 2]))
		tool.index()
		var maker := ImporterMesh.new()
		maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, tool.commit_to_arrays())
		maker.generate_lods(40.0, 60.0, [])
		shapes["Stone%d" % k] = [maker.get_mesh()]
	var about: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORK + "places.json"))
	var file := FileAccess.open(WORK + "places.bin", FileAccess.READ)
	var places := {}
	for kind in about: places[kind] = file.get_buffer(int(about[kind]) * 60).to_float32_array()
	for extra in ["Kelp"]:
		if not FileAccess.file_exists(WORK + extra + ".bin"): places.erase(extra); continue
		var n := FileAccess.get_file_as_bytes(WORK + extra + ".bin").to_float32_array()
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in range(0, n.size(), 8): tool.set_normal(Vector3(n[i + 3], n[i + 4], n[i + 5])); tool.set_uv(Vector2(n[i + 6], n[i + 7])); tool.add_vertex(Vector3(n[i], n[i + 1], n[i + 2]))
		tool.index()
		shapes[extra] = [tool.commit()]
		var skin := StandardMaterial3D.new()
		skin.albedo_texture = keep(ImageTexture.create_from_image(packed(extra + ".png")), extra + "Color.res")
		skin.roughness = 0.45 if extra == "Kelp" else 0.9
		skin.cull_mode = BaseMaterial3D.CULL_DISABLED
		node.looks[extra] = keep(skin, extra + ".tres")
	if "looks" in OS.get_cmdline_user_args() or not ResourceLoader.exists(OUT + "HarbourAir2.tres"): # The old harbour's air, with haze that turns far layers pale and blue.
		var air: Environment = load("res://Assets/Props/Harbour/HarbourAir.tres").duplicate()
		air.fog_mode = Environment.FOG_MODE_DEPTH
		air.fog_light_color = Color(0.64, 0.77, 0.95)
		air.fog_density = 0.62
		air.fog_depth_begin = 16.0
		air.fog_depth_end = 230.0
		air.fog_depth_curve = 0.9
		ResourceSaver.save(air, OUT + "HarbourAir2.tres")
	node.air = ResourceLoader.load(OUT + "HarbourAir2.tres", "", ResourceLoader.CACHE_MODE_REPLACE)
	node.mist_look = look("HarbourMist", "HarbourMist", {})
	node.mist = PackedVector4Array([Vector4(-27, 11.0, -51, 20), Vector4(-17, 12.6, -55, 18), Vector4(-3, 13.0, -62, 24), Vector4(8, 6.0, -42, 20), Vector4(-36, 7.0, -44, 18), Vector4(-52, 12, -58, 30), Vector4(2, 6.2, -29, 14), Vector4(-26, 5.2, -13, 13), Vector4(18, 2.5, -8, 22)])
	node.places = places; node.shapes = shapes; node.far_shapes = far
	node.looks.merge({"Short": blade, "Wild": blade, "Leaf": blade, "Heath": blade})
	for k in 6: node.looks["Stone%d" % k] = pebble
	node.ground = ground; node.grey_rock = grey; node.red_rock = red; node.cliff_rock = mass; node.sea = sea
	var shore := {}
	for p in [["stone", "Stone", ""], ["block", "Block", "round2/"], ["lip", "Turf", "round2/"]]:
		var values := shared.merged({"cracks": cracks, "turf": p[0] == "lip"})
		for q in [["stone_color", "Color"], ["stone_normal", "Normal"], ["stone_shade", "Shade"]]:
			var path: String = "Shore" + p[1] + q[1] + ".res"
			if "places" in OS.get_cmdline_user_args() and ResourceLoader.exists(OUT + path): values[q[0]] = load(OUT + path); continue
			var image := Image.load_from_file(ProjectSettings.globalize_path("res://") + "../SourceAssets/Levels/Village/HarbourShoreRock/" + p[2] + p[1] + q[1] + ".png")
			image.convert(Image.FORMAT_L8 if q[1] == "Shade" else Image.FORMAT_RGB8)
			image.generate_mipmaps()
			image.compress(Image.COMPRESS_BPTC if q[1] != "Shade" else Image.COMPRESS_S3TC)
			total += image.get_data_size()
			values[q[0]] = keep(ImageTexture.create_from_image(image), path)
		shore[p[0]] = look("HarbourCarved", "HarbourShore" + p[1], values)
	shore.merge({"red": red, "grey": grey, "fibres": look("HarbourFibre", "HarbourFibre", {})})
	rocks(node, shore)
	var scene := PackedScene.new()
	scene.pack(node)
	print("SURFACES saved ", error_string(ResourceSaver.save(scene, OUT + "HarbourSurfaces.scn", ResourceSaver.FLAG_COMPRESS)), ", pictures %.1f MB" % (total / 1048576.0))
	for k in shapes: print("  ", k, " ", shapes[k][0].get_faces().size() / 3, " triangles x ", places.get(k, PackedFloat32Array()).size() / 15)
	node.free()
