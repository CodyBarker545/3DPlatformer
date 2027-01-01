extends Node3D
## The harbour study's land, baked by Tools/art/harbour_land_v2_bake.gd. This lays out its loose rock and plants from the stored places.
## H shows the whole land in plain grey and back, so that its shape can be judged without paint.

const CELL := 8.0
const KEEP := 2.0 # The switch from a near to a far plant happens this far beyond the cell's own edge.
## Every place, 16 numbers each, by kind: row by row, as Blender writes them.
@export var places := {}
@export var shapes := {}
@export var far_shapes := {}
@export var looks := {}
@export var ground_look: ShaderMaterial
@export var rock_look: ShaderMaterial
@export_range(10.0, 80.0) var thin_from := 27.0
@export_range(10.0, 120.0) var thin_to := 48.0
@export var near_until := 11.0
@export var rock_near_until := 14.0 ## Loose rock beyond this is drawn with fewer triangles.

var plants: Node3D
var count := 0

func _ready() -> void:
	plants = Node3D.new()
	plants.name = "Plants"
	add_child(plants)
	show_finished(true)
	for kind: String in places:
		var cells := {}
		for at: Transform3D in stands(kind):
			var key := Vector2i(floori(at.origin.x / CELL), floori(at.origin.z / CELL))
			if not cells.has(key):
				cells[key] = []
			cells[key].append(at)
		for key: Vector2i in cells:
			_lay(kind, cells[key])

func stands(kind: String) -> Array[Transform3D]:
	var all: Array[Transform3D] = []
	var n: PackedFloat32Array = places[kind]
	for i in range(0, n.size(), 16):
		all.append(Transform3D(Vector3(n[i], n[i + 4], n[i + 8]), Vector3(n[i + 1], n[i + 5], n[i + 9]), Vector3(n[i + 2], n[i + 6], n[i + 10]), Vector3(n[i + 3], n[i + 7], n[i + 11])))
	return all

func _lay(kind: String, here: Array) -> void:
	var rock := kind.begins_with("Kit_") or kind.begins_with("Wall_")
	var spruce := kind == "Spruce"
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(kind) + here.size() * 31
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = not rock and not spruce
	many.mesh = shapes[kind]
	many.instance_count = here.size()
	var room := AABB(here[0].origin, Vector3.ZERO)
	for i in here.size():
		many.set_instance_transform(i, here[i])
		room = room.expand(here[i].origin)
		if many.use_custom_data:
			many.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), thin_from, thin_to))
	count += here.size()
	var reach := room.size.length() * 0.5
	var near := _bed(kind, many, rock or spruce)
	if rock or spruce:
		if far_shapes.has(kind):
			var plain := MultiMesh.new()
			plain.transform_format = MultiMesh.TRANSFORM_3D
			plain.mesh = far_shapes[kind]
			plain.instance_count = here.size()
			for i in here.size():
				plain.set_instance_transform(i, here[i])
			var light := _bed(kind + "Far", plain, true, looks.get(kind))
			if spruce: # Only its shadow: the tree itself is always the full one.
				near.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			else:
				near.visibility_range_end = rock_near_until + reach
				light.visibility_range_begin = rock_near_until + reach
		return
	near.visibility_range_end = thin_to + reach + 1.0
	if far_shapes.has(kind):
		near.visibility_range_end = near_until + reach + KEEP
		var light := MultiMesh.new()
		light.transform_format = MultiMesh.TRANSFORM_3D
		light.use_custom_data = true
		light.mesh = far_shapes[kind]
		light.instance_count = here.size()
		for i in here.size():
			light.set_instance_transform(i, here[i])
			light.set_instance_custom_data(i, many.get_instance_custom_data(i) if DisplayServer.get_name() != "headless" else Color())
		var far := _bed(kind + "Far", light, false)
		far.visibility_range_begin = near_until + reach + KEEP
		far.visibility_range_end = thin_to + reach + 1.0
		far.material_override = looks.get(kind)

func _bed(kind: String, many: MultiMesh, shadow: bool, paint: Material = null) -> MultiMeshInstance3D:
	var bed := MultiMeshInstance3D.new()
	bed.name = "%s_%d" % [kind, plants.get_child_count()]
	bed.multimesh = many
	bed.material_override = paint if paint else looks.get(kind)
	bed.extra_cull_margin = 0.4
	if not shadow:
		bed.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if kind in ["Fern_1", "Bush_Common"]:
		bed.set_instance_shader_parameter("understory", true)
	plants.add_child(bed)
	return bed

func show_finished(on: bool) -> void:
	for look in [ground_look, rock_look]:
		look.set_shader_parameter("harbour_finished", 1.0 if on else 0.0)
	for bed in plants.get_children():
		bed.visible = on or str(bed.name).begins_with("Kit_") or str(bed.name).begins_with("Wall_")

func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo() and event.physical_keycode == KEY_H:
		show_finished(ground_look.get_shader_parameter("harbour_finished") < 0.5)
