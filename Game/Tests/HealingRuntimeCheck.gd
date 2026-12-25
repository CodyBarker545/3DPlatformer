extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/HealingRuntimeCheck.gd
# Healing by a pickup and by what a robot drops, where drops land, and that the wharf has neither.
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
const WHARF = preload("res://Scenes/Levels/WharfLevel.tscn")
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const MENU = preload("res://Scenes/Debug/PlaygroundMenu.tscn")
const PICKUP = preload("res://Scenes/Collectibles/HealPickup.tscn")
const CLOCKER = preload("res://Scenes/Enemies/Clocker.tscn")
const LOOKOUT = preload("res://Scenes/Enemies/Lookout.tscn")
var failures := 0
var checks := 0
var level: Node
var player: CharacterBody3D
var ring: Control
var drops: Node

func _initialize() -> void:
	run.call_deferred()
	create_timer(200.0).timeout.connect(func(): print("HEALING VALIDATION FAILED: timed out"); quit(1))

func check(ok: bool, message: String) -> void:
	checks += 1
	print("HEALING: %s %s" % ["ok" if ok else "FAIL", message])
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
	level.add_child(body)

func jars() -> Array:
	return get_nodes_in_group("heal_pickups").filter(func(jar): return jar.IsDrop and not jar.is_queued_for_deletion())

func hurt() -> void:
	player.TakeFall()

# Destroys a robot at a place the way a stomp ends, and returns the jar it left.
func destroy(scene: PackedScene, at: Vector3) -> Node3D:
	var before := jars()
	var robot: Node3D = scene.instantiate()
	robot.position = at
	level.add_child(robot)
	await ticks(1)
	robot.call("StartDying", 0.0) if robot.has_method("StartDying") else robot.free()
	await ticks(3)
	for jar in jars():
		if not before.has(jar):
			return jar
	return null

