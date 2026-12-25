extends SceneTree
## Real moves show the right face, the tongue keeps charge of the jaw, and faces never change where he goes.

const PLAYER := preload("res://Scenes/Player/PlayerController.tscn")
const FACE_BONES := ["Jaw", "EyeL", "EyeR", "LidTopL", "LidTopR", "LidLowL", "LidLowR", "BrowL", "BrowR", "MouthL", "MouthR"]

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var face: Node
var skeleton: Skeleton3D
var failures := 0
var seen := {}
var path := []

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, message: String) -> void:
	print(("ok   " if condition else "FAIL ") + message)
	failures += int(not condition)

func box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = center
	world.add_child(body)

func setup(start: Vector3, strength := 1.0) -> void:
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	box(Vector3(0, 10, -12), Vector3(12, 20, 2))
	player = PLAYER.instantiate()
	player.position = start
	world.add_child(player)
	face = player.get_node("FrogFace")
	face.Strength = strength
	skeleton = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	seen = {}
	path = []

func steps(count: int) -> void:
	for i in count:
		await observer.stepped
		seen[face.CurrentName] = seen.get(face.CurrentName, 0) + 1
		path.append(player.global_position)

func turned(bone: String) -> float:
	var index := skeleton.find_bone(bone)
	return rad_to_deg(skeleton.get_bone_rest(index).basis.get_rotation_quaternion().angle_to(skeleton.get_bone_pose_rotation(index)))

func hop_and_shoot(strength: float) -> Array:
	setup(Vector3(0, 0.05, 2), strength)
	await steps(20)
	Input.action_press("move_forward")
	await steps(12)
	Input.action_press("jump")
	await steps(12)
	player.get_node("TongueGrapple").Range = 12.0 # These shots are laid out for 12 m. The length in play is shorter.
	player.get_node("TongueGrapple").Fire(Vector3(0, 6, -11), Vector3(0, 0.3, -1).normalized())
	Input.action_release("move_forward")
	Input.action_release("jump")
	await steps(110)
	return path.duplicate()

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)

	setup(Vector3(0, 0.05, 2))
	for bone in FACE_BONES:
		check(skeleton.find_bone(bone) >= 0, "the model has " + bone)
	await steps(60)
	check(face.CurrentName == "LookAround", "standing: " + face.CurrentName)
	Input.action_press("jump")
	await steps(24)
	check(face.CurrentName == "Wheee" and turned("Jaw") > 5.0, "rising: %s, jaw open %.0f degrees" % [face.CurrentName, turned("Jaw")])
	Input.action_release("jump")
	var lids := 0.0
	for i in 60:
		await steps(1)
		if face.CurrentName == "Blink":
			lids = maxf(lids, turned("LidTopL"))
	check(lids > 60.0 and not seen.has("Worried"), "an ordinary jump lands with a blink (lids %.0f degrees) and no worry" % lids)

	setup(Vector3(0, 40, 2))
	await steps(45)
	check(face.CurrentName == "Worried", "long drop: " + face.CurrentName)
	await steps(20)
	check(face.CurrentName == "Panic", "longer drop: " + face.CurrentName)

	var with_faces := await hop_and_shoot(1.0)
	check(seen.has("Determined") and seen.has("Whoa") and seen.has("Ouch") and seen.has("Gulp"), "run, shot and pull: %s" % seen)
	var without := await hop_and_shoot(0.0)
	var gap := 0.0
	for i in with_faces.size():
		gap = maxf(gap, with_faces[i].distance_to(without[i]))
	check(gap < 0.0001, "faces never change his path (%.6f)" % gap)

	setup(Vector3(0, 0.05, 2))
	await steps(10)
	player.get_node("TongueGrapple").Range = 12.0 # These shots are laid out for 12 m. The length in play is shorter.
	player.get_node("TongueGrapple").Fire(Vector3(0, 8, -11), Vector3(0, 0.5, -1).normalized())
	await steps(5)
	check(turned("Jaw") > 18.0, "a shot opens the jaw over any face (%.0f degrees)" % turned("Jaw"))

	setup(Vector3(0, 0.05, 2))
	face.SleepyDelay = 1.0
	await steps(90)
	check(face.CurrentName == "Yawn", "long rest: " + face.CurrentName)
	await steps(240)
	check(face.CurrentName == "Sleepy" and face.Asleep, "then he dozes: " + face.CurrentName)
	print("FROG FACE RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
