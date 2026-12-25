extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/CameraRuntimeCheck.gd
# The camera stays out of walls, drifts back out, sees over the floor, aims where the tongue goes and faces the way on after a fall.
# Without --headless it also sends real mouse movement.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const WHARF = preload("res://Scenes/Levels/WharfLevel.tscn")
var FULL := 0.0 # How far back it is set to stand.
var world: Node3D
var player: CharacterBody3D
var arm: SpringArm3D
var camera: Camera3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("CAMERA: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1
		push_error("CAMERA: " + message)

func frames(count := 1) -> void:
	for i in count:
		await physics_frame
		await process_frame

func box(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = center
	var collision := CollisionShape3D.new()
	collision.shape = BoxShape3D.new()
	collision.shape.size = size
	body.add_child(collision)
	world.add_child(body)
	return body

func fresh() -> void:
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(80, 1, 80))
	player = PLAYER.instantiate()
	player.position.y = 0.05
	world.add_child(player)
	find_parts()
	await frames(20)

func find_parts() -> void:
	arm = player.get_node("CameraPivot/SpringArm3D")
	FULL = arm.spring_length
	camera = arm.get_node("Camera3D")

func look(pitch: float, yaw := 0.0) -> void:
	arm.rotation_degrees = Vector3(pitch, yaw, 0)

func distance() -> float:
	return camera.global_position.distance_to(arm.global_position)

func in_solid() -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = SphereShape3D.new()
	query.shape.radius = 0.1
	query.transform.origin = camera.global_position
	query.exclude = [player.get_rid()]
	return not world.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()

func in_the_open() -> void:
	await fresh()
	var off := 0.0
	var turned := 0.0
	for pitch in [-60, -35, -15, 0]:
		for yaw in [0, 70, -130]:
			look(pitch, yaw)
			await frames(1)
			off = maxf(off, camera.global_position.distance_to(arm.global_transform * Vector3(0, 0, FULL)))
			turned = maxf(turned, camera.global_basis.get_rotation_quaternion().angle_to(arm.global_basis.get_rotation_quaternion()))
	check(off < 0.001 and turned < 0.001, "in the open it is exactly behind him, on the frame he looks (%.4f m, %.4f rad)" % [off, turned])

func mouse() -> void:
	await fresh()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if DisplayServer.get_name() == "headless" or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		print("CAMERA: no mouse here, real mouse movement not tried")
		return
	look(-15)
	await frames(2)
	var event := InputEventMouseMotion.new()
	event.relative = Vector2(100, 40)
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	var way := camera.global_rotation_degrees
	check(way.distance_to(Vector3(-15 - 40 * arm.MouseSensitivity, -100 * arm.MouseSensitivity, 0)) < 0.01, "the mouse turns it fully at once (%s)" % way)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func walls() -> void:
	await fresh()
	look(-10)
	await frames(2)
	var wall := box(Vector3(0, 5, 2.5), Vector3(20, 10, 1))
	await frames(2)
	check(not in_solid() and distance() < 2.0, "a wall behind him stops it at once")
	# A post that is only there for a moment must not make it pump: it waits, counted from when it last had to move in.
	var start := distance()
	wall.free()
	await frames(6)
	check(distance() - start < 0.1, "it waits before it drifts out (%.2f m)" % (distance() - start))
	var most := 0.0
	var last := distance()
	for i in 240:
		await frames()
		most = maxf(most, distance() - last)
		last = distance()
	check(most < 0.25 and last > FULL - 0.02, "it drifts out without a jump (%.2f m in a frame) to %.2f m" % [most, last])
	# Turning all the way round between walls, a post and a low roof, while he runs.
	for at in [[Vector3(-2, 5, 0), Vector3(1, 10, 9)], [Vector3(0, 5, 3), Vector3(9, 10, 1)], [Vector3(3, 2, -1), Vector3(0.6, 4, 0.6)], [Vector3(0, 3.4, 0), Vector3(12, 0.4, 5)]]:
		box(at[0], at[1])
	var inside := 0
	for i in 360:
		look(-20 + 45 * sin(i * 0.05), i * 7.0)
		Input.action_press("move_forward" if i / 20 % 2 else "move_right")
		Input.action_release("move_right" if i / 20 % 2 else "move_forward")
		await frames()
		inside += int(in_solid())
	Input.action_release("move_forward")
	Input.action_release("move_right")
	check(inside == 0, "never inside a wall, post or roof (%d frames)" % inside)

func looking_up() -> void:
	await fresh()
	var nearest := FULL
	var most := 0.0
	var last := distance()
	for i in 80:
		look(lerpf(-15, 30, smoothstep(0, 18, i) - smoothstep(50, 68, i)))
		await frames()
		nearest = minf(nearest, distance())
		most = maxf(most, absf(distance() - last))
		last = distance()
		if i == 40:
			var size := root.get_visible_rect()
			check(size.has_point(camera.unproject_position(player.global_position + Vector3.UP * 1.2)) and not in_solid(), "looking up from the ground, he is in the picture")
	check(nearest > 4.0 and most < 0.3, "looking up does not shove it into his back (nearest %.2f m, %.2f m in a frame)" % [nearest, most])

# The tongue has to stick where the crosshair is, whatever the camera is doing.
func aim(gap: float, label: String, wait := 20, remove := false, pitch := 0.0) -> void:
	await fresh()
	box(Vector3(0, 5, -4.5), Vector3(40, 30, 1))
	look(pitch, 12)
	var wall: StaticBody3D
	if gap > 0.0:
		wall = box(Vector3(0, 5, gap + 0.5), Vector3(30, 10, 1))
	await frames(wait)
	if remove:
		wall.free()
		await frames(25)
		check(distance() > 0.7 and distance() < FULL - 0.3, "aim is tried while it is still drifting out (%.1f m)" % distance())
	var tongue := player.get_node("TongueGrapple")
	var reticle: Control = player.get_node("TongueAimHUD/Center/Reticle")
	var point: Vector2 = reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
	var eye := camera.project_ray_origin(point)
	var query := PhysicsRayQueryParameters3D.create(eye, eye + camera.project_ray_normal(point) * 40, 1, [player.get_rid()])
	var under: Dictionary = world.get_world_3d().direct_space_state.intersect_ray(query)
	tongue.FireAtReticle(tongue.GetAimPoint(camera), camera)
	var tip := Vector3.INF
	for i in 20:
		await physics_frame
		if tongue.IsAttached:
			tip = tongue.Tip
			break
	check(not under.is_empty() and tip.distance_to(under.position) < 0.05, "%s: the tongue sticks where the crosshair is (%.3f m off)" % [label, tip.distance_to(under.position) if under else INF])

func loose_things() -> void:
	await fresh()
	var thing := MeshInstance3D.new()
	thing.mesh = BoxMesh.new()
	thing.mesh.size = Vector3(3, 3, 0.2)
	thing.mesh.material = StandardMaterial3D.new()
	thing.position = Vector3(0, 1.8, 2.5)
	var world_before := world
	world = Node3D.new()
	root.add_child(world)
	world_before.reparent(world)
	world.add_child(thing)
	# It looks for such things once, as the level starts.
	var old := player
	player = PLAYER.instantiate()
	old.free()
	world.add_child(player)
	find_parts()
	look(-10)
	await frames(8)
	var clear := arm.get_node("SeeThrough")
	check(distance() > FULL - 0.01, "a thing without collision does not move it")
	check(clear.IsFading(thing) and clear.AlphaAt(camera.global_position.lerp(arm.global_position, 0.5)) < 0.01, "the part in the way is clear")
	check(clear.AlphaAt(camera.global_position.lerp(arm.global_position, 0.5) + Vector3(1.2, 0, 0)) > 0.99, "the rest stays as painted")
	look(-10, 180)
	await frames(3)
	check(not clear.IsFading(thing) and thing.get_active_material(0) == thing.mesh.material, "it gets its own material back")

func respawn() -> void:
	world.free()
	world = WHARF.instantiate()
	world.get_node("Robots").free()
	root.add_child(world)
	player = world.get_node("Player")
	find_parts()
	await frames(5)
	var ways := {Start = Vector3(11.4, 0, -10), Pots = Vector3(-1.5, 0, -26), Boat = Vector3(-41, 0, -7), Tubs = Vector3(-1, 0, 0), Loft = Vector3(0, 0, -1)}
	for spot in ways:
		var away: float = rad_to_deg(atan2(ways[spot].x, ways[spot].z)) - player.get_node("CameraPivot").rotation_degrees.y
		look(-30, away)
		player.global_position = world.get_node("Checkpoints/%s/Spawn" % spot).global_position
		player.velocity = Vector3.ZERO
		await frames(6)
		check(world.ActiveCheckpoint == spot and absf(angle_difference(arm.rotation.y, deg_to_rad(away))) < 0.001, "touching %s does not turn it" % spot)
		player.global_position = Vector3(45, -4.2, 44)
		await frames(60)
		check(off_way(ways[spot]) < 2.0 and player.global_position.distance_to(world.get_node("Checkpoints/" + spot).global_position) < 1.0, "after a fall it faces the way on from %s" % spot)
		check(distance() > 4.0 or spot == "Tubs", "and stands back at once (%.1f m)" % distance())
	look(-30, 200)
	var key := InputEventKey.new()
	key.physical_keycode = KEY_R
	key.pressed = true
	Input.parse_input_event(key)
	Input.flush_buffered_events()
	await frames(3)
	check(off_way(ways.Loft) < 2.0, "R does the same")

func off_way(way: Vector3) -> float:
	var ahead := -camera.global_basis.z
	return rad_to_deg(absf(Vector2(ahead.x, ahead.z).angle_to(Vector2(way.x, way.z))))

func run() -> void:
	await in_the_open()
	await mouse()
	await walls()
	await looking_up()
	await aim(0.0, "in the open")
	await aim(0.0, "looking up along the floor", 20, false, 20.0)
	await aim(1.5, "squeezed")
	await aim(0.6, "hard against a wall")
	await aim(1.5, "drifting out", 20, true)
	await loose_things()
	await respawn()
	world.free()
	print("CAMERA CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
