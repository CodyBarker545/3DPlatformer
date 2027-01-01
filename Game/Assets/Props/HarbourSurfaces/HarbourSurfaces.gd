extends Node3D
## Lays the baked surfaces over HarbourStudyCliff.tscn: ground, rock, sea, and the blades and loose stones of the dressed strip.
## The land, the cliff and their files stay as they are, and nothing here is solid. H goes back to plain grey, as before.

const CELL := 8.0
@export var land: Node3D
@export var cliff: Node3D
@export var own_ground: Node3D ## The harbour's new ground, if it has one.
@export var sea_parts: Array[NodePath] = [] ## The pieces of water that take the new sea.
@export var ground: ShaderMaterial
@export var grey_rock: ShaderMaterial ## Hills and low shore.
@export var red_rock: ShaderMaterial ## The eastern sea cliff.
@export var cliff_rock: ShaderMaterial ## The west cliff outside its two baked sections.
@export var sea: ShaderMaterial
@export var air: Environment ## Sky, haze, glow and color: HarbourAir2.tres.
@export var mist_look: ShaderMaterial
@export var mist := PackedVector4Array() ## Soft low clouds: where (x, y, z) and how wide.
@export var places := {} ## 15 numbers each: three directions, where it stands, its color.
@export var shapes := {}
@export var far_shapes := {}
@export var looks := {}
@export_range(0.0, 1.3) var small_detail := 1.0: ## 0: calm and painted. 1: every blade and stone as it was baked.
	set(value): small_detail = value; tune()
@export_range(0.0, 1.0) var color_calm := 0.6: ## Pulls stones toward rose and grey, and grass toward one warm light green.
	set(value): color_calm = value; tune()
@export_range(5.0, 60.0) var short_until := 24.0 ## Metres. Blades have thinned out to nothing here.
@export_range(5.0, 80.0) var wild_until := 42.0
@export_range(5.0, 120.0) var plants_until := 60.0 ## Leafy plants and low bushes.
@export_range(2.0, 30.0) var near_until := 9.0 ## Beyond this a clump has fewer, wider blades.
@export_range(5.0, 80.0) var pebbles_until := 34.0
@export var red_from := 5.0 ## Old cliff rock east of this (x) and north of red_north is sea cliff.
@export var red_north := -34.0

var dressing := Node3D.new()
var swaps := [] # [what, its own look, the new look]
var on := true

func _ready() -> void:
	tune()
	for old in ["Fallen slabs", "Solid Fallen slabs"]: cliff.get_node("Wedges/" + old).queue_free() # Broken rock lies there now.
	dressing.name = "Dressing"
	add_child(dressing)
	for kind: String in places: lay(kind)
	for m in mist:
		var card := MeshInstance3D.new()
		card.mesh = QuadMesh.new()
		card.mesh.size = Vector2(m.w, m.w * 0.30)
		card.position = Vector3(m.x, m.y + m.w * 0.10, m.z)
		card.material_override = mist_look
		card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		card.extra_cull_margin = m.w * 0.5
		dressing.add_child(card)
	clear_old()
	gather.call_deferred()

func tune() -> void:
	for look in [ground, grey_rock, red_rock, cliff_rock, looks.get("Short"), looks.get("Stone0")]:
		if look is ShaderMaterial: look.set_shader_parameter("small_detail", small_detail); look.set_shader_parameter("color_calm", color_calm)

func gather() -> void: # After the cliff has taken its old pieces out.
	land.get_parent().get_node("WorldEnvironment").environment = air
	for thing: GeometryInstance3D in land.get_node("Ground").find_children("*", "MeshInstance3D", true, false) + cliff.get_node("Ground").find_children("*", "MeshInstance3D", true, false): swaps.append([thing, ground])
	if own_ground:
		for thing in own_ground.get_children():
			if thing is MeshInstance3D: swaps.append([thing, ground])
	for part in ["Cliffs", "Turf"]:
		for thing: MeshInstance3D in land.get_node(part).find_children("*", "MeshInstance3D", true, false):
			var tall := thing.get_aabb().size.y
			swaps.append([thing, red_rock if thing.position.x > red_from and thing.position.z < red_north and (tall > 6.0 or thing.position.y > 13.0) else grey_rock])
	for thing in cliff.get_node("Wedges").find_children("*", "MeshInstance3D", true, false): swaps.append([thing, cliff_rock])
	for thing in $Rocks.get_children(): # In grey, the new rock shows its plain shape too.
		if thing is MeshInstance3D:
			swaps.append([thing, thing.material_override])
			thing.material_override = cliff.get_node("Ground/Shape").material_override
	for bed: MultiMeshInstance3D in land.plants.get_children():
		var kind := str(bed.name)
		if kind.begins_with("Kit_") or kind.begins_with("Wall_"): swaps.append([bed, grey_rock])
		elif kind.begins_with("Clump") or kind.begins_with("Tuft"): swaps.append([bed, looks.Short])
	for path in sea_parts: swaps.append([get_node(path), sea])
	cliff.changed.connect(show_finished)
	show_finished(not cliff.bare)

