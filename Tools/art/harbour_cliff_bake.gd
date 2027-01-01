extends SceneTree
# Step 4 of the harbour's west cliff, version 3: meshes, pictures, solid shapes and the cliff's scene in Game/Assets/Props/HarbourCliff, and HarbourStudyCliff.tscn.
#   Godot --headless --path Game --script ../Tools/art/harbour_cliff_bake.gd
# All .res and .scn, so nothing needs an import and an open editor is left alone.
const WORK := "F:/PlatformerScratch/cliff/"
const OUT := "res://Assets/Props/HarbourCliff/"
const LEVEL := "res://Scenes/Levels/HarbourStudyCliff.tscn"
var cliff: Node3D

func _initialize() -> void:
	bake()
	quit()

func picture(file: String) -> Texture2D: # Packed for the graphics card: a quarter of the plain size.
	var path := OUT + file.get_basename() + ".res"
	if ResourceLoader.exists(path) and FileAccess.get_modified_time(path) > FileAccess.get_modified_time(WORK + file): return load(path)
	var image := Image.load_from_file(WORK + file)
	image.generate_mipmaps()
	if image.compress(Image.COMPRESS_BPTC if "shade" not in file else Image.COMPRESS_S3TC): push_error("not packed " + file)
	print("  ", file, " ", image.get_size(), " %.1f MB " % (image.get_data_size() / 1048576.0), error_string(ResourceSaver.save(ImageTexture.create_from_image(image), path, ResourceSaver.FLAG_COMPRESS)))
	return load(path)

func child(node: Node, parent: Node, name_: String) -> Node:
	node.name = name_
	parent.add_child(node)
	node.owner = cliff
	return node

func section(name_: String, one: Dictionary, looks: Array[ShaderMaterial]) -> void:
	var path := OUT + name_ + "Look.tres"
	var look: ShaderMaterial = load(path) if ResourceLoader.exists(path) else ShaderMaterial.new()
	look.shader = load(OUT + "HarbourCliff.gdshader")
	for key in ["normal", "color", "shade"]: look.set_shader_parameter("baked_" + key, picture("%s_%s.png" % [name_, key]))
	look.set_shader_parameter("cracks", load("res://Assets/Props/OpenHall/WestMineral.png"))
	look.set_shader_parameter("surface", load("res://Assets/Props/VillageArt/Ground_Surface.png"))
	ResourceSaver.save(look, path)
	look = load(path)
	looks.append(look)
	var b: Array = one.basis
	var place := Transform3D(Vector3(b[0], b[1], b[2]), Vector3(b[3], b[4], b[5]), Vector3(b[6], b[7], b[8]), Vector3(one.at[0], one.at[1], one.at[2]))
	var body: Node3D = child(StaticBody3D.new(), cliff, name_)
	var file := FileAccess.open(WORK + name_ + ".bin", FileAccess.READ)
	for k in 3:
		var n := file.get_buffer(int(one.corners[k]) * 32).to_float32_array()
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in int(one.corners[k]):
			var j := i * 8
			tool.set_normal(Vector3(n[j + 3], n[j + 4], n[j + 5])); tool.set_uv(Vector2(n[j + 6], n[j + 7])); tool.add_vertex(Vector3(n[j], n[j + 1], n[j + 2]))
		tool.index()
		var mesh := tool.commit()
		var saved := OUT + "%s%d.res" % [name_, k]
		ResourceSaver.save(mesh, saved, ResourceSaver.FLAG_COMPRESS)
		var thing: MeshInstance3D = child(MeshInstance3D.new(), body, "Weight%d" % k)
		thing.mesh = load(saved); thing.transform = place; thing.material_override = look
		thing.visibility_range_begin = [0.0, 30.0, 75.0][k]; thing.visibility_range_end = [30.0, 75.0, 0.0][k]
		if k == 1: # What he can touch: the middle weight, already turned into place.
			var faces := PackedVector3Array()
			for p in mesh.get_faces(): faces.append(place * p)
			var shape := ConcavePolygonShape3D.new()
			shape.set_faces(faces)
			child(CollisionShape3D.new(), body, "Solid").shape = shape

