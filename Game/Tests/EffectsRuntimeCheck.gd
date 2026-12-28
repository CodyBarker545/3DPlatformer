extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/EffectsRuntimeCheck.gd
# The real frog: each effect appears when and where it should, off means nothing, and effects never change his path.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const EFFECTS = preload("res://Scenes/Effects/FrogEffects.tscn")
const CLOCKER = preload("res://Scenes/Enemies/Clocker.tscn")
const STAMPER = preload("res://Scenes/Enemies/Stamper.tscn")
const RAISE := 1
var world: Node3D
var player: CharacterBody3D
var effects: Node
var seen := []
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("EFFECTS: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func release() -> void:
	for action in ["move_forward", "move_backward", "jump", "crouch"]:
		Input.action_release(action)

func box(at: Vector3, size: Vector3, slick := false) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	if slick:
		body.add_to_group("tongue_slick")
	world.add_child(body)

func setup(on := true, with_effects := true) -> void:
	release()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	player = PLAYER.instantiate()
	player.position = Vector3(0, 0.02, 0)
	world.add_child(player)
	effects = null
	if with_effects:
		effects = EFFECTS.instantiate()
		world.add_child(effects)
		effects.Enabled = on
		effects.Shown.connect(func(what, at, size): seen.append({"what": str(what), "at": at, "size": size, "feet": player.global_position}))
	await ticks(30)
	seen.clear()

func of(what: String) -> Array:
	return seen.filter(func(s): return s.what == what)

func playing() -> int:
	return effects.get_children().filter(func(b): return b.IsPlaying or b.visible or b.emitting).size()

func drop(height: float) -> Array:
	player.global_position += Vector3.UP * height
	player.velocity = Vector3.ZERO
	await physics_frame
	seen.clear()
	for i in 200:
		await physics_frame
		if player.is_on_floor():
			break
	await ticks(1)
	return of("landing")

func robot(scene: PackedScene, at: Vector3) -> Node3D:
	var item: Node3D = scene.instantiate()
	item.position = at
	world.add_child(item)
	return item

# The same moves each time. Returns where he was on every tick.
func route(on: bool, with_effects := true) -> Array:
	await setup(on, with_effects)
	box(Vector3(0, 3, -34), Vector3(12, 6, 1))
	var path := []
	for tick in 330:
		match tick:
			1: Input.action_press("move_forward")
			50: Input.action_press("jump")
			65: Input.action_release("jump")
			110: Input.action_press("crouch")
			125: Input.action_release("crouch")
			150:
				Input.action_release("move_forward")
				Input.action_press("move_backward")
			175: Input.action_release("move_backward")
			200: player.get_node("TongueGrapple").Fire(player.global_position + Vector3(0, 0.6, -2), Vector3.FORWARD)
			230: player.KnockBack(Vector3(3, 6, 5))
			290: player.BounceUp(9.0)
		await physics_frame
		path.append([player.global_position, player.velocity])
	release()
	return path

# In the real level: exactly one set, switched on, and it answers a landing.
func level_has_effects(level_name: String) -> void:
	world = load("res://Scenes/Levels/%s.tscn" % level_name).instantiate()
	root.add_child(world)
	current_scene = world
	var found := world.find_children("FrogEffects*", "Node", true, false)
	check(found.size() == 1 and found[0].Enabled, "%s has one set of effects, switched on" % level_name)
	player = world.get_node("Player")
	await ticks(60)
	seen.clear()
	found[0].Shown.connect(func(what, at, size): seen.append({"what": str(what), "at": at, "size": size, "feet": player.global_position}))
	var dust: Array = await drop(2.2)
	check(dust.size() == 1 and dust[0].at.distance_to(player.global_position) < 0.3, "and a landing there puffs at his feet")
	world.free()
	await process_frame

func run() -> void:
	await setup()
	check(playing() == 0, "nothing shows while he stands still")

	# Landings.
	check((await drop(0.2)).is_empty(), "a tiny step down leaves nothing")
	var sizes := []
	for height in [1.0, 2.2, 6.0, 9.0]:
		var found: Array = await drop(height)
		check(found.size() == 1 and found[0].at.distance_to(player.global_position) < 0.3, "a %.1f m drop puffs once, at his feet" % height)
		sizes.append(found[0].size if found else 0.0)
		var burst = effects.get_children().filter(func(b): return b.IsPlaying)
		var share: float = burst[-1].amount_ratio if burst else 0.0
		check(is_equal_approx(share, 1.0 if height >= 6.0 else effects.SoftLandingPieces), "and is %s" % ("a full ring" if height >= 6.0 else "a small puff"))
		await ticks(40)
	check(sizes[0] < sizes[1] and sizes[1] < sizes[2] and sizes[2] < sizes[3], "dust grows with fall speed %s" % [sizes.map(func(s): return snappedf(s, 0.01))])
	check(playing() == 0, "and is gone 0.7 s later")

	# Running, skidding and sliding.
	seen.clear()
	Input.action_press("move_forward")
	await ticks(100)
	var steps := of("step")
	check(steps.size() >= 3, "running fast puffs at the feet (%d in 1.7 s)" % steps.size())
	check(steps.size() <= 5, "at most three times a second")
	check(steps.all(func(s): return absf(s.at.y) < 0.1 and s.at.distance_to(s.feet) < 1.0), "each at a foot on the floor")
	seen.clear()
	Input.action_release("move_forward")
	Input.action_press("move_backward")
	await ticks(20)
	check(of("scuff").size() == 1, "a turnaround scuffs once")
	check(of("scuff").all(func(s): return s.at.distance_to(s.feet) < 0.8), "at his feet")
	await ticks(60)
	seen.clear()
	Input.action_press("crouch")
	await ticks(30)
	check(of("scuff").size() == 2, "a slide keeps scuffing, under three times a second (%d in half a second)" % of("scuff").size())
	release()
	await ticks(90)

	# Tongue.
	var tongue := player.get_node("TongueGrapple")
	var here := player.global_position
	box(here + Vector3(0, 3, -5), Vector3(4, 6, 1))
	await ticks(2)
	seen.clear()
	tongue.Fire(here + Vector3(0, 1.2, -5), Vector3.FORWARD)
	await ticks(8)
	var splats := of("splat")
	check(splats.size() == 1 and absf(splats[0].at.z - (here.z - 4.5)) < 0.05, "the tongue splats where it sticks")
	var burst = effects.get_children().filter(func(b): return b.IsPlaying and b.scene_file_path.ends_with("TongueSplat.tscn"))
	check(burst.size() == 1 and burst[0].global_basis.z.normalized().dot(Vector3.BACK) > 0.99, "and lies flat on that surface")
	check(of("drops").is_empty(), "with no droplets")
	await setup()
	tongue = player.get_node("TongueGrapple")
	box(Vector3(0, 3, -5), Vector3(4, 6, 1), true)
	await ticks(2)
	tongue.Fire(Vector3(0, 1.2, -5), Vector3.FORWARD)
	await ticks(8)
	check(of("drops").size() == 1 and of("splat").is_empty() and absf(of("drops")[0].at.z + 4.5) < 0.05, "a slick wall gives droplets, not a splat")

	# Hits.
	await setup()
	var bot := robot(CLOCKER, Vector3(0, 0.05, -5))
	await ticks(3)
	seen.clear()
	player.get_node("TongueGrapple").Fire(bot.global_position + Vector3.UP * 0.6, Vector3.FORWARD)
	await ticks(50)
	var stars := of("star")
	check(stars.size() == 2 and stars[0].size < stars[1].size, "a zip stars small on the catch and big on the stomp")
	check(of("hurt").is_empty() and of("splat").is_empty() and of("drops").is_empty(), "and nothing else")
	await setup()
	robot(CLOCKER, Vector3(0, 0.05, 0))
	player.global_position = Vector3(0, 3, 0)
	await ticks(35)
	check(of("star").size() == 1 and of("star")[0].at.distance_to(of("star")[0].feet) < 0.3, "a stomp stars at his feet")
	await setup()
	robot(CLOCKER, Vector3(0, 0.05, -2.2))
	for i in 200:
		await physics_frame
		if player.IsSafeFromHits:
			break
	check(of("hurt").size() == 1 and of("star").is_empty(), "being bumped shows the hurt burst, not the star")
	await setup()
	var stamper := robot(STAMPER, Vector3(0, 0.05, -4))
	for i in 400:
		await physics_frame
		if stamper.Mood == RAISE and not stamper.CanBeHurt:
			break
	seen.clear()
	player.global_position = stamper.global_position - stamper.global_basis.z * 0.6 + Vector3.UP * 3.2
	player.velocity = Vector3(0, -12, 0)
	var bounced := [false]
	player.Bounced.connect(func(): bounced[0] = true)
	for i in 12:
		await physics_frame
		if bounced[0]:
			break
	check(bounced[0] and of("star").is_empty() and of("landing").size() == 1, "bouncing off a raised stamp gives dust, because it hurt nobody")

	# Off, and leaving a level.
	await setup()
	player.global_position.y += 5.0
	for i in 200:
		await physics_frame
		if of("landing"):
			break
	check(playing() > 0, "dust is up")
	effects.Enabled = false
	check(playing() == 0, "switching off hides it at once")
	var on: Array = await route(true)
	var kinds := {}
	for s in seen:
		kinds[s.what] = true
	check(kinds.size() >= 5, "the route sets off %s" % [kinds.keys()])
	var off: Array = await route(false)
	check(seen.is_empty() and playing() == 0, "with effects off the same route shows nothing")
	var none: Array = await route(false, false)
	check(on == off and on == none, "his path is exactly the same with effects on, off and not in the level (%d ticks)" % on.size())
	var last: Vector3 = on[-1][0]
	check(last.length() > 1.0, "and he did move")

	await setup()
	await ticks(60)
	var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var pool := effects.get_child_count()
	Input.action_press("move_forward")
	await ticks(200)
	check(effects.get_child_count() == pool and int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)) == nodes, "running makes no new nodes")
	release()
	player.global_position.y += 9.0
	await ticks(50)
	var bursts := effects.get_children()
	world.free()
	await process_frame
	check(bursts.all(func(b): return not is_instance_valid(b)) and root.get_children().filter(func(n): return n is GPUParticles3D).is_empty(), "a freed level leaves no effect behind")

	for level_name in ["WharfLevel", "Village"]:
		await level_has_effects(level_name)
	print("EFFECTS: %d failures" % failures)
	quit(1 if failures else 0)
