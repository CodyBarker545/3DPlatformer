extends SceneTree
## The drawn tongue must leave through the mouth: past the lips it may not pass through the head, body or hat.

const PLAYER := preload("res://Scenes/Player/PlayerController.tscn")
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

## One solid shape for each bone in SOLID, made of the triangles that mostly follow it.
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
				if not faces.has(solid):
					faces[solid] = PackedVector3Array()
				for step in 3:
					faces[solid].append(points[index[corner + step]])
	for solid in faces:
		var shape := TriangleMesh.new()
		shape.create_from_faces(faces[solid])
		solids[skeleton.find_bone(solid)] = shape

## How many pieces of the drawn tongue pass through the frog, along its middle and both edges.
func buried(tongue: Skeleton3D) -> int:
	var hits := 0
	for bone in solids:
		var moved := skeleton.global_transform * skeleton.get_bone_global_pose(bone) * skeleton.get_bone_global_rest(bone).affine_inverse()
		var inside: Transform3D = moved.affine_inverse() * tongue.global_transform
		for edge in [-0.035, 0.0, 0.035]:
			for link in range(LIPS, 12):
				var a := tongue.get_bone_global_pose(link)
				var b := tongue.get_bone_global_pose(link + 1)
				var from: Vector3 = inside * (a.origin + a.basis.x.normalized() * edge)
				var to: Vector3 = inside * (b.origin + b.basis.x.normalized() * edge)
				hits += int(not solids[bone].intersect_segment(from, to).is_empty())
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
	print("TONGUE CLEARANCE RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
