extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/TongueViewRuntimeCheck.gd
# The drawn tongue sticks exactly to the real contact, hides inside the mouth when idle, and resets.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
# Start, aim
const HITS := {
	"full range": [Vector3(0, 3, 4), Vector3(0, 4.5, -7)],
	"short": [Vector3(0, 3, -4.6), Vector3(0, 4.2, -7)],
	"straight up": [Vector3(0, 3, 0), Vector3(0, 12, -0.05)],
	"down": [Vector3(0, 6, 0), Vector3(0, 0, -2)],
	"moving": [Vector3(0, 3, 0), Vector3(0, 4.5, -7)],
}

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var view: Node3D
var wall: AnimatableBody3D
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("TONGUE VIEW CHECK: ", "PASS " if ok else "FAIL ", message)
	if not ok:
		failures += 1
		push_error(message)

func box(center: Vector3, size: Vector3) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	body.position = center
	var collision := CollisionShape3D.new()
	collision.shape = BoxShape3D.new()
	collision.shape.size = size
	body.add_child(collision)
	world.add_child(body)
	return body

func setup(start: Vector3) -> void:
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(100, 1, 100))
	wall = box(Vector3(0, 10, -8), Vector3(12, 20, 2))
	box(Vector3(0, 11, 0), Vector3(6, 1, 6))
	player = PLAYER.instantiate()
	player.position = start
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")
	tongue.Range = 12.0 # These shots are laid out for 12 m. The length in play is shorter.
	view = tongue.get_node("TongueView")
	for frame in 3:
		await observer.stepped

func fire(aim: Vector3) -> void:
	tongue.Fire(aim, (aim - player.global_position).normalized())

func hidden() -> bool:
	return not view.TongueVisible and view.MouthOpen == 0.0

func hits() -> void:
	for shot in HITS:
		await setup(HITS[shot][0])
		check(hidden(), "%s: nothing shows before the shot" % shot)
		fire(HITS[shot][1])
		await observer.stepped
		check(view.TongueVisible and view.MouthOpen >= 1.0, "%s: tongue and mouth show on the first tick" % shot)
		var attached := 0
		var gap := 0.0
		var root_gap := 0.0
		var marker: Node3D = player.get_node("VisualRoot/JawAttachment/TongueRoot")
		for frame in 120:
			if shot == "moving":
				wall.position.x += 0.05
			await observer.stepped
			if tongue.IsAttached:
				attached += 1
				gap = maxf(gap, view.DrawnTip.distance_to(tongue.Tip))
				root_gap = maxf(root_gap, view.DrawnRoot.distance_to(marker.global_position))
		check(attached > 3 and gap < 0.001, "%s: drawn tip is on the contact for %d ticks (%.5f m)" % [shot, attached, gap])
		check(root_gap < 0.001, "%s: root stays in the mouth (%.5f m)" % [shot, root_gap])
		check(tongue.CanFire and hidden(), "%s: tongue is away and the mouth shut afterwards" % shot)

func reset_and_repeat() -> void:
	await setup(Vector3(0, 3, 4))
	fire(Vector3(0, 4.5, -7))
	for frame in 4:
		await observer.stepped
	player.ResetTongueGrapple()
	check(hidden(), "a reset hides everything at once")
	await observer.stepped
	check(hidden(), "and it stays hidden")

	await setup(Vector3(0, 0.05, 3))
	fire(Vector3(0, 1.5, 40))
	while not tongue.CanFire:
		await observer.stepped
	check(view.MouthOpen > 0.0, "the mouth is still open as the tongue gets home")
	fire(Vector3(0, 1.5, 40))
	await observer.stepped
	check(view.TongueVisible and view.MouthOpen >= 1.0, "a new shot cuts the swallow short")

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await hits()
	await reset_and_repeat()
	print("TONGUE VIEW RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
