extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/PlatformPropsCheck.gd
# Every platform object: he stands still on top, hops onto the low ones, and his tongue holds the tall ones.
var player: CharacterBody3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("PLATFORM PROPS: %s %s %s" % ["ok" if ok else "FAIL", message, player.global_position])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func put(at: Vector3) -> void:
	player.ResetTongueGrapple()
	player.global_position = at
	player.velocity = Vector3.ZERO
	await ticks(50)

func run() -> void:
	var yard: Node3D = load("res://Scenes/Levels/PropYard.tscn").instantiate()
	root.add_child(yard)
	player = yard.get_node("Player")
	var props := yard.get_node("Props")
	for item in [["Dory", 1.83], ["Mattress", 1.34], ["Woodpile1", 6.52], ["Chimney1", 7.04],
			["Crate", 1.8], ["Pallet", 0.38], ["CableSpool", 1.66], ["LobsterPot", 1.6], ["Tire", 0.8], ["NetTrampoline", 0.86], ["CrackedCrate", 1.56]]:
		var at: Vector3 = props.get_node(item[0]).global_position
		await put(at + Vector3.UP * (item[1] + 0.3))
		var rested := player.global_position
		await ticks(60)
		check(player.is_on_floor() and player.global_position.y > item[1] - 0.45, "stands on " + item[0])
		check(rested.distance_to(player.global_position) < 0.1, "and does not slide off")
	for item in ["Dory", "Mattress"]:
		var at: Vector3 = props.get_node(item).global_position
		await put(at + Vector3(0, 0.05, 3.6))
		Input.action_press("move_forward")
		await ticks(4)
		Input.action_press("jump")
		for i in 60:
			await physics_frame
			if player.global_position.z < at.z + 1.4: # Over it: let go, and steer back to stop there.
				Input.action_release("move_forward")
				if player.velocity.z < -1.0:
					Input.action_press("move_backward")
				else:
					Input.action_release("move_backward")
		Input.action_release("move_forward")
		Input.action_release("move_backward")
		Input.action_release("jump")
		check(player.is_on_floor() and player.global_position.y > 0.9, "one jump gets him onto " + item)
	for item in ["Woodpile2", "Chimney2"]:
		var at: Vector3 = props.get_node(item).global_position
		await put(at + Vector3(0, 0.05, 5))
		var mouth: Vector3 = player.get_node("VisualRoot/MouthAttachment/TongueOrigin").global_position
		var aim := at + Vector3(0, 4.2, 0.9)
		player.get_node("TongueGrapple").Fire(aim, (aim - mouth).normalized())
		var highest := 0.0
		for i in 60:
			await physics_frame
			highest = maxf(highest, player.global_position.y)
		check(highest > 2.4 and absf(player.global_position.z - at.z) < 3.0, "the tongue pulls him up " + item)
	for item in [["CargoPlatform", 0.47], ["BarrelRaft", 1.27], ["RailCart", 0.9], ["PlankSwing/Swing", 0.24]]:
		var body: Node3D = props.get_node(item[0])
		player.ResetTongueGrapple()
		player.global_position = body.to_global(Vector3(0, item[1] + 0.15, 0))
		player.velocity = Vector3.ZERO
		await ticks(20)
		var start := body.to_local(player.global_position)
		var from := body.global_position
		var travelled := 0.0
		var drift := 0.0
		for i in 420:
			await physics_frame
			travelled = maxf(travelled, body.global_position.distance_to(from))
			drift = maxf(drift, start.distance_to(body.to_local(player.global_position)))
		check(travelled > 2.0 and drift < 0.8, "%s carries him %.1f m, and he slips %.2f m" % [item[0], travelled, drift])
	print("PLATFORM PROPS: %d failures" % failures)
	yard.free()
	quit(1 if failures else 0)
