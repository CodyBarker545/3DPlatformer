extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/StaplerRuntimeCheck.gd
# The real frog against the real Stapler: the hop, running under it, the bite, edges, the tongue and the stomp.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const STAPLER = preload("res://Scenes/Enemies/Stapler.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { IDLE, CROUCH, HOP, SNAP, REST }
var world: Node3D
var player: CharacterBody3D
var destroyed := 0
var blocked := 0
var hits := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("STAPLER: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func setup(player_at: Vector3, floor_size := 80.0) -> CharacterBody3D:
	Input.action_release("jump")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(floor_size, 1, floor_size)
	body.add_child(shape)
	body.position.y = -0.5
	world.add_child(body)
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	var stapler := STAPLER.instantiate()
	stapler.position = Vector3(0, 0.02, 0)
	world.add_child(stapler)
	destroyed = 0
	blocked = 0
	hits = 0
	stapler.Destroyed.connect(func(): destroyed += 1)
	stapler.Blocked.connect(func(): blocked += 1)
	stapler.HitPlayer.connect(func(): hits += 1)
	return stapler

func until(stapler: Node3D, mood: int) -> void:
	for i in 600:
		if not is_instance_valid(stapler) or stapler.Mood == mood:
			return
		await physics_frame

func shoot(stapler: Node3D) -> void:
	var middle: Vector3 = stapler.global_position + Vector3.UP * 0.6
	player.get_node("TongueGrapple").Fire(middle, (middle - player.global_position - Vector3.UP * 1.2).normalized())

func run() -> void:
	var stapler := await setup(Vector3(0, 0.05, 14))
	await ticks(60)
	check(stapler.Mood == IDLE, "idles while the frog is far away")

	# Standing still gets him bitten, once, and then it rests.
	player.position = Vector3(3, 0.05, 5)
	await until(stapler, HOP)
	check((-stapler.global_basis.z).dot((player.position - stapler.position).normalized()) > 0.98, "turns to the frog before it hops")
	var peak := 0.0
	while stapler.Mood == HOP:
		await physics_frame
		peak = maxf(peak, stapler.position.y)
	check(hits == 1 and stapler.Mood == REST, "lands on a frog who stands still, then rests")
	check(peak > 2.5 and peak < 3.3, "hops %.1f m high" % peak)

	# Running under it, he comes out behind, unhurt, with the rest of its stop to hit back.
	stapler = await setup(Vector3(0, 0.05, 6))
	await until(stapler, HOP)
	await ticks(6)
	Input.action_press("move_forward")
	var under := false
	while stapler.Mood == HOP:
		await physics_frame
		under = under or (stapler.position.y > 1.8 and absf(player.position.z - stapler.position.z) < 0.5)
	Input.action_release("move_forward")
	check(under and hits == 0, "he can run under the hop")
	check(player.position.z < stapler.position.z - 1.5, "and comes out behind it")

	# Three hops in a row before it rests.
	stapler = await setup(Vector3(0, 0.05, 8))
	player.CannotBeHurt = true
	var hops := 0
	var before := IDLE
	while stapler.Mood != REST and hops < 9:
		if stapler.Mood == HOP and before != HOP:
			hops += 1
		before = stapler.Mood
		await physics_frame
	check(hops == 3, "hops %d times, then rests" % hops)

	# It bites the tongue away while it crouches, and is caught once it rests.
	stapler = await setup(Vector3(0, 0.05, 6))
	await until(stapler, CROUCH)
	shoot(stapler)
	await ticks(15)
	check(destroyed == 0 and blocked == 1, "crouching, it bites the tongue away")
	player.CannotBeHurt = true
	await until(stapler, REST)
	player.position = stapler.position + Vector3(0, 0, 6)
	player.velocity = Vector3.ZERO
	await ticks(3)
	shoot(stapler)
	await ticks(45)
	check(destroyed == 1, "resting, a real tongue shot destroys it")

	# A stomp works on the floor and in the air.
	for mood in [REST, HOP]:
		stapler = await setup(Vector3(0, 0.05, 6))
		player.CannotBeHurt = true
		await until(stapler, mood)
		if mood == HOP:
			await ticks(20)
		player.position = stapler.position + Vector3(0, 2, 0.5)
		player.velocity = Vector3(0, -8, 0)
		var up := 0.0
		for i in 30:
			await physics_frame
			up = maxf(up, player.velocity.y)
		check(destroyed == 1 and up > 5.0, "a stomp destroys it %s" % ["in the air" if mood == HOP else "on the floor"])

	# Resting it does no harm, and it never hops off its floor.
	stapler = await setup(Vector3(0, 0.05, 6))
	player.CannotBeHurt = true
	await until(stapler, REST)
	await ticks(10)
	player.CannotBeHurt = false
	player.position = stapler.position + Vector3(0, 0.05, 1.3)
	await ticks(30)
	check(hits == 0 and not player.IsSafeFromHits, "touching it while it rests does no harm")
	stapler = await setup(Vector3(0, 0.05, 5), 12.0)
	player.set_physics_process(false)
	player.position = Vector3(0, 0.05, 9)
	await ticks(480)
	check(stapler.position.y > -0.1 and stapler.position.z > 1.0, "stays on its floor at an edge (%.1f m along)" % stapler.position.z)

	# Enemy Yard: three wait on their own floor, and one starts when he comes.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	await ticks(60)
	var staplers := world.get_node("StaplerPatch/Staplers").get_children()
	check(staplers.size() == 3 and staplers.all(func(s): return s.Mood == IDLE and s.is_on_floor()), "three wait in the Enemy Yard")
	world.get_node("Player").global_position = Vector3(42, 0.05, 18.5)
	await ticks(20)
	check(staplers[0].Mood == CROUCH and staplers[1].Mood == IDLE, "one crouches when he comes near")

	print("STAPLER: %d failures" % failures)
	quit(1 if failures else 0)
