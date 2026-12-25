extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/SweaterRuntimeCheck.gd
# His sweater swings like heavy wool: it answers every move, later than the hat, never jumps or flies off him, lets no more
# skin through than the stiff one, lies still when he stands, and changes nothing but how he looks.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const LINING := 24 # Triangles, last in the mesh. As in SweaterBend.
const LEVEL := Vector3(0, 0.1, -1)
const UP := Vector3(0, 1, -0.3)
# Name: height, what happens on which tick, what is near, the least it must move
const MOVES := {
	"run and turn": [0.05, {0: "+move_forward", 40: "-move_forward", 41: "+move_right", 70: "-move_right"}, "", 0.2],
	"jump": [0.05, {0: "+jump", 25: "-jump"}, "", 0.2],
	"somersault": [0.05, {0: "+move_forward", 40: "-move_forward", 41: "+move_backward", 48: "+jump", 80: "-move_backward", 81: "-jump"}, "", 0.5],
	"dash": [8.0, {10: "+air_dash", 12: "-air_dash"}, "", 0.5],
	"slide": [0.05, {0: "+move_forward", 40: "+crouch", 90: "-crouch", 91: "-move_forward"}, "", 0.1],
	"long fall": [15.0, {}, "", 0.6],
	"hit": [0.05, {10: Vector3(3, 6, 6)}, "", 0.2],
	"shot": [0.05, {10: LEVEL}, "", 0.3],
	"shot up": [0.05, {10: UP}, "", 0.2],
	"shot aside": [0.05, {10: Vector3(1, 0.1, 0)}, "", 0.3],
	"falling shot": [15.0, {10: LEVEL}, "", 0.3],
	"falling shot down": [15.0, {10: Vector3(0, -1, -0.4)}, "", 0.3],
	"pull to a wall": [6.0, {10: LEVEL}, "wall", 0.5],
	"wall slide": [7.0, {0: "+move_forward", 45: "+jump", 48: "-jump", 60: "-move_forward"}, "near", 0.2],
}

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var tongue: Node3D
var pose: Node
var skeleton: Skeleton3D
var sweater: MeshInstance3D
var body: MeshInstance3D
var wool := {} # Points, bones and weights of the sweater, and how far each shape moves each point.
var skin := {} # The same for the skin it covers at rest.
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func frames(count := 1) -> void:
	for i in count:
		await observer.stepped

func check(ok: bool, message: String) -> void:
	print("SWEATER: ", "ok   " if ok else "FAIL ", message)
	failures += int(not ok)

func box(at: Vector3, size: Vector3, solid: PhysicsBody3D = StaticBody3D.new()) -> PhysicsBody3D:
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	solid.add_child(shape)
	solid.position = at
	world.add_child(solid)
	return solid

func let_go() -> void:
	for action in ["move_forward", "move_backward", "move_left", "move_right", "jump", "air_dash", "crouch"]:
		Input.action_release(action)

func fresh(height: float, swing: float, extra := "") -> void:
	let_go()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	if extra != "":
		box(Vector3(0, 10, -8 if extra == "wall" else -2), Vector3(12, 20, 2))
	player = PLAYER.instantiate()
	player.position = Vector3(0, height, 0)
	world.add_child(player)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	tongue = player.get_node("TongueGrapple")
	pose = player.get_node("TongueBodyPose")
	pose.SweaterSwing = swing
	skeleton = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	sweater = player.find_child("NewfieSweater", true, false)
	body = player.find_child("NewfieBody", true, false)
	player.FaceDirection(Vector3.FORWARD, 1.0)
	if height < 1.0:
		await frames(60)

func read(mesh: MeshInstance3D) -> Dictionary:
	var data: Array = mesh.mesh.surface_get_arrays(0)
	var bones := []
	for bind in mesh.skin.get_bind_count():
		bones.append(skeleton.find_bone(mesh.skin.get_bind_name(bind)))
	return {"points": data[Mesh.ARRAY_VERTEX], "normals": data[Mesh.ARRAY_NORMAL], "bones": data[Mesh.ARRAY_BONES], "weights": data[Mesh.ARRAY_WEIGHTS], "index": data[Mesh.ARRAY_INDEX], "names": bones,
		"per": data[Mesh.ARRAY_BONES].size() / data[Mesh.ARRAY_VERTEX].size()}

func solid(points: PackedVector3Array) -> TriangleMesh:
	var faces := PackedVector3Array()
	for corner in wool.index.size() - LINING * 3: # The sheet that closes it inside is no cover.
		faces.append(points[wool.index[corner]])
	var shape := TriangleMesh.new()
	shape.create_from_faces(faces)
	return shape

