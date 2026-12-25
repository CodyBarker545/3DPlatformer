extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/PlaygroundMenuRuntimeCheck.gd
# The F4 menu in the enemy yard: every robot by code and by its real button, clear, come back, stations, frog, and bare levels.
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const MENU = preload("res://Scenes/Debug/PlaygroundMenu.tscn")
const PICKUP = preload("res://Scenes/Collectibles/HealPickup.tscn")
const KINDS := ["Clocker", "Lookout", "Stamper", "LooseClaw"]
const OPEN_FLOOR := Vector3(12, 0.05, 8) # An empty corner of the yard.
var failures := 0
var checks := 0
var level: Node
var player: CharacterBody3D
var menu: CanvasLayer

func _initialize() -> void:
	run.call_deferred()
	create_timer(200.0).timeout.connect(func(): print("PLAYGROUND MENU VALIDATION FAILED: timed out"); quit(1))

func check(ok: bool, message: String) -> void:
	checks += 1
	print("MENU: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func press(key: Key) -> void:
	for down in [true, false]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.pressed = down
		Input.parse_input_event(event)
	Input.flush_buffered_events()
	await process_frame

func button(name: String) -> BaseButton:
	return menu.find_child(name, true, false)

# A real click with the mouse on the middle of the button.
func click(name: String) -> void:
	var target := button(name)
	if target == null or not target.is_visible_in_tree():
		check(false, "the button %s is there" % name)
		return
	var at := target.get_global_transform_with_canvas() * (target.size * 0.5)
	for down in [true, false]:
		var event := InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = at
		event.global_position = at
		event.pressed = down
		root.push_input(event, true)
	await process_frame

func robots(kind: String) -> Array:
	return menu.get_node("Robots").find_children("*", "CharacterBody3D", true, false).filter(
		func(body): return body.get_script().resource_path.ends_with("/%s.cs" % kind) and not body.is_queued_for_deletion())

func stand(at: Vector3, way := Vector3.FORWARD) -> void:
	player.PlaceAt(at, way)
	await ticks(20)

func aim(at: Vector3) -> void:
	var arm: Node3D = player.get_node("CameraPivot/SpringArm3D")
	arm.look_at(at)
	await ticks(3)

func marker(name: String, group: String, at: Vector3, yaw := 0.0) -> Marker3D:
	var made := Marker3D.new()
	made.name = name
	made.add_to_group(group)
	level.add_child(made)
	made.global_position = at
	made.rotation.y = yaw
	return made

func run() -> void:
	root.size = Vector2i(1280, 720)
	level = YARD.instantiate()
	menu = MENU.instantiate()
	level.add_child(menu)
	root.add_child(level)
	player = level.get_node("Player")
	await ticks(20)
	check(not menu.visible, "it starts closed")
	await press(KEY_F4)
	check(menu.visible, "F4 opens it")
	check(not button("InArena").visible, "with no arena it does not offer one")
	check(menu.find_children("GoTo*", "Button", true, false).is_empty(), "with no stations it lists none")

	# Every kind, by code and by its button.
	await stand(OPEN_FLOOR)
	for i in KINDS.size():
		for by_button in [false, true]:
			if by_button:
				await click("Spawn" + KINDS[i])
			else:
				menu.Spawn(i, 1, false)
			await ticks(2)
			var there := robots(KINDS[i])
			var how: String = "its button" if by_button else "code"
			check(there.size() == 1 and there[0].global_position.distance_to(player.global_position) > 2.5, "%s appears by %s, not on top of him" % [KINDS[i], how])
			await click("ClearSpawned")
			await ticks(2)
			check(robots(KINDS[i]).is_empty() and menu.SpawnedCount == 0, "and is cleared")
	await stand(OPEN_FLOOR)
	menu.Spawn(0, 1, false)
	await press(KEY_F4)
	check(not menu.visible, "F4 closes it")
	await press(KEY_G)
	check(robots("Clocker").size() == 2, "G spawns the last kind again with the menu closed")
	menu.ClearSpawned()
	await press(KEY_F4)

	# Where the crosshair points, and in front of him when that is no floor.
	await stand(OPEN_FLOOR)
	await aim(OPEN_FLOOR + Vector3(2, 0, -2))
	menu.Spawn(2, 1, false)
	await ticks(1)
	var stamper: Node3D = robots("Stamper")[0]
	var reticle: Control = player.get_node("TongueAimHUD/Center/Reticle")
	var seen: Vector2 = player.get_node("CameraPivot/SpringArm3D/Camera3D").unproject_position(stamper.global_position)
	var off := seen.distance_to(reticle.get_global_transform_with_canvas() * (reticle.size * 0.5))
	check(off < 15.0 and menu.find_child("Status", true, false).text.ends_with("crosshair"), "it lands where the crosshair points (%d pixels off)" % off)
	menu.ClearSpawned()
	await aim(OPEN_FLOOR + Vector3(0, 40, -10))
	menu.Spawn(0, 1, false)
	await ticks(1)
	var clocker: Node3D = robots("Clocker")[0]
	var ahead := clocker.global_position - player.global_position
	check(ahead.z < -3.0 and absf(ahead.x) < 1.0 and absf(ahead.y) < 0.5, "pointing at the sky puts it on the floor in front of him")
	menu.ClearSpawned()

	# Several, in the arena.
	marker("Arena", "enemy_arena", Vector3(12, 0, -2))
	marker("Low", "playground_station", Vector3(10, 0, 6), PI / 2)
	marker("High", "playground_station", Vector3(-8, 1.5, -26), PI)
	await press(KEY_F4)
	await press(KEY_F4)
	var names := menu.find_children("GoTo*", "Button", true, false).map(func(b): return b.text)
	check(names == ["Low", "High"], "it lists the stations in order: %s" % [names])
	await click("InArena")
	await click("Count5")
	for kind in KINDS:
		await click("Spawn" + kind)
		await ticks(1)
		var group := robots(kind)
		var closest := 99.0
		for a in group:
			for b in group:
				if a != b:
					closest = minf(closest, a.global_position.distance_to(b.global_position))
		check(group.size() == 5 and closest > 1.8, "five of %s in the arena, %.1f m apart" % [kind, closest])
		var near := group.all(func(one): return Vector2(one.global_position.x - 12, one.global_position.z + 2).length() < 8.0)
		check(near, "all of them near its middle")
		menu.ClearSpawned()
		await ticks(1)

	# Stations.
	player.velocity = Vector3(9, 5, 0)
	var tongue = player.get_node("TongueGrapple")
	tongue.Fire(player.global_position + Vector3(0, 1, -30), Vector3.FORWARD)
	await click("GoToHigh")
	await ticks(1)
	var camera_way: Vector3 = -player.get_node("CameraPivot/SpringArm3D").global_basis.z
	check(player.global_position.distance_to(Vector3(-8, 1.5, -26)) < 0.4 and player.velocity.length() < 1.0, "a station button puts him there at rest")
	check(tongue.CanFire and camera_way.z > 0.7, "with his tongue back, looking along the marker")
	if level.has_method("ReturnTo"):
		await stand(OPEN_FLOOR)
		await click("BackToCheckpoint")
		await ticks(1)
		check(player.global_position.distance_to(Vector3(-8, 1.5, -26)) < 0.6, "and a fall or R brings him back there, not to the start")

	# Spawned robots behave: one hurts him, one is stomped, one is zipped to, and they come back when asked.
	await click("Count1")
	await click("AtCrosshair")
	await stand(OPEN_FLOOR)
	menu.Spawn(0, 1, false)
	await ticks(1)
	clocker = robots("Clocker")[0]
	player.PlaceAt(clocker.global_position + Vector3(0, 0, 4), Vector3.FORWARD)
	for i in 400:
		if player.Health < 3:
			break
		await physics_frame
	check(player.Health == 2, "a spawned Clocker chases and hurts him")
	await click("FillHealth")
	check(player.Health == 3, "fill health does")
	await click("CannotBeHurt")
	await ticks(100)
	check(not player.KnockBack(Vector3(3, 5, 0)) and player.Health == 3, "cannot be hurt means no hits")
	player.TakeFall()
	check(player.Health == 3, "and free falls")
	menu.ClearSpawned()
	await stand(OPEN_FLOOR)
	menu.Spawn(0, 1, false)
	await ticks(2)
	clocker = robots("Clocker")[0]
	player.PlaceAt(clocker.global_position + Vector3(0, 2.5, 0), Vector3.FORWARD)
	await ticks(45)
	check(menu.SpawnedCount == 0, "a stomp destroys a spawned one")
	await ticks(300)
	check(menu.SpawnedCount == 0 and menu.get_node("Robots").get_child_count() == 0, "it stays gone when they don't come back, and leaves nothing behind")
	await click("ComeBack")
	await stand(OPEN_FLOOR)
	menu.Spawn(1, 1, false)
	await ticks(2)
	var lookout: Node3D = robots("Lookout")[0]
	player.PlaceAt(Vector3(lookout.global_position.x, 0.05, lookout.global_position.z + 5), Vector3.FORWARD)
	await ticks(10)
	var aim_at := lookout.global_position + Vector3.UP * 0.45
	tongue.Fire(aim_at, (aim_at - player.global_position).normalized())
	await ticks(60)
	check(menu.SpawnedCount == 0, "a spawned Lookout is zipped to and destroyed")
	await stand(OPEN_FLOOR)
	await ticks(200)
	check(menu.SpawnedCount == 1, "and comes back when that is ticked")
	menu.ClearSpawned()
	await ticks(250)
	check(menu.SpawnedCount == 0 and robots("Lookout").is_empty(), "but not after clear all")

	# The claw has no boss here.
	await click("CannotBeHurt")
	await stand(OPEN_FLOOR)
	menu.Spawn(3, 1, false)
	await ticks(1)
	var claw: Node3D = robots("LooseClaw")[0]
	for i in 400:
		if player.Health < 3:
			break
		await physics_frame
	check(player.Health == 2, "the claw crawls to him and pinches without the boss")
	await ticks(100)
	player.PlaceAt(claw.global_position + Vector3(0, 2.5, 0), Vector3.FORWARD)
	for i in 40:
		await physics_frame
		if claw.IsFlipped:
			break
	check(claw.IsFlipped, "and a stomp flips it")
	menu.ClearSpawned()

	# Back to the checkpoint.
	await stand(Vector3(12, 0.05, -2))
	await click("BackToCheckpoint")
	await ticks(1)
	check(player.global_position.distance_to(Vector3(12, 0, -2)) > 5.0, "back to checkpoint leaves the spot")
	level.free()

	# A bare level: no groups, no level script.
	level = Node3D.new()
	root.add_child(level)
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(60, 1, 60)
	ground.add_child(shape)
	ground.position.y = -0.5
	level.add_child(ground)
	menu = MENU.instantiate()
	level.add_child(menu) # Before the frog, on purpose.
	player = PLAYER.instantiate()
	level.add_child(player)
	var jar: Node3D = PICKUP.instantiate()
	jar.position = Vector3(8, 0, 8)
	level.add_child(jar)
	await ticks(20)
	await press(KEY_F4)
	check(menu.visible and menu.Spawn(0, 3, true) == 3, "it works in a bare level, and arena falls back to the crosshair")
	await click("PickupsOn")
	check(not jar.visible, "pickups off hides them")
	await click("PickupsOn")
	check(jar.visible, "and on brings them back")
	await click("BackToCheckpoint")
	check(player.global_position.length() < 0.5, "back to checkpoint is the start where a level has none")
	level.free()
	# No frog at all.
	level = Node3D.new()
	root.add_child(level)
	menu = MENU.instantiate()
	level.add_child(menu)
	await ticks(3)
	await press(KEY_F4)
	check(menu.visible and menu.Spawn(0, 1, false) == 0, "without a frog it opens and does nothing")
	await click("FillHealth")
	await click("BackToCheckpoint")
	level.free()

	print("PLAYGROUND MENU VALIDATION %s, %d checks" % ["PASSED" if failures == 0 else "FAILED", checks])
	quit(1 if failures else 0)
