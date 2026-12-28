extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/SwingPoseRuntimeCheck.gd
# How he looks on a hook: he kicks, grabs his tongue and never settles, yet the legs follow the real swing, joints stay sane, the leap plays and hands over to the fall,
# his hat clears the way for a shot, everything goes back afterward, and none of it changes where he goes.
const HIGH := Vector3(0, 7, -5)
const FALLING := "Falling"
var failures := 0
var checks := 0
var pose: Node
var skeleton: Skeleton3D
var model: Node3D
var hat: MeshInstance3D
var pops := {}
var knees := {"least": 999.0, "most": 0.0, "side": 0.0}
var last := {}

func check(ok: bool, message: String) -> bool:
	checks += 1
	print("SWING POSE: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1
	return ok

func find_parts() -> void:
	pose = player.get_node("TongueBodyPose")
	model = player.get_node("VisualRoot/FrogHero")
	skeleton = model.get_node("SmartRigArmature/Skeleton3D")
	hat = player.find_child("NewfieHat", true, false)
	last = {}

func joint(name: String) -> Vector3:
	return skeleton.to_global(skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + name)).origin)

# Metres his feet are ahead of his hips, across his own body.
func feet_ahead() -> float:
	var feet := (joint("LeftFoot") + joint("RightFoot")) * 0.5 - joint("Hips")
	return feet.dot(model.global_basis.z.normalized())

# Knees fold only backward and never past what a leg can do. No bone jumps between ticks.
func look_at_joints(label: String) -> void:
	for side in ["Left", "Right"]:
		var thigh := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_%sUpLeg" % side))
		var shin := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_%sLeg" % side))
		var foot := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_%sFoot" % side))
		var upper := (shin.origin - thigh.origin).normalized()
		var lower := (foot.origin - shin.origin).normalized()
		knees.least = minf(knees.least, 180.0 - rad_to_deg(upper.angle_to(lower)))
		knees.most = maxf(knees.most, 180.0 - rad_to_deg(upper.angle_to(lower)))
		# How far the shin is twisted on the thigh, about its own length.
		var local := skeleton.get_bone_pose_rotation(skeleton.find_bone("mixamorig_%sLeg" % side))
		var from_rest := skeleton.get_bone_rest(skeleton.find_bone("mixamorig_%sLeg" % side)).basis.get_rotation_quaternion().inverse() * local
		knees.side = maxf(knees.side, absf(rad_to_deg(2.0 * atan2(from_rest.y, from_rest.w)) if absf(from_rest.w) > 0.01 else 0.0))
	for bone in skeleton.get_bone_count():
		var name := skeleton.get_bone_name(bone)
		if not name.begins_with("mixamorig"):
			continue
		var now := skeleton.get_bone_pose_rotation(bone).normalized()
		if last.has(bone):
			var step := rad_to_deg(now.angle_to(last[bone]))
			if step > pops.get(label, [0.0])[0]:
				pops[label] = [snappedf(step, 0.1), name, pose.BeatName]
		last[bone] = now

func follow_the_swing() -> void:
	await fresh(Vector3(0, 0.05, 9))
	find_parts()
	var ring := hook(HIGH)
	await frames(2)
	await enter("run", ring)
	var longest := 1.0
	var showing := 0
	var behind := []
	var ahead_of := []
	for i in 400:
		await frames()
		look_at_joints("catch" if i < 14 else "swing")
		longest = maxf(longest, model.basis.y.length() / 1.25)
		showing += int(pose.SwingWeight == 1.0)
		if i < 60:
			continue
		var angle: float = player.SwingAhead
		var out := feet_ahead()
		if angle < -30 and angle > -50 and player.SwingSpeedAhead > 0:
			behind.append(out)
		if angle > 40 and angle < 55 and player.SwingSpeedAhead > 0:
			ahead_of.append(out)
	check(showing > 390, "the hanging pose shows all the way (%d of 400 ticks)" % showing)
	check(longest > 1.12 and longest < 1.45, "the catch stretches him (%.2f times)" % longest)
	check(not behind.is_empty() and behind.max() < -0.1, "coming down, his feet trail behind (%.2f to %.2f m)" % [behind.min(), behind.max()])
	check(not ahead_of.is_empty() and ahead_of.min() > 0.05, "going up, they float ahead (%.2f to %.2f m)" % [ahead_of.min(), ahead_of.max()])
	# In line with the tongue: his middle to his neck points up it.
	await until(func(): return player.SwingAhead > 25 and player.SwingAhead < 40)
	var body: Vector3 = joint("Neck") - joint("Hips")
	var off := rad_to_deg(body.angle_to(tongue.Tip - joint("Hips")))
	check(off < 25.0, "his body hangs in line with the tongue (%.0f degrees off)" % off)

