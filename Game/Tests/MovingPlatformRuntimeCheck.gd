extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/MovingPlatformRuntimeCheck.gd
# Jumps keep a moving platform's speed, and a held ledge takes him along with it.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const SHUTTLE = preload("res://Scripts/Levels/ShuttlePlatform.cs")
const HANG = 5
var world: Node3D
var player: CharacterBody3D
var ride: AnimatableBody3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("PLATFORM: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func setup(at: Vector3, travel: Vector3, player_at: Vector3, size := Vector3(6, 1, 6)) -> void:
	for action in ["jump", "move_forward", "move_backward"]:
		Input.action_release(action)
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	ride = AnimatableBody3D.new()
	ride.set_script(SHUTTLE)
	ride.Travel = travel
	ride.OneWaySeconds = 4.0
	ride.DockPauseSeconds = 0.5
	ride.position = at
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	ride.add_child(shape)
	world.add_child(ride)
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)

func jump() -> void:
	Input.action_press("jump")

# Returns [furthest he drifted from his spot on the platform when he landed, height gained above the take-off].
func hop(travel: Vector3) -> Array:
	setup(Vector3(0, -0.5, 0), travel, Vector3(0, 0.05, 0))
	await ticks(120)
	var spot := player.global_position - ride.global_position
	var from := player.global_position.y
	jump()
	await ticks(2)
	var top := from
	for i in 150:
		await physics_frame
		top = maxf(top, player.global_position.y)
		if player.is_on_floor():
			break
	Input.action_release("jump")
	var landed := player.is_on_floor()
	await ticks(30)
	var slip := player.global_position - ride.global_position - spot
	slip.y = 0
	return [slip.length() if landed else INF, top - from]

func hang(travel: Vector3) -> bool:
	# He falls past the south edge of a block, pushing north into it.
	setup(Vector3(0, 0, 0), travel, Vector3(0, 0.75, 3.75), Vector3(12, 4, 6))
	player.velocity = Vector3(0, -0.05, 0)
	Input.action_press("move_forward")
	for i in 60:
		await physics_frame
		if int(player.get("GameplayState")) == HANG:
			break
	Input.action_release("move_forward")
	return int(player.get("GameplayState")) == HANG

# Pulls him to a wall that slides sideways. Returns the ticks he hung on the tongue after he got there.
func pull(travel: Vector3) -> int:
	setup(Vector3(0, 6, -6), travel, Vector3(0, 3, 0), Vector3(12, 8, 1))
	ride.OneWaySeconds = 1.6
	await ticks(60)
	player.global_position = Vector3(ride.global_position.x, 5, 0)
	player.velocity = Vector3.ZERO
	await ticks(1)
	var tongue: Node3D = player.get_node("TongueGrapple")
	tongue.Fire(ride.global_position + Vector3(0, 0, 0.5), Vector3(0, 0, -1))
	var caught := false
	var waited := 0
	for i in 150:
		await physics_frame
		caught = caught or tongue.IsAttached
		if caught and not tongue.IsAttached:
			return waited
		if tongue.IsAttached and player.global_position.z < ride.global_position.z + 1.0:
			waited += 1
	return 999

func run() -> void:
	var still: Array = await hop(Vector3.ZERO)
	check(still[0] < 0.05, "still platform: lands where he left (%.2f m)" % still[0])
	var side: Array = await hop(Vector3(24, 0, 0))
	check(side[0] < 0.8, "platform doing 9 m/s sideways: a jump straight up lands back on his spot (%.2f m off)" % side[0])
	var up: Array = await hop(Vector3(0, 12, 0))
	check(up[1] > still[1] + 1.0, "rising platform: the jump goes higher (%.2f m, %.2f m from still)" % [up[1], still[1]])
	var down: Array = await hop(Vector3(0, -12, 0))
	check(absf(down[1] - still[1]) < 0.15, "sinking platform: the jump keeps its normal height (%.2f m)" % down[1])

	for travel in [Vector3(16, 0, 0), Vector3(0, 0, 16), Vector3(0, 0, -16), Vector3(0, 12, 0), Vector3(0, -12, 0)]:
		var caught: bool = await hang(travel)
		var spot := player.global_position - ride.global_position
		var worst := 0.0
		var start := ride.global_position
		var held := caught
		for i in 130:
			await physics_frame
			worst = maxf(worst, (player.global_position - ride.global_position - spot).length())
			held = held and int(player.get("GameplayState")) == HANG
		check(held and worst < 0.2, "holds a ledge moving %s for %.1f m (drift %.2f m)" % [travel.normalized(), start.distance_to(ride.global_position), worst])
		var event := InputEventKey.new()
		event.physical_keycode = KEY_W
		event.pressed = true
		Input.parse_input_event(event)
		await ticks(2)
		event = event.duplicate()
		event.pressed = false
		Input.parse_input_event(event)
		await ticks(40)
		check(player.is_on_floor() and player.global_position.y - ride.global_position.y > 1.9, "climbs up onto it while it moves")

	var ready: bool = await hang(Vector3(16, 0, 0))
	await ticks(80)
	jump()
	await ticks(6)
	check(ready and player.velocity.x > 3.0 and player.velocity.z > 3.0, "kicking off a moving ledge keeps its speed %s" % player.velocity)
	for travel in [Vector3.ZERO, Vector3(6, 0, 0), Vector3(0, 4, 0)]:
		var waited := await pull(travel)
		check(waited < 15, "a tongue pull to a wall moving %s lets go on arrival (%d ticks)" % [travel.normalized(), waited])
	Input.action_release("jump")
	print("PLATFORM: %d failures" % failures)
	world.free()
	quit(1 if failures else 0)