func read_wool() -> void:
	wool = read(sweater)
	var shapes := []
	for shape in sweater.mesh.surface_get_blend_shape_arrays(0):
		var moves := PackedVector3Array()
		for i in wool.points.size():
			moves.append(shape[Mesh.ARRAY_VERTEX][i] - wool.points[i])
		shapes.append(moves)
	wool["shapes"] = shapes
	skin = read(body)
	var covered := []
	var cloth := solid(wool.points)
	for i in skin.points.size():
		if skin.points[i].y < 0.72 and not cloth.intersect_segment(skin.points[i], skin.points[i] + skin.normals[i] * 0.2).is_empty():
			covered.append(i)
	skin["covered"] = covered

func bones_now(part: Dictionary) -> Array:
	return part.names.map(func(bone): return skeleton.get_bone_global_pose(bone) * skeleton.get_bone_global_rest(bone).affine_inverse())

## The sweater as it is drawn, in the space of the skeleton.
func drawn() -> PackedVector3Array:
	var points: PackedVector3Array = wool.points.duplicate()
	for shape in wool.shapes.size():
		var amount := sweater.get_blend_shape_value(shape)
		if amount != 0.0:
			for i in points.size():
				points[i] += wool.shapes[shape][i] * amount
	var moves := bones_now(wool)
	var out := PackedVector3Array()
	for i in points.size():
		var at := Vector3.ZERO
		for slot in range(i * wool.per, (i + 1) * wool.per):
			if wool.weights[slot] > 0.0:
				at += moves[wool.bones[slot]] * points[i] * wool.weights[slot]
		out.append(at)
	return out

## Points of his covered skin that poke through: wool close behind them and none in front. A thigh under a raised hem has
## none behind it and does not count.
func poking(cloth: TriangleMesh) -> int:
	var moves := bones_now(skin)
	var out := 0
	for i: int in skin.covered:
		var at := Vector3.ZERO
		var way := Vector3.ZERO
		for slot in range(i * skin.per, (i + 1) * skin.per):
			if skin.weights[slot] > 0.0:
				at += moves[skin.bones[slot]] * skin.points[i] * skin.weights[slot]
				way += moves[skin.bones[slot]].basis * skin.normals[i] * skin.weights[slot]
		way = way.normalized()
		out += int(cloth.intersect_segment(at, at + way * 0.25).is_empty() and not cloth.intersect_segment(at, at - way * 0.06).is_empty())
	return out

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

func play(move: Array, swing: float, look: bool) -> Dictionary:
	await fresh(move[0], swing, move[2])
	var out := {"path": [], "most": 0.0, "step": 0.0, "bare": 0, "looks": 0, "still": true, "far": 0.0, "what": ""}
	var last: Array = pose.SweaterShape()
	var rest: PackedVector3Array = wool.points
	for tick in 110:
		if move[1].has(tick):
			act(move[1][tick])
		await frames()
		out.path.append([player.global_position, player.velocity, tongue.Tip, tongue.CanFire, tongue.IsAttached, tongue.ShotDirection, player.GameplayState])
		var now: Array = pose.SweaterShape()
		for shape in now.size():
			out.still = out.still and now[shape] == 0.0
			out.most = maxf(out.most, absf(now[shape]))
			if absf(now[shape] - last[shape]) > out.step:
				out.step = absf(now[shape] - last[shape])
				out.what = "%s on tick %d" % [sweater.mesh.get_blend_shape_name(sweater.get_blend_shape_count() - now.size() + shape), tick]
		last = now
		if look and tick % 7 == 5:
			out.looks += 1
			out.bare += poking(solid(drawn()))
			# How far the wool goes from where the bones alone would put it, in the rest pose.
			for i in range(0, rest.size(), 5):
				var off := Vector3.ZERO
				for shape in range(sweater.get_blend_shape_count() - now.size(), sweater.get_blend_shape_count()):
					off += wool.shapes[shape][i] * sweater.get_blend_shape_value(shape)
				out.far = maxf(out.far, off.length())
	return out

