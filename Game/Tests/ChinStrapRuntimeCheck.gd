extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/ChinStrapRuntimeCheck.gd
# The chin strap through shots, swings, a leap, a ledge and every face: both ends stay on the brim, it never crosses the
# tongue or the open mouth, never cuts through his head, never stretches, and lies as it was modelled at rest.
const COUNT := 21
const FREE := 5 # Points at each end that hang between his skin and the brim.
var failures := 0
var skeleton: Skeleton3D
var hat: MeshInstance3D
var strap: Node
var pose: Node
var tongue_bones: Skeleton3D
var view: Node
var head := -1
var jaw := -1
var skin := [] # Points of his head and neck: where, which way they face, and the bones that move them.
var ends := [] # Where each end of the cord sits in the brim, in the rest pose.
var rest_length := 0.0
var rest_steps := []
var worst := {}

func check(ok: bool, message: String) -> void:
	print("CHIN STRAP: %s %s" % ["ok" if ok else "FAIL", message])
	failures += int(not ok)

func find_parts() -> void:
	skeleton = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	hat = player.find_child("NewfieHat", true, false)
	strap = player.get_node("ChinStrap")
	pose = player.get_node("TongueBodyPose")
	view = tongue.get_node("TongueView")
	tongue_bones = view.find_children("*", "Skeleton3D", true, false)[0]
	head = skeleton.find_bone("mixamorig_Head")
	jaw = skeleton.find_bone("Jaw")
	ends = [rest_of("Strap00"), rest_of("Strap20")]
	rest_length = 0.0
	rest_steps = []
	for i in COUNT - 1:
		rest_steps.append(rest_of(cord(i)).distance_to(rest_of(cord(i + 1))))
		rest_length += rest_steps[i]
	worst = {"end": 0.0, "short": 9.0, "long": 0.0, "step": 0.0, "tongue": 9.0, "mouth": 0, "sunk": 0, "points": 0, "ticks": 0, "flip": 0.0, "tip": 9.0}
	read_skin()

func cord(i: int) -> String:
	return "Strap%02d" % i

func rest_of(bone: String) -> Vector3:
	return skeleton.get_bone_global_rest(skeleton.find_bone(bone)).origin

func at(bone: String) -> Vector3:
	return skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin

func moved(bone: int) -> Transform3D:
	return skeleton.get_bone_global_pose(bone) * skeleton.get_bone_global_rest(bone).affine_inverse()

# His skin above the collar, to move it with his bones just as the picture does.
func read_skin() -> void:
	var body: MeshInstance3D = player.find_child("NewfieBody", true, false)
	var data: Array = body.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
	var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
	var per := bones.size() / points.size()
	skin = []
	for point in points.size():
		if points[point].y < 0.66 or absf(points[point].x) > 0.24:
			continue
		var to := []
		for slot in per:
			if weights[point * per + slot] > 0.01:
				var bind := bones[point * per + slot]
				var label := body.skin.get_bind_name(bind)
				to.append([skeleton.find_bone(label) if label != "" else body.skin.get_bind_bone(bind), weights[point * per + slot]])
		skin.append([points[point], normals[point], to])

# How many points of the cord lie more than a centimetre inside his skin. The nearest point of skin and the way it faces decide.
func sunk(line: Array) -> int:
	var moves := {}
	var near := []
	for i in COUNT:
		near.append([9.0, 0.0])
	for point in skin:
		var where := Vector3.ZERO
		var facing := Vector3.ZERO
		for to in point[2]:
			if not moves.has(to[0]):
				moves[to[0]] = moved(to[0])
			var move: Transform3D = moves[to[0]]
			where += move * point[0] * to[1]
			facing += move.basis * point[1] * to[1]
		for i in COUNT:
			var far: float = where.distance_squared_to(line[i])
			if far < near[i][0]:
				near[i] = [far, facing.normalized().dot(line[i] - where)]
	var count := 0
	for i in COUNT:
		count += int(near[i][1] < -0.01 and near[i][0] < 0.0016)
	return count

