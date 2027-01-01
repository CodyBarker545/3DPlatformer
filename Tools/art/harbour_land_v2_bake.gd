extends SceneTree
# Step 3 of the harbour land study: light meshes at several distances, solid shapes, materials and the land's scene.
#   Godot --headless --path Game --script ../Tools/art/harbour_land_v2_bake.gd
# Everything is written as .res and .scn, so nothing needs an import and an open editor is left alone.
const WORK := "F:/PlatformerScratch/harbour/"
const OUT := "res://Assets/Props/Harbour/"
const ART := "res://Assets/Props/VillageArt/"
const WOOD := "res://Assets/Props/Outport/"
var land: Node3D

func _initialize() -> void:
	bake()
	quit()

func picture(file: String, name_: String) -> Texture2D:
	var t := PortableCompressedTexture2D.new()
	t.keep_compressed_buffer = true
	t.create_from_image(Image.load_from_file(WORK + file), PortableCompressedTexture2D.COMPRESSION_MODE_LOSSLESS)
	ResourceSaver.save(t, OUT + name_ + ".res", ResourceSaver.FLAG_COMPRESS)
	return load(OUT + name_ + ".res")

func look(shader: String, file: String, values: Dictionary) -> ShaderMaterial:
	var path := OUT + file + ".tres"
	var m: ShaderMaterial = load(path) if ResourceLoader.exists(path) else ShaderMaterial.new() # Values tuned by hand stay.
	m.shader = load(shader)
	for key in values: m.set_shader_parameter(key, values[key])
	ResourceSaver.save(m, path)
	return load(path)

func child(node: Node, parent: Node, name_: String) -> Node:
	node.name = name_
	parent.add_child(node)
	node.owner = land
	return node

func inner(path: String) -> Mesh:
	var scene: Node = load(path).instantiate()
	var mesh: Mesh = scene.find_children("*", "MeshInstance3D", true, false)[0].mesh
	scene.free()
	return mesh

func tuft() -> Mesh: # The village's bent grass, with the color numbers that VillagePlant.gdshader reads.
	var maker: Node = load(ART + "BankGrass.gd").new()
	var a: Array = maker._tuft(true).surface_get_arrays(0)
	maker.free()
	var c := PackedColorArray()
	for uv: Vector2 in a[Mesh.ARRAY_TEX_UV]: c.append(Color(clampf(uv.x, 0, 1), 0.0, 0.5 + 0.5 * uv.x))
	a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_TEX_UV] = null
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

func lighter(from: Mesh, most: int, flat := false) -> Mesh: # The same stone with few triangles, for far away. Corners are joined first, or the reduction has nothing to work with.
	var a := from.surface_get_arrays(0)
	var ids := {}
	var at := PackedVector3Array(); var up := PackedVector3Array(); var paint := PackedColorArray(); var index := PackedInt32Array()
	for i: int in a[Mesh.ARRAY_INDEX]:
		var key: Vector3 = a[Mesh.ARRAY_VERTEX][i].snappedf(0.001)
		if not ids.has(key):
			ids[key] = at.size()
			at.append(key); up.append(Vector3.ZERO); paint.append(a[Mesh.ARRAY_COLOR][i] if a[Mesh.ARRAY_COLOR] else Color.WHITE)
		up[ids[key]] += a[Mesh.ARRAY_NORMAL][i]
		index.append(ids[key])
	for i in up.size(): up[i] = up[i].normalized()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up; arrays[Mesh.ARRAY_COLOR] = paint; arrays[Mesh.ARRAY_INDEX] = index
	var maker := ImporterMesh.new()
	maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	maker.generate_lods(60.0, 60.0, [])
	for i in maker.get_surface_lod_count(0):
		arrays[Mesh.ARRAY_INDEX] = maker.get_surface_lod_indices(0, i)
		if arrays[Mesh.ARRAY_INDEX].size() / 3 <= most: break
	if flat: # Every face keeps its own direction, so that a far stone stays a cut stone.
		var few: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var spots := PackedVector3Array(); var ways := PackedVector3Array(); var paints := PackedColorArray()
		for i in range(0, few.size(), 3):
			var way := (at[few[i + 2]] - at[few[i]]).cross(at[few[i + 1]] - at[few[i]]).normalized()
			for k in 3: spots.append(at[few[i + k]]); ways.append(way); paints.append(paint[few[i + k]])
		arrays[Mesh.ARRAY_VERTEX] = spots; arrays[Mesh.ARRAY_NORMAL] = ways; arrays[Mesh.ARRAY_COLOR] = paints; arrays[Mesh.ARRAY_INDEX] = null
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func landing(at: PackedVector3Array, index: PackedInt32Array) -> ConvexPolygonShape3D: # A plain level block under the drooping turf, so that his hands find a clean edge all round.
	var area := {}
	var all := 0.0
	for i in range(0, index.size(), 3): # The height that most of the turf's upper face has.
		var a := at[index[i]]; var b := at[index[i + 1]]; var c := at[index[i + 2]]
		var wide := (c - a).cross(b - a)
		if absf(wide.normalized().y) < 0.995 or wide.y < 0.0: continue
		var k := snappedf((a.y + b.y + c.y) / 3.0, 0.02)
		area[k] = area.get(k, 0.0) + wide.y; all += wide.y
	var best := 0.0
	for k in area:
		if area[k] > area.get(best, 0.0): best = k
	var top := 0.0; var most := 0.0
	for k in area:
		if absf(k - best) < 0.045: top += k * area[k]; most += area[k]
	top /= most
	var rim := PackedVector2Array()
	for p in at:
		if p.y > top - 0.16: rim.append(Vector2(p.x, p.z))
	var points := PackedVector3Array()
	for p in Geometry2D.convex_hull(rim):
		points.append(Vector3(p.x, top, p.y)); points.append(Vector3(p.x, top - 1.3, p.y))
	var block := ConvexPolygonShape3D.new()
	block.points = points
	print("  landing: %.0f%% of its level turf is within 4 cm" % (100.0 * most / all))
	return block

