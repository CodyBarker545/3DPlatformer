extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/HealthRuntimeCheck.gd
# Three hits, a safe moment after each, falls, defeat, and the level starting over.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const WHARF = preload("res://Scenes/Levels/WharfLevel.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
var failures := 0
var defeats := 0

func _initialize() -> void:
	run.call_deferred()
	create_timer(60.0).timeout.connect(func(): print("HEALTH VALIDATION FAILED: timed out"); quit(1))

func check(ok: bool, message: String) -> void:
	print("HEALTH: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func hit(player: Node) -> bool:
	return player.KnockBack(Vector3(3, 5, 0))

func open(scene: PackedScene) -> Node:
	var level := scene.instantiate()
	root.add_child(level)
	defeats = 0
	level.get_node("Player").Defeated.connect(func(): defeats += 1)
	await ticks(30)
	return level

func run() -> void:
	# On his own, with a floor and no level.
	var world := Node3D.new()
	root.add_child(world)
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(200, 1, 200)
	ground.add_child(shape)
	ground.position.y = -0.5
	world.add_child(ground)
	var player: CharacterBody3D = PLAYER.instantiate()
	world.add_child(player)
	await ticks(10)
	var ring: Control = player.get_node("HealthHUD/Ring")
	check(player.Health == 3 and ring.Shown == 3, "he starts with a full circle of three")
	check(hit(player) and player.Health == 2 and ring.Shown == 2, "a hit takes a third")
	check(not hit(player) and player.Health == 2, "a second hit straight after does nothing")
	await ticks(100)
	check(hit(player) and player.Health == 1 and not player.IsDefeated, "once the safe time is over, the next hit takes another third")
	await ticks(100)
	hit(player)
	check(player.IsDefeated and ring.Shown == 0, "the third hit empties the circle")
	await ticks(30)
	Input.action_press("move_forward")
	Input.action_press("jump")
	await ticks(10)
	check(not hit(player) and player.velocity.y <= 0.01, "he can't be hit or controlled while he tumbles")
	Input.action_release("move_forward")
	Input.action_release("jump")
	await ticks(30)
	check(player.Health == 3 and ring.Shown == 3, "with no level to put him back he still recovers")
	world.free()

	# The wharf: checkpoint, robots and falls.
	var level := await open(WHARF)
	player = level.get_node("Player")
	var start := player.global_position
	var robots := level.get_node("Robots")
	var count := robots.get_child_count()
	var clocker: Node3D = robots.get_node("WharfClocker")
	var clocker_at := clocker.position
	var clocker_parts := clocker.get_child_count()
	clocker.free()
	robots.get_node("BoatClocker1").position += Vector3(2, 0, 0)
	player.global_position = Vector3(0, 60, 0)
	for i in 3:
		await ticks(100)
		player.global_position = Vector3(0, 60, 0)
		hit(player)
	await ticks(70)
	check(defeats == 1 and player.Health == 3, "three hits on the wharf is one defeat, and his health is full again")
	check(player.global_position.distance_to(start) < 1.5, "he is back at the checkpoint")
	var back: Node3D = robots.get_node_or_null("WharfClocker")
	check(back != null and back.position.distance_to(clocker_at) < 1.0 and robots.get_child_count() == count, "the destroyed robot is back in its place, with no doubles")
	check(back != null and back.get_child_count() == clocker_parts, "the robot that came back has the same parts")
	player.global_position = Vector3(0, -20, 200)
	await ticks(2)
	check(player.Health == 2, "falling in the water costs one")
	await ticks(120)
	check(player.global_position.distance_to(start) < 1.5 and player.visible and player.Health == 2, "and puts him back at the checkpoint without refilling")
	for i in 2:
		player.global_position = Vector3(0, -20, 200)
		await ticks(120)
	check(player.Health == 3 and player.visible and player.global_position.distance_to(start) < 1.5, "a last fall starts him over with full health")
	level.free()

	# The enemy yard uses the simpler level script.
	level = await open(YARD)
	player = level.get_node("Player")
	start = player.global_position
	for i in 3:
		player.global_position = Vector3(0, -20, 0)
		await ticks(3)
	check(player.Health == 3 and player.global_position.distance_to(start) < 1.5, "the enemy yard starts him over too")
	level.free()

	print("HEALTH VALIDATION %s" % ("PASSED" if failures == 0 else "FAILED"))
	quit(1 if failures else 0)
