extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --path Game --script res://Tests/SwingYardCheck.gd
# A scripted player finishes every section of SwingYard from its checkpoint, using the real camera, reticle and keys.
# He lets go at 40 degrees, and again early and late where that should still work.
const LEVEL = preload("res://Scenes/Levels/SwingYard.tscn")
var failures := 0
var checks := 0

func check(ok: bool, message: String) -> bool:
	checks += 1
	print("SWING YARD: %s %s   at %s" % ["ok" if ok else "FAIL", message, player.global_position.snappedf(0.01)])
	if not ok:
		failures += 1
	return ok

func from_checkpoint(name: String) -> void:
	let_go_all()
	var area: Node3D = world.get_node("Checkpoints/" + name)
	player.ResetTongueGrapple()
	player.velocity = Vector3.ZERO
	player.global_position = area.global_position + Vector3.UP * 0.08
	await frames(10)
	check(str(world.get("ActiveCheckpoint")) == name, "checkpoint %s" % name)
	# R puts him there facing the way on, as a miss does.
	arm.rotation_degrees = Vector3(-15, 0, 0)

func ring(name: String) -> Node3D:
	return world.get_node("Hooks/" + name)

func run_to(z: float) -> void:
	hold("move_forward")
	for i in 200:
		if player.global_position.z <= z:
			return
		await frames()

func swing_from(z: float, target: Node3D, wait := 9) -> bool:
	await run_to(z)
	hold("jump")
	await frames(wait)
	hold("jump", false)
	await shoot(target.global_position)
	return check(await stuck(), "%s: tongue sticks" % target.name)

func release_at(target: Node3D, angle: float) -> void:
	var last := -999.0
	for i in 200:
		var now := ahead(target)
		if now >= angle or (now > 5.0 and now < last):
			break
		last = now
		await frames()
	await tap("jump")

func land(label: String, top: float, beyond: float) -> void:
	for i in 200:
		if player.is_on_floor() or player.global_position.y < -1.5:
			break
		await frames()
		if int(player.get("GameplayState")) == 5: # Caught the edge.
			for pressed in [true, false]:
				var event := InputEventAction.new()
				event.action = "move_forward"
				event.pressed = pressed
				Input.parse_input_event(event)
				Input.flush_buffered_events()
	let_go_all()
	check(player.is_on_floor() and absf(player.global_position.y - top) < 0.2 and player.global_position.z < beyond, label)

func run() -> void:
	world = LEVEL.instantiate()
	root.add_child(world)
	player = world.get_node("Player")
	tongue = player.get_node("TongueGrapple")
	arm = player.get_node("CameraPivot/SpringArm3D")
	camera = arm.get_node("Camera3D")
	reticle = player.get_node("TongueAimHUD/Center/Reticle")
	await frames(20)

	await from_checkpoint("Start")
	if await swing_from(-2.5, ring("One")):
		await release_at(ring("One"), 40)
		await land("1, one hook over the ground", 0, -10)

	for angle in [20.0, 40.0, 60.0]:
		await from_checkpoint("Gap")
		if await swing_from(-23.5, ring("Two")):
			await release_at(ring("Two"), angle)
			await land("2, gap, let go at %d degrees" % angle, 0, -38)

	for angle in [30.0, 45.0]:
		await from_checkpoint("Row")
		if await swing_from(-51.5, ring("Row1")):
			for i in 4:
				await release_at(ring("Row%d" % (i + 1)), angle)
				if i == 3:
					break
				var next := ring("Row%d" % (i + 2))
				# A player looks up and clicks once it is in reach.
				var got := false
				for frame in 40:
					await frames()
					if player.global_position.y < -1.0:
						break
					if (player.global_position + Vector3.UP * 1.4).distance_to(next.global_position) < 7.8:
						await shoot(next.global_position)
						got = await stuck()
						break
				if not check(got, "%s: tongue sticks in flight" % next.name):
					break
			await land("3, row, let go at %d degrees" % angle, 0, -97)

	for angle in [40.0, 55.0]:
		await from_checkpoint("Ledge")
		if await swing_from(-110.5, ring("Up")):
			await release_at(ring("Up"), angle)
			await land("4, higher ledge, let go at %d degrees" % angle, 3.5, -122)

	await from_checkpoint("Robot")
	var robot: Node3D = world.get_node("Robots").get_child(0)
	if await swing_from(-136.5, ring("Last")):
		await release_at(ring("Last"), 40)
		for frame in 40:
			await frames()
			if (player.global_position + Vector3.UP * 1.4).distance_to(robot.global_position) < 7.8:
				break
		await shoot(robot.global_position + Vector3.UP * 0.45)
		hold("jump")
		for frame in 60:
			await frames()
			if not is_instance_valid(robot) or robot.IsDying:
				break
		check(not is_instance_valid(robot) or robot.IsDying, "5, the shot after the swing gets the robot")
		await land("5, bounces on to the end", 3.5, -160)

	print("SWING YARD: %d checks, %d failures" % [checks, failures])
	world.free()
	quit(1 if failures else 0)
