extends Node3D
## Coastal grass beside the fishing stages. Use the same safe planting sites as
## VillageGrowth. The short grass elsewhere keeps its cheaper distance meshes.

const Grass = preload("res://addons/simplegrasstextured/grass.gd")
@export var seed_value := 1933
@export_range(0.0, 1.0) var density := 0.83
@export_range(0.2, 1.5) var height_scale := 1.0
@export_range(0.0, 1.0) var stiffness := 0.69

# Keep the submitted roots as VillageGrowth does. The headless renderer
# returns an identity transform for every MultiMesh readback.
var roots := PackedVector3Array()

# Visibility ranges use the batch centre. Keep the nearest edge alive through
# the per-plant shader fade, including beds that span multiple terrace heights.
static func finish_bed(bed: MultiMeshInstance3D, bounds: AABB, fade_end: float) -> void:
	bed.visibility_range_end = fade_end + bounds.size.length() * .5 + 1.
	bed.extra_cull_margin = .4

func _ready() -> void:
	var growth = get_node("../Growth")
	var sites: PackedVector3Array = growth.Places
	var map: Image = growth.Grow
	var corner: Vector2 = growth.MapCorner
	var pixels := Vector2(map.get_size()) / Vector2(growth.MapSize)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var banks := [[], [], [], []]
	var patches := FastNoiseLite.new()
	patches.seed = seed_value
	patches.frequency = 0.29
	patches.fractal_octaves = 2
	for at in sites:
		if at.x < -43 or at.x > -8 or at.z < -11 or at.z > 11:
			continue
		var pos := Vector2(at.x, at.z)
		var mask := map.get_pixelv(Vector2i((pos - corner) * pixels))
		if mask.r < 0.06:
			continue
		var cover := smoothstep(-0.32, 0.36, patches.get_noise_2dv(pos))
		# Pockets along the foot of the bank. The empty spaces between
		# these groups keep the path open and the rock visible.
		if at.y < 0.1 and mask.g > 0.22:
			var pocket := patches.get_noise_2dv(pos + Vector2(12, 42))
			if pocket > 0.14 and rng.randf() < 0.36:
				var spread := rng.randf_range(0.68, 1.15)
				var turn := Basis(Vector3.UP, rng.randf_range(-PI, PI))
				banks[3].append(Transform3D(turn.scaled(Vector3(spread, spread * height_scale, spread)), at))
				continue
			cover = maxf(cover, smoothstep(-0.4, 0.1, pocket))
		if rng.randf() > density * cover:
			continue
		var variety := 0
		if mask.g > 0.35 and cover > 0.72 and rng.randf() < 0.20:
			variety = 2
		elif mask.r > 0.35 and cover > 0.46:
			variety = 1
		var size := rng.randf_range(0.76, 1.14)
		var height := height_scale * size * (0.62 + 0.46 * cover)
		var basis := Basis(Vector3.UP, rng.randf_range(-0.8, 0.8))
		banks[variety].append(Transform3D(basis.scaled(Vector3(size, height, size)), at))
	for kind in banks.size():
		if not banks[kind].is_empty():
			_plant(kind, banks[kind], growth)

func _plant(kind: int, stands: Array, growth: Node) -> void:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = kind == 2
	batch.instance_count = stands.size()
	var bounds := AABB(stands[0].origin, Vector3.ZERO)
	for i in stands.size():
		bounds = bounds.expand(stands[i].origin)
		batch.set_instance_transform(i, stands[i])
		roots.append(stands[i].origin)
		if kind == 2:
			batch.set_instance_custom_data(i, Color(0.04, 0.65, growth.ThinFrom, growth.ThinTo))
	var bed: MultiMeshInstance3D
	if kind == 2:
		var plant: Node = growth.Flowers[0].instantiate()
		batch.mesh = plant.find_children("*", "MeshInstance3D", true, false)[0].mesh
		plant.free()
		bed = MultiMeshInstance3D.new()
		bed.material_override = growth.FlowerLooks[0]
	else:
		var grass := Grass.new()
		grass.interactive = false
		grass.mesh = _dock_leaves() if kind == 3 else _tuft(kind == 1)
		grass.texture_albedo = _colours(kind)
		grass.normal_scale = 0.0
		grass.specular = 0.12
		grass.grass_strength = maxf(stiffness, 0.86) if kind == 3 else stiffness
		# The addon's optimisation scales the whole plant. These small beds
		# stay at full height and rely on ordinary frustum culling.
		grass.optimization_by_distance = false
		batch.mesh = grass.mesh
		bed = grass
	bed.name = ["BentGrass", "SeedHeads", "Lupins", "SeaDock"][kind]
	bed.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bed.multimesh = batch
	if kind == 2:
		finish_bed(bed, bounds, growth.ThinTo)
	else:
		bed.extra_cull_margin = .4
	add_child(bed)

