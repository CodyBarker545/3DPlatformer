extends SceneTree
## The drawn tongue must leave through the mouth: past the lips it may not pass through the head, body or hat.

const PLAYER := preload("res://Scenes/Player/PlayerController.tscn")
const HOOK := preload("res://Scenes/Interactables/SwingHook.tscn")
const HANG := 5 # Value of GameplayState while hanging.
const LIPS := 2 # Bone between the lips. Everything before it is inside the mouth.
const PITCHES := [-80, -50, -20, 0, 30, 60, 85]
const YAWS := [0, 45, 90, 135, 180, -90]

# Bone that owns a triangle: bone whose movement the shape follows.
const SOLID := {"mixamorig_Head": "mixamorig_Head", "HatBack": "mixamorig_Head", "BrowL": "mixamorig_Head", "BrowR": "mixamorig_Head",
	"mixamorig_Spine1": "mixamorig_Spine1", "mixamorig_Spine2": "mixamorig_Spine2",
	"mixamorig_Spine": "mixamorig_Spine", "mixamorig_Hips": "mixamorig_Hips"}

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var skeleton: Skeleton3D
var solids := {}
var hat_faces := PackedVector3Array() # The hat bends, so its solid is made again each tick.
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, message: String) -> void:
	print(("ok   " if condition else "FAIL ") + message)
	failures += int(not condition)

func floor_box() -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(400, 1, 400)
	body.add_child(shape)
	body.position.y = -0.5
	world.add_child(body)

## One solid shape for each bone in SOLID, made of the triangles that mostly follow it. The hat is its own, because it
## flips back on its hinge. Keys are [bone, mesh].
func build_solids() -> void:
	solids.clear()
	skeleton = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
	var faces := {}
	for mesh in skeleton.find_children("*", "MeshInstance3D", true, false):
		var skin: Skin = mesh.skin
		for surface in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(surface).resource_name == "NewfieMouth":
				continue
			var data: Array = mesh.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
			var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
			var per := bones.size() / points.size()
			var owners := []
			for point in points.size():
				var best := 0
				for slot in per:
					if weights[point * per + slot] > weights[point * per + best]:
						best = slot
				var bind := bones[point * per + best]
				var label := str(skin.get_bind_name(bind))
				owners.append(label if label != "" else str(skeleton.get_bone_name(skin.get_bind_bone(bind))))
			var index: PackedInt32Array = data[Mesh.ARRAY_INDEX]
			for corner in range(0, index.size(), 3):
				var owner_name: String = owners[index[corner]]
				var solid: String = SOLID.get(owner_name, "")
				if solid == "" or owners[index[corner + 1]] != owner_name or owners[index[corner + 2]] != owner_name:
					continue
				var key := [skeleton.find_bone(solid), mesh if mesh.name == "NewfieHat" else null]
				if not faces.has(key):
					faces[key] = PackedVector3Array()
				for step in 3:
					faces[key].append(points[index[corner + step]])
	for key in faces:
		var shape := TriangleMesh.new()
		shape.create_from_faces(faces[key])
		solids[key] = shape
		if key[1]:
			hat_faces = faces[key]

## How many pieces of the drawn tongue pass through the frog, along its middle and both edges.
func buried(tongue: Skeleton3D) -> int:
	var hits := 0
	for key in solids:
		var bone: int = key[0]
		var flipped: Transform3D = key[1].transform if key[1] else Transform3D.IDENTITY
		var moved := skeleton.global_transform * flipped * skeleton.get_bone_global_pose(bone) * skeleton.get_bone_global_rest(bone).affine_inverse()
		var inside: Transform3D = moved.affine_inverse() * tongue.global_transform
		var solid: TriangleMesh = solids[key]
		if key[1]:
			solid = TriangleMesh.new()
			solid.create_from_faces(player.get_node("TongueBodyPose").BendHatPoints(hat_faces))
		for edge in [-0.035, 0.0, 0.035]:
			for link in range(LIPS, 12):
				var a := tongue.get_bone_global_pose(link)
				var b := tongue.get_bone_global_pose(link + 1)
				var from: Vector3 = inside * (a.origin + a.basis.x.normalized() * edge)
				var to: Vector3 = inside * (b.origin + b.basis.x.normalized() * edge)
				hits += int(not solid.intersect_segment(from, to).is_empty())
	return hits

