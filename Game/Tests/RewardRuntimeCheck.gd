extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/RewardRuntimeCheck.gd
# Flies are taken by touch or by tongue, once each. The squeezebox takes a touch, opens, and stays lit.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const FLY = preload("res://Scenes/Collectibles/ExplorationMarker.tscn")
const LANTERN = preload("res://Scenes/Collectibles/LanternReward.tscn")
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("REWARD: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func place(scene: PackedScene, at: Vector3) -> Area3D:
	var item: Area3D = scene.instantiate()
	item.position = at
	world.add_child(item)
	return item

func shoot(at: Vector3) -> void:
	await ticks(30)
	var mouth: Vector3 = player.get_node("VisualRoot/MouthAttachment/TongueOrigin").global_position
	tongue.Fire(at, (at - mouth).normalized())

func run() -> void:
	# The words on screen: one squeezebox keeps its own line, several are counted.
	for extra in [0, 2]:
		var level: Node = load("res://Scenes/Levels/WharfLevel.tscn").instantiate()
		var boxes := []
		for n in extra:
			var more: Area3D = LANTERN.instantiate()
			level.add_child(more)
			more.position = Vector3(0, 80 + n * 5, 0)
			boxes.append(more)
		root.add_child(level)
		await ticks(3)
		var words: String = level.get_node("HUD/Rewards").text
		if extra == 0:
			check(words.ends_with("|   Squeezebox: asleep"), "one squeezebox: %s" % words)
		else:
			check(words.ends_with("|   Squeezeboxes: 0 / 3"), "three squeezeboxes: %s" % words)
			level.get_node("Player").global_position = boxes[0].global_position - Vector3(0, 0.9, 0)
			await ticks(5)
			words = level.get_node("HUD/Rewards").text
			check(words.ends_with("|   Squeezeboxes: 1 / 3"), "and after one: %s" % words)
		level.free()

	world = Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(60, 1, 60)
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	world.add_child(floor_body)
	player = PLAYER.instantiate()
	player.position = Vector3(0, 0.05, 0)
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")

	var touched := place(FLY, Vector3(4, 0.8, 0))
	await ticks(10)
	check(not touched.IsCollected, "a fly waits for him")
	player.global_position = Vector3(4, 0.05, 0)
	await ticks(4)
	check(touched.IsCollected and not touched.visible, "touching a fly takes it")

	player.global_position = Vector3(0, 0.05, 0)
	var near := place(FLY, Vector3(0, 1.6, -4))
	var line := place(FLY, Vector3(0.3, 1.6, -7))
	var wide := place(FLY, Vector3(3, 1.6, -5))
	var far := place(FLY, Vector3(0, 1.6, -11))
	var count := [0]
	near.Collected.connect(func(): count[0] += 1)
	await shoot(Vector3(0, 1.6, -7))
	await ticks(5)
	check(near.IsCollected and near.visible, "the tongue takes a fly, and carries it")
	await ticks(40)
	check(not near.visible and tongue.CanFire, "and he swallows it")
	check(line.IsCollected, "one shot takes two flies in a line")
	check(not wide.IsCollected, "a fly off to the side stays")
	check(not far.IsCollected, "a fly out of reach stays")
	check(count[0] == 1, "each fly counts once")

	var lamp := place(LANTERN, Vector3(-6, 1.2, 0))
	var other := place(LANTERN, Vector3(-14, 1.2, 0))
	await ticks(5)
	check(lamp.Lit == 0.0 and lamp.get_node("Light").light_energy == 0.0, "the squeezebox starts dark")
	check(lamp.Open < 0.5, "and shut")
	var widest := [0.0]
	process_frame.connect(func(): widest[0] = maxf(widest[0], lamp.Open))
	await shoot(Vector3(-6, 1.4, 0))
	await ticks(40)
	check(not lamp.IsCollected, "the tongue alone does not light it")
	player.global_position = Vector3(-5.5, 0.05, 0)
	await ticks(90)
	check(lamp.IsCollected and lamp.Lit == 1.0 and lamp.get_node("Light").light_energy > 1.0, "touching it lights it")
	check(widest[0] > 1.2 and lamp.Open > 0.7, "and it opens wide, then stays open")
	player.global_position = Vector3(6, 0.05, 0)
	await ticks(60)
	check(lamp.visible and lamp.Lit == 1.0, "and it stays lit once he leaves")
	check(other.Lit == 0.0 and other.get_node("Light").light_energy == 0.0, "another one is still dark")
	check(other.Open < 0.5, "and still shut")

	print("REWARD: %d failures" % failures)
	quit(1 if failures else 0)