func run() -> void:
	level = Node3D.new()
	root.add_child(level)
	box(Vector3(0, -0.5, 0), Vector3(40, 1, 40))
	box(Vector3(10, 1.5, 0), Vector3(1, 3, 10)) # A wall.
	player = PLAYER.instantiate()
	level.add_child(player)
	var jar: Node3D = PICKUP.instantiate()
	jar.position = Vector3(4, 0, 0)
	jar.ReturnTime = 2.0
	level.add_child(jar)
	ring = player.get_node("HealthHUD/Ring")
	await ticks(20)

	# The pickup.
	player.PlaceAt(Vector3(4, 0.05, 0), Vector3.FORWARD)
	await ticks(10)
	check(jar.IsReady and player.Health == 3, "a full frog leaves it")
	hurt()
	check(player.Health == 2 and ring.Shown == 2, "a hit takes a third")
	await ticks(3)
	check(player.Health == 3 and ring.Shown == 3 and not jar.IsReady, "standing on it he takes it, and the circle fills a third")
	await ticks(30)
	check(not jar.get_node("Jar").visible, "the jar is gone")
	hurt()
	await ticks(60)
	check(player.Health == 2, "nothing to take while it is away")
	await ticks(60)
	check(player.Health == 3, "it comes back after a while")
	hurt()
	hurt()
	await ticks(140)
	check(player.Health == 2, "one jar gives one third, not all of it")
	hurt()
	hurt()
	check(player.IsDefeated and not player.Heal(1), "it can't undo a defeat")
	await ticks(80)
	jar.free()

	# Drops. None without the menu.
	hurt()
	for i in 8:
		await destroy(CLOCKER, Vector3(-6, 0.05, 0))
	check(jars().is_empty(), "with no menu in the level robots leave nothing")
	var menu := MENU.instantiate()
	level.add_child(menu)
	drops = menu.get_node("HealDrops")
	await ticks(3)
	drops.Chance = 0.0
	var left := 0
	for i in 8:
		if await destroy(CLOCKER, Vector3(-6, 0.05, 0)) != null:
			left += 1
	check(left == 2, "out of luck, every fourth robot still leaves one (%d of 8)" % left)
	drops.Clear()
	drops.Enabled = false
	drops.SureAfter = 1
	check(await destroy(CLOCKER, Vector3(-6, 0.05, 0)) == null, "switched off they leave none")
	drops.Enabled = true
	await ticks(12)

	player.PlaceAt(Vector3(0, 0.05, 6), Vector3.FORWARD)
	await ticks(10)
	jar = await destroy(CLOCKER, Vector3(-6, 0.05, 0))
	await ticks(40)
	check(jar != null and jar.global_position.distance_to(Vector3(-6, 0, 0)) < 0.5 and jar.IsReady, "a drop lands where the robot stood")
	jar = await destroy(CLOCKER, Vector3(9.35, 0.05, 0))
	await ticks(40)
	check(jar.global_position.x < 9.06 and absf(jar.global_position.y) < 0.1, "beside a wall it lands clear of it (x %.2f)" % jar.global_position.x)
	jar = await destroy(LOOKOUT, Vector3(-6, 3, -6))
	await ticks(40)
	check(absf(jar.global_position.y) < 0.1, "from a Lookout it falls to the floor below")
	jar = await destroy(LOOKOUT, Vector3(0, 3, 40))
	await ticks(40)
	check(jar.global_position.distance_to(Vector3(0, 0, 6)) < 0.6, "over a pit it goes back to the last ground he stood on")
	drops.Clear()

	# He walks up to one and it comes to him. Full, he leaves it.
	await ticks(2)
	player.Heal(3)
	jar = await destroy(CLOCKER, Vector3(-6, 0.05, 0))
	player.PlaceAt(Vector3(-6, 0.05, 2.4), Vector3.FORWARD)
	await ticks(60)
	check(jar.IsReady and jar.global_position.distance_to(Vector3(-6, 0, 0)) < 0.5, "a full frog leaves a drop alone too")
	hurt()
	await ticks(20)
	check(player.Health == 3, "hurt, it flies to him from %.1f m" % 2.4)

	# In a chain: he zips to a robot in the air and gets it on the way out.
	player.PlaceAt(Vector3(-10, 0.05, 6), Vector3.FORWARD)
	await ticks(10)
	hurt()
	var robot: Node3D = CLOCKER.instantiate()
	robot.position = Vector3(-10, 0.05, 0)
	level.add_child(robot)
	await ticks(2)
	var at := robot.global_position + Vector3.UP * 0.6
	player.get_node("TongueGrapple").Fire(at, (at - player.global_position).normalized())
	var took := -1
	for i in 120:
		await physics_frame
		if player.Health == 3:
			took = i
			break
	check(took > 0, "he gets one straight after a zip (%.1f s after the shot)" % (took / 60.0))

	# It blinks, then goes.
	player.PlaceAt(Vector3(0, 0.05, 15), Vector3.FORWARD)
	drops.Clear()
	jar = await destroy(CLOCKER, Vector3(-6, 0.05, 0))
	var blinked := -1
	var gone := -1
	var flips := 0
	var shown := true
	for i in 800:
		await physics_frame
		if not is_instance_valid(jar):
			gone = i
			break
		if jar.IsBlinking:
			if blinked < 0:
				blinked = i
			if jar.get_node("Jar").visible != shown:
				shown = not shown
				flips += 1
	check(blinked > 300 and gone - blinked > 150 and gone < 700, "it blinks from %.1f s and is gone at %.1f s" % [blinked / 60.0, gone / 60.0])
	check(flips >= 10 and flips / 2.0 / ((gone - blinked) / 60.0) < 3.0, "the blink is clear and under three a second (%d changes)" % flips)
	level.free()

	# Existing levels are left alone.
	level = WHARF.instantiate()
	root.add_child(level)
	await ticks(20)
	for i in 5:
		await destroy(CLOCKER, level.get_node("Player").position + Vector3(0, 3, 0))
	check(get_nodes_in_group("heal_pickups").is_empty() and level.find_children("*", "CanvasLayer", true, false).filter(func(n): return n.name == "PlaygroundMenu").is_empty(), "the wharf has no jars and no drops")
	level.free()

	print("HEALING VALIDATION %s, %d checks" % ["PASSED" if failures == 0 else "FAILED", checks])
	quit(1 if failures else 0)
