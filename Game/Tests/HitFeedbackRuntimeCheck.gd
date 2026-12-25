extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/HitFeedbackRuntimeCheck.gd
# He flashes and blinks until he can be hit again, and only the robot that hit him shows off.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const CLOCKER = preload("res://Scenes/Enemies/Clocker.tscn")
const STAMPER = preload("res://Scenes/Enemies/Stamper.tscn")
var world: Node3D
var player: CharacterBody3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("HIT FEEDBACK: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func robot(scene: PackedScene, at: Vector3) -> Node3D:
	var item: Node3D = scene.instantiate()
	item.position = at
	world.add_child(item)
	return item

func until(done: Callable, limit := 400) -> bool:
	for i in limit:
		if done.call():
			return true
		await physics_frame
	return false

func run() -> void:
	world = Node3D.new()
	root.add_child(world)
	var ground := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(200, 1, 200)
	ground.add_child(shape)
	ground.position.y = -0.5
	world.add_child(ground)
	player = PLAYER.instantiate()
	world.add_child(player)
	var blink := player.get_node("HitBlink")
	var visual: Node3D = player.get_node("VisualRoot")
	await ticks(20)
	check(visual.visible and not blink.IsFlashing, "he is plain to see before a hit")

	var lines := {}
	for part in visual.find_children("*", "MeshInstance3D", true, false):
		lines[part] = part.material_overlay
	check(lines.values().any(func(line): return line != null), "he has an ink line")
	player.KnockBack(Vector3(2, 4, 0))
	check(blink.IsFlashing and visual.visible, "a hit flashes him")
	var blinks := 0
	var was := true
	var hidden_when_open := false
	while player.IsSafeFromHits:
		await process_frame
		if was and not visual.visible:
			blinks += 1
		was = visual.visible
	await process_frame
	for i in 30:
		hidden_when_open = hidden_when_open or not visual.visible
		await process_frame
	check(blinks >= 3 and blinks <= 3 * player.HitSafeTime, "he blinks while he is safe, at most three times a second (%d times)" % blinks)
	check(not hidden_when_open, "and stops as soon as he can be hit again")
	check(lines.keys().all(func(part): return part.material_overlay == lines[part]), "and his ink line is back")

	# Two of each. The first is the one that touches him.
	player.Revive()
	await ticks(100)
	player.global_position = Vector3(40, 0.05, 0)
	var near := robot(CLOCKER, Vector3(40, 0.05, -2.2))
	var other := robot(CLOCKER, Vector3(40, 0.05, 6))
	check(await until(func(): return near.get_node("Visual").IsLaughing), "the Clocker that bumped him laughs")
	var others_laughed := false
	for i in 40:
		others_laughed = others_laughed or other.get_node("Visual").IsLaughing
		await physics_frame
	check(not others_laughed, "the other Clocker does not")
	check(await until(func(): return not near.get_node("Visual").IsLaughing), "the laugh ends")
	near.queue_free()
	other.queue_free()

	player.Revive()
	await ticks(100)
	player.global_position = Vector3(-40, 0.05, 0)
	player.velocity = Vector3.ZERO
	var slammer := robot(STAMPER, Vector3(-40, 0.05, -6))
	var idle: Node3D = STAMPER.instantiate()
	idle.StartDelay = 60.0
	idle.position = Vector3(-40, 0.05, 9)
	world.add_child(idle)
	check(await until(func(): return player.IsSafeFromHits and slammer.IsCrowing), "the Stamper whose wave hit him shows off")
	check(not idle.IsCrowing, "the other Stamper does not")
	check(await until(func(): return slammer.IsCrowing and slammer.CanBeHurt and slammer.get_node("Visual").position.y > 0.15), "he hops on his feet, open to a hit")
	check(await until(func(): return not slammer.IsCrowing), "then goes back to work")
	print("HIT FEEDBACK: %d failures" % failures)
	world.free()
	quit(1 if failures else 0)
