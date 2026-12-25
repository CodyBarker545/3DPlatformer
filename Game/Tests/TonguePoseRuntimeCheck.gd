extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/TonguePoseRuntimeCheck.gd
# The tongue shot and pull poses show at the right time, hand over cleanly, and change no result:
# every shot is run with the poses on and off and must give the same tip, path and timing.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const CATCH := 4
const HANG := 5
# Name: start, aim, seconds of running first, wall top
const SHOTS := {
	"standing": [Vector3(0, 0.05, 0), Vector3(1, 3, -7), 0.0, 20.0],
	"running miss": [Vector3(0, 0.05, 0), Vector3(40, 3, 0), 0.3, 20.0],
	"running hit": [Vector3(0, 0.05, 3), Vector3(0, 4, -7), 0.3, 20.0],
	"air level": [Vector3(0, 3, 0), Vector3(0, 4, -7), 0.0, 20.0],
	"air up": [Vector3(0, 3, 0), Vector3(1, 10, -7), 0.0, 20.0],
	"air down": [Vector3(0, 3, 0), Vector3(0, 0, -5), 0.0, 20.0],
	"ledge": [Vector3(0, 3, 0), Vector3(0, 9.6, -7), 0.0, 10.0],
	"behind": [Vector3(0, 3, 0), Vector3(0, 3, 20), 0.0, 20.0],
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
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func frames(count := 1) -> void:
	for frame in count:
		await observer.stepped

func check(ok: bool, message: String) -> void:
	print("TONGUE POSE CHECK: ", "PASS " if ok else "FAIL ", message)
	if not ok:
		failures += 1
		push_error(message)

func box(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.position = center
	var collision := CollisionShape3D.new()
	collision.shape = BoxShape3D.new()
	collision.shape.size = size
	body.add_child(collision)
	world.add_child(body)

func setup(start: Vector3, wall_top: float, strength: float) -> void:
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	box(Vector3(0, -0.5, 0), Vector3(100, 1, 100))
	box(Vector3(0, wall_top * 0.5, -8), Vector3(12, wall_top, 2))
	player = PLAYER.instantiate()
	player.position = start
	world.add_child(player)
	tongue = player.get_node("TongueGrapple")
	tongue.Range = 12.0 # These shots are laid out for 12 m. The length in play is shorter.
	pose = player.get_node("TongueBodyPose")
	pose.Strength = strength
	model = player.get_node("VisualRoot/FrogHero")
	skeleton = model.get_node("SmartRigArmature/Skeleton3D")

func fire(aim: Vector3) -> void:
	tongue.Fire(aim, (aim - player.global_position).normalized())

func joint(label: String) -> Vector3:
	return player.to_local(skeleton.to_global(
		skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + label)).origin))

func record(shot: String, strength: float) -> Dictionary:
	var values: Array = SHOTS[shot]
	setup(values[0], values[3], strength)
	await frames(12 if values[0].y < 1.0 else 3)
	if values[2] > 0.0:
		var action := "move_right" if shot == "running miss" else "move_forward"
		Input.action_press(action)
		await frames(roundi(values[2] * 60.0))
	fire(values[1])
	var track := []
	var marks := {"shot": 0.0, "pull": 0.0, "attached": false, "handover": 0.0, "settled": true}
	for frame in 90:
		await frames()
		# A second shot starts while the last reaction may still be fading.
		if shot == "running miss" and tongue.CanFire and frame < 40:
			fire(Vector3(player.position.x + 30, 1.4, 0))
		track.append([tongue.Tip, player.global_position, player.velocity,
			tongue.CanFire, tongue.IsAttached, player.GameplayState])
		marks.shot = maxf(marks.shot, pose.ShotWeight)
		marks.pull = maxf(marks.pull, pose.PullWeight)
		marks.attached = marks.attached or tongue.IsAttached
		if player.IsWallSliding or player.GameplayState == HANG:
			marks.handover = maxf(marks.handover, pose.PullWeight)
	marks.settled = pose.PullWeight == 0.0 and pose.ShotWeight == 0.0 \
		and model.transform.is_equal_approx(Transform3D(Basis.from_scale(Vector3.ONE * 1.25), Vector3.ZERO))
	Input.action_release("move_right")
	Input.action_release("move_forward")
	return {"track": track, "marks": marks}

func greatest_gap(a: Array, b: Array) -> float:
	var gap := 0.0
	for frame in a.size():
		for value in 6:
			if value < 3:
				gap = maxf(gap, a[frame][value].distance_to(b[frame][value]))
			elif a[frame][value] != b[frame][value]:
				return INF
	return gap