func bake() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORK + "scene.json"))
	var maps := {"corner_map": picture("corner.png", "CornerMap"), "turf_normal": load(ART + "GroundTurf_Normal.png"), "surface": load(ART + "Ground_Surface.png")}
	var ground := maps.merged({"ground_map": picture("mask.png", "GroundMap"), "dirt_normal": load(ART + "GroundDirt_Normal.png"), "slab": load(ART + "GroundSlab.png"), "sand": load(ART + "GroundSand.png"), "slope_map": picture("slope.png", "SlopeMap")})
	var ground_look := look(OUT + "HarbourGround.gdshader", "HarbourGround", ground)
	var rock_look := look(OUT + "HarbourRock.gdshader", "HarbourRock", maps.merged({"bedding_normal": load(ART + "Bedding_Normal.png"), "minerals": load(ART + "Minerals.png")}))
	look("res://Assets/Materials/VillageArt/VillageSea.gdshader", "HarbourSea", {"height_scale": 0.55, "shore_map": picture("shore.png", "ShoreMap"), "web": load("res://Assets/Materials/WaterWeb.png")})
	var bloom: ShaderMaterial = load("res://Assets/Materials/VillageArt/VillageLupin.tres").duplicate()
	bloom.set_shader_parameter("painted_bloom", true)
	ResourceSaver.save(bloom, OUT + "HarbourLupin.tres")
	var spruce := ShaderMaterial.new()
	spruce.shader = load("res://Assets/Props/OpenHall/Spruce.gdshader")
	ResourceSaver.save(spruce, OUT + "HarbourSpruce.tres")

	land = Node3D.new()
	land.name = "Land"
	land.set_script(load(OUT + "HarbourLand.gd"))
	var bodies := {}
	for layer in ["Ground", "Cliffs", "Turf", "LooseRock", "Walls"]: bodies[layer] = child(StaticBody3D.new(), land, layer)
	var file := FileAccess.open(WORK + "meshes.bin", FileAccess.READ)
	var kits := {}
	var totals := {}
	for one: Dictionary in data.meshes:
		var numbers := file.get_buffer(int(one.verts) * 40).to_float32_array()
		var index := file.get_buffer(int(one.tris) * 12).to_int32_array()
		var at := PackedVector3Array(); var up := PackedVector3Array(); var paint := PackedColorArray()
		for i in int(one.verts):
			var k := i * 10
			at.append(Vector3(numbers[k], numbers[k + 1], numbers[k + 2]))
			up.append(Vector3(numbers[k + 3], numbers[k + 4], numbers[k + 5]).normalized())
			paint.append(Color(clampf(numbers[k + 6], 0, 1), clampf(numbers[k + 7], 0, 1), clampf(numbers[k + 8], 0, 1), clampf(numbers[k + 9], 0, 1)))
		var layer: String = {"01": "Ground", "02": "Far", "04": "Cliffs", "05": "Turf", "06": "Kit"}[one.layer.substr(0, 2)]
		var middle := Vector3.ZERO
		if layer != "Kit": # Each piece around its own middle, so that distances and sorting are right.
			var box := AABB(at[0], Vector3.ZERO)
			for p in at: box = box.expand(p)
			middle = box.get_center().snappedf(0.01)
			for i in at.size(): at[i] -= middle
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up; arrays[Mesh.ARRAY_INDEX] = index
		if layer in ["Cliffs", "Turf", "Kit"]: arrays[Mesh.ARRAY_COLOR] = paint
		var maker := ImporterMesh.new()
		maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
		if layer in ["Cliffs", "Turf", "Kit"]: maker.generate_lods(25.0, 60.0, [])
		var mesh := maker.get_mesh()
		totals[layer] = totals.get(layer, 0) + int(one.tris)
		if layer == "Kit":
			kits[one.name] = mesh
			continue
		var thing: MeshInstance3D = child(MeshInstance3D.new(), bodies["Ground" if layer == "Far" else layer], one.name)
		thing.mesh = mesh
		thing.position = middle
		thing.material_override = ground_look if layer in ["Ground", "Far"] else rock_look
		if layer == "Ground": thing.visibility_range_end = 46.0
		if one.name.ends_with("_far1"): thing.visibility_range_begin = 46.0; thing.visibility_range_end = 100.0
		if one.name.ends_with("_far2"): thing.visibility_range_begin = 100.0
		if layer in ["Ground", "Far"]: thing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if layer != "Far":
			var solid: CollisionShape3D = child(CollisionShape3D.new(), bodies[layer], "Solid" + one.name)
			solid.position = middle
			var faces := PackedVector3Array()
			for i in index: faces.append(at[i])
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces(faces)
			solid.shape = shape
			if layer == "Turf" and ("Ledge" in one.name or "Crown" in one.name): solid.shape = landing(at, index)
	for house in data.houses: # He can touch every wall and roof he sees. The village's own simple shapes cover only part of some houses.
		var walls: ConcavePolygonShape3D = inner("res://Assets/Props/VillageHouses/%s.glb" % house).create_trimesh_shape()
		print("  house ", house, " ", walls.get_faces().size() / 3, " ", error_string(ResourceSaver.save(walls, OUT + "Walls%s.res" % house, ResourceSaver.FLAG_COMPRESS)))
	var shapes := kits.duplicate()
	var far := {}
	var looks := {}
	for k in kits:
		looks[k] = rock_look
		far[k] = lighter(kits[k], 110 if k.begins_with("Kit_") else 22, true)
		print("  ", k, " far: ", far[k].get_faces().size() / 3)
	for k in ["Clump1", "Clump2", "Clump3"]:
		shapes[k] = inner(ART + k + ".glb"); far[k] = inner(ART + k + "Far.glb"); looks[k] = load("res://Assets/Materials/VillageArt/VillageGrass.tres")
	shapes["Tuft"] = tuft(); looks["Tuft"] = looks["Clump1"]
	for k in ["Daisy", "Buttercup"]: shapes[k] = inner(ART + k + ".glb"); looks[k] = load("res://Assets/Materials/VillageArt/Village%s.tres" % k)
	shapes["Lupin"] = load("res://Assets/Props/OpenHall/CoveTerrain.res").get_meta("Wild0").duplicate(); looks["Lupin"] = load(OUT + "HarbourLupin.tres")
	far["Lupin"] = lighter(shapes["Lupin"], 420)
	print("  Lupin far: ", far["Lupin"].get_faces().size() / 3)
	for k in ["Fern_1", "Bush_Common"]: shapes[k] = load(WOOD + k + ".res")
	shapes["Spruce"] = load("res://Assets/Props/OpenHall/SaltSpruce.res"); looks["Spruce"] = load(OUT + "HarbourSpruce.tres")
	far["Spruce"] = lighter(shapes["Spruce"], 2500)
	print("  Spruce shadow: ", far["Spruce"].get_faces().size() / 3)
	var places := {}
	for kind in data.place:
		var flat := PackedFloat32Array()
		for m in data.place[kind]: flat.append_array(PackedFloat32Array(m))
		places[kind] = flat
	for w: Array in data.walls: # Middle, half length, half thickness, half height, turn.
		var box := BoxShape3D.new()
		box.size = Vector3(w[3], w[5], w[4]) * 2.0
		var solid: CollisionShape3D = child(CollisionShape3D.new(), bodies.Walls, "Wall%d" % bodies.Walls.get_child_count())
		solid.transform = Transform3D(Basis(Vector3.UP, deg_to_rad(w[6])), Vector3(w[0], w[2], -w[1]))
		solid.shape = box
	for kind in kits: # Rock he can bump into or stand on gets a simple hull. Small stones are only looks.
		if kind.begins_with("Wall_"): continue
		var hull: PackedVector3Array = kits[kind].create_convex_shape(true, true).points
		var n: PackedFloat32Array = places.get(kind, PackedFloat32Array())
		for i in range(0, n.size(), 16):
			var basis := Basis(Vector3(n[i], n[i + 4], n[i + 8]), Vector3(n[i + 1], n[i + 5], n[i + 9]), Vector3(n[i + 2], n[i + 6], n[i + 10]))
			if basis.get_scale().x < 0.42: continue
			var points := PackedVector3Array()
			for p in hull: points.append(basis * p)
			var shape := ConvexPolygonShape3D.new()
			shape.points = points
			var solid: CollisionShape3D = child(CollisionShape3D.new(), bodies.LooseRock, "%s_%d" % [kind, i / 16])
			solid.position = Vector3(n[i + 3], n[i + 7], n[i + 11])
			solid.shape = shape
	land.places = places; land.shapes = shapes; land.far_shapes = far; land.looks = looks; land.ground_look = ground_look; land.rock_look = rock_look
	var packed := PackedScene.new()
	packed.pack(land)
	print("BAKE saved ", error_string(ResourceSaver.save(packed, OUT + "HarbourLand.scn", ResourceSaver.FLAG_COMPRESS)), " triangles ", totals, " solids ", bodies.LooseRock.get_child_count())
	for k in shapes: print("  ", k, " ", shapes[k].get_faces().size() / 3, " x ", places.get(k, PackedFloat32Array()).size() / 16)
	land.free()