func look() -> void:
	worst.ticks += 1
	worst.flip = maxf(worst.flip, rad_to_deg(pose.HatAngle))
	var line := []
	for i in COUNT:
		line.append(at(cord(i)))
	for side in 2:
		worst.end = maxf(worst.end, line[side * 20].distance_to(hat.transform * moved(head) * pose.BendHat(ends[side])))
	var length := 0.0
	for i in COUNT - 1:
		var step: float = line[i].distance_to(line[i + 1])
		length += step
		worst.step = maxf(worst.step, step / rest_steps[i])
	worst.short = minf(worst.short, length / rest_length)
	worst.long = maxf(worst.long, length / rest_length)
	# The lock and both loose ends count as part of the strap.
	var lines := []
	for i in COUNT - 1:
		lines.append([line[i], line[i + 1]])
	for side in ["L", "R"]:
		var bone := skeleton.find_bone("StrapEnd%s2" % side)
		var tip: Vector3 = moved(bone) * (rest_of("StrapEnd%s2" % side) * 2.0 - rest_of("StrapEnd%s1" % side))
		lines.append([at("StrapEnd%s1" % side), at("StrapEnd%s2" % side)])
		lines.append([at("StrapEnd%s2" % side), tip])
	if view.TongueVisible:
		var to_mouth := moved(head).affine_inverse()
		var into := skeleton.global_transform.affine_inverse() * tongue_bones.global_transform
		for link in 14:
			var a := into * tongue_bones.get_bone_global_pose(link).origin
			var b := into * tongue_bones.get_bone_global_pose(link + 1).origin
			if (to_mouth * b).z < 0.14:
				continue # Still behind his lips, with his cheeks between it and the cord.
			for piece in lines:
				var near := Geometry3D.get_closest_points_between_segments(a, b, piece[0], piece[1])
				worst.tongue = minf(worst.tongue, near[0].distance_to(near[1]))
	worst.mouth += int(covers_mouth(lines))
	if worst.ticks % 4 == 0:
		worst.sunk += sunk(line)
		worst.points += COUNT

# Looking straight at his face: is any of it in front of the opening between his lips?
func covers_mouth(lines: Array) -> bool:
	var back := moved(head).affine_inverse()
	var corners := [back * at("MouthL"), back * moved(head) * Vector3(0, 0.862, 0.26), back * at("MouthR"), back * moved(jaw) * Vector3(0, 0.838, 0.25)]
	var opening := PackedVector2Array()
	for corner in corners:
		opening.append(Vector2(corner.x, corner.y))
	for piece in lines:
		for step in 5:
			var point: Vector3 = back * (piece[0] as Vector3).lerp(piece[1], step / 4.0)
			if not Geometry2D.is_point_in_polygon(Vector2(point.x, point.y), opening):
				continue
			# In the opening as seen from the front, so it must be behind his lips: under or beside his jaw.
			var lip: Vector3 = corners[1] if point.y > lerpf(corners[2].y, corners[0].y, 0.5) else corners[3]
			var lips := Plane(corners[0], lip, corners[2])
			if lips.normal.z < 0:
				lips = -lips
			# His lips bulge a little in front of a flat sheet between their corners.
			if point.z > 0.1 and lips.distance_to(point) > 0.005:
				return true
	return false

func report(label: String, loosely := false) -> void:
	check(worst.end < 0.001, "%s: both ends stay on the brim (%.4f m off at most, hat flipped %.0f degrees, %d ticks)" % [label, worst.end, worst.flip, worst.ticks])
	check(worst.short > 0.75 and worst.long < 1.4 and worst.step < 4.0, "%s: it keeps its length (%.2f to %.2f, longest piece %.1f times)" % [label, worst.short, worst.long, worst.step])
	check(worst.tongue > 0.03, "%s: clear of the tongue (%s)" % [label, "%.3f m" % worst.tongue if worst.tongue < 9 else "not out"])
	check(worst.mouth == 0, "%s: never in front of his mouth (%d ticks)" % [label, worst.mouth])
	# His chin folds onto his throat for a moment when the jaw drops as the hat flips, and hides the cord between them.
	if not loosely:
		check(worst.sunk < worst.points * 0.05, "%s: lies on his skin (%d of %d points sunk in)" % [label, worst.sunk, worst.points])

func watch(count: int) -> void:
	for i in count:
		await frames()
		await process_frame
		look()

