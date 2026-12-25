extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/ClockerRuntimeCheck.gd
# The real frog against the real Clocker: notice, startle, rush, bump, stomp and tongue hit.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const CLOCKER = preload("res://Scenes/Enemies/Clocker.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { MOPE, STARTLED, RUSH, RECOVER }
var world: Node3D
var player: CharacterBody3D
var clocker: CharacterBody3D
var destroyed := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("CLOCKER: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func setup(player_at: Vector3, clocker_at := Vector3.ZERO, floor_size := Vector3(60, 1, 60)) -> void:
	Input.action_release("jump")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = floor_size
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	world.add_child(floor_body)
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	clocker = CLOCKER.instantiate()
	clocker.position = clocker_at
	world.add_child(clocker)
	destroyed = 0
	clocker.Destroyed.connect(func(): destroyed += 1)

func wait_for_mood(mood: int, limit: int) -> int:
	for i in limit:
		if clocker.Mood == mood:
			return i
		await physics_frame
	return -1

func shoot(range_m: float) -> void:
	var tongue = player.get_node("TongueGrapple")
	tongue.Range = range_m
	var aim: Vector3 = clocker.global_position + Vector3.UP * 0.6
	tongue.Fire(aim, (aim - player.global_position).normalized())

func run() -> void:
	# Out of his field he mopes near home; inside it he jumps, then comes slowly.
	await setup(Vector3(0, 0.05, 9))
	var farthest := 0.0
	for i in 360:
		await physics_frame
		farthest = maxf(farthest, Vector2(clocker.position.x, clocker.position.z).length())
	check(clocker.Mood == MOPE, "mopes while the frog is far away")
	check(farthest > 0.3 and farthest < 4.5, "wanders near home (%.1f m)" % farthest)

	await setup(Vector3(0, 0.05, 5))
	check(await wait_for_mood(STARTLED, 10) >= 0, "is startled when the frog is in his field")
	var hop := 0.0
	for i in 30:
		await physics_frame
		hop = maxf(hop, clocker.position.y)
	check(hop > 0.2, "hops in fright (%.2f m)" % hop)
	check(await wait_for_mood(RUSH, 30) >= 0, "then rushes")
	await ticks(20)
	var before: float = clocker.position.distance_to(player.position)
	await ticks(30)
	var speed: float = (before - clocker.position.distance_to(player.position)) * 2.0
	check(speed > 2.0 and speed < 5.0, "comes straight at him, slower than he runs (%.1f m/s)" % speed)

	# The bump knocks the frog away and cannot repeat at once.
	var start := player.position
	var bumped := false
	for i in 120:
		await physics_frame
		if clocker.Mood == RECOVER:
			bumped = true
			break
	check(bumped and player.IsSafeFromHits, "bumps the frog, who is then safe for a while")
	await ticks(25)
	check(player.position.distance_to(start) > 1.5, "the bump knocks him back (%.1f m)" % player.position.distance_to(start))
	check(destroyed == 0, "a bump does not hurt the Clocker")

	# Stomp, tapped and held.
	var peaks: Array[float] = []
	for held in [false, true]:
		await setup(Vector3(0, 3.5, 0))
		if held:
			Input.action_press("jump")
		var peak := 0.0
		var stomped := false
		for i in 90:
			await physics_frame
			if is_instance_valid(clocker) and clocker.IsDying:
				stomped = true
			if stomped:
				peak = maxf(peak, player.position.y)
		check(stomped and destroyed == 1, "one stomp destroys him")
		check(not player.IsSafeFromHits, "a stomp does not hurt the frog")
		peaks.append(peak)
	check(peaks[0] > 1.8, "the stomp bounces the frog up (%.1f m)" % peaks[0])
	check(peaks[1] > peaks[0] + 1.8, "holding jump bounces much higher (%.1f m)" % peaks[1])

	# Tongue: in range zips the frog onto him and bounces him off, out of range does nothing.
	await setup(Vector3(0, 0.05, 6.5))
	await ticks(5)
	var stood := player.position
	shoot(7.0)
	var bounced := false
	var ready_in_air := false
	for i in 60:
		await physics_frame
		bounced = bounced or (player.velocity.y > 5.0 and player.position.distance_to(stood) > 4.0)
		ready_in_air = ready_in_air or (bounced and not player.is_on_floor() and player.get_node("TongueGrapple").CanFire)
	check(destroyed == 1 and bounced, "one tongue shot zips the frog to him, destroys him and bounces off")
	check(not player.IsSafeFromHits, "zipping in never counts as a bump")
	check(ready_in_air, "the shot comes back before he lands")
	await ticks(90)
	check(world.find_children("Burst*", "", true, false).is_empty(), "the bolts and smoke clean up")

	await setup(Vector3(0, 0.05, 8.8))
	await ticks(5)
	shoot(7.0)
	await ticks(30)
	check(destroyed == 0, "a 7 m tongue misses from 8.8 m")

	# He stays on his platform.
	await setup(Vector3(0, 0.05, 2.6), Vector3.ZERO, Vector3(5.5, 1, 5.5))
	player.position = Vector3(0, 0.0, 5)
	player.set_physics_process(false)
	await ticks(240)
	check(clocker.position.y > -0.2, "stops at an edge")

	# The yard loads, and brings a beaten one back.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	await ticks(5)
	var robots := world.get_node("Robots")
	var first := robots.get_child(0)
	player = world.get_node("Player")
	player.global_position = first.global_position + Vector3.UP * 3.0
	player.velocity = Vector3.ZERO
	await ticks(50)
	check(not is_instance_valid(first), "the yard's Clocker can be beaten")
	await ticks(200)
	var count := robots.get_children().filter(func(n): return n is CharacterBody3D).size()
	check(count == 5, "he comes back in the yard (%d of 5)" % count)

	print("CLOCKER CHECK %s" % ("PASSED" if failures == 0 else "FAILED (%d)" % failures))
	world.free()
	quit(1 if failures > 0 else 0)
