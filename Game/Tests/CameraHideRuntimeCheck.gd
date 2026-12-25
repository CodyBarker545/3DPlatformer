extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/CameraHideRuntimeCheck.gd
# The camera must never draw the inside of the frog.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
var player: CharacterBody3D
var arm: SpringArm3D
var wall: StaticBody3D
var last := Last.new()
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error("CAMERA HIDE: " + message)

func box(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = center
	var collision := CollisionShape3D.new()
	collision.shape = BoxShape3D.new()
	collision.shape.size = size
	body.add_child(collision)
	root.add_child(body)
	return body

func shadows() -> Array:
	return player.get_node("VisualRoot").find_children("*", "GeometryInstance3D", true, false).map(func(mesh): return mesh.cast_shadow)

func all_are(setting: int) -> bool:
	var found := shadows()
	return found.size() >= 4 and found.all(func(value): return value == setting)

# How far the lens is from him: his body as a line, and his head and hat as a ball. Measured here, not asked of the camera.
func room() -> float:
	var eye: Vector3 = arm.get_node("Camera3D").global_position
	var hat: Vector3 = player.get_node("VisualRoot/MouthAttachment").global_position + Vector3.UP * 0.1
	var feet := player.global_position
	return minf(eye.distance_to(hat), eye.distance_to(Geometry3D.get_closest_point_to_segment(eye, feet, Vector3(feet.x, hat.y, feet.z))))

# Looks after everything else in the frame has run, which is what gets drawn.
class Last extends Node:
	signal ran
	func _process(_delta: float) -> void:
		ran.emit()

# Puts the wall this far behind his center. The camera eases out slowly, so going out needs a longer wait than coming in.
# On every frame in between he is either not drawn or clear of the lens.
func back_wall(gap: float, wait := 8) -> void:
	wall.position.z = gap + 0.5
	for i in wait:
		await physics_frame
		await last.ran
		check(arm.BodyHidden or room() > 0.5, "the lens is never inside him (%.2f m, wall at %.2f)" % [room(), gap])

func run() -> void:
	box(Vector3(0, -0.5, 0), Vector3(40, 1, 40))
	wall = box(Vector3(0, 5, 20), Vector3(20, 10, 1))
	var roof := box(Vector3(0, 30, 0), Vector3(20, 1, 20))
	player = PLAYER.instantiate()
	root.add_child(player)
	arm = player.get_node("CameraPivot/SpringArm3D")
	last.process_priority = 1000
	root.add_child(last)
	for pitch in [-60, -15, 0, 30]:
		arm.rotation_degrees = Vector3(pitch, 0, 0)
		await back_wall(12.0, 150)
		check(not arm.BodyHidden and all_are(GeometryInstance3D.SHADOW_CASTING_SETTING_ON), "he is drawn in the open at pitch %d" % pitch)
		# With only a wall it may rise and look over his hat. Under a low roof there is no room for that.
		await back_wall(0.45)
		roof.position.y = 2.2
		await back_wall(0.45)
		check(arm.BodyHidden and all_are(GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY), "only his shadow is drawn with a wall at his back and a low roof at pitch %d" % pitch)
		roof.position.y = 30.0
	# Swaying either side of the limit under the roof, wherever the limit is.
	arm.rotation_degrees = Vector3.ZERO
	roof.position.y = 2.2
	await back_wall(3.0, 150)
	check(not arm.BodyHidden, "he comes back when there is room")
	var limit := 3.0
	while not arm.BodyHidden and limit > 0.4:
		limit -= 0.02
		await back_wall(limit)
	check(arm.BodyHidden, "hidden near the limit")
	await back_wall(limit + 0.03, 30)
	await back_wall(limit, 30)
	var changes := 0
	for i in 12:
		var was: bool = arm.BodyHidden
		await back_wall(limit if i % 2 else limit + 0.03, 30)
		changes += int(arm.BodyHidden != was)
	check(changes == 0, "small camera movement at the limit does not flicker (%d changes)" % changes)
	arm.HideBodyDistance = 0.0
	wall.position.z = 0.95
	for i in 8:
		await physics_frame
		await process_frame
	check(not arm.BodyHidden, "zero turns hiding off")
	print("CAMERA HIDE CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
