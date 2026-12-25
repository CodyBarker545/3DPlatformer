extends "res://Tests/MovingPlatformRuntimeCheck.gd"

# Godot .NET --headless --path Game --script res://Tests/TurningPlatformCheck.gd
# The frog rides wheel cars, swings, clock hands and rollers, jumps off them, and hangs from a car.
const TURNER = preload("res://Scripts/Levels/TurningPlatform.cs")

func turner(at: Vector3, size: Vector3, settings: Dictionary, player_at := Vector3.INF, shape: Shape3D = null) -> void:
	for action in ["jump", "move_forward", "move_backward"]:
		Input.action_release(action)
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	ride = AnimatableBody3D.new()
	ride.set_script(TURNER)
	for key in settings:
		ride.set(key, settings[key])
	ride.position = at
	var collision := CollisionShape3D.new()
	collision.shape = shape if shape else BoxShape3D.new()
	if not shape:
		collision.shape.size = size
	ride.add_child(collision)
	world.add_child(ride)
	player = PLAYER.instantiate()
	player.position = player_at if player_at.is_finite() else ride.position + Vector3.UP * (size.y * 0.5 + 0.05)
	world.add_child(player)

# Rides without touching anything. Returns [furthest he slid on it, fastest it went, seconds in the air, most it tilted].
func ride_along(seconds: float) -> Array:
	await ticks(20)
	var spot := ride.to_local(player.global_position)
	var before := ride.to_global(spot)
	var slip := 0.0
	var fastest := 0.0
	var airborne := 0
	var tilt := 0.0
	for i in int(seconds * 60):
		await physics_frame
		slip = maxf(slip, (ride.to_local(player.global_position) - spot).length())
		fastest = maxf(fastest, (ride.to_global(spot) - before).length() * 60.0)
		before = ride.to_global(spot)
		airborne += 0 if player.is_on_floor() else 1
		tilt = maxf(tilt, ride.global_basis.y.angle_to(Vector3.UP))
	return [slip, fastest, airborne / 60.0, tilt]

func run() -> void:
	var car := {"Pivot": Vector3(0, 9, 0), "Axis": Vector3(0, 0, -1), "SecondsPerTurn": 14.0}
	turner(Vector3.ZERO, Vector3(3.6, 0.6, 3), car)
	var got := await ride_along(14.0)
	check(got[0] < 0.3 and got[2] < 0.1 and got[3] < 0.001, "wheel car, a whole turn at %.1f m/s: stays aboard and level (slid %.2f m, %.2f s in the air)" % [got[1], got[0], got[2]])

	# Off the top of the wheel he keeps its speed: compare a jump there with one from a car at rest.
	var reach := []
	for moving in [false, true]:
		var settings := car.duplicate()
		settings["Phase"] = 0.47
		settings["SecondsPerTurn"] = 12.0 if moving else 1e9
		turner(Vector3.ZERO, Vector3(3.6, 0.6, 3), settings, Vector3(0, 18.4, 0))
		player.global_position = ride.global_position + Vector3.UP * 0.35
		await ticks(20)
		var from := player.global_position
		jump()
		await ticks(3)
		while player.global_position.y > from.y and player.velocity.length() > 0.1:
			await physics_frame
		reach.append(player.global_position.x - from.x)
	check(reach[1] - reach[0] > 2.5 and absf(reach[0]) < 0.1, "a jump straight up off the top car carries him %.1f m" % reach[1])

	turner(Vector3.ZERO, Vector3(3, 0.6, 3), {"Pivot": Vector3(0, 9, 0), "Axis": Vector3(0, 0, 1), "SecondsPerTurn": 6.5, "SwingDegrees": 35.0})
	var least := INF
	var most := -INF
	got = await ride_along(6.5)
	for i in 400:
		await physics_frame
		least = minf(least, ride.position.x)
		most = maxf(most, ride.position.x)
	check(got[0] < 0.4 and got[2] < 0.2, "hanging crate, there and back at %.1f m/s: stays aboard (slid %.2f m)" % [got[1], got[0]])
	check(absf(most - 5.16) < 0.1 and absf(least + 5.16) < 0.1, "it swings evenly to both sides (%.2f to %.2f m)" % [least, most])

	var hand := {"SecondsPerTurn": 19.2, "Stops": 12, "StopSeconds": 0.6, "StaysUpright": false}
	turner(Vector3.ZERO, Vector3(18, 0.6, 2.4), hand, Vector3(8, 0.35, 0))
	got = await ride_along(9.6)
	check(got[0] < 0.6 and got[2] < 0.1, "ticking hand, half a turn at up to %.1f m/s: stays on its tip (slid %.2f m)" % [got[1], got[0]])
	var still := 0
	var was := ride.rotation.y
	for i in 1152:
		await physics_frame
		still += 1 if is_equal_approx(ride.rotation.y, was) else 0
		was = ride.rotation.y
	check(absf(still / 60.0 - 7.2) < 0.6, "it rests 12 times a turn, %.1f s in all" % (still / 60.0))

	# A roller turns on the spot: its top carries him along.
	var drum := CylinderShape3D.new()
	drum.radius = 1.6
	drum.height = 5.0
	turner(Vector3.ZERO, Vector3(5, 3.2, 3.2), {"Axis": Vector3(1, 0, 0), "SecondsPerTurn": 4.0, "StaysUpright": false}, Vector3(0, 1.65, 0), drum)
	ride.get_child(0).rotation.z = PI / 2
	await ticks(16)
	check(player.global_position.z > 0.25, "a roller carries him with its top, %.2f m in 0.27 s" % player.global_position.z)

	# Hang from the side of a rising car, then climb up.
	turner(Vector3(0, 0, 0), Vector3(6, 4, 6), {"Pivot": Vector3(14, 0, 0), "Axis": Vector3(0, 0, -1), "SecondsPerTurn": 40.0}, Vector3(0, 0.75, 3.75))
	player.velocity = Vector3(0, -0.05, 0)
	Input.action_press("move_forward")
	for i in 60:
		await physics_frame
		if int(player.get("GameplayState")) == HANG:
			break
	Input.action_release("move_forward")
	var held := int(player.get("GameplayState")) == HANG
	var spot := player.global_position - ride.global_position
	var worst := 0.0
	for i in 240:
		await physics_frame
		worst = maxf(worst, (player.global_position - ride.global_position - spot).length())
	check(held and worst < 0.2 and int(player.get("GameplayState")) == HANG, "holds the edge of a rising car for 4 s (drift %.2f m)" % worst)

	Input.action_release("jump")
	print("PLATFORM: %d failures" % failures)
	world.free()
	quit(1 if failures else 0)