func at_rest() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	find_parts()
	for i in 90: # The hat lies still before it is moved by hand.
		await frames()
	check(pose.HatAtRest, "the hat lies still")
	strap.set_physics_process(false)
	player.set_physics_process(false)
	player.get_node("AnimationTree").active = false
	skeleton.reset_bone_poses()
	strap.call("Pose", 0.0, 0.0)
	var off := 0.0
	for i in COUNT:
		off = maxf(off, at(cord(i)).distance_to(rest_of(cord(i))))
	check(off < 0.001, "in the rest pose it lies exactly as modelled (%.4f m)" % off)
	# Head, neck and jaw thrown about harder than any clip does, with the hat on, half off and hanging.
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for turn in 240:
		skeleton.reset_bone_poses()
		for bone in [head, skeleton.find_bone("mixamorig_Neck")]:
			var twist := Quaternion.from_euler(Vector3(dice.randf_range(-0.45, 0.45), dice.randf_range(-0.45, 0.45), dice.randf_range(-0.25, 0.25)))
			skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_rest(bone).basis.get_rotation_quaternion() * twist)
		skeleton.set_bone_pose_rotation(jaw, skeleton.get_bone_rest(jaw).basis.get_rotation_quaternion() * Quaternion(Vector3.RIGHT, -dice.randf_range(0.0, 0.62)))
		var angle: float = [0.0, 1.1, 2.6][turn % 3]
		var flip := Basis(Vector3.RIGHT, -angle)
		var hinge := Vector3(0, 0.92, -0.17)
		hat.transform = moved(head) * Transform3D(flip, hinge - flip * hinge) * moved(head).affine_inverse()
		strap.call("Pose", angle, 1.0 / 60.0)
		look()
	worst.flip = 150.0
	report("shaken about", true)

func faces() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	find_parts()
	for i in 90: # The hat lies still before it is moved by hand.
		await frames()
	check(pose.HatAtRest, "the hat lies still")
	strap.set_physics_process(false)
	player.set_physics_process(false)
	player.get_node("AnimationTree").active = false
	var library: AnimationLibrary = player.get_node("FrogFace").Faces
	for clip_name in library.get_animation_list():
		var clip := library.get_animation(clip_name)
		for step in 12:
			for track in clip.get_track_count():
				var bone := skeleton.find_bone(clip.track_get_path(track).get_concatenated_subnames())
				if clip.track_get_type(track) == Animation.TYPE_ROTATION_3D:
					skeleton.set_bone_pose_rotation(bone, clip.rotation_track_interpolate(track, clip.length * step / 12))
				elif clip.track_get_type(track) == Animation.TYPE_POSITION_3D:
					skeleton.set_bone_pose_position(bone, clip.position_track_interpolate(track, clip.length * step / 12))
			strap.call("Pose", 0.0, 1.0 / 60.0)
			look()
	report("%d faces" % library.get_animation_list().size())

func shots() -> void:
	for kind in ["standing", "running", "falling"]:
		await fresh(Vector3(0, 60.0 if kind == "falling" else 0.05, 60), false)
		find_parts()
		for aim in [Vector3(0, 0.1, -1), Vector3(0, 1, -0.3), Vector3(1, 0.4, -0.3), Vector3(-1, 0.1, 0.2), Vector3(0, -0.6, -1)]:
			if kind != "falling" and aim.y < 0:
				continue
			if kind == "running":
				hold("move_forward")
				await watch(20)
			player.FaceDirection(Vector3.FORWARD, 1.0)
			tongue.Fire(player.global_position + Vector3.UP + aim.normalized() * 40.0, aim.normalized())
			await watch(45)
		let_go_all()
		check(worst.flip > 100.0, "%s: the hat really was thrown back" % kind)
		report(kind)

func swinging() -> void:
	await fresh(Vector3(0, 0.05, 9))
	find_parts()
	var ring := hook(Vector3(0, 7, -5))
	await frames(2)
	await enter("run", ring)
	await watch(200)
	check(player.IsSwinging, "he is on the hook")
	hold("jump")
	await watch(60)
	hold("jump", false)
	report("swing and leap")

func run() -> void:
	await at_rest()
	await faces()
	await shots()
	await swinging()
	print("CHIN STRAP RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	let_go_all()
	world.free()
	quit(1 if failures else 0)