# A long and a short tongue swing at different rates. His legs must keep up with both, a moment late. They hang down
# at the top of a high swing on purpose, so only the middle of the arc counts.
func keeps_time() -> void:
	for height in [7.0, 4.5]:
		await fresh(Vector3(0, 0.05, 9))
		find_parts()
		var ring := hook(Vector3(0, height, -5))
		await frames(2)
		await enter("run", ring)
		var angle := []
		var feet := []
		for i in 400:
			await frames()
			angle.append(player.SwingAhead)
			feet.append(feet_ahead())
		var best := 0.0
		var late := 0
		var turns := 0
		for i in range(61, 400):
			turns += int(signf(angle[i]) != signf(angle[i - 1]))
		for lag in 20:
			var both := 0.0
			var one := 0.0
			var other := 0.0
			for i in range(60, 400):
				if absf(angle[i]) < 50.0:
					both += angle[i - lag] * feet[i]
					one += angle[i - lag] * angle[i - lag]
					other += feet[i] * feet[i]
			if both / sqrt(one * other) > best:
				best = both / sqrt(one * other)
				late = lag
		check(player.IsSwinging and best > 0.75, "hook at %.1f m, %d passes: his legs keep time with the swing, %d ticks late (fit %.2f)" % [height, turns, late, best])
		let_go_all()

func until(ready: Callable, limit := 300) -> void:
	for i in limit:
		if ready.call():
			return
		await frames()

func leap(angle: float) -> void:
	await fresh(Vector3(0, 0.05, 9))
	find_parts()
	var ring := hook(HIGH)
	await frames(2)
	await enter("run", ring)
	await until(func(): return ahead(ring) >= angle)
	last = {}
	look_at_joints("leap")
	hold("jump")
	var most := 0.0
	var behind := 0.0
	var width := 0.0
	var shown := 0
	var over := false
	var tucked := 0.0
	for i in 200:
		await frames()
		if player.is_on_floor():
			break
		look_at_joints("leap")
		most = maxf(most, pose.LeapWeight)
		shown += int(pose.LeapWeight == 1.0)
		if pose.LeapWeight == 1.0:
			var feet := (joint("LeftFoot") + joint("RightFoot")) * 0.5
			behind = maxf(behind, feet.z - joint("Hips").z) # He flies toward -z.
			width = maxf(width, absf(joint("LeftHand").x - joint("RightHand").x))
		if pose.LeapWeight == 0.0 and i > 5 and not over:
			over = true
			tucked = player.velocity.y
	hold("jump", false)
	check(most == 1.0 and shown > 12, "let go at %.0f: the leap shows at once (%d ticks)" % [angle, shown])
	check(behind > 0.3 and width > 0.9, "let go at %.0f: legs straight behind (%.2f m), arms wide (%.2f m)" % [angle, behind, width])
	check(over and tucked < 0.0 and pose.SwingWeight == 0.0 and model.transform.is_equal_approx(rest()), "let go at %.0f: it hands over to the fall before he lands" % angle)

