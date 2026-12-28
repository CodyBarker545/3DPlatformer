extends Node3D
## 15 x 20 m terrain study at the lighthouse overlook.
@export var seed_value := 5082
@export_range(0., 1.) var meadow_density := .8
const START = Vector2(68.5, -.5)
const CORNER = Vector2(65, -7)
var arch_materials := {}
var rng := RandomNumberGenerator.new()

func _ready():
	var growth = get_node_or_null("../Land/Growth")
	if growth == null:
		return
	_ridge_materials(true)
	rng.seed = seed_value
	var mask: Image = growth.Grow
	var step: Vector2 = growth.MapSize / Vector2(mask.get_size())
	var first := Vector2i((CORNER - Vector2(growth.MapCorner)) / step)
	var drift := FastNoiseLite.new()
	drift.seed = seed_value
	drift.frequency = .32
	drift.fractal_octaves = 2
	var beds := [[], [], [], [], [], []]
	for x in roundi(12. / step.x):
		for z in roundi(12. / step.y):
			var pixel := first + Vector2i(x, z)
			var soil := mask.get_pixelv(pixel)
			var h := (soil.b * 65280. + soil.a * 255.) / 65535. * 40. - 4.
			if soil.r <= 0. or h < 14.:
				continue
			var p := CORNER + (Vector2(x,z) + Vector2(.5,.5)) * step
			var edge := minf(minf(x, z), minf(12. / step.x - x, 12. / step.y - z))
			if p.distance_to(START) < 1.5 or rng.randf() > meadow_density * smoothstep(0., 8., edge):
				continue
			var wave := drift.get_noise_2d(p.x * .63, p.y * 1.35)
			var root := Vector3(p.x, h - .025, p.y)
			# Long banks of rose flower spikes with shorter gold and white margins.
			var band := drift.get_noise_2d(p.x * 1.4 + 45., p.y * 2.2) + rng.randf_range(-.19,.19)
			if band > .17 and rng.randf() < .46:
				beds[0 if wave < .14 else 1].append(root)
			elif band > -.18 and rng.randf() < .16:
				beds[2 if wave > 0. else 3].append(root)
			elif rng.randf() < .62 + wave * .55:
				beds[4 if wave < .08 else 5].append(root)
	var rose: ShaderMaterial = growth.FlowerLooks[0].duplicate()
	rose.set_shader_parameter("petal_low", Color("a73262"))
	rose.set_shader_parameter("petal_high", Color("eb8fae"))
	var straw: ShaderMaterial = growth.GrassLook.duplicate()
	straw.set_shader_parameter("root", Color("38582e"))
	straw.set_shader_parameter("tip", Color("afbc47"))
	var rush: ShaderMaterial = growth.GrassLook.duplicate()
	rush.set_shader_parameter("root", Color("20452f"))
	rush.set_shader_parameter("tip", Color("749a38"))
	_plant(beds[0], growth.Flowers[0], rose, 1.12)
	_plant(beds[1], growth.Flowers[0], growth.FlowerLooks[0], 1.04)
	_plant(beds[2], growth.Flowers[1], growth.FlowerLooks[1], 1.12)
	_plant(beds[3], growth.Flowers[2], growth.FlowerLooks[2], 1.18)
	var blades := _tuft()
	_batch(beds[4], blades, rush, 1.26)
	_batch(beds[5], blades, straw, .94)
	_crags()
	var shelf := preload("res://Assets/Props/OpenHall/Shelf.gd").new()
	add_child(shelf)
	shelf.build(growth, seed_value)

func _plant(roots: Array, model: PackedScene, look: Material, size: float):
	if roots.is_empty():
		return
	var plant := model.instantiate()
	var shape: Mesh = plant.find_children("*", "MeshInstance3D", true, false)[0].mesh
	plant.free()
	_batch(roots, shape, look, size)

