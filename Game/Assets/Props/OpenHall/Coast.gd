extends Node3D
## The original overlook and its surrounding village share materials and meshes.
@export var seed_value := 5082
@export_range(0., 1.) var meadow_density := .8
const START = Vector2(68.5, -.5)
const CORNER = Vector2(65, -7)
var original_materials := {}
const COVE = preload("res://Assets/Props/OpenHall/CoveTerrain.res")
var old_ground := {}
var old_heights := {}
var growth_map: Node
var bank_grass: Node
var rise: PackedFloat32Array = COVE.get_meta("banks")

func _lift(p: Vector3) -> float:
	var at := Vector2i((Vector2(p.x,p.z)-Vector2(-74,-72))*6.)
	if at.x<0 or at.y<0 or at.x>=1032 or at.y>=852: return 0.
	return rise[at.y*1032+at.x]

func _fit_plants(offsets: PackedFloat32Array):
	var before: PackedVector3Array = growth_map.Places
	growth_map.FitBanks(offsets)
	var after: PackedVector3Array = growth_map.Places
	if not is_instance_valid(bank_grass): return
	var remap := {}
	for i in before.size(): remap[before[i]]=after[i]
	var index := 0
	for bed in bank_grass.get_children():
		if not bed is MultiMeshInstance3D: continue
		var batch: MultiMesh = bed.multimesh
		for j in batch.instance_count:
			var pose := batch.get_instance_transform(j)
			pose.origin = remap[bank_grass.roots[index]]
			bank_grass.roots[index] = pose.origin
			batch.set_instance_transform(j,pose)
			index+=1

var bank_rocks: Array[Node3D] = []
var rng := RandomNumberGenerator.new()

func _ready():
	var growth = get_node_or_null("../Land/Growth")
	if growth == null:
		return
	growth_map = growth
	bank_grass = get_node_or_null("../Land/BankGrass")
	_fit_plants(rise)
	for plant in get_node("../Land/Trees").find_children("*","MeshInstance3D",false,false):
		if plant.name.begins_with("Pine_"): continue
		old_heights[plant] = plant.position.y
		plant.position.y += _lift(plant.position)
	var ground_body := StaticBody3D.new()
	ground_body.name = "CoveBanks"
	add_child(ground_body)
	for tile in get_node("../Land/Ground").find_children("*","MeshInstance3D",true,false):
		if not COVE.has_meta(tile.name): continue
		old_ground[tile] = [tile.mesh,tile.get_surface_override_material(0)]
		var surface = tile.get_active_material(0)
		tile.mesh = COVE.get_meta(tile.name)
		tile.set_surface_override_material(0,surface)
		var key := "Solid"+str(tile.name)
		if COVE.has_meta(key):
			var shape := CollisionShape3D.new()
			shape.shape = COVE.get_meta(key)
			ground_body.add_child(shape)
			shape.global_transform = tile.global_transform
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
	var landscape := preload("res://Assets/Props/OpenHall/Landscape.gd").new()
	add_child(landscape)
	landscape.build(growth, shelf, seed_value, [rose,growth.FlowerLooks[0],growth.FlowerLooks[1],growth.FlowerLooks[2],rush,straw], _tuft(9))
	_lightstation(shelf)

func _finish(node: GeometryInstance3D, surface: Material):
	original_materials[node] = node.material_override
	node.material_override = surface

