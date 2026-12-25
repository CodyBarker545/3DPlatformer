extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/TongueRecoilRuntimeCheck.gd
# A shot kicks the whole frog, on the ground and in the air, and changes nothing but how he looks: same tip, path, speed
# and timing with the recoil off, on and wild. It starts at once, never jumps, and leaves nothing behind.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const HOOK = preload("res://Scenes/Interactables/SwingHook.tscn")
const LEVEL := Vector3(0, 0.1, -1)
const REST := Vector3(1.25, 1.25, 1.25)
# Name: height, held key, aim, what is out there, second shots
const SHOTS := {
	"standing": [0.05, "", LEVEL, "", false],
	"standing, up": [0.05, "", Vector3(0, 1, -0.3), "", false],
	"standing, at his feet": [0.05, "", Vector3(0, -1, -0.7), "floor", false],
	"running": [0.05, "move_forward", LEVEL, "", false],
	"running, back": [0.05, "move_forward", Vector3(0.2, 0.2, 1), "", false],
	"falling": [14.0, "", LEVEL, "", false],
	"falling, up": [14.0, "", Vector3(0, 1, -0.3), "", false],
	"falling, down": [14.0, "", Vector3(0, -1, -0.4), "", false],
	"falling, side": [14.0, "move_forward", Vector3(1, 0.1, 0), "", false],
	"wall": [0.05, "", Vector3(0, 0.3, -1), "wall", false],
	"wall in the air": [8.0, "", LEVEL, "wall", false],
	"ring": [8.0, "", Vector3(0, 1, -1), "ring", false],
	"rapid": [0.05, "", LEVEL, "", true],
	"rapid, running": [0.05, "move_forward", LEVEL, "", true],
	"rapid, falling": [60.0, "", LEVEL, "", true],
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
var model: Node3D
var skeleton: Skeleton3D
var bones := []
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func frames(count := 1) -> void:
	for i in count:
		await observer.stepped

func check(ok: bool, message: String) -> void:
	print("TONGUE RECOIL: ", "ok   " if ok else "FAIL ", message)
	failures += int(not ok)

func box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)

func joint(label: String) -> Vector3:
	return player.to_local(skeleton.to_global(skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + label)).origin))

func fire(aim: Vector3) -> void:
	aim = aim.normalized()
	player.FaceDirection(aim, 1.0) # As a click does.
	tongue.Fire(player.global_position + Vector3.UP * 1.2 + aim * 30.0, aim)

func setup(values: Array, recoil: float) -> void:
	Input.action_release("move_forward")
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(200, 1, 200))
	if values[3] == "wall":
		box(Vector3(0, 10, -8), Vector3(12, 20, 2))
	player = PLAYER.instantiate()
	player.position = Vector3(0, values[0], 0)
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")
	pose = player.get_node("TongueBodyPose")
	pose.ShotRecoil = recoil
	model = player.get_node("VisualRoot/FrogHero")
	skeleton = model.get_node("SmartRigArmature/Skeleton3D")
	bones = range(skeleton.get_bone_count()).filter(func(bone): return skeleton.get_bone_name(bone).begins_with("mixamorig"))
	player.FaceDirection(Vector3.FORWARD, 1.0)
	if values[3] == "ring":
		var ring: Node3D = HOOK.instantiate()
		ring.position = player.position + Vector3(0, 1.2, 0) + values[2].normalized() * 6.0
		world.add_child(ring)
	await frames(20 if values[0] < 1.0 else 3)
	if values[1] != "":
		Input.action_press(values[1])
		await frames(35)

func record(values: Array, recoil: float) -> Dictionary:
	await setup(values, recoil)
	if values[4]:
		tongue.AirShots = 0.0
	var out := {"path": [], "joints": [], "body": [], "turn": 0.0, "where": "", "shift": 0.0, "hips": 0.0, "hipstick": 0, "tick2": 0.0, "shots": 0}
	var last := {}
	var held := 0
	var before := joint("Hips")
	var place := joint("Hips")
	fire(values[2])
	for tick in 110:
		await frames()
		if values[4] and tongue.CanFire and tick < 55:
			out.shots += 1
			fire([Vector3(0.6, 0.2, -1), Vector3(0, 1, -0.4), Vector3(-0.6, 0.1, -1)][out.shots % 3])
		out.path.append([tongue.Tip, player.global_position, player.velocity, tongue.CanFire, tongue.IsAttached, player.GameplayState, tongue.ShotDirection])
		held = held + 1 if tongue.IsAttached else 0
		var now := {}
		for bone in bones:
			now[bone] = skeleton.get_bone_pose_rotation(bone).normalized()
			# The yank of a pull is meant to snap.
			if last.has(bone) and (held == 0 or held > 4):
				var turn := rad_to_deg(now[bone].angle_to(last[bone]))
				if turn > out.turn:
					out.turn = turn
					out.where = "%s on tick %d" % [skeleton.get_bone_name(bone), tick]
		last = now
		out.joints.append(now)
		out.body.append(model.transform)
		var hips := joint("Hips")
		out.shift = maxf(out.shift, hips.distance_to(place))
		place = hips
		if hips.distance_to(before) > out.hips and tick < 12:
			out.hips = hips.distance_to(before)
			out.hipstick = tick + 1
	out["rest"] = settled()
	return out

