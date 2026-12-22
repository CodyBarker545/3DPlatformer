extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/AudioRuntimeCheck.gd
# The right sound at the right moment: footsteps against the feet, the ugly stick against its beater,
# movement and tongue against what the frog does, and the robots, motes and checkpoints.
# It cannot say how anything sounds.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const CLOCKER = preload("res://Scenes/Enemies/Clocker.tscn")
const LOOKOUT = preload("res://Scenes/Enemies/Lookout.tscn")
const STAMPER = preload("res://Scenes/Enemies/Stamper.tscn")
const MOTE = preload("res://Scenes/Collectibles/ExplorationMarker.tscn")

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var heard: Array = [] # [sound, tick]
var tick: int:
	get:
		return Engine.get_physics_frames()
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("AUDIO: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func frames(count := 1) -> void:
	for i in count:
		await observer.stepped

func listen(node: Node) -> void:
	node.Played.connect(func(sound): heard.append([str(sound), tick]))

func count(sound: String) -> int:
	return heard.filter(func(entry): return entry[0] == sound).size()

func when(sound: String) -> int:
	for entry in heard:
		if entry[0] == sound:
			return entry[1]
	return -1000

func box(at: Vector3, size: Vector3, group := "") -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	if group != "":
		body.add_to_group(group)
	world.add_child(body)

func setup(at := Vector3(0, 0.05, 0), flourish_delay := 0.0) -> void:
	for action in ["jump", "crouch", "move_left", "move_right", "move_forward", "move_backward", "air_dash"]:
		Input.action_release(action)
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	player = PLAYER.instantiate()
	player.position = at
	player.set("FlourishDelay", flourish_delay)
	world.add_child(player)
	listen(player.get_node("FrogSounds"))
	await frames(40)
	heard.clear()

func foot(side: String) -> float:
	var skeleton: Skeleton3D = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	var pose := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_%sToeBase" % side))
	return skeleton.to_global(pose.origin).y - player.global_position.y

func loop(name: String) -> bool:
	return player.get_node("FrogSounds/%s_loop" % name).playing

func shoot(direction: Vector3) -> void:
	var tongue := player.get_node("TongueGrapple")
	var mouth: Vector3 = player.global_position + Vector3.UP * 1.2
	tongue.Fire(mouth + direction.normalized() * 10.0, direction.normalized())

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	check(AudioServer.get_bus_index("Sfx") >= 0 and AudioServer.get_bus_index("Ambience") >= 0, "the Sfx and Ambience buses exist")

	await footsteps()
	await movement()
	await walls_and_ledges()
	await tongue()
	await idle_acts()
	await robots()
	await world_sounds()

	for action in ["jump", "crouch", "move_forward", "move_backward", "move_right", "air_dash"]:
		Input.action_release(action)
	print("AUDIO RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)

func footsteps() -> void:
	await setup()
	await frames(120)
	check(count("step") == 0, "standing still (and tapping his foot) makes no footsteps")
	Input.action_press("move_forward")
	await frames(40)
	heard.clear()
	var lows := []
	var was_down := {"Left": true, "Right": true}
	var contacts := []
	for i in 180:
		await frames()
		for side in was_down:
			var down := foot(side) < 0.1
			if down and not was_down[side]:
				contacts.append(tick)
			was_down[side] = down
		if heard.size() > 0 and heard[-1][1] == tick and heard[-1][0] == "step":
			lows.append(minf(foot("Left"), foot("Right")))
	var steps := heard.filter(func(entry): return entry[0] == "step").map(func(entry): return entry[1])
	var matched := contacts.filter(func(at): return steps.any(func(s): return absi(s - at) <= 2))
	check(contacts.size() >= 7 and matched.size() == contacts.size() and steps.size() == contacts.size(),
		"one footstep on each of %d foot contacts (%d played, %d within two ticks)" % [contacts.size(), steps.size(), matched.size()])
	check(lows.size() > 0 and lows.max() < 0.11, "a foot is on the floor when each step plays (highest %.3f m)" % (lows.max() if lows else 9.0))
	Input.action_release("move_forward")

func movement() -> void:
	await setup()
	Input.action_press("jump")
	await frames(2)
	check(count("jump") == 1 and when("jump") >= tick - 1, "a jump sounds as he leaves the ground")
	var airborne_steps := count("step")
	while not player.is_on_floor():
		await frames()
	var landed := tick
	Input.action_release("jump")
	await frames(3)
	check(count("land_soft") == 1 and absi(when("land_soft") - landed) <= 1, "and lands softly on the tick he touches down")
	check(count("land_hard") == 0 and count("step") == airborne_steps, "with no hard landing and no steps in the air")

	await setup(Vector3(0, 0.05, 0))
	player.global_position.y = 2.4 # Short of the teleport distance, so it counts as a fall.
	await frames(60)
	check(count("land_soft") == 1, "a short drop lands softly")
	await setup()
	player.BounceUp(17.0) # About 6 m up.
	await frames(90)
	check(count("land_hard") == 1 and count("land_soft") == 0, "a long fall lands hard")

	await setup()
	player.global_position = Vector3(30, 0.05, 30)
	await frames(30)
	check(heard.is_empty(), "being moved by a reset is silent")

	await setup()
	Input.action_press("move_forward")
	await frames(40)
	Input.action_press("crouch")
	await frames(8)
	check(loop("slide"), "a slide scrapes while it lasts")
	Input.action_press("jump")
	await frames(8)
	check(count("long_jump") == 1 and count("jump") == 0, "a long jump has its own sound")
	check(not loop("slide"), "and the scrape stops in the air")
	Input.action_release("crouch")
	Input.action_release("jump")
	Input.action_release("move_forward")

	await setup()
	Input.action_press("move_forward")
	await frames(40)
	Input.action_release("move_forward")
	Input.action_press("move_backward")
	await frames(3)
	check(count("skid") == 1, "turning hard back skids")
	Input.action_press("jump")
	await frames(3)
	check(count("somersault") == 1, "jumping out of the skid flips, with its own sound")
	Input.action_release("jump")
	Input.action_release("move_backward")

	await setup()
	Input.action_press("jump")
	await frames(10)
	Input.action_press("air_dash")
	await frames(3)
	check(count("air_dash") == 1, "an air dash sounds once")
	Input.action_release("air_dash")
	Input.action_release("jump")

	await setup()
	player.BounceUp(9.0)
	await frames(2)
	check(count("bounce") == 1, "a stomp bounce boings")
	check(player.KnockBack(Vector3(5, 5, 0)), "he can be hit")
	await frames(2)
	check(count("hurt") == 1, "a hit squawks")

func walls_and_ledges() -> void:
	await setup()
	box(Vector3(1.5, 6, 0), Vector3(1, 12, 12))
	player.global_position = Vector3(0, 2, 0)
	await frames(1)
	heard.clear()
	player.velocity = Vector3(8, 6, 0)
	Input.action_press("move_right")
	var scraped := false
	for i in 30:
		await frames()
		if player.IsWallSliding:
			await frames(2)
			scraped = loop("wall_slide")
			break
	check(scraped, "a wall slide squeaks")
	Input.action_press("jump")
	await frames(3)
	check(count("wall_kick") == 1 and count("jump") == 0, "a wall kick has its own sound")
	await frames(6)
	check(not loop("wall_slide"), "and the squeak stops")
	Input.action_release("jump")
	Input.action_release("move_right")

	await setup()
	box(Vector3(0, 2.1, -3), Vector3(5, 4.2, 2))
	player.global_position = Vector3(0, 3.56, 0)
	await frames(1)
	heard.clear()
	Input.action_press("move_forward")
	player.velocity = Vector3(0, -0.05, -10)
	await frames(30)
	Input.action_release("move_forward")
	check(count("ledge_grab") == 1, "catching a ledge slaps once")
	await frames(10)
	var press := InputEventAction.new()
	press.action = "move_forward"
	press.pressed = true
	Input.parse_input_event(press)
	await frames(40)
	press = InputEventAction.new()
	press.action = "move_forward"
	Input.parse_input_event(press)
	check(count("ledge_climb") == 1, "climbing it sounds once")
	check(count("land_soft") + count("land_hard") == 0, "and arriving on top is not a landing")

func tongue() -> void:
	await setup()
	box(Vector3(0, 2, -5), Vector3(4, 4, 1))
	await frames(2)
	shoot(Vector3(0, 0.1, -1))
	await frames(8)
	check(count("tongue_shot") == 1, "a shot thwips")
	check(count("tongue_stick") == 1 and when("tongue_stick") - when("tongue_shot") <= 6, "and sticks to the wall")
	check(loop("tongue_pull"), "the pull creaks while attached")
	await frames(60)
	check(not loop("tongue_pull"), "and stops when he lets go")
	check(count("tongue_return") == 1 and count("tongue_miss") == 0 and count("tongue_slip") == 0, "then he swallows it, with no miss")

	await setup()
	shoot(Vector3(0, 0.5, -1))
	await frames(30)
	check(count("tongue_shot") == 1 and count("tongue_miss") == 1 and count("tongue_return") == 1, "a shot at nothing flops and comes back")
	check(when("tongue_miss") < when("tongue_return"), "the flop before the slurp")

	await setup()
	box(Vector3(0, 2, -4), Vector3(4, 4, 1), "tongue_slick")
	await frames(2)
	shoot(Vector3(0, 0.1, -1))
	await frames(30)
	check(count("tongue_slip") == 1 and count("tongue_miss") == 0 and count("tongue_stick") == 0, "a slick wall squeaks him off, not a miss")

	await setup()
	shoot(Vector3(0, 0.5, -1))
	await frames(3)
	player.ResetTongueGrapple()
	await frames(20)
	check(count("tongue_miss") == 0 and count("tongue_return") == 0, "a reset clears the tongue silently")

func idle_acts() -> void:
	await setup(Vector3(0, 0.05, 0), 2.0)
	var playback: AnimationNodeStateMachinePlayback = player.get_node("AnimationTree").get("parameters/Movement/playback")
	var props: Node3D = player.get_node("VisualRoot/FrogHero/IdleProps")
	var stick: Node3D = props.get_node("UglyStick")
	for i in 400:
		if playback.get_current_node() == &"Flourish":
			break
		await frames()
	await frames(150) # Playing by now.
	heard.clear()
	var thumps := []
	var was_up := false
	for i in 180:
		await frames()
		var height := stick.global_position.y - player.global_position.y
		if height > 0.03:
			was_up = true
		elif was_up and height <= 0.006:
			was_up = false
			thumps.append(tick)
	var played := heard.filter(func(entry): return entry[0] == "stick_thump").map(func(entry): return entry[1])
	check(thumps.size() >= 5 and played == thumps, "the boot thumps when the stick lands (%d of %d)" % [played.size(), thumps.size()])
	check(count("stick_hit") >= 5, "the beater clacks between thumps (%d in 3 s)" % count("stick_hit"))
	check(count("step") == 0 and count("tap") == 0, "his time-keeping toes stay quiet under it")
	for i in 600:
		if playback.get_current_node() == &"Flourish" and not props.visible:
			break
		await frames()
	heard.clear()
	await frames(350)
	check(count("tap") >= 8 and count("stick_thump") == 0, "the step dance taps (%d)" % count("tap"))
	check(count("step") == 0, "and is not mistaken for running")

func enemy(scene: PackedScene, at: Vector3) -> Node3D:
	var robot: Node3D = scene.instantiate()
	robot.position = at
	world.add_child(robot)
	listen(robot.get_node("Sounds"))
	return robot

func robots() -> void:
	await setup()
	var clocker := enemy(CLOCKER, Vector3(0, 0.02, -5))
	await frames(100)
	check(count("clock_notice") == 1, "the Clocker rings when he notices")
	check(count("clock_tick") >= 4, "and ticks as he waddles (%d)" % count("clock_tick"))
	clocker.TakeTongueHit(Vector3.BACK)
	player.global_position = clocker.global_position + Vector3.UP * 2.2
	player.velocity = Vector3.ZERO
	await frames(40)
	check(count("robot_burst") == 1 and count("bounce") == 1, "stomping him boings and bursts him")

	await setup()
	var lookout := enemy(LOOKOUT, Vector3(0, 2, -6))
	await frames(60)
	check(lookout.get_node("Sounds/Hum").playing, "the Lookout hums")
	check(count("lamp_startle") == 1, "and hoots when startled")

	await setup()
	var stamper := enemy(STAMPER, Vector3(0, 0.02, -6))
	var slammed := [-1]
	stamper.Slammed.connect(func(): slammed[0] = tick)
	await frames(30)
	stamper.TakeTongueHit(Vector3.BACK)
	await frames(100)
	check(count("stamp_heave") >= 1 and when("stamp_heave") < when("stamp_smack"), "the Stamper groans as he heaves up")
	check(count("stamp_smack") == 1 and count("stamp_wave") == 1 and absi(when("stamp_smack") - slammed[0]) <= 1, "smacks and sends the wave on the slam")
	check(count("stamp_block") == 1, "and clonks when his stamp stops the tongue")

func world_sounds() -> void:
	await setup()
	var mote := MOTE.instantiate()
	mote.position = Vector3(0, 0.9, -3)
	world.add_child(mote)
	var sound: AudioStreamPlayer3D = mote.get_node("Sound")
	check(not sound.playing, "a mote waits quietly")
	Input.action_press("move_forward")
	await frames(30)
	Input.action_release("move_forward")
	check(mote.IsCollected and sound.playing, "and ticks when collected")

	# A small level of the playground kind, with one checkpoint ahead of him.
	world.free()
	world = Node3D.new()
	world.set_script(load("res://Scripts/Levels/Playground.cs"))
	var hud := CanvasLayer.new()
	hud.name = "HUD"
	var status := Label.new()
	status.name = "Status"
	hud.add_child(status)
	world.add_child(hud)
	var area := Area3D.new()
	area.name = "Pier"
	area.position = Vector3(0, 1, -8)
	area.add_to_group("playground_checkpoints", true)
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(4, 2, 4)
	area.add_child(shape)
	var spawn := Marker3D.new()
	spawn.name = "Spawn"
	area.add_child(spawn)
	world.add_child(area)
	box(Vector3(0, -0.5, 0), Vector3(40, 1, 40))
	player = PLAYER.instantiate()
	player.name = "Player"
	player.position = Vector3(0, 0.05, 0)
	player.get_node("LevelSounds").set("AmbienceLevels", PackedStringArray([""]))
	world.add_child(player)
	root.add_child(world) # Last, so the level finds him when it wakes.
	listen(player.get_node("LevelSounds"))
	heard.clear()
	await frames(50)
	check(count("checkpoint") == 0, "no checkpoint sound at the start")
	check(player.get_node("LevelSounds/wharf_water").playing and player.get_node("LevelSounds/wharf_wind").playing, "harbour water and wind play where asked for")
	Input.action_press("move_forward")
	await frames(70)
	check(count("checkpoint") == 1, "reaching a checkpoint plays the squeeze-box once")
	Input.action_release("move_forward")
	await setup()
	check(player.get_node_or_null("LevelSounds/wharf_water") == null, "and there is no harbour elsewhere")
