extends SceneTree
# Step 3 of the harbour's surfaces: how high the ground, the rock and the houses stand in HarbourStudyCliff.tscn, every 25 cm, measured with rays so that it is what he stands on.
#   Godot --headless --path Game --script ../Tools/art/harbour_surface_survey.gd
# Writes F:/PlatformerScratch/surf/survey.bin: rows from north to south, columns from west to east, three numbers each. -50 where nothing is.
const X0 := -84.0
const Z0 := -120.0
const STEP := 0.25
const COLS := 673
const ROWS := 577

func _initialize() -> void: go.call_deferred()

func go() -> void:
	var level: Node = load("res://Scenes/Levels/HarbourStudyCliff.tscn").instantiate()
	root.add_child(level)
	current_scene = level
	for i in 4: await physics_frame
	var kinds := [[], [], []] # Ground, rock, houses and walls.
	for body: CollisionObject3D in level.find_children("*", "CollisionObject3D", true, false):
		var kind := -1
		if body is StaticBody3D:
			var path := str(level.get_path_to(body))
			kind = 0 if body.name == "Ground" else 2 if path.begins_with("Houses") or body.name == "Walls" else 1
		for k in 3:
			if k != kind: kinds[k].append(body.get_rid())
	var space: PhysicsDirectSpaceState3D = level.get_node("Player").get_world_3d().direct_space_state
	var out := PackedFloat32Array()
	out.resize(ROWS * COLS * 3)
	for k in 3:
		var ray := PhysicsRayQueryParameters3D.new()
		ray.exclude = kinds[k]
		ray.collision_mask = 1
		for r in ROWS:
			for c in COLS:
				ray.from = Vector3(X0 + c * STEP, 70, Z0 + r * STEP)
				ray.to = ray.from + Vector3.DOWN * 90
				var hit := space.intersect_ray(ray)
				out[(r * COLS + c) * 3 + k] = hit.position.y if hit else -50.0
	FileAccess.open("F:/PlatformerScratch/surf/survey.bin", FileAccess.WRITE).store_buffer(out.to_byte_array())
	print("SURVEY done")
	quit()