func settled() -> bool:
	for bone in skeleton.get_bone_count():
		if not skeleton.get_bone_pose_scale(bone).is_equal_approx(Vector3.ONE):
			return false
	return model.transform.is_equal_approx(Transform3D(Basis.from_scale(REST), Vector3.ZERO))

func same(a: Array, b: Array) -> bool:
	for tick in a.size():
		if a[tick] != b[tick]:
			return false
	return a.size() == b.size()

func every_shot() -> void:
	for shot in SHOTS:
		var off := await record(SHOTS[shot], 0.0)
		var on := await record(SHOTS[shot], 1.0)
		var wild := await record(SHOTS[shot], 1.5)
		check(same(off.path, on.path) and same(off.path, wild.path), "%s: tip, path, speed, state and timing are exactly the same with the recoil" % shot)
		if off.rest: # On the ring he is still swinging.
			check(on.rest and wild.rest, "%s: nothing of it is left afterwards" % shot)
		var last: int = on.joints.size() - 1
		var left := 0.0
		for bone in bones:
			left = maxf(left, rad_to_deg(on.joints[last][bone].angle_to(off.joints[last][bone])))
		if SHOTS[shot][3] == "":
			check(left < 0.1, "%s: every joint is back in the movement's own pose (%.4f degrees)" % [shot, left])
		check(on.turn < maxf(60.0, off.turn + 10.0), "%s: no joint jumps, at most %.0f degrees a tick (%s), %.0f without" % [shot, on.turn, on.where, off.turn])
		check(on.shift < 0.35, "%s: his hips move at most %.2f m a tick, %.2f without" % [shot, on.shift, off.shift])
		check(on.hips > off.hips + 0.1 or SHOTS[shot][3] != "" or SHOTS[shot][1] != "", "%s: he is shoved %.2f m, %.2f without, at its height on tick %d" % [shot, on.hips, off.hips, on.hipstick])

# Peak of a shot. Shoved is where his hips go, tip how far his back leans away from the shot.
func peak(values: Array, recoil := 1.0) -> Dictionary:
	await setup(values, recoil)
	var before := {}
	for label in ["Hips", "Head", "LeftFoot", "RightFoot"]:
		before[label] = joint(label)
	fire(values[2])
	var out := {"first": 0.0, "tip": 0.0, "feet": 0.0, "sink": 0.0, "rise": -INF, "swing": 0.0, "late": 0.0}
	for tick in 30:
		await frames()
		var hips := joint("Hips")
		if tick == 1:
			out.first = hips.distance_to(before.Hips)
		var up := model.transform.basis.y.normalized()
		out.tip = maxf(out.tip, rad_to_deg(up.angle_to(Vector3.UP)))
		out.sink = maxf(out.sink, before.Hips.y - hips.y)
		out.rise = maxf(out.rise, hips.y - before.Hips.y)
		for foot in ["LeftFoot", "RightFoot"]:
			out.feet = maxf(out.feet, joint(foot).distance_to(before[foot]))
			out.swing = maxf(out.swing, joint(foot).y - before[foot].y)
	return out

func ground_and_air() -> void:
	var ground := await peak([0.05, "", LEVEL, "", false])
	var air := await peak([14.0, "", LEVEL, "", false])
	check(ground.first > 0.05 and air.first > 0.05, "he is moving two ticks after the button (%.2f and %.2f m)" % [ground.first, air.first])
	check(air.tip > ground.tip + 15.0, "in the air he tips right over, %.0f degrees, on the ground %.0f" % [air.tip, ground.tip])
	check(air.swing > ground.swing + 0.2, "in the air his feet fly up %.2f m, on the ground %.2f" % [air.swing, ground.swing])
	var up := await peak([0.05, "", Vector3(0, 1, -0.2), "", false])
	var down := await peak([14.0, "", Vector3(0, -1, -0.4), "", false])
	check(up.sink > 0.15, "a shot up presses him %.2f m down" % up.sink)
	check(down.rise > 0.15, "a shot down kicks him %.2f m up" % down.rise)

# The run owns his feet: with the recoil they are where the run alone would have them.
func feet_keep_running() -> void:
	var tracks := []
	for recoil in [0.0, 1.0]:
		await setup([0.05, "move_forward", LEVEL, "", false], recoil)
		fire(LEVEL)
		var track := []
		for tick in 40:
			await frames()
			track.append([joint("LeftFoot"), joint("RightFoot")])
		tracks.append(track)
	var gap := 0.0
	for tick in 40:
		for foot in 2:
			gap = maxf(gap, tracks[0][tick][foot].distance_to(tracks[1][tick][foot]))
	check(gap < 0.05, "running, his feet stay within %.3f m of the run" % gap)

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await every_shot()
	await ground_and_air()
	await feet_keep_running()
	# A respawn in the middle leaves nothing.
	await setup([0.05, "", LEVEL, "", false], 1.0)
	fire(LEVEL)
	await frames(4)
	check(pose.RecoilAmount > 0.5 and not settled(), "he is in the middle of it (%.2f)" % pose.RecoilAmount)
	player.ResetTongueGrapple()
	check(pose.RecoilAmount == 0.0 and settled(), "a respawn clears it at once")
	Input.action_release("move_forward")
	print("TONGUE RECOIL RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
