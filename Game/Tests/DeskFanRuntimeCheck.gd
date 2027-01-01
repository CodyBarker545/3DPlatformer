extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/DeskFanRuntimeCheck.gd
# The real frog against the real Desk Fan: the push, shelter, walls behind him, a tailwind jump, the covered front and the openings.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const FAN = preload("res://Scenes/Enemies/DeskFan.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { IDLE, WIND_UP, BLOW, DROOP }
var world: Node3D
var player: CharacterBody3D
var destroyed := 0
var blocked := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("FAN: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)

func release() -> void:
	for action in ["jump", "move_forward", "move_backward"]:
		Input.action_release(action)

# The fan stands at the middle. sweep 0 keeps it blowing straight at him.
func setup(player_at: Vector3, sweep := 0.0) -> CharacterBody3D:
	release()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(120, 1, 120))
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	var fan := FAN.instantiate()
	fan.position = Vector3(0, 0.02, 0)
	fan.SweepAngle = sweep
	world.add_child(fan)
	destroyed = 0
	blocked = 0
	fan.Destroyed.connect(func(): destroyed += 1)
	fan.Blocked.connect(func(): blocked += 1)
	return fan

func until(fan: Node3D, mood: int) -> void:
	for i in 600:
		if not is_instance_valid(fan) or fan.Mood == mood:
			return
		await physics_frame

func shoot(fan: Node3D) -> void:
	var middle: Vector3 = fan.global_position + Vector3.UP
	player.get_node("TongueGrapple").Fire(middle, (middle - player.global_position - Vector3.UP * 1.2).normalized())

func run() -> void:
	var fan := await setup(Vector3(0, 0.05, 16))
	await ticks(60)
	check(fan.Mood == IDLE, "nods off while the frog is far away")

	# It shoves a frog who stands still out of its reach, unhurt, and leaves his own speed alone.
	player.position = Vector3(0, 0.05, 5)
	await until(fan, WIND_UP)
	await ticks(30)
	check(absf(player.position.z - 5.0) < 0.01, "does not push while it winds up")
	await until(fan, BLOW)
	await ticks(60)
	check(player.velocity.length() < 0.1 and player.is_on_floor(), "the wind does not touch his own speed")
	await until(fan, DROOP)
	check(player.position.z > 8.0 and player.position.z < 11.5, "blows him back to %.1f m" % player.position.z)
	check(not player.IsSafeFromHits, "without hurting him")

	# Against the wind he still gets there.
	fan = await setup(Vector3(0, 0.05, 6))
	await until(fan, BLOW)
	await ticks(30)
	var from: float = player.position.z
	Input.action_press("move_forward")
	await ticks(60)
	release()
	check(from - player.position.z > 1.5 and from - player.position.z < 6.0, "running into it he gains %.1f m in a second" % (from - player.position.z))

	# A wall in front shelters him, and a wall behind stops him.
	fan = await setup(Vector3(0, 0.05, 6))
	await until(fan, BLOW)
	player.position = Vector3(0, 0.05, 6)
	box(Vector3(0, 1.5, 4), Vector3(6, 3, 0.4))
	await ticks(60)
	check(absf(player.position.z - 6.0) < 0.3, "a wall shelters him")
	fan = await setup(Vector3(0, 0.05, 4))
	box(Vector3(0, 1.5, 6), Vector3(6, 3, 0.4))
	await until(fan, DROOP)
	check(player.position.z > 4.5 and player.position.z < 5.81, "a wall behind him stops him (%.1f m)" % player.position.z)

	# With the wind at his back a jump goes farther.
	var reach := []
	for windy in [false, true]:
		fan = await setup(Vector3(0, 0.05, 2.5))
		if not windy:
			fan.WindSpeed = 0.0
		await until(fan, BLOW)
		player.position = Vector3(0, 0.05, 2.5)
		await ticks(25)
		player.position = Vector3(0, player.position.y, 2.5)
		Input.action_press("move_backward")
		Input.action_press("jump")
		await ticks(4)
		while not player.is_on_floor():
			await physics_frame
		release()
		reach.append(player.position.z - 2.5)
	check(reach[1] > reach[0] + 1.5, "a jump goes %.1f m with the wind, %.1f without" % [reach[1], reach[0]])

	# The front throws the tongue back. The side does not, and nor does the front once it droops.
	for side in ["front", "side", "droop"]:
		fan = await setup(Vector3(0, 0.05, 5))
		await until(fan, DROOP if side == "droop" else BLOW)
		await ticks(5)
		player.position = Vector3(5, 0.05, 0) if side == "side" else Vector3(0, 0.05, 5)
		await ticks(2)
		shoot(fan)
		await ticks(45)
		check(destroyed == (0 if side == "front" else 1) and blocked == (1 if side == "front" else 0),
			"a tongue shot from the %s %s" % [side, "is thrown back" if side == "front" else "destroys it"])

	# As it sweeps, it turns its covered front away from him again and again.
	fan = await setup(Vector3(0, 0.05, 5), 50.0)
	await until(fan, BLOW)
	player.set_physics_process(false)
	var open := 0
	var covered := 0
	while fan.Mood == BLOW:
		await physics_frame
		if fan.CoversFrom(player.position):
			covered += 1
		else:
			open += 1
	check(open > 60 and covered > 60, "sweeping, it looks away for %.1f s of its blow" % (open / 60.0))

	# A stomp works even while it blows.
	fan = await setup(Vector3(0, 0.05, 5))
	await until(fan, BLOW)
	player.position = Vector3(0, 2.8, 0)
	player.velocity = Vector3(0, -4, 0)
	await ticks(30)
	check(destroyed == 1, "a stomp destroys it while it blows")

	# Enemy Yard: it waits across a plank.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	await ticks(60)
	fan = world.get_node("FanPatch/Fans/Fan1")
	check(fan.Mood == IDLE and fan.is_on_floor(), "one waits in the Enemy Yard")
	world.get_node("Player").global_position = Vector3(40, 0.05, 4)
	await ticks(20)
	check(fan.Mood == WIND_UP, "and winds up when he comes along the plank")

	release()
	print("FAN: %d failures" % failures)
	quit(1 if failures else 0)