# Twenty seconds on one hook. He must fight it in several ways, hold on to the real tongue, never repeat a stretch of
# it, stay within his joints, and do exactly the same the next time.
func fights_it() -> void:
	var takes := []
	for take in 2:
		await fresh(Vector3(0, 0.05, 9))
		find_parts()
		var ring := hook(HIGH)
		await frames(2)
		await enter("run", ring)
		var track := []
		var beats := []
		var seen := {}
		var held := 0
		var off := 0.0
		var stillest := 999.0
		var calmest := 999.0
		var moved := 0.0
		var spots := {}
		for i in 1200:
			await frames()
			look_at_joints("long hang")
			var beat: String = pose.BeatName
			if beats.is_empty() or beats[-1][0] != beat:
				beats.append([beat, i])
			seen[beat] = seen.get(beat, 0) + 1
			for side in ["Left", "Right"]:
				if pose.get(side + "Grip") >= 1.0:
					held += 1
					var from: Vector3 = tongue.get_node("TongueView").DrawnRoot
					var way: Vector3 = (tongue.Tip - from).normalized()
					var to_hand := joint(side + "Hand") - from
					off = maxf(off, (to_hand - way * to_hand.dot(way)).length())
			for name in ["LeftHand", "RightHand", "LeftFoot", "RightFoot"]:
				var at: Vector3 = model.to_local(joint(name))
				if spots.has(name):
					moved += at.distance_to(spots[name])
				spots[name] = at
			if i % 30 == 29:
				if beat == "Limp":
					calmest = minf(calmest, moved)
				elif beats[-1][1] < i - 30:
					stillest = minf(stillest, moved)
				moved = 0.0
			track.append(skeleton.get_bone_pose_rotation(skeleton.find_bone("mixamorig_LeftLeg")))
			track.append(skeleton.get_bone_pose_rotation(skeleton.find_bone("mixamorig_RightForeArm")))
		takes.append(track)
		if take > 0:
			continue
		check(seen.size() == 6 and seen.Kick > 300 and seen.Kick < 900, "20 s: he does all of it (%s)" % seen)
		check(held > 200 and off < 0.14, "20 s: his hands stay on his tongue (%.2f m off at most, %d ticks)" % [off, held])
		check(stillest > 0.5 and calmest > 0.1, "20 s: his hands and feet never rest (%.1f m in the calmest half second, %.1f m worn out)" % [stillest, calmest])
		var closest := 999.0
		for lag in range(60, 600, 2): # In ticks. Half of the hang laid over the other half.
			var apart := 0.0
			for i in range(0, 1200, 6):
				apart += rad_to_deg(track[i].angle_to(track[i + lag * 2]))
			closest = minf(closest, apart / 200.0)
		check(closest > 10.0, "20 s: no stretch of it comes round again (%.0f degrees apart at the closest)" % closest)
	var same := true
	for i in takes[0].size():
		same = same and takes[0][i].is_equal_approx(takes[1][i])
	check(same, "20 s: the same play looks the same twice")
	let_go_all()

func rest() -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3.ONE * 1.25), Vector3.ZERO)

# Falling, the hat may strain at its strap, so then only the flip has to be gone.
func gone(falling := false) -> bool:
	return pose.SwingWeight == 0.0 and pose.LeapWeight == 0.0 and pose.HatAngle == 0.0 \
		and (hat.transform.is_equal_approx(Transform3D.IDENTITY) or falling and on_his_head()) and model.transform.is_equal_approx(rest()) and bones_back()

# The parts no movement clip keys: sizes, his neck and his fingers.
func bones_back() -> bool:
	for bone in skeleton.get_bone_count():
		if not skeleton.get_bone_pose_scale(bone).is_equal_approx(Vector3.ONE):
			return false
	var head := skeleton.find_bone("mixamorig_Head")
	var finger := skeleton.find_bone("mixamorig_LeftHandIndex1")
	return skeleton.get_bone_pose_position(head).is_equal_approx(skeleton.get_bone_rest(head).origin) \
		and skeleton.get_bone_pose_rotation(finger).angle_to(skeleton.get_bone_rest(finger).basis.get_rotation_quaternion()) < 0.01

func on_his_head() -> bool:
	var top := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_HeadTop_End")).origin
	return (hat.transform * top).distance_to(top) < 0.2

func on_hook() -> Node3D:
	await fresh(Vector3(0, 0.05, 9))
	find_parts()
	var ring := hook(HIGH)
	await frames(2)
	await enter("run", ring)
	await frames(15)
	return ring