func same_results() -> void:
	for shot in SHOTS:
		var plain := await record(shot, 0.0)
		var posed := await record(shot, 1.0)
		var gap := greatest_gap(plain.track, posed.track)
		check(gap < 0.0001, "%s: same tip, path and timing with the poses (%.6f)" % [shot, gap])
		var marks: Dictionary = posed.marks
		check(marks.shot == 1.0, "%s: the shot reaction shows" % shot)
		if marks.attached:
			check(marks.pull > 0.8, "%s: the pull pose shows (%.2f)" % [shot, marks.pull])
		check(marks.handover < 0.05, "%s: the wall or ledge takes over from the pull (%.2f)" % [shot, marks.handover])
		check(marks.settled, "%s: both poses are gone afterwards" % shot)

func shot_and_pull_shape() -> void:
	setup(Vector3(0, 3, 0), 20.0, 1.0)
	await frames(3)
	var head_before := joint("Head")
	fire(Vector3(0, 6, -7))
	await frames(2)
	check(joint("Head").distance_to(head_before) > 0.03, "the head moves within two ticks of the shot")
	while not tongue.IsAttached:
		await frames()
	await frames(8)
	# He faces -Z here and digs his heels in, so his feet are ahead of his hips and his back leans away from the wall.
	var hips := joint("Hips")
	check(joint("Neck").z - hips.z > 0.05, "he leans back from where he is going (%.2f m)" % (joint("Neck").z - hips.z))
	for side in ["Left", "Right"]:
		var foot := joint(side + "Foot")
		check(hips.z - foot.z > 0.15 and foot.y < joint("Head").y, "%s heel is out in front of his hips (%.2f m)" % [side, hips.z - foot.z])
	var mouth: Node3D = player.get_node("VisualRoot/JawAttachment/TongueRoot")
	check(tongue.get_node("TongueView").DrawnRoot.distance_to(mouth.global_position) < 0.03, "the drawn tongue still starts at the mouth")

# Pull after pull into a wall: he fights each one another way, in every direction, with sane joints, and the same every run.
func fights_the_pull() -> void:
	var takes := []
	for take in 2:
		setup(Vector3(0, 6, 3), 20.0, 1.0)
		await frames(3)
		var ways := {}
		var track := []
		var pop := 0.0
		var popped := ""
		var knee := 180.0
		var frantic := 999.0
		var flat := 0.0
		for shot in 9:
			var aim: Vector3 = [Vector3(0, 7, -7), Vector3(4, 9, -7), Vector3(-5, 4, -7), Vector3(1, 11, -7), Vector3(3, 0, -4)][shot % 5]
			place(Vector3(0, 6, 3))
			await frames(4)
			fire(aim)
			var last := {}
			var pulled := 0
			var moved := 0.0
			for frame in 100:
				await frames()
				if tongue.IsAttached:
					pulled += 1
					ways[pose.PullName] = true
				flat = maxf(flat, pose.Squash)
				for side in ["Left", "Right"]:
					var hip := joint(side + "UpLeg")
					var bend := joint(side + "Leg")
					var foot := joint(side + "Foot")
					knee = minf(knee, 180.0 - rad_to_deg((bend - hip).angle_to(foot - bend)))
				for bone in skeleton.get_bone_count():
					if not skeleton.get_bone_name(bone).begins_with("mixamorig"):
						continue
					var now := skeleton.get_bone_pose_rotation(bone).normalized()
					# The yank itself is meant to snap.
					if last.has(bone) and (pulled == 0 or pulled > 4):
						var step := rad_to_deg(now.angle_to(last[bone]))
						if step > pop:
							pop = step
							popped = "%s, shot %d, tick %d of the pull, %s" % [skeleton.get_bone_name(bone), shot, pulled, pose.PullName]
					if last.has(bone) and pulled > 0 and pulled <= 10 and skeleton.get_bone_name(bone).ends_with("Leg"):
						moved += rad_to_deg(now.angle_to(last[bone]))
					last[bone] = now
				track.append(skeleton.get_bone_pose_rotation(skeleton.find_bone("mixamorig_LeftArm")))
				track.append(skeleton.get_bone_pose_rotation(skeleton.find_bone("mixamorig_RightLeg")))
			frantic = minf(frantic, moved)
			check(pose.PullWeight == 0.0 and settled(), "pull %d: nothing of it is left afterwards" % shot)
		takes.append(track)
		if take > 0:
			continue
		check(ways.size() == 3, "he fights in three ways (%s)" % [ways.keys()])
		check(pop < 60.0, "no joint jumps in one tick (%.0f degrees, %s)" % [pop, popped])
		check(knee > 25.0, "knees fold no tighter than %.0f degrees" % knee)
		check(frantic > 500.0, "his legs are frantic within the first ten ticks (%.0f degrees altogether)" % frantic)
		check(flat > 0.3 and flat < 0.9, "the wall flattens him for a moment (%.2f)" % flat)
	var same := true
	for i in takes[0].size():
		same = same and takes[0][i].is_equal_approx(takes[1][i])
	check(same, "the same pulls look the same twice")

