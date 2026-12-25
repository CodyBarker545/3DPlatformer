extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/HatRuntimeCheck.gd
# His floppy hat: it moves with everything he does, never hides the tongue, keeps hold of its strap, never jumps, lies
# still when he stands, stays calm on lifts, teleports and bad frame rates, and changes nothing but how he looks.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const COUNT := 21 # Points along the chin strap.
const LIPS := 2 # Bone between the lips. Everything before it is inside the mouth.
const LEVEL := Vector3(0, 0.1, -1)
const UP := Vector3(0, 1, -0.3)
# Name: height, what happens on which tick
const MOVES := {
	"run and turn": [0.05, {0: "+move_forward", 40: "-move_forward", 41: "+move_right", 70: "-move_right"}],
	"jump": [0.05, {0: "+jump", 25: "-jump"}],
	"somersault": [0.05, {0: "+move_forward", 40: "-move_forward", 41: "+move_backward", 48: "+jump", 80: "-move_backward", 81: "-jump"}],
	"dash": [8.0, {10: "+air_dash", 12: "-air_dash"}],
	"long fall": [15.0, {}],
	"hit": [0.05, {10: Vector3(3, 6, 6)}],
	"shot": [0.05, {10: LEVEL}],
	"shot up": [0.05, {10: UP}],
	"shot aside": [0.05, {10: Vector3(1, 0.1, 0)}],
	"running shot": [0.05, {0: "+move_forward", 40: LEVEL}],
	"falling shot": [15.0, {10: LEVEL}],
	"falling shot up": [15.0, {10: UP}],
	"falling shot down": [15.0, {10: Vector3(0, -1, -0.4)}],
	"rapid shots": [0.05, {10: LEVEL, 30: UP, 50: Vector3(-1, 0.1, -0.4), 70: LEVEL}],
	"pull to a wall": [6.0, {10: LEVEL}, "wall"],
}

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var view: Node
var tongue_bones: Skeleton3D
var pose: Node
var skeleton: Skeleton3D
var hat: MeshInstance3D
var head := -1
var rest_length := 0.0
var points := PackedVector3Array()
var index := PackedInt32Array()
var skull := [] # Points of his skin that lie under the hat at rest.
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func frames(count := 1) -> void:
	for i in count:
		await observer.stepped

func check(ok: bool, message: String) -> void:
	print("HAT: ", "ok   " if ok else "FAIL ", message)
	failures += int(not ok)

func box(at: Vector3, size: Vector3, body: PhysicsBody3D = StaticBody3D.new()) -> PhysicsBody3D:
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)
	return body

func let_go() -> void:
	for action in ["move_forward", "move_backward", "move_left", "move_right", "jump", "air_dash"]:
		Input.action_release(action)

func fresh(height: float, floppy: float, extra := "") -> void:
	let_go()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	if extra == "wall":
		box(Vector3(0, 10, -8), Vector3(12, 20, 2))
	player = PLAYER.instantiate()
	player.position = Vector3(0, height, 0)
	world.add_child(player)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	tongue = player.get_node("TongueGrapple")
	view = tongue.get_node("TongueView")
	tongue_bones = view.find_children("*", "Skeleton3D", true, false)[0]
	pose = player.get_node("TongueBodyPose")
	pose.HatFloppy = floppy
	skeleton = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	hat = player.find_child("NewfieHat", true, false)
	head = skeleton.find_bone("mixamorig_Head")
	player.FaceDirection(Vector3.FORWARD, 1.0)
	rest_length = 0.0
	for i in COUNT - 1:
		rest_length += rest_of(i).distance_to(rest_of(i + 1))
	var data: Array = hat.mesh.surface_get_arrays(0)
	points = data[Mesh.ARRAY_VERTEX]
	index = data[Mesh.ARRAY_INDEX]
	if height < 1.0:
		await frames(50)

func rest_of(i: int) -> Vector3:
	return skeleton.get_bone_global_rest(skeleton.find_bone("Strap%02d" % i)).origin

func moved_head() -> Transform3D:
	return skeleton.get_bone_global_pose(head) * skeleton.get_bone_global_rest(head).affine_inverse()

## The hat as it is drawn, as a solid in the head's rest pose.
func solid(bend := true) -> TriangleMesh:
	var bent: PackedVector3Array = pose.BendHatPoints(points) if bend else points
	var faces := PackedVector3Array()
	for corner in index:
		faces.append(bent[corner])
	var shape := TriangleMesh.new()
	shape.create_from_faces(faces)
	return shape