func _batch(roots: Array, shape: Mesh, look: Material, size: float):
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = true
	batch.mesh = shape
	batch.instance_count = roots.size()
	for i in roots.size():
		var scale_factor := rng.randf_range(.72, 1.26) * size
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * scale_factor)
		batch.set_instance_transform(i, Transform3D(basis, roots[i]))
		batch.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), 12, 26))
	var plants := MultiMeshInstance3D.new()
	plants.multimesh = batch
	plants.material_override = look
	plants.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plants.visibility_range_end = 27
	add_child(plants)

func _exit_tree():
	_ridge_materials(false)
	for rock in arch_materials:
		if is_instance_valid(rock):
			rock.material_override = arch_materials[rock]

func _ridge_materials(enabled: bool):
	for path in ["../Land/Ground", "../Land/Lips", "../Land/Rock"]:
		var part := get_node_or_null(path)
		if part:
			for mesh in part.find_children("*", "MeshInstance3D", true, false):
				mesh.set_instance_shader_parameter("ridge_study", enabled)

# Curving ribbons with a low, dark fan and a few longer sunlit blades.
func _tuft() -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 22:
		var out := Vector3.RIGHT.rotated(Vector3.UP, i * 2.4)
		var side := out.cross(Vector3.UP) * rng.randf_range(.016, .035)
		var foot := out * rng.randf_range(.01, .14)
		var top := Vector3.UP * rng.randf_range(.17, .44)
		var mid := foot + top * .56 + out * .047
		var tip := foot + top + out * rng.randf_range(.085, .21)
		var points := [foot-side, foot+side, mid-side*.59, mid+side*.59, tip]
		var tone := rng.randf()
		for index in [0,1,2, 2,1,3, 2,3,4]:
			st.set_normal((Vector3.UP + out * .36).normalized())
			st.set_color(Color([0.,0.,.52,.52,1.][index],0.,tone))
			st.add_vertex(points[index])
	return st.commit()

func _crags():
	# Split the smooth toe of the western headland into tilted beds and a low reef.
	var gate := get_node("../Land/Trees/NeedleGate") as Node3D
	var stone := ShaderMaterial.new()
	stone.shader = preload("res://Assets/Props/OpenHall/Strata.gdshader")
	var rocks := [preload("res://Assets/Props/Outport/Rock_Medium_1.res"),
		preload("res://Assets/Props/Outport/Rock_Medium_2.res"),
		preload("res://Assets/Props/Outport/Rock_Medium_3.res")]
	for i in 24:
		var z := -63. + i * 4.6 + rng.randf_range(-1.,1.)
		var crest := 5.6 + sin(z*.12)*2.4 + cos(z*.29)*1.7
		var foot := Vector3(-88. + cos(z*.18)*2.,-3.,z)
		_slab(rocks, stone, foot, 1.54, Vector3(rng.randf_range(2.4,4.3),crest + 1.4,5.1))
		if i % 4 != 1:
			_slab(rocks, stone, foot + Vector3(rng.randf_range(5.,11.),0.,2.), 1.57, Vector3(rng.randf_range(1.2,2.8),crest*.38 + 1.,2.9))
	if gate:
		for rock in gate.find_children("Rock_*", "MeshInstance3D", false, false):
			arch_materials[rock] = rock.material_override
			rock.material_override = stone
		for side in [-1., 1.]:
			for i in 7:
				var foot := gate.transform * Vector3(side*(8.8+i*1.9),-3.,-4.5 + sin(i)*1.8)
				_slab(rocks, stone, foot, gate.rotation.y, Vector3(rng.randf_range(1.1,1.95), 5.8-i*.59 + rng.randf_range(-.86,.85), 2.5))

func _slab(rocks: Array, stone: Material, foot: Vector3, yaw: float, size: Vector3):
	var slab := MeshInstance3D.new()
	slab.mesh = rocks[rng.randi_range(0,2)]
	slab.material_override = stone
	slab.position = foot
	slab.basis = Basis(Vector3.UP, yaw + rng.randf_range(-.2,.2)) * Basis(Vector3.FORWARD, rng.randf_range(.13,.46)).scaled_local(size)
	slab.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(slab)