func show_finished(finished: bool) -> void:
	on = finished
	dressing.visible = on
	if on:
		for swap in swaps:
			if not is_instance_valid(swap[0]): continue
			swap.resize(3)
			if swap[0].material_override != swap[1]: swap[2] = swap[0].material_override
			swap[0].material_override = swap[1]
	else:
		for swap in swaps:
			if is_instance_valid(swap[0]) and swap.size() == 3 and swap[0].material_override == swap[1]: swap[0].material_override = swap[2]

func clear_old() -> void: # In the strip the old tufts and square beach stones make room. Only looks: none of them is solid.
	var mine := {}
	for kind in places:
		var n: PackedFloat32Array = places[kind]
		for i in range(0, n.size(), 15): mine[Vector2i(floori(n[i + 9]), floori(n[i + 11]))] = true
	for bed: MultiMeshInstance3D in land.plants.get_children():
		var kind := str(bed.name)
		var stones := kind.begins_with("Wall_Stone")
		if kind.begins_with("Lupin"): # Few flowers, in small groups.
			for i in bed.multimesh.instance_count:
				var at := bed.multimesh.get_instance_transform(i)
				if at.origin.x > -32 and at.origin.x < 14 and at.origin.z < 3 and at.origin.z > -54 and hash(Vector2i(floori(at.origin.x / 2.5), floori(at.origin.z / 2.5))) % 10 < 7: bed.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), at.origin))
		if not (stones or kind.begins_with("Clump") or kind.begins_with("Tuft")): continue
		for i in bed.multimesh.instance_count:
			var at := bed.multimesh.get_instance_transform(i)
			if not mine.has(Vector2i(floori(at.origin.x), floori(at.origin.z))): continue
			if stones and (at.origin.y > 1.25 or at.basis.get_scale().x > 0.66): continue
			bed.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), at.origin))

func lay(kind: String) -> void:
	var n: PackedFloat32Array = places[kind]
	var cells := {}
	for i in range(0, n.size(), 15):
		var key := Vector3i(floori(n[i + 9] / CELL), floori(n[i + 11] / CELL), (i / 15) % shapes[kind].size())
		if not cells.has(key): cells[key] = PackedInt32Array()
		cells[key].append(i)
	var blades := kind in ["Short", "Wild", "Leaf", "Heath"]
	var until := short_until if kind == "Short" else plants_until if kind in ["Leaf", "Heath"] else wild_until if blades else pebbles_until if kind.begins_with("Stone") else 90.0
	for key: Vector3i in cells:
		var near := bed(kind, n, cells[key], shapes[kind][key.z], until)
		var reach: float = near.get_meta("reach")
		near.visibility_range_end = until + reach
		near.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if blades else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if not far_shapes.has(kind): near.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; continue
		near.visibility_range_end = near_until + reach
		var light := bed(kind, n, cells[key], far_shapes[kind], until)
		light.visibility_range_begin = near_until + reach
		light.visibility_range_end = until + reach
		light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func bed(kind: String, n: PackedFloat32Array, which: PackedInt32Array, mesh: Mesh, until: float) -> MultiMeshInstance3D:
	var blades := kind in ["Short", "Wild", "Leaf", "Heath"]
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = blades
	many.use_colors = kind.begins_with("Stone")
	many.mesh = mesh
	many.instance_count = which.size()
	var middle := Vector3.ZERO
	for i in which: middle += Vector3(n[i + 9], n[i + 10], n[i + 11]) / which.size()
	var reach := 0.0
	var rng := RandomNumberGenerator.new()
	for k in which.size():
		var i := which[k]
		var at := Vector3(n[i + 9], n[i + 10], n[i + 11])
		reach = maxf(reach, at.distance_to(middle))
		many.set_instance_transform(k, Transform3D(Basis(Vector3(n[i], n[i + 1], n[i + 2]), Vector3(n[i + 3], n[i + 4], n[i + 5]), Vector3(n[i + 6], n[i + 7], n[i + 8])), at - middle))
		rng.seed = i
		if blades: many.set_instance_custom_data(k, Color(rng.randf(), {"Short": 0.10, "Wild": 0.28}.get(kind, 0.0), until * 0.55, until))
		if many.use_colors: many.set_instance_color(k, Color(n[i + 12], n[i + 13], n[i + 14]))
	var it := MultiMeshInstance3D.new()
	it.multimesh = many
	it.position = middle
	it.material_override = looks[kind]
	it.extra_cull_margin = 0.5
	it.set_meta("reach", reach)
	it.name = "%s_%d" % [kind, dressing.get_child_count()]
	dressing.add_child(it)
	return it