## Pieces of the drawn tongue that pass through the hat, along its middle and both edges.
func blocked() -> int:
	var shape := solid()
	var into := (skeleton.global_transform * hat.transform * moved_head()).affine_inverse() * tongue_bones.global_transform
	var hits := 0
	for edge in [-0.035, 0.0, 0.035]:
		for link in range(LIPS, 12):
			var a := tongue_bones.get_bone_global_pose(link)
			var b := tongue_bones.get_bone_global_pose(link + 1)
			hits += int(not shape.intersect_segment(into * (a.origin + a.basis.x.normalized() * edge), into * (b.origin + b.basis.x.normalized() * edge)).is_empty())
	return hits

## Points of the top of his head that poke out through the top of the hat, seen along the hat.
func poking(shape: TriangleMesh, seat: Transform3D) -> int:
	var out := 0
	var back := seat.affine_inverse()
	for point in skull:
		out += int(shape.intersect_segment(back * point, back * point + Vector3.UP * 0.6).is_empty())
	return out

func find_skull() -> void:
	var body: MeshInstance3D = player.find_child("NewfieBody", true, false)
	var shape := solid(false)
	skull = []
	for point: Vector3 in body.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if point.y > 0.98 and Vector2(point.x, point.z).length() < 0.13 and not shape.intersect_segment(point, point + Vector3.UP * 0.6).is_empty():
			skull.append(point)

func act(what) -> void:
	if what is String:
		if what[0] == "+":
			Input.action_press(what.substr(1))
		else:
			Input.action_release(what.substr(1))
	elif what.length() > 3.0:
		player.KnockBack(what)
	else:
		var aim: Vector3 = what.normalized()
		player.FaceDirection(aim, 1.0) # As a click does.
		tongue.Fire(player.global_position + Vector3.UP * 1.2 + aim * 30.0, aim)

func play(move: Array, floppy: float, look: bool) -> Dictionary:
	await fresh(move[0], floppy, move[2] if move.size() > 2 else "")
	var out := {"path": [], "hats": [], "step": 0.0, "hat": 0.0, "lift": 0.0, "brim": 0.0, "squash": 0.0, "off": 0.0, "long": 0.0, "hits": 0, "poke": 0, "ticks": 0}
	var last := []
	for tick in 110:
		if move[1].has(tick):
			act(move[1][tick])
		await frames()
		out.path.append([player.global_position, player.velocity, tongue.Tip, tongue.CanFire, tongue.IsAttached, tongue.ShotDirection, player.GameplayState])
		out.hats.append([hat.transform, pose.HatAngle, pose.HatShape()])
		if not look:
			continue
		var shape: Array = pose.HatShape()
		out.lift = maxf(out.lift, shape[0])
		out.brim = maxf(out.brim, absf(shape[1]))
		out.squash = maxf(out.squash, shape[5])
		# How far its top and four sides of its edge go in a tick, seen from his head.
		var seat := moved_head().affine_inverse() * hat.transform * moved_head()
		var marks := []
		for mark in [Vector3(0, 1.18, 0), Vector3(0, 0.88, -0.28), Vector3(0, 1.06, 0.21), Vector3(0.29, 0.95, -0.02), Vector3(-0.29, 0.95, -0.02)]:
			marks.append(seat * pose.BendHat(mark))
		if not last.is_empty() and pose.HatAngle < 0.01 and out.hat < 0.01:
			for i in marks.size():
				out.step = maxf(out.step, marks[i].distance_to(last[i]))
		out.hat = pose.HatAngle
		last = marks
		for side in 2:
			out.off = maxf(out.off, skeleton.get_bone_global_pose(skeleton.find_bone("Strap%02d" % (side * 20))).origin.distance_to(hat.transform * moved_head() * pose.BendHat(rest_of(side * 20))))
		var length := 0.0
		for i in COUNT - 1:
			length += skeleton.get_bone_global_pose(skeleton.find_bone("Strap%02d" % i)).origin.distance_to(skeleton.get_bone_global_pose(skeleton.find_bone("Strap%02d" % (i + 1))).origin)
		if length / rest_length > out.long:
			out.long = length / rest_length
			out.when = [tick, rad_to_deg(pose.HatAngle), pose.HatShape()]
		if view.TongueVisible:
			out.ticks += 1
			out.hits += int(blocked() > 0)
		elif pose.HatAngle < 0.01 and tick % 3 == 0:
			out.poke = maxi(out.poke, poking(solid(), seat))
	return out

