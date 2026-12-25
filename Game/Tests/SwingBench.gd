extends SceneTree

# A bare world with one or more swing hooks, driven with real inputs. SwingRuntimeCheck.gd builds on it.
# On its own it prints the reach table in Docs/Movement.md:
# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/SwingBench.gd
# The start deck ends at z = 0 and he heads for -z. The pit under the hooks is 4 m deep and flat.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const HOOK = preload("res://Scenes/Interactables/SwingHook.tscn")

var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var camera: Camera3D
var arm: Node3D
var reticle: Control

func _initialize() -> void:
	run.call_deferred()

func frames(count := 1) -> void:
	for i in count:
		await physics_frame

func block(at: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)
	return body

func hook(at: Vector3) -> Node3D:
	var ring: Node3D = HOOK.instantiate()
	ring.position = at
	world.add_child(ring)
	return ring

func hold(action: String, on := true) -> void:
	if on:
		Input.action_press(action)
	else:
		Input.action_release(action)

func let_go_all() -> void:
	for action in ["move_forward", "move_backward", "move_left", "move_right", "jump", "crouch", "air_dash"]:
		hold(action, false)

func tap(action: String) -> void:
	hold(action, false)
	hold(action)
	await frames(2) # The frame signal comes before his tick, so one would release it unseen.
	hold(action, false)

func fresh(start := Vector3(0, 0.05, 1), pit := true) -> void:
	let_go_all()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	if pit:
		block(Vector3(0, -2, 10), Vector3(30, 4, 20))
		block(Vector3(0, -4.5, -40), Vector3(60, 1, 120))
	else:
		block(Vector3(0, -0.5, 0), Vector3(60, 1, 160))
	player = PLAYER.instantiate()
	player.position = start
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")
	arm = player.get_node("CameraPivot/SpringArm3D")
	arm.rotation_degrees = Vector3(-10, 0, 0)
	camera = arm.get_node("Camera3D")
	reticle = player.get_node("TongueAimHUD/Center/Reticle")
	await frames(20)

# Turns the real view until the reticle is on the target, then fires as a click does.
func shoot(target: Vector3) -> void:
	var at := target - arm.global_position
	for i in 12:
		var point := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
		var ray := camera.project_ray_normal(point)
		var want := (target - camera.project_ray_origin(point)).normalized()
		arm.rotation.y += wrapf(atan2(-want.x, -want.z) - atan2(-ray.x, -ray.z), -PI, PI)
		arm.rotation.x = clampf(arm.rotation.x + asin(want.y) - asin(ray.y), deg_to_rad(arm.get("MinPitch")), deg_to_rad(arm.get("MaxPitch")))
		arm.force_update_transform()
	tongue.FireAtReticle(tongue.GetAimPoint(camera), camera)

func stuck(limit := 14) -> bool:
	for i in limit:
		if player.IsSwinging:
			return true
		await frames()
	return player.IsSwinging

func speed() -> float:
	return player.velocity.length()

# Angle past straight down, positive on the far side.
func ahead(ring: Node3D) -> float:
	return player.SwingAngle * signf(ring.global_position.z - player.global_position.z)

# Leaves the deck and fires. "stand" jumps from the edge without running.
func enter(kind: String, ring: Node3D, wait := 9) -> bool:
	var edge := 0.35 if kind == "stand" else (1.0 if kind == "long" else 0.7)
	if kind != "stand":
		hold("move_forward")
	for i in 120:
		if player.global_position.z < edge:
			break
		await frames()
	if kind == "long":
		hold("crouch")
		await frames(2)
	hold("jump", false)
	hold("jump")
	await frames(3 if kind == "long" else wait)
	for i in 12: # A player waits until it is in reach.
		if (player.global_position + Vector3.UP * 1.4).distance_to(ring.global_position) < 8.3:
			break
		await frames()
	hold("crouch", false)
	await shoot(ring.global_position)
	var ok: bool = await stuck()
	let_go_all()
	return ok

# Row: entry speed, bottom speed, seconds to release, release speed, where he comes down (metres past the deck).
func swing(kind: String, at: Vector3, release: float, depth := 0.0) -> Dictionary:
	await fresh(Vector3(0, 0.05, 0.4 if kind == "stand" else 9.0))
	var ring := hook(at)
	await frames(2)
	if not await enter(kind, ring):
		return {"ok": false}
	var row := {"ok": true, "in": speed(), "fast": 0.0, "time": 0.0, "length": player.global_position.distance_to(at) - 0.9}
	var turned := false
	var last := -999.0
	for i in 240:
		row.fast = maxf(row.fast, speed())
		var now := ahead(ring)
		turned = now < last and now > 5.0
		last = now
		if now >= release or turned:
			break
		await frames()
		row.time += 1.0 / 60
	row.angle = ahead(ring)
	hold("move_forward")
	hold("jump")
	await frames(2)
	row.out = speed()
	row.from = -player.global_position.z
	for i in 200:
		if (player.global_position.y <= depth and player.velocity.y < 0) or player.is_on_floor():
			break
		await frames()
	row.down = -player.global_position.z
	let_go_all()
	return row

func table() -> void:
	print("entry   hook        in    fast  swing  let go at  out   flew   lands past the deck")
	for place in [Vector3(0, 6, -4), Vector3(0, 7, -5), Vector3(0, 8, -5)]:
		for kind in ["stand", "run", "long"]:
			for release in [0.0, 25.0, 40.0, 55.0, 75.0]:
				var row: Dictionary = await swing(kind, place, release)
				if not row.ok:
					print("%-6s %s  MISSED THE HOOK" % [kind, place])
					break
				print("%-6s y%d z%d  %5.1f %5.1f  %4.2fs  %4.0f deg  %5.1f  %5.1f  %5.1f" % [kind, place.y, place.z,
					row.in, row.fast, row.time, row.angle, row.out, row.down - row.from, row.down])

func run() -> void:
	await table()
	world.free()
	quit(0)