func bake() -> void:
	var about: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORK + "cliff.json"))
	cliff = Node3D.new()
	cliff.name = "WestCliff"
	cliff.set_script(load(OUT + "HarbourCliff.gd"))
	var looks: Array[ShaderMaterial] = []
	for name_ in about.sections: section(name_, about.sections[name_], looks)
	var plain := StandardMaterial3D.new()
	plain.albedo_color = Color(0.60, 0.595, 0.58); plain.roughness = 0.9
	var file := FileAccess.open(WORK + "mass.bin", FileAccess.READ)
	var wedges: Node3D = child(StaticBody3D.new(), cliff, "Wedges")
	for one: Array in about.wedges:
		var n := file.get_buffer(int(one[1]) * 24).to_float32_array()
		var at := PackedVector3Array(); var up := PackedVector3Array()
		for i in range(0, n.size(), 6): at.append(Vector3(n[i], n[i + 1], n[i + 2])); up.append(Vector3(n[i + 3], n[i + 4], n[i + 5]))
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var thing: MeshInstance3D = child(MeshInstance3D.new(), wedges, one[0])
		thing.mesh = mesh; thing.material_override = plain
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(at)
		child(CollisionShape3D.new(), wedges, "Solid " + one[0]).shape = shape
	var rows := int(about.ground[0]); var cols := int(about.ground[1])
	var g := file.get_buffer(rows * cols * 24).to_float32_array()
	var at := PackedVector3Array(); var up := PackedVector3Array(); var index := PackedInt32Array()
	for i in range(0, g.size(), 6): at.append(Vector3(g[i], g[i + 1], g[i + 2])); up.append(Vector3(g[i + 3], g[i + 4], g[i + 5]))
	for r in rows - 1:
		for c in cols - 1:
			var i := r * cols + c
			index.append_array([i, i + cols, i + 1, i + 1, i + cols, i + cols + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at; arrays[Mesh.ARRAY_NORMAL] = up; arrays[Mesh.ARRAY_INDEX] = index
	var maker := ImporterMesh.new()
	maker.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	maker.generate_lods(25.0, 60.0, [])
	var ground: Node3D = child(StaticBody3D.new(), cliff, "Ground")
	var thing: MeshInstance3D = child(MeshInstance3D.new(), ground, "Shape")
	thing.mesh = maker.get_mesh(); thing.material_override = plain # The harbour's own paint maps still show the old wall here.
	child(CollisionShape3D.new(), ground, "Solid").shape = thing.mesh.create_trimesh_shape()
	cliff.looks = looks
	# The ground tiles beside the cliff still hold a strip of the old wall. Copies of them are let down to the new ground.
	var side: Dictionary = about.beside
	var heights := FileAccess.get_file_as_bytes(WORK + "beside.bin").to_float32_array()
	var wide := int(side.size[1]); var count := wide * int(side.size[0])
	var source: Node = load("res://Assets/Props/Harbour/HarbourLand.scn").instantiate()
	for piece in source.get_node("Ground").get_children():
		if not piece is MeshInstance3D or str(piece.name).get_slice("_far", 0) not in ["Ground_3_3", "Ground_3_4", "Ground_3_5"]: continue
		var a: Array = piece.mesh.surface_get_arrays(0)
		var spots: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ways: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for i in spots.size():
			var p: Vector3 = spots[i] + piece.position
			var c := clampi(roundi((p.x - side.x) / side.step), 1, wide - 2); var r := clampi(roundi((-p.z - side.y) / side.step), 1, int(side.size[0]) - 2)
			var k := r * wide + c
			if absf(heights[count + k]) < 0.05 and absf(heights[count + k - 1]) < 0.05 and absf(heights[count + k + 1]) < 0.05: continue
			spots[i].y = heights[k] - piece.position.y
			ways[i] = Vector3(heights[k - 1] - heights[k + 1], 2.0 * side.step, heights[k + wide] - heights[k - wide]).normalized()
		a[Mesh.ARRAY_VERTEX] = spots; a[Mesh.ARRAY_NORMAL] = ways
		var copy := ArrayMesh.new()
		copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var tile: MeshInstance3D = child(MeshInstance3D.new(), ground, "Beside" + str(piece.name))
		tile.mesh = copy; tile.position = piece.position; tile.material_override = plain
		tile.visibility_range_begin = piece.visibility_range_begin; tile.visibility_range_end = piece.visibility_range_end
		if "_far" not in str(piece.name):
			var hard: CollisionShape3D = child(CollisionShape3D.new(), ground, "Solid" + str(piece.name))
			hard.shape = copy.create_trimesh_shape(); hard.position = piece.position
	source.free()
	var old: PackedStringArray = []
	var land: Node = load("res://Assets/Props/Harbour/HarbourLand.scn").instantiate()
	for part in ["Cliffs", "Turf"]:
		for piece in land.get_node(part).get_children():
			if piece is MeshInstance3D and piece.position.x < -5: old.append(piece.name)
	land.free()
	cliff.old_rocks = old
	var tiles: PackedStringArray = []
	for i in 4:
		for j in [3, 4, 5]: tiles.append("Ground_%d_%d" % [i, j])
	cliff.old_ground = tiles
	cliff.cleared = PackedVector2Array([Vector2(-84, -50), Vector2(-62, -43), Vector2(-46, -44), Vector2(-33, -46.5), Vector2(-22, -51), Vector2(-12, -58), Vector2(-7, -64), Vector2(-7, -120), Vector2(-84, -120)])
	var packed := PackedScene.new()
	packed.pack(cliff)
	print("cliff saved ", error_string(ResourceSaver.save(packed, OUT + "HarbourCliff.scn", ResourceSaver.FLAG_COMPRESS)), ", old pieces taken out: ", old.size())
	cliff.free()
	if FileAccess.file_exists(LEVEL): return # Anything changed there by hand stays.
	var text := "[gd_scene format=3]\n\n[ext_resource type=\"PackedScene\" path=\"res://Scenes/Levels/HarbourStudy.tscn\" id=\"1\"]\n[ext_resource type=\"PackedScene\" path=\"%sHarbourCliff.scn\" id=\"2\"]\n\n[node name=\"HarbourStudyCliff\" instance=ExtResource(\"1\")]\n\n[node name=\"WestCliff\" parent=\".\" node_paths=PackedStringArray(\"land\") instance=ExtResource(\"2\")]\nland = NodePath(\"../Land\")\n" % OUT
	FileAccess.open(LEVEL, FileAccess.WRITE).store_string(text)
	print("scene written")