func goes_back() -> void:
	await on_hook()
	check(not gone(), "the pose and the hat show while he swings")
	player.ResetTongueGrapple()
	check(gone(), "a respawn clears all of it at once")
	await on_hook()
	player.KnockBack(Vector3(3, 6, 6))
	await frames(6)
	check(pose.SwingWeight == 0.0 and pose.LeapWeight == 0.0, "a hit ends the swing pose, with no leap")
	await frames(40)
	check(gone(not player.is_on_floor()), "and nothing of it is left")
	var ring := await on_hook()
	await frames(20)
	ring.free()
	await frames(80) # He drops to the floor of the pit, and his hat settles from that.
	check(not player.IsSwinging and gone(not player.is_on_floor()), "a hook that vanishes lets go of all of it")
	await on_hook()
	await tap("jump")
	await frames(5)
	check(pose.LeapWeight == 1.0, "he leaps")
	player.KnockBack(Vector3(3, 6, 6))
	await frames(6)
	check(pose.LeapWeight == 0.0, "a hit ends the leap")
	await on_hook()
	await tap("jump")
	await frames(6)
	await tap("air_dash")
	await frames(5)
	check(pose.LeapWeight == 0.0, "so does the dash")

func hat_clears_the_shot() -> void:
	for kind in ["standing", "running", "in the air"]:
		await fresh(Vector3(0, 0.05, 1), false)
		find_parts()
		if kind != "standing":
			hold("move_forward")
			await frames(30)
		if kind == "in the air":
			hold("jump")
			await frames(12)
		for up in [false, true]:
			var aim := Vector3(0, 0.95 if up else 0.1, -0.3 if up else -1.0).normalized()
			player.FaceDirection(Vector3.FORWARD, 1.0)
			tongue.Fire(player.global_position + Vector3.UP + aim * 40.0, aim)
			await frames(5)
			var open := rad_to_deg(pose.HatAngle)
			check(open > 70.0, "%s, shot %s: the hat is flipped back (%.0f degrees)" % [kind, "up" if up else "forward", open])
			await until(func(): return tongue.CanFire, 60)
			await frames(30)
			# It bobs with every step and lifts in the air, so only standing does it lie quite still.
			if kind == "standing":
				check(hat.transform.is_equal_approx(Transform3D.IDENTITY), "and back on his head half a second after (%s)" % hat.transform)
			else:
				check(pose.HatAngle < 0.1 and on_his_head(), "and back on his head half a second after")
		let_go_all()

# The same inputs with the poses on and off: every place, speed and tongue tip must match, through a shot out of the leap.
func same_result() -> void:
	var tracks := []
	for strength in [0.0, 1.0]:
		await fresh(Vector3(0, 0.05, 9))
		find_parts()
		pose.Strength = strength
		var first := hook(HIGH)
		var second := hook(HIGH + Vector3(0, 0, -10))
		await frames(2)
		await enter("run", first)
		var track := []
		var shots := 0
		for i in 160:
			if i == 28:
				hold("jump")
			if i == 32:
				hold("jump", false)
			if i in [44, 90] and tongue.CanFire:
				shots += 1
				var at := second.global_position if i == 44 else player.global_position + Vector3(2, 9, -9)
				tongue.Fire(at, (at - player.global_position).normalized())
			if i == 80:
				await tap("jump")
			await frames()
			track.append([player.global_position, player.velocity, tongue.Tip])
		tracks.append(track)
		let_go_all()
		check(shots == 2, "strength %.0f: both later shots go off" % strength)
	var gap := 0.0
	for i in tracks[0].size():
		for part in 3:
			gap = maxf(gap, tracks[0][i][part].distance_to(tracks[1][i][part]))
	check(gap < 0.0001, "same path, speed and tongue with the poses on and off (%.6f)" % gap)

func run() -> void:
	await follow_the_swing()
	await keeps_time()
	await fights_it()
	for angle in [5.0, 45.0, 72.0]:
		await leap(angle)
	await goes_back()
	await hat_clears_the_shot()
	await same_result()
	check(knees.least > 25.0 and knees.most <= 180.0, "knees fold no tighter than %.0f degrees" % knees.least)
	check(knees.side < 45.0, "and never twist more than %.0f" % knees.side)
	for label in pops:
		check(pops[label][0] < 50.0, "%s: no joint jumps in one tick (%s)" % [label, pops[label]])
	print("SWING POSE: %d checks, %d failures" % [checks, failures])
	let_go_all()
	world.free()
	quit(1 if failures else 0)
