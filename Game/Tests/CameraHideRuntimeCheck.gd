extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/CameraHideRuntimeCheck.gd
# The camera must never draw the inside of the frog.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
var player: CharacterBody3D
var arm: SpringArm3D
var wall: StaticBody3D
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

# Puts the wall this far behind his center and waits for the arm.
func back_wall(gap: float) -> void:
	wall.position.z = gap + 0.5
	for i in 4:
		await physics_frame
		await process_frame

func run() -> void:
	box(Vector3(0, -0.5, 0), Vector3(40, 1, 40))
	wall = box(Vector3(0, 5, 20), Vector3(20, 10, 1))
	player = PLAYER.instantiate()
	root.add_child(player)
	arm = player.get_node("CameraPivot/SpringArm3D")
	for pitch in [-60, -15, 0, 30]:
		arm.rotation_degrees = Vector3(pitch, 0, 0)
		await back_wall(12.0)
		check(not arm.BodyHidden and all_are(GeometryInstance3D.SHADOW_CASTING_SETTING_ON), "he is drawn in the open at pitch %d" % pitch)
		await back_wall(0.45)
		check(arm.BodyHidden and all_are(GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY), "only his shadow is drawn with a wall at his back at pitch %d" % pitch)
	arm.rotation_degrees = Vector3.ZERO
	# The arm stops about 0.18 m short of the wall. Sway either side of the limit.
	await back_wall(1.4)
	var before: bool = arm.BodyHidden
	await back_wall(1.13)
	var changes := 0
	for i in 12:
		var was: bool = arm.BodyHidden
		await back_wall(1.13 if i % 2 else 1.25)
		changes += int(arm.BodyHidden != was)
	check(before == false or arm.BodyHidden, "hidden near the limit")
	check(changes == 0, "small camera movement at the limit does not flicker (%d changes)" % changes)
	await back_wall(3.0)
	check(not arm.BodyHidden, "he comes back when there is room")
	arm.HideBodyDistance = 0.0
	await back_wall(0.45)
	check(not arm.BodyHidden, "zero turns hiding off")
	print("CAMERA HIDE CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
