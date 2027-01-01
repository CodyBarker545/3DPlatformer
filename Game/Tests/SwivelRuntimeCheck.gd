extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/SwivelRuntimeCheck.gd
# The real frog against the real Swivel: the round, the hit, walls, edges, and the fling by foot and by tongue.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const SWIVEL = preload("res://Scenes/Enemies/Swivel.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { IDLE, WIND_UP, SPIN, DIZZY }
var world: Node3D
var player: CharacterBody3D
var destroyed := 0
var blocked := 0
var bonked := 0
var hits := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("SWIVEL: %s %s" % ["ok" if ok else "FAIL", message])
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

func setup(player_at: Vector3, floor_size := 80.0) -> CharacterBody3D:
	Input.action_release("jump")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(floor_size, 1, floor_size))
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	var swivel := SWIVEL.instantiate()
	swivel.position = Vector3(0, 0.02, 0)
	world.add_child(swivel)
	destroyed = 0
	blocked = 0
	bonked = 0
	hits = 0
	swivel.Destroyed.connect(func(): destroyed += 1)
	swivel.Blocked.connect(func(): blocked += 1)
	swivel.Bonked.connect(func(): bonked += 1)
	swivel.HitPlayer.connect(func(): hits += 1)
	return swivel

func until(swivel: Node3D, mood: int) -> void:
	for i in 400:
		if not is_instance_valid(swivel) or swivel.Mood == mood:
			return
		await physics_frame

# Starts a round, then takes the frog out of its way until it is dizzy.
func dizzy(player_at: Vector3) -> CharacterBody3D:
	var swivel := await setup(Vector3(0, 0.05, 9))
	await until(swivel, SPIN)
	player.position = Vector3(30, 0.05, 30)
	await until(swivel, DIZZY)
	player.position = swivel.position + player_at
	player.velocity = Vector3.ZERO
	return swivel

func run() -> void:
	var swivel := await setup(Vector3(0, 0.05, 14))
	await ticks(60)
	check(swivel.Mood == IDLE, "idles while the frog is far away")

	# A frog who stands still is hit once, and that ends the spin.
	player.position = Vector3(0, 0.05, 8)
	await until(swivel, SPIN)
	var started: Vector3 = swivel.position
	await until(swivel, DIZZY)
	check(hits == 1 and player.IsSafeFromHits, "spins into a frog who stands still")
	check(swivel.position.distance_to(started) > 4.0, "rolled over to him (%.1f m)" % swivel.position.distance_to(started))

	# One who runs across its path is not.
	swivel = await setup(Vector3(0, 0.05, 9))
	await until(swivel, SPIN)
	var nearest := 99.0
	Input.action_press("move_right")
	for i in 90:
		await physics_frame
		nearest = minf(nearest, player.position.distance_to(swivel.position))
	Input.action_release("move_right")
	check(hits == 0, "misses a frog who runs aside (nearest %.1f m)" % nearest)

	# While it whirls, tongue and feet are thrown off.
	swivel = await setup(Vector3(0, 0.05, 9))
	await until(swivel, SPIN)
	check(not swivel.TakeTongueHit(Vector3.BACK) and blocked == 1, "the spin throws off the tongue")
	# It keeps rolling while he falls, so he comes down a little ahead of it.
	player.position = swivel.position + Vector3(0, 1.6, 0.7)
	player.velocity = Vector3(0, -6, 0)
	var up := 0.0
	for i in 25:
		await physics_frame
		up = maxf(up, player.velocity.y)
	check(destroyed == 0 and blocked == 2 and up > 5.0 and up < 9.0, "a stomp only bounces off the spin (up at %.1f m/s)" % up)

	# Walls and edges turn it round. It stays on its floor.
	swivel = await setup(Vector3(0, 0.05, 9))
	box(Vector3(0, 0.3, 5), Vector3(6, 0.6, 0.5))
	await until(swivel, SPIN)
	var farthest := 0.0
	while swivel.Mood == SPIN:
		await physics_frame
		farthest = maxf(farthest, swivel.position.z)
	check(bonked > 0 and farthest < 4.8 and hits == 0, "bounces off a low wall (%d times)" % bonked)
	swivel = await setup(Vector3(0, 0.05, 5), 12.0)
	await until(swivel, WIND_UP)
	player.position = Vector3(0, 0.05, 9)
	player.set_physics_process(false)
	await until(swivel, DIZZY)
	check(bonked > 0 and swivel.position.y > -0.1, "turns back at an edge (%d times)" % bonked)

	# Dizzy, the seat flings him up, by foot and by tongue.
	swivel = await dizzy(Vector3(0, 2.6, 0))
	var floor_y: float = swivel.position.y
	var peak := 0.0
	for i in 90:
		await physics_frame
		peak = maxf(peak, player.position.y - floor_y)
	check(destroyed == 1 and hits == 0, "landing on the seat destroys it")
	check(peak > 5.0 and peak < 7.0, "and flings him up (%.1f m)" % peak)

	swivel = await dizzy(Vector3(0, 0.05, 6))
	await ticks(3)
	var middle: Vector3 = swivel.global_position + Vector3.UP * 0.7
	var mouth: Vector3 = player.global_position + Vector3.UP * 1.2
	player.get_node("TongueGrapple").Fire(middle, (middle - mouth).normalized())
	peak = 0.0
	for i in 90:
		await physics_frame
		peak = maxf(peak, player.position.y)
	check(destroyed == 1 and peak > 5.0, "a real tongue shot does the same (%.1f m)" % peak)

	# Walking into it while it is dizzy is harmless, and it recovers.
	swivel = await dizzy(Vector3(0, 0.05, 0.8))
	await ticks(60)
	check(hits == 0 and not player.IsSafeFromHits and destroyed == 0, "touching it while dizzy does no harm")
	await ticks(90)
	check(swivel.Mood in [WIND_UP, SPIN], "then it winds up again")

	# Enemy Yard: a real one stands there, idle until he comes.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	await ticks(60)
	swivel = world.get_node("SwivelPatch/Swivels/Swivel1")
	check(swivel.Mood == IDLE and swivel.is_on_floor(), "one waits in the Enemy Yard")
	world.get_node("Player").global_position = Vector3(0, 0.05, 23.5)
	await ticks(30)
	check(swivel.Mood == WIND_UP, "and winds up when he comes near")

	print("SWIVEL: %d failures" % failures)
	quit(1 if failures else 0)