func sweep(label: String, start: Vector3, running: bool) -> void:
	var bad := {}
	var ticks := 0
	var bad_ticks := 0
	var worst := 0.0
	for yaw in YAWS:
		for pitch in PITCHES:
			if running and pitch < 0:
				continue
			# Straight down behind his own back. He turns to face every shot, so this cannot happen in play.
			if yaw == 180 and pitch == -80:
				continue
			player.ResetTongueGrapple()
			player.global_position = start
			player.velocity = Vector3.ZERO
			if running:
				Input.action_press("move_forward")
			for frame in 14 if running else 2:
				await observer.stepped
			var grapple := player.get_node("TongueGrapple")
			var view := grapple.get_node("TongueView")
			var tongue: Skeleton3D = view.find_children("*", "Skeleton3D", true, false)[0]
			var facing: Basis = player.get_node("VisualRoot").global_basis.orthonormalized()
			var aim := facing * (Basis.from_euler(Vector3(-deg_to_rad(pitch), deg_to_rad(yaw), 0)) * Vector3.BACK)
			grapple.Fire(player.global_position + Vector3.UP + aim * 40.0, aim)
			for frame in 30:
				await observer.stepped
				if grapple.CanFire:
					break
				if not view.TongueVisible:
					continue
				ticks += 1
				var hits := buried(tongue)
				# The snout must point where the tongue goes once it has cleared the lips.
				# Looking down stops early on purpose, to stay clear of the belly.
				if pitch >= -20 and grapple.Tip.distance_to(view.DrawnRoot) > 1.5:
					var head := skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_Head")) \
						* skeleton.get_bone_global_rest(skeleton.find_bone("mixamorig_Head")).affine_inverse()
					worst = maxf(worst, rad_to_deg((head.basis * Vector3.BACK).angle_to(grapple.Tip - view.DrawnRoot)))
				if hits > 0:
					bad_ticks += 1
					bad["%d/%d" % [yaw, pitch]] = bad.get("%d/%d" % [yaw, pitch], 0) + 1
			Input.action_release("move_forward")
	check(worst < 20.0, "%s: the snout points along the tongue, at most %.1f degrees off" % [label, worst])
	check(bad_ticks == 0, "%s: tongue clear of the frog on %d of %d ticks. Clips at yaw/pitch: %s" % [label, ticks - bad_ticks, ticks, bad])

## He keeps his grip on a ledge, and only his head turns, when he fires out to the side.
func ledge() -> void:
	var platform := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(5, 4.2, 2)
	platform.add_child(shape)
	platform.position = Vector3(0, 2.1, -3)
	world.add_child(platform)
	player.free()
	player = PLAYER.instantiate()
	player.position = Vector3(0, 3.56, 0)
	world.add_child(player)
	build_solids()
	player.velocity = Vector3(0, -0.05, -10)
	Input.action_press("move_forward")
	for frame in 60:
		await observer.stepped
		if player.GameplayState == HANG:
			break
	Input.action_release("move_forward")
	check(player.GameplayState == HANG, "ledge: he is hanging")
	for frame in 20:
		await observer.stepped
	var sweater: MeshInstance3D = player.get_node("VisualRoot").find_child("NewfieSweater", true, false)
	check(is_equal_approx(sweater.get("blend_shapes/Hang"), 1.0), "ledge: the sweater hangs slim")
	for aim in [Vector3(1, 0.3, 0.2), Vector3(-1, 0.6, 0.6), Vector3(0.1, 1, 0.3), Vector3(0.5, 0.2, 1)]:
		var grapple := player.get_node("TongueGrapple")
		var view := grapple.get_node("TongueView")
		var tongue: Skeleton3D = view.find_children("*", "Skeleton3D", true, false)[0]
		var hand := skeleton.find_bone("mixamorig_LeftHand")
		var before := skeleton.to_global(skeleton.get_bone_global_pose(hand).origin)
		grapple.Fire(player.global_position + Vector3.UP + aim.normalized() * 40.0, aim.normalized())
		var hits := 0
		var slip := 0.0
		for frame in 40:
			await observer.stepped
			slip = maxf(slip, before.distance_to(skeleton.to_global(skeleton.get_bone_global_pose(hand).origin)))
			if view.TongueVisible:
				hits += int(buried(tongue) > 0)
		check(hits == 0 and slip < 0.06, "ledge, aim %s: clipped on %d ticks, hand moved %.3f m" % [aim, hits, slip])