func every_move() -> void:
	await fresh(0.05, 1.0)
	read_wool()
	check(skin.covered.size() > 150, "%d points of skin lie under the wool" % skin.covered.size())
	for move in MOVES:
		var off := await play(MOVES[move], 0.0, true)
		var on := await play(MOVES[move], 1.0, true)
		var wild := await play(MOVES[move], 1.5, false)
		check(off.path == on.path and off.path == wild.path, "%s: place, speed, tongue and timing are exactly the same with a stiff, swinging and wild sweater" % move)
		check(off.still, "%s: at 0 it only follows his bones" % move)
		check(on.most > MOVES[move][3], "%s: it swings (%.2f)" % [move, on.most])
		check(on.far < 0.2, "%s: it stays on him (%.2f m from the stiff one at most)" % [move, on.far])
		check(on.step < 0.45 and wild.step < 0.6, "%s: it never jumps (%.2f a tick, wild %.2f, %s)" % [move, on.step, wild.step, on.what])
		var points: float = on.looks * skin.covered.size()
		check(on.bare <= off.bare + points * 0.02, "%s: no more skin through the wool than before (%.1f%% of it, %.1f%% stiff)" % [move, 100.0 * on.bare / points, 100.0 * off.bare / points])

func still() -> bool:
	return Array(pose.SweaterShape()).all(func(amount): return amount == 0.0)

func rests() -> void:
	await fresh(0.05, 1.0)
	act(LEVEL)
	await frames(90)
	var ticks := 0
	for i in 240:
		await frames()
		ticks += int(still())
	check(ticks == 240, "standing, it hangs still a second and a half after a shot (%d of 240 ticks)" % ticks)
	Input.action_press("move_forward")
	await frames(40)
	Input.action_release("move_forward")
	await frames(90)
	check(still(), "and after a run")
	player.global_position += Vector3(60, 0, -40)
	await frames()
	check(still(), "put down somewhere else, it does not stir")
	act(LEVEL)
	await frames(6)
	check(not still(), "a shot kicks it")
	player.ResetTongueGrapple()
	check(still(), "a respawn clears it at once")
	await frames(40)
	act(LEVEL)
	await frames(6)
	var was: Array = pose.SweaterShape()
	paused = true
	for i in 20:
		await process_frame
	check(was == Array(pose.SweaterShape()), "it stops with the game")
	paused = false

func lifts() -> void:
	for way in [Vector3(6, 0, 0), Vector3(0, 6, 0), Vector3(0, -6, 0)]:
		await fresh(0.05, 1.0)
		player.global_position = Vector3(0, 60.05, 0)
		var lift: AnimatableBody3D = box(Vector3(0, 59.5, 0), Vector3(8, 1, 8), AnimatableBody3D.new())
		await frames(40)
		var ticks := 0
		for i in 180:
			lift.position += way / 60.0
			await frames()
			ticks += int(i >= 100 and still())
		check(player.is_on_floor() and ticks == 80, "carried at %s m/s it hangs still (%d of 80 ticks)" % [way, ticks])

# The hat answers first and the wool comes after, so they overlap.
func after_the_hat() -> void:
	await fresh(0.05, 1.0)
	act(LEVEL)
	var hat := [0.0, 0]
	var hem := [0.0, 0]
	for tick in 40:
		await frames()
		if pose.HatAngle > hat[0]:
			hat = [pose.HatAngle, tick]
		var out: float = Array(pose.SweaterShape()).slice(0, 2).max()
		if out > hem[0]:
			hem = [out, tick]
	check(hem[1] > hat[1] + 2, "the hat is thrown first, on tick %d, and the hem swings out after it, on tick %d" % [hat[1], hem[1]])

func rates() -> void:
	for rate in [15, 30, 60, 120, 0]:
		Engine.physics_ticks_per_second = rate if rate else 60
		await fresh(12.0, 1.5)
		var most := 0.0
		var time := 0.0
		var fired := false
		var ticks := 0
		while time < 4.2:
			ticks += 1
			if rate == 0:
				Engine.physics_ticks_per_second = [60, 25, 90, 15][ticks % 4]
			if time > 1.6 and not fired:
				fired = true
				act(LEVEL)
			await frames()
			time += 1.0 / Engine.physics_ticks_per_second
			for amount in pose.SweaterShape():
				most = maxf(most, absf(amount)) if is_finite(amount) else INF
		check(most > 0.5 and most < 1.35, "%s: at most %.2f" % ["%d frames a second" % rate if rate else "uneven frames", most])
		check(still(), "and still at the end")
	Engine.physics_ticks_per_second = 60

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await every_move()
	await rests()
	await lifts()
	await after_the_hat()
	await rates()
	print("SWEATER RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	let_go()
	world.free()
	quit(0 if failures == 0 else 1)
