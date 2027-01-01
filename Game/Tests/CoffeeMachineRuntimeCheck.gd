extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/CoffeeMachineRuntimeCheck.gd
# The real frog against the real Coffee Machine: the warning, the chase, the burst, shelter, and what it takes along.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const MACHINE = preload("res://Scenes/Enemies/CoffeeMachine.tscn")
const YARD = preload("res://Scenes/Levels/EnemyYard.tscn")
enum { IDLE, BOIL, CHASE, BURST }
var world: Node3D
var player: CharacterBody3D
var destroyed := 0
var exploded := 0
var blocked := 0
var hits := 0
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("COFFEE: %s %s" % ["ok" if ok else "FAIL", message])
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

func setup(player_at: Vector3, floor_size := 120.0) -> CharacterBody3D:
	Input.action_release("jump")
	Input.action_release("move_backward")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(floor_size, 1, floor_size))
	player = PLAYER.instantiate()
	player.position = player_at
	world.add_child(player)
	var machine := MACHINE.instantiate()
	machine.position = Vector3(0, 0.02, 0)
	world.add_child(machine)
	destroyed = 0
	exploded = 0
	blocked = 0
	hits = 0
	machine.Destroyed.connect(func(): destroyed += 1)
	machine.Exploded.connect(func(): exploded += 1)
	machine.Blocked.connect(func(): blocked += 1)
	machine.HitPlayer.connect(func(): hits += 1)
	return machine

func until(machine: Node3D, mood: int) -> void:
	for i in 600:
		if not is_instance_valid(machine) or machine.Mood == mood:
			return
		await physics_frame

func gone(machine: Node3D) -> void:
	for i in 600:
		if not is_instance_valid(machine):
			return
		await physics_frame

func shoot(machine: Node3D) -> void:
	var middle: Vector3 = machine.global_position + Vector3.UP
	player.get_node("TongueGrapple").Fire(middle, (middle - player.global_position - Vector3.UP * 1.2).normalized())

func run() -> void:
	var machine := await setup(Vector3(0, 0.05, 14))
	await ticks(60)
	check(machine.Mood == IDLE, "idles while the frog is far away")

	# In time, the tongue or a stomp stops it, and nothing bursts.
	player.position = Vector3(0, 0.05, 7)
	await until(machine, BOIL)
	await ticks(20)
	shoot(machine)
	await ticks(45)
	check(destroyed == 1 and exploded == 0 and not player.IsSafeFromHits, "a tongue shot while it boils stops it")
	machine = await setup(Vector3(0, 0.05, 6))
	await until(machine, BOIL)
	player.position = Vector3(0, 2.8, 0.3)
	player.velocity = Vector3.ZERO
	await ticks(40)
	check(destroyed == 1 and exploded == 0 and player.velocity.y > -20.0, "so does a stomp")

	# Too late: it is hot, catches him if he stands still, and bursts.
	machine = await setup(Vector3(0, 0.05, 8))
	await until(machine, CHASE)
	shoot(machine)
	await ticks(12)
	check(blocked == 1 and destroyed == 0, "once it runs it is too hot for the tongue")
	await gone(machine)
	check(exploded == 1 and hits == 1 and player.IsSafeFromHits, "it bursts on a frog who stands still")

	machine = await setup(Vector3(0, 0.05, 9))
	await until(machine, CHASE)
	await ticks(10)
	player.position = machine.position + Vector3(0, 2.3, 0) - machine.global_basis.z * 0.9
	player.velocity = Vector3(0, -6, 0)
	var up := 0.0
	for i in 12:
		await physics_frame
		up = maxf(up, player.velocity.y)
	check(blocked == 1 and destroyed == 0 and up > 5.0, "a stomp only bounces off the hot lid (up at %.1f m/s)" % up)

	# He can outrun it.
	machine = await setup(Vector3(0, 0.05, 7))
	await until(machine, CHASE)
	Input.action_press("move_backward")
	await gone(machine)
	Input.action_release("move_backward")
	check(exploded == 1 and hits == 0, "a frog who runs gets away")

	# The burst reaches 3 m and a wall stops it.
	for spot in [[2.2, false, true], [4.0, false, false], [2.2, true, false]]:
		machine = await setup(Vector3(0, 0.05, 9))
		if spot[1]:
			box(Vector3(20, 1, 21.1), Vector3(4, 2, 0.3))
		machine.TouchRange = 0.5
		await until(machine, CHASE)
		machine.RunSpeed = 0.0
		machine.position = Vector3(20, 0.02, 20)
		player.position = Vector3(20, 0.05, 20 + spot[0])
		player.velocity = Vector3.ZERO
		await gone(machine)
		check((hits == 1) == spot[2], "%.1f m away%s he is %s" % [spot[0], " behind a wall" if spot[1] else "", "hit" if spot[2] else "safe"])

	# It takes every other kind along, sets off its own kind, and leaves those out of reach.
	machine = await setup(Vector3(0, 0.05, 9))
	var fallen := []
	var spots := [["Clocker", Vector3(21.8, 0.05, 20)], ["Stamper", Vector3(18.2, 0.05, 20)], ["Stapler", Vector3(20, 0.05, 18)],
		["Lookout", Vector3(21.2, 1.2, 21.4)], ["Swivel", Vector3(18.6, 0.05, 21.4)], ["CoffeeMachine", Vector3(20, 0.05, 22.5)], ["DeskFan", Vector3(22.2, 0.05, 18.6)], ["Clocker", Vector3(30, 0.05, 20)]]
	await until(machine, CHASE)
	machine.RunSpeed = 0.0
	player.position = Vector3(20, 0.05, 50)
	machine.position = Vector3(20, 0.02, 20)
	for spot in spots:
		var robot: Node3D = load("res://Scenes/Enemies/%s.tscn" % spot[0]).instantiate()
		robot.position = spot[1]
		world.add_child(robot)
		robot.Destroyed.connect(func(): fallen.append("%s %d" % [spot[0], spot[1].x]))
	await gone(machine)
	await ticks(40)
	fallen.sort()
	check(fallen == ["Clocker 21", "CoffeeMachine 20", "DeskFan 22", "Lookout 21", "Stamper 18", "Stapler 20", "Swivel 18"], "takes the others along: %s" % ", ".join(fallen))

	# It stops at an edge.
	machine = await setup(Vector3(0, 0.05, 5), 12.0)
	player.set_physics_process(false)
	await until(machine, CHASE)
	player.position = Vector3(0, 0.05, 12)
	var lowest := 0.0
	while is_instance_valid(machine):
		lowest = minf(lowest, machine.position.y)
		await physics_frame
	check(lowest > -0.1, "stops at an edge")

	# Enemy Yard.
	world.free()
	world = YARD.instantiate()
	root.add_child(world)
	await ticks(60)
	var machines := world.get_node("CoffeePatch/Machines").get_children()
	check(machines.size() == 2 and machines.all(func(m): return m.Mood == IDLE and m.is_on_floor()), "two wait in the Enemy Yard")
	world.get_node("Player").global_position = Vector3(-42, 0.05, 18.5)
	await ticks(20)
	check(machines[0].Mood == BOIL and machines[1].Mood == IDLE, "one boils when he comes near")

	print("COFFEE: %d failures" % failures)
	quit(1 if failures else 0)