func every_move() -> void:
	await fresh(0.05, 1.0)
	find_skull()
	check(skull.size() > 50, "%d points of his head lie under the hat" % skull.size())
	for move in MOVES:
		var off := await play(MOVES[move], 0.0, false)
		var on := await play(MOVES[move], 1.0, true)
		var wild := await play(MOVES[move], 1.5, true)
		check(off.path == on.path and off.path == wild.path, "%s: place, speed, tongue and timing are exactly the same with a stiff, floppy and wild hat" % move)
		var stiff := true
		for now in off.hats:
			stiff = stiff and Array(now[2]).max() == 0.0 and Array(now[2]).min() == 0.0 and (now[1] > 0.0 or now[0] == Transform3D.IDENTITY)
		check(stiff, "%s: at 0 it is the stiff hat, that only flips" % move)
		for one in [["floppy", on, 1.4, 0.16], ["wild", wild, 1.55, 0.18]]:
			var it: Dictionary = one[1]
			var label := "%s, %s" % [move, one[0]]
			check(it.lift > 0.01 or it.brim > 0.15, "%s: it moves (%.2f m off his head, back brim %.2f, crown %.2f)" % [label, it.lift, it.brim, it.squash])
			check(it.hits == 0, "%s: clear of the tongue on %d of %d ticks" % [label, it.ticks - it.hits, it.ticks])
			check(it.off < 0.001 and it.long < one[2], "%s: the strap holds it (%.4f m off, %.2f times as long at most, tick, flip and shape %s)" % [label, it.off, it.long, it.when])
			check(it.step < one[3], "%s: on his head it never jumps (%.3f m a tick at most)" % [label, it.step])
			check(it.poke <= skull.size() * 0.04, "%s: his head stays under it (%d of %d points out)" % [label, it.poke, skull.size()])

func still() -> bool:
	return pose.HatAtRest and hat.transform == Transform3D.IDENTITY and Array(pose.HatShape()).max() == 0.0 and Array(pose.HatShape()).min() == 0.0

func rests() -> void:
	await fresh(0.05, 1.0)
	act(LEVEL)
	await frames(75)
	var ticks := 0
	for i in 240:
		await frames()
		ticks += int(still())
	check(ticks == 240, "standing, it lies quite still a second after a shot (%d of 240 ticks)" % ticks)
	Input.action_press("move_forward")
	await frames(40)
	Input.action_release("move_forward")
	await frames(75)
	check(still(), "and after a run")
	player.global_position += Vector3(60, 0, -40)
	await frames()
	check(still(), "put down somewhere else, it does not stir")
	act(LEVEL)
	await frames(5)
	check(not still(), "it is thrown back")
	player.ResetTongueGrapple()
	check(still(), "a respawn puts it back at once")
	await frames(40)
	act(LEVEL)
	await frames(5)
	var was := [hat.transform, pose.HatShape()]
	paused = true
	for i in 20:
		await process_frame
	check(was == [hat.transform, pose.HatShape()], "it stops with the game")
	paused = false

# A lift that carries him at 6 m/s: it may stir as the lift starts, then it must lie still.
func lifts() -> void:
	for way in [Vector3(6, 0, 0), Vector3(0, 6, 0), Vector3(0, -6, 0)]:
		await fresh(0.05, 1.0)
		player.global_position = Vector3(0, 60.05, 0)
		var lift: AnimatableBody3D = box(Vector3(0, 59.5, 0), Vector3(8, 1, 8), AnimatableBody3D.new())
		await frames(40)
		var ticks := 0
		for i in 150:
			lift.position += way / 60.0
			await frames()
			ticks += int(i >= 70 and still())
		check(player.is_on_floor() and ticks >= 78, "carried at %s m/s it lies still (%d of 80 ticks)" % [way, ticks])

# The same fall, landing and shot at other frame rates.
func rates() -> void:
	var lifts_seen := []
	for rate in [20, 30, 60, 120, 0]:
		Engine.physics_ticks_per_second = rate if rate else 60
		await fresh(12.0, 1.5)
		var most := 0.0
		var brim := 0.0
		var time := 0.0
		var fired := false
		var ticks := 0
		while time < 4.0:
			ticks += 1
			if rate == 0:
				Engine.physics_ticks_per_second = [60, 25, 90, 15][ticks % 4]
			if time > 1.6 and not fired:
				fired = true
				act(LEVEL)
			await frames()
			time += 1.0 / Engine.physics_ticks_per_second
			var shape: Array = pose.HatShape()
			for value in shape:
				brim = maxf(brim, absf(value)) if is_finite(value) else INF
			most = maxf(most, shape[0]) if hat.transform.is_finite() else INF
		lifts_seen.append(most)
		check(most < 0.16 and most > 0.08 and brim < 1.35, "%s: at most %.2f m off his head, bent %.2f" % ["%d frames a second" % rate if rate else "uneven frames", most, brim])
		check(still(), "and still at the end")
	Engine.physics_ticks_per_second = 60

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await every_move()
	await rests()
	await lifts()
	await rates()
	print("HAT RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	let_go()
	world.free()
	quit(0 if failures == 0 else 1)