func _colours(kind: int) -> GradientTexture1D:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, 0.42, 0.78, 0.84, 1.0])
	ramp.colors = PackedColorArray([Color("293d30"), Color("537642"),
		Color("a2b957") if kind == 1 else Color("85ac57"), Color("b59251"), Color("ebd58a")])
	if kind == 3:
		ramp.colors = PackedColorArray([Color("203e32"), Color("396944"), Color("579547"),
			Color("75a644"), Color("9abb58")])
	var tex := GradientTexture1D.new()
	tex.gradient = ramp
	return tex

# A low rosette of cupped leaves. The lighter folded midrib is a strip of
# geometry so the shape is still visible at grazing angles.
func _dock_leaves() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var widths := [0.016, 0.085, 0.133, 0.09, 0.008]
	for j in 8:
		var a := j * 2.4
		var way := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-way.z, 0, way.x)
		for row in 5:
			var t := row * 0.25
			var mid := way * (0.035 + t * t * (0.16 + 0.059 * j))
			mid.y = sin(t * (1.54 + j * 0.14)) * (0.72 - j * 0.052) - 0.035
			for col in 3:
				var fold := sin(t * PI) * (0.05 if col == 1 else 0.0)
				st.set_uv(Vector2(0.06 + 0.67 * t + fold * 3.0 + 0.023 * j, 0.5))
				st.set_normal((Vector3.UP + way * 0.35).normalized())
				st.add_vertex(mid + side * widths[row] * (col - 1) + Vector3.UP * fold)
			if row > 0:
				for col in 2:
					var k := j * 15 + (row - 1) * 3 + col
					for index in [0, 1, 3, 1, 4, 3]:
						st.add_index(k + index)
	return st.commit()

# Broad, bent ribbons with a common wind direction. UV.x selects height in
# the colour ramp. The last two stalks carry a pale, tapered seed head.
func _tuft(tall: bool) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var first := 0
	for j in (9 if tall else 7):
		var stalk := j >= 7
		var a := j * 2.4
		var forward := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-forward.z, 0, forward.x)
		var length := (0.52 if tall else 0.34) * (1.0 - j * 0.065)
		if stalk:
			length = 0.74 if j == 7 else 0.62
		var steps := [0.0, 0.42, 0.74, 0.80, 0.94, 1.0] if stalk else [0.0, 0.55, 0.86, 1.0]
		for row in steps.size():
			var t: float = steps[row]
			var reach := (0.06 if stalk else 0.13 + j * 0.026) * t * t
			var mid := forward * (0.045 + reach) + Vector3(0.15, 0, 0.055) * t * t
			mid.y = length * t - 0.027
			var width: float = [0.009, 0.009, 0.008, 0.031, 0.024, 0.004][row] if stalk else [0.051, 0.055, 0.034, 0.004][row]
			for sign_x in [-1, 1]:
				st.set_uv(Vector2(t if stalk else t * (0.60 + 0.025 * j), 0.5))
				st.set_normal((Vector3.UP + forward * 0.3).normalized())
				st.add_vertex(mid + side * width * sign_x)
			if row > 0:
				var k := first + (row - 1) * 2
				for index in [0, 1, 2, 1, 3, 2]:
					st.add_index(k + index)
		first += steps.size() * 2
	return st.commit()
