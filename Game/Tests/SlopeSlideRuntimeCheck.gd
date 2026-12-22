extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/SlopeSlideRuntimeCheck.gd
# Slides and long jumps up ramps with real input. The flat run guards the feel the developer signed off.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const SLIDING := 2
const LONG_JUMP := 3
var world: Node3D
var player: CharacterBody3D
var failures := 0
var checks := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error("SLOPE SLIDE: " + message)

func box(center: Vector3, size: Vector3, angle := 0.0) -> void:
	var body := StaticBody3D.new()
	body.position = center
	body.rotation.x = angle
	var collision := CollisionShape3D.new()
	collision.shape = BoxShape3D.new()
	collision.shape.size = size
	body.add_child(collision)
	world.add_child(body)

# Flat ground, then a long ramp rising toward -Z from z = -4.
func setup(degrees: float) -> void:
	release_all()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	var angle := deg_to_rad(degrees)
	box(Vector3(0, -0.5, 26), Vector3(40, 1, 60))
	box(Vector3(0, sin(angle) * 30, -4 - cos(angle) * 30) - Vector3(0, cos(angle), sin(angle)) * 0.5, Vector3(8, 1, 60), angle)
	player = PLAYER.instantiate()
	player.position = Vector3(0, 0.05, 3)
	world.add_child(player)
	for i in 10:
		await physics_frame

func release_all() -> void:
	for action in ["jump", "crouch", "move_forward"]:
		Input.action_release(action)

func slide_up_to(z: float) -> void:
	Input.action_press("move_forward")
	for i in 120:
		if player.position.z < z:
			break
		await physics_frame
	Input.action_press("crouch")
	await physics_frame
	await physics_frame

func long_jump(degrees: float) -> void:
	await setup(degrees)
	await slide_up_to(-6.0)
	check(int(player.get("GameplayState")) == SLIDING, "%d degrees: slides before the jump" % degrees)
	Input.action_press("jump")
	await physics_frame
	await physics_frame
	var launch: Vector3 = player.velocity
	var air := 0
	var height := 0.0
	while not player.is_on_floor() and air < 120:
		air += 1
		height = maxf(height, player.position.y - (-4 - player.position.z) * tan(deg_to_rad(degrees)))
		await physics_frame
	print("SLOPE LONG JUMP %d degrees: launch %.2f forward %.2f up, %d ticks in the air, %.2f m over the ramp" % [degrees, -launch.z, launch.y, air, height])
	check(air > 30 and air < 45, "%d degrees: a real arc (%d ticks)" % [degrees, air])
	check(height > 0.8 and height < 1.3, "%d degrees: the same low arc over the surface (%.2f m)" % [degrees, height])
	check(launch.y <= player.get("LongJumpVerticalVelocity") + player.get("LongJumpSlopeLiftLimit") + 0.01, "%d degrees: slope lift stays under its limit" % degrees)
	if degrees == 0:
		check(is_equal_approx(-launch.z, 17.0) and is_equal_approx(launch.y, 5.8), "flat launch is unchanged")
	# Crouch is still held, so he lands into a slide and brakes uphill without leaving the floor.
	var lost := 0
	for i in 60:
		await physics_frame
		if not player.is_on_floor() or int(player.get("GameplayState")) == LONG_JUMP and i > 1:
			lost += 1
	check(lost == 0, "%d degrees: the slide after landing keeps the floor (%d ticks lost)" % [degrees, lost])

# With slope lift off, the ramp swallows the jump again. The slide must still not flicker.
func swallowed_jump(degrees: float) -> void:
	await setup(degrees)
	player.set("LongJumpSlopeLift", 0.0)
	await slide_up_to(-6.0)
	Input.action_press("jump")
	for i in 4:
		await physics_frame
	var lost := 0
	for i in 60:
		await physics_frame
		if not player.is_on_floor():
			lost += 1
	check(lost == 0, "%d degrees: a caught jump leaves no upward speed behind (%d ticks lost)" % [degrees, lost])

func tilt() -> void:
	await setup(25.0)
	var visual: Node3D = player.get_node("VisualRoot")
	await slide_up_to(-6.0)
	for i in 20:
		await physics_frame
	var normal := Vector3(0, cos(deg_to_rad(25)), sin(deg_to_rad(25)))
	check(visual.global_basis.y.normalized().angle_to(normal) < deg_to_rad(4), "the drawn frog tilts to the ramp while sliding")
	check(player.global_basis.is_equal_approx(Basis.IDENTITY), "the body stays upright")
	Input.action_release("crouch")
	for i in 40:
		await physics_frame
	check(visual.global_basis.y.normalized().angle_to(Vector3.UP) < deg_to_rad(1), "he stands upright again after the slide")

func run() -> void:
	for degrees in [0.0, 10.0, 20.0, 30.0, 40.0]:
		await long_jump(degrees)
	for degrees in [20.0, 30.0]:
		await swallowed_jump(degrees)
	await tilt()
	release_all()
	print("SLOPE SLIDE CHECK %s checks=%d" % ["PASSED" if failures == 0 else "FAILED", checks])
	quit(0 if failures == 0 else 1)