func _lightstation(shelf: Node):
	# StageBank's old boulders protrude through the ledge behind the fish box.
	var bank := get_node_or_null("../Land/Trees/StageBank")
	if bank:
		for stone in bank.find_children("Rock_*","MeshInstance3D",false,false):
			if stone.visible:
				bank_rocks.append(stone)
				stone.hide()
	var tower := get_node_or_null("../../Lighthouse") as Node3D
	if not tower: return
	var finishes := []
	for kind in 4:
		var surface := ShaderMaterial.new()
		surface.shader = preload("res://Assets/Props/OpenHall/Lightstation.gdshader")
		surface.set_shader_parameter("grain",preload("res://Assets/Props/VillageArt/Minerals.png"))
		surface.set_shader_parameter("finish",kind)
		finishes.append(surface)
	for part in ["Base","Wall"]:
		_finish(tower.get_node(part),finishes[0])
	_finish(tower.get_node("Cap"),finishes[1])
	for part in ["LampFloor","LampSkirt","CapLining"]:
		_finish(tower.get_node(part),finishes[3])
	_finish(tower.get_node("Rock"),shelf.mineral)
	for step in tower.find_children("Step*","CSGBox3D",false,false):
		_finish(step,finishes[2])
	for plank in tower.get_node("../Bridge").find_children("Plank*","CSGBox3D",false,false):
		_finish(plank,finishes[2])
	# Short chords follow the battered circular footing. The western half is
	# buried in the island, so only the seaward arc needs a stone skin.
	for i in range(-1,9):
		var angle := i*TAU/16.
		var outward := Vector3(sin(angle),0.,cos(angle))
		var frame := Basis(Vector3.UP,angle).scaled_local(Vector3(.39,.85,.36+.06*cos(i*3.)))
		frame.y -= outward*.33
		_island_face(tower.position + outward*10.42 - Vector3.UP*3.5,frame,shelf.cliff_material)
	# Follow the actual two island outlines, leaving the bridge landing flat.
	for part in ["Shore","Top"]:
		var land := tower.get_node("../Island/"+part) as CSGPolygon3D
		var rim := land.polygon
		for i in rim.size():
			var a := rim[i]
			var b := rim[(i+1)%rim.size()]
			var mid := (a+b)*.5
			var at := Vector3(mid.x,land.position.y,-mid.y)
			if at.distance_to(tower.position) < 9.4: continue
			var edge := Vector3(b.x-a.x,0.,a.y-b.y)
			var normal := Vector3(edge.z,0.,-edge.x).normalized()
			var height := 2.55 if part == "Shore" else .9
			var depth := .28 if part == "Shore" else .115
			var basis := Basis(Vector3.UP,atan2(normal.x,normal.z))
			_island_face(at-Vector3.UP*(height+.11),basis.scaled_local(Vector3(edge.length()*.101,height/3.89,depth)),shelf.cliff_material)
			if part == "Shore":
				# Split the waterline at the corners, below the playable rim.
				var toe := Vector3(a.x,-1.38,-a.y)
				var stone := MeshInstance3D.new()
				stone.mesh = load("res://Assets/Props/Outport/Rock_Medium_%d.res" % (1+i%3))
				stone.material_override = shelf.mineral
				stone.transform = Transform3D(basis*Basis(Vector3.FORWARD,.27),toe)
				stone.scale = Vector3(1.22,.58,.97)
				stone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(stone)

func _island_face(at: Vector3, frame: Basis, look: Material):
	var stone := MeshInstance3D.new()
	stone.mesh = COVE.get_meta("Bed"+str(posmod(roundi(at.x+at.z*3.),4)))
	stone.material_override = look
	stone.transform = Transform3D(frame,at)
	stone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stone.lod_bias = .2
	add_child(stone)

func _plant(roots: Array, model: PackedScene, look: Material, size: float):
	if roots.is_empty():
		return
	var plant := model.instantiate()
	var shape: Mesh = plant.find_children("*", "MeshInstance3D", true, false)[0].mesh
	plant.free()
	_batch(roots, shape, look, size)

func _batch(roots: Array, shape: Mesh, look: Material, size: float):
	if roots.is_empty(): return
	var growth = get_node("../Land/Growth")
	var bounds := AABB(roots[0], Vector3.ZERO)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = true
	batch.mesh = shape
	batch.instance_count = roots.size()
	for i in roots.size():
		bounds = bounds.expand(roots[i])
		var scale_factor := rng.randf_range(.72, 1.26) * size
		var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * scale_factor)
		batch.set_instance_transform(i, Transform3D(basis, roots[i]))
		batch.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), growth.ThinFrom, growth.ThinTo))
	var plants := MultiMeshInstance3D.new()
	plants.multimesh = batch
	plants.material_override = look
	plants.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	preload("res://Assets/Props/VillageArt/BankGrass.gd").finish_bed(plants, bounds, growth.ThinTo)
	add_child(plants)

func _exit_tree():
	if is_instance_valid(growth_map) and growth_map.is_inside_tree():
		_fit_plants(PackedFloat32Array())
	for plant in old_heights:
		if is_instance_valid(plant): plant.position.y = old_heights[plant]
	for tile in old_ground:
		if is_instance_valid(tile):
			tile.mesh = old_ground[tile][0]
			tile.set_surface_override_material(0,old_ground[tile][1])
	_ridge_materials(false)
	for stone in bank_rocks:
		if is_instance_valid(stone): stone.show()
	for part in original_materials:
		if is_instance_valid(part):
			part.material_override = original_materials[part]

func _ridge_materials(enabled: bool):
	for path in ["../Land/Ground", "../Land/Lips", "../Land/Rock"]:
		var part := get_node_or_null(path)
		if part:
			for mesh in part.find_children("*", "MeshInstance3D", true, false):
				mesh.set_instance_shader_parameter("ridge_study", enabled)

# Curving ribbons with a low, dark fan and a few longer sunlit blades.
func _tuft(count := 22) -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in count:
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
	if gate:
		for rock in gate.find_children("Rock_*", "MeshInstance3D", false, false):
			_finish(rock, stone)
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
