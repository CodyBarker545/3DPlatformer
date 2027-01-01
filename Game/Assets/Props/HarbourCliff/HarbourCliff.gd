extends Node3D
## The new west cliff for HarbourStudyCliff.tscn. It takes the old west cliff, its ledges and the ground under them out of the harbour's land as the level opens. The land's own files stay as they are.
## Starts in plain grey, to judge the shape. H shows the paint the sections have so far.

signal changed(finished: bool)

@export var land: Node3D
@export var old_rocks: PackedStringArray ## Cliff and turf pieces of the old west cliff, by name.
@export var old_ground: PackedStringArray ## Ground tiles that the new ground replaces.
@export var cleared := PackedVector2Array() ## Old loose rock inside this outline (x, z) goes as well.
@export var looks: Array[ShaderMaterial]
@export var bare := true

func _ready() -> void:
	for part in ["Cliffs", "Turf", "Ground"]:
		for thing in land.get_node(part).get_children():
			var own := str(thing.name).trim_prefix("Solid")
			if own in old_rocks or (part == "Ground" and own.get_slice("_far", 0) in old_ground):
				thing.queue_free()
	for thing in land.get_node("LooseRock").get_children():
		if gone(thing.position): thing.queue_free()
	for bed: MultiMeshInstance3D in land.plants.get_children():
		if not bed.get_aabb().grow(1).intersects(AABB(Vector3(-84, -20, -120), Vector3(76, 100, 78))): continue
		for i in bed.multimesh.instance_count:
			var at := bed.multimesh.get_instance_transform(i)
			if gone(at.origin): bed.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), at.origin))
	show_bare(bare)

func gone(at: Vector3) -> bool:
	return Geometry2D.is_point_in_polygon(Vector2(at.x, at.z), cleared)

func show_bare(on: bool) -> void:
	bare = on
	land.show_finished(not on)
	for thing in land.get_node("Ground").get_children(): # The land's own shade map still holds the old wall's darkness here.
		if thing is MeshInstance3D and str(thing.name).get_slice("_far", 0) in ["Ground_0_2", "Ground_1_2", "Ground_2_2", "Ground_3_2"]:
			thing.material_override = $Ground/Shape.material_override if on else land.ground_look
	for thing in $Ground.get_children(): # The road beside the cliff keeps its paint.
		if str(thing.name).begins_with("Beside"): thing.material_override = $Ground/Shape.material_override if on else land.ground_look
	for look in looks: look.set_shader_parameter("painted", 0.0 if on else 1.0)
	changed.emit(not on)

func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_pressed() and not event.is_echo() and event.physical_keycode == KEY_H:
		show_bare.call_deferred(not bare) # After the land's own switch.
