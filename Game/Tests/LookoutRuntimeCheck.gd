extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/LookoutRuntimeCheck.gd
# The real frog against the real Lookout: noticing, staring, stomps, tongue zips, and both chains in the Enemy Yard.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const LOOKOUT = preload("res://Scenes/Enemies/Lookout.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
const DECK := 3.0
enum { DOZE, STARTLED, WATCH }
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var destroyed := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("LOOKOUT: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func release() -> void:
	for action in ["jump", "move_forward", "move_backward"]:
		Input.action_release(action)

func setup(player_at: Vector3, lookout_at: Vector3) -> CharacterBody3D:
	release()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(80, 1, 80)
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	world.add_child(floor_body)
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")
	var lookout := LOOKOUT.instantiate()
	lookout.position = lookout_at
	world.add_child(lookout)
	destroyed = 0
	lookout.Destroyed.connect(func(): destroyed += 1)
	return lookout

func load_yard(start: Vector3) -> Array:
	release()
	if is_instance_valid(world):
		world.free()
	world = YARD.instantiate()
	root.add_child(world)
	player = world.get_node("Player")
	tongue = player.get_node("TongueGrapple")
	player.global_position = start
	player.velocity = Vector3.ZERO
	destroyed = 0
	var robots := world.get_node("LookoutCourse/Lookouts").get_children().filter(func(n): return n is CharacterBody3D)
	for robot in robots:
		robot.Destroyed.connect(func(): destroyed += 1)
	await ticks(30)
	return robots

func shoot(at: Vector3) -> void:
	tongue.Fire(at, (at - player.global_position).normalized())

func gaze_error(lookout: Node3D) -> float:
	var to_frog: Vector3 = player.global_position + Vector3.UP * 0.9 - lookout.get_node("Visual/Head").global_position
	return rad_to_deg(lookout.get_node("Visual").Gaze.angle_to(to_frog))

func run() -> void:
	# Noticing and staring.
	var lookout := await setup(Vector3(0, 0.05, 14), Vector3(0, 1.4, 0))
	await ticks(120)
	check(lookout.Mood == DOZE, "dozes while the frog is far away")
	player.position = Vector3(0, 0.05, 9)
	await ticks(3)
	check(lookout.Mood == STARTLED, "is startled when the frog comes into view")
	var tilt := 0.0
	for i in 30:
		await physics_frame
		tilt = maxf(tilt, absf(lookout.get_node("Visual").rotation_degrees.z))
	check(tilt > 12.0, "wobbles in fright (%.0f degrees)" % tilt)
	await ticks(40)
	check(lookout.Mood == WATCH, "then settles into watching")
	var worst := 0.0
	player.position = Vector3(-6, 0.05, 4)
	await ticks(60)
	worst = gaze_error(lookout)
	player.position = Vector3(5, 0.05, 3)
	await ticks(60)
	worst = maxf(worst, gaze_error(lookout))
	check(worst < 12.0, "keeps his eye on the frog (off by %.0f degrees at most)" % worst)
	player.position = Vector3(0, 0.05, 20)
	await ticks(10)
	check(lookout.Mood == DOZE, "dozes off once the frog is gone")

	# Walking into him does no harm.
	lookout = await setup(Vector3(0, 0.05, 0), Vector3(0, 0.8, 0))
	await ticks(60)
	check(not player.IsSafeFromHits and destroyed == 0 and player.position.length() < 0.3, "a touch hurts neither of them")

	# Stomp, tapped and held.
	var peaks: Array[float] = []
	for held in [false, true]:
		lookout = await setup(Vector3(0, 4.5, 0), Vector3(0, 1.4, 0))
		if held:
			Input.action_press("jump")
		var peak := 0.0
		for i in 90:
			await physics_frame
			if destroyed > 0 or (is_instance_valid(lookout) and lookout.IsDying):
				peak = maxf(peak, player.position.y)
		check(destroyed == 1, "one stomp destroys him")
		peaks.append(peak)
	check(peaks[0] > 3.4, "the stomp bounces the frog up (%.1f m)" % peaks[0])
	check(peaks[1] > peaks[0] + 0.8, "holding jump bounces higher (%.1f m)" % peaks[1])

	# Tongue: from level, above, below and the ground he is zipped to, then bounced off. A tap of jump on the way in bounces higher.
	peaks.clear()
	for from in [[Vector3(0, 3, 6), false], [Vector3(0, 3, 6), true], [Vector3(0, 6.5, 4), false], [Vector3(0, 1.0, 2.5), false], [Vector3(2, 0.05, 4), false]]:
		lookout = await setup(from[0], Vector3(0, 3.4, 0))
		await ticks(4)
		shoot(lookout.Center)
		var peak := 0.0
		var ready_after := -1
		for i in 60:
			await physics_frame
			if from[1] and tongue.IsAttached:
				Input.action_press("jump")
			elif from[1]:
				Input.action_release("jump")
			if destroyed > 0 or not is_instance_valid(lookout) or lookout.IsDying:
				peak = maxf(peak, player.position.y)
				if ready_after < 0 and tongue.CanFire:
					ready_after = i + 1
		check(destroyed == 1 and peak > 5.4, "a shot from %s zips to him and bounces off (%.1f m)" % [from[0], peak])
		check(ready_after > 0, "and the shot comes back (%d ticks after firing)" % ready_after)
		peaks.append(peak)
	check(peaks[1] > peaks[0] + 0.8, "tapping jump on the way in bounces higher (%.1f over %.1f m)" % [peaks[1], peaks[0]])

	# Losing him half way must not leave him stuck.
	lookout = await setup(Vector3(0, 3, 6), Vector3(0, 3.4, 0))
	await ticks(4)
	shoot(lookout.Center)
	while not tongue.IsAttached:
		await physics_frame
	player.position = Vector3(0, 0.05, 25)
	player.ResetTongueGrapple()
	await ticks(60)
	check(destroyed == 0 and lookout.Mood == DOZE and not lookout.IsDying, "if the zip is cut short he goes back to normal")
	lookout = await setup(Vector3(0, 0.05, 9), Vector3(0, 1.4, 0))
	await ticks(5)
	shoot(lookout.Center)
	await ticks(30)
	check(destroyed == 0, "a 7 m tongue misses from 9 m")

	# Yard: each line crossed with shots alone, one after another, never touching the ground.
	for line in [[3.0, -1.5, 0, -11.5], [-10.0, -13.7, 3, -36.5]]:
		var targets := await load_yard(Vector3(-22, DECK + 0.05, line[0]))
		Input.action_press("move_forward")
		while player.position.z > line[1]:
			await physics_frame
		Input.action_press("jump")
		await ticks(2)
		var aim: int = line[2]
		var last: int = aim + 3
		var shots := 0
		for i in 300:
			await physics_frame
			if player.is_on_floor():
				break
			while aim < last and (not is_instance_valid(targets[aim]) or targets[aim].IsDying):
				aim += 1
			release_moves()
			if aim < last or player.position.z + player.velocity.z * 0.2 > line[3] + 0.5:
				Input.action_press("move_forward")
			elif player.position.z + player.velocity.z * 0.2 < line[3] - 0.5:
				Input.action_press("move_backward")
			if aim < last and tongue.CanFire and player.velocity.y < 2.0 and player.global_position.distance_to(targets[aim].Center) < 6.3:
				shoot(targets[aim].Center)
				shots += 1
		release()
		await ticks(15)
		check(destroyed == 3 and shots == 3, "three zips in a row with three shots (%d hits, %d shots)" % [destroyed, shots])
		check(player.is_on_floor() and player.position.y > DECK - 0.1 and absf(player.position.z - line[3]) < 3.2,
			"and he lands on the next deck (%.1f, %.1f)" % [player.position.y, player.position.z])

	# Second line again, crossed by stomping on all three.
	var robots := await load_yard(Vector3(-22, DECK + 0.05, -10))
	Input.action_press("move_forward")
	while player.position.z > -13.7:
		await physics_frame
	Input.action_press("jump")
	await ticks(2)
	var next := 3
	for i in 300:
		await physics_frame
		if player.is_on_floor():
			break
		while next < 6 and (not is_instance_valid(robots[next]) or robots[next].IsDying):
			next += 1
		var goal: float = robots[next].global_position.z if next < 6 else -36.0
		# Eases off early, as a player does.
		var ahead: float = player.position.z - goal + player.velocity.z * 0.12
		release_moves()
		Input.action_press("jump")
		if ahead > 0.5:
			Input.action_press("move_forward")
		elif ahead < -0.4:
			Input.action_press("move_backward")
	release()
	await ticks(15)
	check(destroyed == 3, "bounces along all three (%d)" % destroyed)
	check(player.is_on_floor() and player.position.y > DECK - 0.1 and player.position.z < -33.0,
		"and reaches the far deck (%.1f, %.1f)" % [player.position.y, player.position.z])
	await ticks(200)
	var back := world.get_node("LookoutCourse/Lookouts").get_children().filter(func(n): return n is CharacterBody3D).size()
	check(back == 6, "they come back in the yard (%d of 6)" % back)

	print("LOOKOUT CHECK %s" % ("PASSED" if failures == 0 else "FAILED (%d)" % failures))
	world.free()
	quit(1 if failures > 0 else 0)

func release_moves() -> void:
	Input.action_release("move_forward")
	Input.action_release("move_backward")