func place(at: Vector3) -> void:
	player.global_position = at
	player.velocity = Vector3.ZERO
	tongue.Recharge()

func settled() -> bool:
	for bone in skeleton.get_bone_count():
		if not skeleton.get_bone_pose_scale(bone).is_equal_approx(Vector3.ONE):
			return false
	return pose.Squash == 0.0 and model.transform.is_equal_approx(Transform3D(Basis.from_scale(Vector3.ONE * 1.25), Vector3.ZERO))

func cut_short() -> void:
	for how in ["the wall vanishes", "a hit", "a respawn"]:
		setup(Vector3(0, 6, 3), 20.0, 1.0)
		await frames(3)
		fire(Vector3(0, 7, -7))
		while not tongue.IsAttached:
			await frames()
		await frames(8)
		check(pose.PullWeight == 1.0 and not settled(), "%s: he is in the middle of a pull" % how)
		match how:
			"the wall vanishes": world.get_child(1).free()
			"a hit": player.KnockBack(Vector3(3, 6, 6))
			"a respawn": player.ResetTongueGrapple()
		if how != "a respawn":
			await frames(30)
		check(pose.PullWeight == 0.0 and settled(), "%s: nothing of it is left" % how)

# Dragged along the floor, the lowest part of him skids on it: not through it, not above it.
func skids() -> void:
	setup(Vector3(0, 0.05, 3), 20.0, 1.0)
	await frames(12)
	fire(Vector3(0, 0.45, -7))
	var ticks := 0
	var low := INF
	var high := -INF
	for frame in 60:
		await frames()
		if not tongue.IsAttached or not player.is_on_floor() or pose.PullWeight < 1.0:
			continue
		ticks += 1
		var least := INF
		for label in ["LeftFoot", "RightFoot", "LeftToe_End", "RightToe_End"]:
			least = minf(least, joint(label).y)
		least = minf(least, joint("Hips").y - 0.15)
		low = minf(low, least)
		high = maxf(high, least)
	check(ticks > 5 and low > 0.03 and high < 0.07, "dragged over the floor, he skids on it (%d ticks, %.2f to %.2f m)" % [ticks, low, high])

func wall_and_ledge() -> void:
	setup(Vector3(0, 6, -6.3), 20.0, 1.0)
	player.velocity = Vector3(0, -1, -6)
	Input.action_press("move_forward")
	for frame in 40:
		await frames()
		if player.IsWallSliding:
			break
	var tree: AnimationTree = player.get_node("AnimationTree")
	await frames(3)
	var wall := -7.0 - player.global_position.z
	var low := {"LeftHand": INF, "RightHand": INF, "LeftToe_End": INF, "RightToe_End": INF}
	var high := {"LeftHand": -INF, "RightHand": -INF}
	var gap := {"LeftHand": INF, "RightHand": INF, "LeftToe_End": INF, "RightToe_End": INF}
	var both_hands_off := false
	for frame in 14:
		await frames()
		if tree.get("parameters/WallSlidePose/blend_amount") < 1.0:
			break # Fading back to the fall.
		for label in low:
			var at := joint(label)
			gap[label] = minf(gap[label], absf(at.z - wall))
			low[label] = minf(low[label], at.y)
			if label in high:
				high[label] = maxf(high[label], at.y)
		# One hand lets go at a time, so he always has a grip.
		both_hands_off = both_hands_off or minf(joint("LeftHand").z, joint("RightHand").z) - wall > 0.12
	for label in gap:
		check(gap[label] < 0.1, "%s grips the wall (%.3f m)" % [label, gap[label]])
	check(not both_hands_off, "one hand always holds the wall")
	check(high.LeftHand - low.LeftHand > 0.06, "a hand slips and grabs again during the slide (%.3f m)" % (high.LeftHand - low.LeftHand))

	setup(Vector3(0, 3.4, -6), 4.6, 1.0)
	player.velocity = Vector3(0, -1, -6)
	for frame in 60:
		await frames()
		if player.GameplayState == HANG:
			break
	check(player.GameplayState == HANG, "reaches the ledge")
	Input.action_release("move_forward")
	await frames(5)
	var hands := {"LeftHand": joint("LeftHand"), "RightHand": joint("RightHand")}
	var slip := 0.0
	# A shot while hanging may turn the head but not the hands.
	fire(Vector3(8, 6, 8))
	for frame in 15:
		await frames()
		for label in hands:
			slip = maxf(slip, joint(label).distance_to(hands[label]))
	check(pose.ShotWeight > 0.0 and slip < 0.005, "hands hold the ledge through a shot (%.4f m)" % slip)

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await same_results()
	await shot_and_pull_shape()
	await fights_the_pull()
	await cut_short()
	await skids()
	await wall_and_ledge()
	print("TONGUE POSE RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
