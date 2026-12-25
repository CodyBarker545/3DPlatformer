extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/AimHelpRuntimeCheck.gd
# A shot that just misses an enemy bends onto it. A clear miss, a wall in the way or a far enemy gets no help.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const LOOKOUT = preload("res://Scenes/Enemies/Lookout.tscn")
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var camera: Camera3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("AIM: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func block(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)

# Aims this many degrees to the side of an enemy straight ahead. Returns [aim point, enemy middle].
func aim(degrees: float, distance: float, wall := false, help := 5.0) -> Array:
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	block(Vector3(0, -0.5, 0), Vector3(60, 1, 60))
	player = PLAYER.instantiate()
	player.position = Vector3(0, 0.05, 0)
	world.add_child(player)
	var enemy := LOOKOUT.instantiate()
	enemy.position = Vector3(0, 0.6, -distance)
	world.add_child(enemy)
	if wall:
		block(Vector3(0, 2, -distance + 1.4), Vector3(1.2, 4, 0.3))
	tongue = player.get_node("TongueGrapple")
	tongue.AimHelp = help
	camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
	for i in 20:
		await physics_frame
	camera.top_level = true
	camera.global_position = Vector3(0, 2.2, 5)
	var middle: Vector3 = (enemy.global_position + enemy.get("TonguePerch")) * 0.5
	await process_frame
	camera.look_at(middle) # Only now is the camera where it stays.
	# The reticle is not at the exact centre of the view, so line it up first.
	var reticle: Control = player.get_node("TongueAimHUD/Center/Reticle")
	var point: Vector2 = reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
	var off := camera.global_basis.inverse() * camera.project_ray_normal(point)
	camera.global_basis = camera.global_basis * Basis(Quaternion(off, Vector3.FORWARD))
	camera.global_rotate(Vector3.UP, deg_to_rad(degrees))
	var seen := rad_to_deg(camera.project_ray_normal(point).angle_to(middle - camera.project_ray_origin(point)))
	check(absf(seen - absf(degrees)) < 0.3, "aimed %.1f degrees off from %.1f m back" % [seen, camera.global_position.distance_to(player.global_position)])
	return [tongue.GetAimPoint(camera), middle]

func run() -> void:
	for side in [-4.0, 4.0]:
		var near: Array = await aim(side, 5.0)
		check(near[0].distance_to(near[1]) < 0.05, "%.0f degrees off: bends onto the enemy" % side)
	var off: Array = await aim(4.0, 5.0, false, 0.0)
	check(off[0].distance_to(off[1]) > 0.5, "help set to 0: no bend")
	var wide: Array = await aim(8.0, 5.0)
	check(wide[0].distance_to(wide[1]) > 0.8, "8 degrees off: a miss stays a miss")
	var hidden: Array = await aim(4.0, 5.0, true)
	check(hidden[0].distance_to(hidden[1]) > 0.5, "enemy behind a wall: no bend")
	var far: Array = await aim(4.0, 10.0)
	check(far[0].distance_to(far[1]) > 0.5, "enemy out of tongue reach: no bend")
	print("AIM: %d failures" % failures)
	world.free()
	quit(1 if failures else 0)
