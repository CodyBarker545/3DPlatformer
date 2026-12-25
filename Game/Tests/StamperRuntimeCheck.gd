extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/StamperRuntimeCheck.gd
# The real frog against the real Stamper: the beat, the flat hang, the shock wave, his cover and his openings.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const STAMPER = preload("res://Scenes/Enemies/Stamper.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { BORED, RAISE, SLAM, HANG, DROP, REST }
var world: Node3D
var player: CharacterBody3D
var destroyed := 0
var blocked := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("STAMPER: %s %s" % ["ok" if ok else "FAIL", message])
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
	world.add_child(body)

func setup(player_at: Vector3, step := 0.0) -> CharacterBody3D:
	Input.action_release("jump")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(80, 1, 80))
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	var stamper := STAMPER.instantiate()
	stamper.position = Vector3(0, 0.02 + step, 0)
	if step > 0.0:
		box(Vector3(0, step * 0.5, 0), Vector3(6, step, 6))
	world.add_child(stamper)
	destroyed = 0
	blocked = 0
	stamper.Destroyed.connect(func(): destroyed += 1)
	stamper.Blocked.connect(func(): blocked += 1)
	return stamper

func until(stamper: Node3D, mood: int) -> void:
	for i in 400:
		if not is_instance_valid(stamper) or stamper.Mood == mood:
			return
		await physics_frame

func wave() -> Node3D:
	for child in world.get_children():
		if child.has_method("IsSheltered") or child.name.begins_with("ShockWave"):
			return child
	return null

func run() -> void:
	# Far away he is bored. Close, he faces the frog, slams, and is flung up flat.
	var stamper := await setup(Vector3(0, 0.05, 14))
	await ticks(60)
	check(stamper.Mood == BORED, "is bored while the frog is far away")
	player.position = Vector3(3, 0.05, 4)
	await until(stamper, SLAM)
	var facing: Vector3 = -stamper.global_basis.z
	check(facing.dot((player.position - stamper.position).normalized()) > 0.98, "turns to the frog before he slams")
	await until(stamper, HANG)
	var view := stamper.get_node("Visual")
	var body := view.get_node("Model/Body")
	var feet := 99.0
	var flat := 0
	await process_frame
	check(body.get_node("LeftLeg").global_position.y < 0.75 and view.BodyTilt < 85.0, "smacks with his feet still down")
	while stamper.Mood == HANG:
		await process_frame
		if stamper.Mood == HANG and stamper.Progress > 0.3:
			feet = minf(feet, body.get_node("LeftLeg").global_position.y)
			flat += 1 if absf(view.BodyTilt - 90.0) < 20.0 else 0
	check(flat > 5 and feet > 0.4, "lies flat in the air with his feet up (%.2f m)" % feet)
	await until(stamper, REST)
	await process_frame
	check(view.BodyTilt < 10.0, "and comes back down onto his feet")

	# The wave catches a frog who stands still, misses one who jumps, and stops at a wall.
	# From a step up, like the hatch on the boat, it still goes through him. From a floor up it does not.
	for way in ["stand", "jump", "wall", "step below", "jump from below", "floor below"]:
		var step: float = 0.9 if way in ["step below", "jump from below"] else 1.8 if way == "floor below" else 0.0
		stamper = await setup(Vector3(0, 0.05, -6), step)
		if way == "wall":
			box(Vector3(0, 0.4, -4), Vector3(4, 0.8, 0.5))
			player.position.z = -4.8
		await until(stamper, HANG)
		await physics_frame
		var ring := wave()
		check(ring != null, "%s: the slam sends out a wave" % way)
		if ring == null:
			continue
		var gap: float = Vector2(player.global_position.x - ring.global_position.x, player.global_position.z - ring.global_position.z).length()
		var caught := false
		var airborne := false
		for i in 70:
			if way.begins_with("jump") and is_instance_valid(ring) and ring.Radius > gap - (2.2 if step == 0.0 else 3.6) and not airborne:
				Input.action_press("jump")
				airborne = true
			await physics_frame
			caught = caught or player.IsSafeFromHits
		check(caught == (way in ["stand", "step below"]), "%s: %s" % [way, "knocked back" if caught else "not touched"])
		check(not is_instance_valid(ring), "%s: the wave ends" % way)

	# His stamp covers him while it is up, then he is open.
	stamper = await setup(Vector3(0, 0.05, -5))
	await until(stamper, RAISE)
	stamper.TakeTongueHit(Vector3.BACK)
	await ticks(15)
	check(destroyed == 0 and blocked == 1, "the raised stamp stops the tongue")
	await until(stamper, HANG)
	player.get_node("TongueGrapple").Fire(stamper.Center, (stamper.Center - player.global_position).normalized())
	await ticks(45)
	check(destroyed == 1, "a real tongue shot destroys him while he hangs")
	for open in [false, true]:
		stamper = await setup(Vector3(0, 0.05, -9))
		await until(stamper, HANG if open else RAISE)
		player.position = Vector3(0, 2.9, 0)
		player.velocity = Vector3.ZERO
		var peak := 0.0
		for i in 40:
			await physics_frame
			peak = maxf(peak, player.velocity.y)
		check(destroyed == (1 if open else 0) and peak > 5.0, "a stomp %s (up at %.1f m/s)" % ["destroys him while he hangs" if open else "bounces off the raised stamp", peak])

	# Bowed over, he is nearly two metres long. The stamp end counts as him, and the air beyond it does not.
	for spot in [[-1.6, 1], [-2.7, 0], [1.4, 0]]:
		stamper = await setup(Vector3(0, 0.05, -9))
		await until(stamper, HANG)
		player.position = Vector3(0, 2.6, spot[0])
		player.velocity = Vector3.ZERO
		await ticks(35)
		check(destroyed == spot[1], "while he hangs, a stomp %.1f m %s him %s" % [absf(spot[0]), "in front of" if spot[0] < 0 else "behind", "counts" if spot[1] else "misses"])
	stamper = await setup(Vector3(0, 0.05, -9))
	await until(stamper, HANG)
	player.position = Vector3(4, 0.05, -1.5)
	await ticks(2)
	var mouth: Vector3 = player.global_position + Vector3.UP * 1.2
	player.get_node("TongueGrapple").Fire(Vector3(0, 0.6, -1.5), (Vector3(0, 0.6, -1.5) - mouth).normalized())
	await ticks(45)
	check(destroyed == 1, "a shot at the planted stamp catches him")

	# Enemy Yard: the pair slam out of step.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	player = world.get_node("Player")
	player.global_position = Vector3(20, 0.05, -23)
	var slams := {}
	for name in ["Stamper2", "Stamper3"]:
		world.get_node("StamperPatch/Stampers/" + name).Slammed.connect(func(): if not slams.has(name): slams[name] = Engine.get_physics_frames())
	await ticks(240)
	check(slams.size() == 2 and absi(slams.get("Stamper2", 0) - slams.get("Stamper3", 0)) > 60, "the pair in the yard are out of step")

	Input.action_release("jump")
	print("STAMPER: %d failures" % failures)
	quit(1 if failures else 0)