## Swinging, from every height he can catch a hook at, for two crosses, then letting go.
func swing() -> void:
	player.free()
	player = PLAYER.instantiate()
	world.add_child(player)
	build_solids()
	var grapple := player.get_node("TongueGrapple")
	var view := grapple.get_node("TongueView")
	var tongue: Skeleton3D = view.find_children("*", "Skeleton3D", true, false)[0]
	for speed in [0.0, 10.0, 19.0]:
		var ring: Node3D = HOOK.instantiate()
		ring.position = Vector3(0, 67, -5)
		world.add_child(ring)
		player.ResetTongueGrapple()
		player.global_position = Vector3(0, 60, 0)
		player.FaceDirection(Vector3.FORWARD, 1.0)
		player.velocity = Vector3(0, 0, -speed)
		await observer.stepped
		grapple.Fire(ring.global_position, Vector3(0, 0.6, -0.8))
		var ticks := 0
		var bad := []
		for frame in 150:
			await observer.stepped
			if view.TongueVisible:
				ticks += 1
				if buried(tongue) > 0:
					bad.append("%d at %.0f" % [frame, player.SwingAhead])
		check(player.IsSwinging and bad.is_empty(), "swinging from %.0f m/s: tongue clear on %d of %d ticks. Clips: %s" % [speed, ticks - bad.size(), ticks, bad])
		ring.queue_free()
		await observer.stepped

## Closest his legs and arms come to the tongue, in metres. His hands may hold it, so they do not count.
func limbs_apart(tongue: Skeleton3D) -> Array:
	var least := [INF, ""]
	for side in ["Left", "Right"]:
		for part in [["UpLeg", "Leg"], ["Leg", "Foot"], ["Foot", "Toe_End"], ["Arm", "ForeArm"]]:
			var ends := []
			for name in part:
				ends.append(skeleton.to_global(skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + side + name)).origin))
			for link in range(LIPS, 12):
				var from := tongue.to_global(tongue.get_bone_global_pose(link).origin)
				var to := tongue.to_global(tongue.get_bone_global_pose(link + 1).origin)
				var near := Geometry3D.get_closest_points_between_segments(ends[0], ends[1], from, to)
				if near[0].distance_to(near[1]) < least[0]:
					least = [near[0].distance_to(near[1]), side + part[0]]
	return least

## Hauled at walls in every direction, three times each so he fights it all three ways.
func pulls() -> void:
	player.free()
	player = PLAYER.instantiate()
	world.add_child(player)
	build_solids()
	var grapple := player.get_node("TongueGrapple")
	grapple.Range = 12.0 # Longer than in play, so there is more of each pull to look at.
	var view := grapple.get_node("TongueView")
	var tongue: Skeleton3D = view.find_children("*", "Skeleton3D", true, false)[0]
	for aim in [Vector3(0, 0, -1), Vector3(0, 0.8, -1), Vector3(0, 1, -0.15), Vector3(0, -0.7, -1), Vector3(0, -1, -0.6), Vector3(1, 0.2, -0.2), Vector3(-0.6, 0.4, 1)]:
		var way: Vector3 = aim.normalized()
		var wall := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = SphereShape3D.new()
		shape.shape.radius = 3.0
		wall.add_child(shape)
		wall.position = Vector3(0, 61, 0) + way * 13.0
		world.add_child(wall)
		var ticks := 0
		var bad := []
		var least := [INF, ""]
		for shot in 3:
			player.global_position = Vector3(0, 60, 0)
			player.velocity = Vector3.ZERO
			player.FaceDirection(Vector3.FORWARD, 1.0)
			grapple.Recharge()
			await observer.stepped
			grapple.Fire(wall.position, way)
			for frame in 70:
				await observer.stepped
				if not grapple.IsAttached or not view.TongueVisible or grapple.PullRemaining < 1.0:
					continue
				ticks += 1
				if buried(tongue) > 0:
					bad.append("%s, tick %d" % [player.get_node("TongueBodyPose").PullName, frame])
				var near := limbs_apart(tongue)
				if near[0] < least[0]:
					least = near + [player.get_node("TongueBodyPose").PullName, frame]
			while not grapple.CanFire:
				await observer.stepped
		check(ticks > 30 and bad.is_empty(), "pulled along %s: tongue clear on %d of %d ticks. Clips: %s" % [aim, ticks - bad.size(), ticks, bad])
		check(least[0] > 0.06, "pulled along %s: arms and legs stay off the tongue %s" % [aim, least])
		wall.free()

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	world = Node3D.new()
	root.add_child(world)
	floor_box()
	player = PLAYER.instantiate()
	world.add_child(player)
	await observer.stepped
	build_solids()
	await sweep("falling", Vector3(0, 60, 0), false)
	await sweep("running", Vector3(0, 0.05, 0), true)
	await ledge()
	await swing()
	await pulls()
	print("TONGUE CLEARANCE RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
