extends Node3D

var player: CharacterBody3D
var playback: AnimationNodeStateMachinePlayback
var skeleton: Skeleton3D
var tick := 0
var failures := 0
var standing_hips := Vector3.ZERO
var prior_hips := Vector3.ZERO
var held_hips := Vector3.ZERO
var held_pose := {}
var previous_weight := 0.0
var saw_slide := false
var saw_settle := false
var character_model: Node3D
var original_model_transform: Transform3D

func check(condition: bool, message: String) -> void:
	print("CROUCH CHECK: ", "PASS " if condition else "FAIL ", message)
	if not condition:
		failures += 1
		push_error(message)

func hips() -> Vector3:
	return skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_Hips")).origin

func bone_position(bone_name: String) -> Vector3:
	return skeleton.get_bone_global_pose(skeleton.find_bone(bone_name)).origin

func _ready() -> void:
	process_physics_priority = 100
	var floor_body := StaticBody3D.new()
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(100, 1, 100)
	collision.shape = shape
	floor_body.position.y = -0.5
	floor_body.add_child(collision)
	add_child(floor_body)
	var floor_mesh := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(20, 0.1, 20)
	floor_mesh.mesh = mesh
	var floor_material := StandardMaterial3D.new()
	floor_material.albedo_color = Color(0.12, 0.15, 0.19)
	floor_mesh.material_override = floor_material
	floor_mesh.position.y = -0.05
	add_child(floor_mesh)
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-45, -30, 0)
	light.light_energy = 0.8
	add_child(light)
	var environment := WorldEnvironment.new()
	environment.environment = Environment.new()
	environment.environment.background_mode = Environment.BG_COLOR
	environment.environment.background_color = Color(0.18, 0.2, 0.24)
	environment.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.environment.ambient_light_color = Color.WHITE
	environment.environment.ambient_light_energy = 0.3
	add_child(environment)
	player = load("res://Scenes/Player/PlayerController.tscn").instantiate()
	player.position = Vector3(0, 0.01, 0)
	add_child(player)
	playback = player.get_node("AnimationTree").get("parameters/Movement/playback")
	var tree: AnimationTree = player.get_node("AnimationTree")
	character_model = tree.get_node(tree.root_node)
	skeleton = character_model.get_node("SmartRigArmature/Skeleton3D")
	# Godot's glTF importer replaces colons in the original Mixamo bone names.
	check(skeleton.find_bone("mixamorig_Hips") >= 0, "target skeleton hips found")
	original_model_transform = character_model.transform
	var camera := Camera3D.new()
	add_child(camera)
	camera.position = Vector3(1.6, 1.0, 2.2)
	camera.look_at(Vector3(0, 0.8, 0))
	camera.current = true

func capture(label: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("user://FrogHero_" + label + ".png"))

func _physics_process(_delta: float) -> void:
	tick += 1
	if tick > 300:
		var weight: float = player.get_node("AnimationTree").get("parameters/SlidePose/blend_amount")
		if weight > 0.99:
			saw_slide = true
		if saw_slide and weight < 0.9 and weight > 0.1 and player.get("GameplayState") == 2:
			saw_settle = true
			for side in ["Left", "Right"]:
				var toe: String = "mixamorig_" + side + "ToeBase"
				check(absf(bone_position(toe).y - held_pose[toe].y) < 0.025,
					side + " toes stay level during the slide blend")
		if saw_slide and player.get("GameplayState") == 1:
			check(saw_settle, "slide eases out while still moving")
			check(previous_weight < 0.05 and weight < 0.001, "slide ends at full crouch weight")
			for bone in held_pose:
				check(bone_position(bone).distance_to(held_pose[bone]) < 0.005, bone + " matches the held crouch")
			saw_slide = false
		previous_weight = weight
	match tick:
		30:
			standing_hips = hips()
			capture("Standing")
			Input.action_press("crouch")
		31:
			check(playback.get_current_node() == &"CrouchEnter", "crouch starts its compression")
		37:
			capture("CrouchEnter")
		65:
			print("CROUCH TIMELINE: state=", playback.get_current_node(), " position=", playback.get_current_play_position(), " length=", playback.get_current_length())
			check(playback.get_current_node() == &"CrouchIdle", "entry finishes in crouch idle")
			check(hips().y < standing_hips.y - 0.15, "crouch pose lowers hips")
			for side in ["Left", "Right"]:
				var shoulder := bone_position("mixamorig_" + side + "Arm")
				var elbow := bone_position("mixamorig_" + side + "ForeArm")
				var wrist := bone_position("mixamorig_" + side + "Hand")
				print("CROUCH ARM ", side, " shoulder=", shoulder, " elbow=", elbow, " wrist=", wrist)
				check(wrist.y < shoulder.y - 0.06 and wrist.y < elbow.y - 0.06,
					"crouch " + side + " arm bends down instead of sticking sideways")
			held_hips = hips()
			for part in ["Hips", "LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase", "LeftHand", "RightHand", "Head"]:
				var bone: String = "mixamorig_" + part
				held_pose[bone] = bone_position(bone)
			capture("CrouchIdle")
		85:
			check(hips().distance_to(held_hips) < 0.01, "crouch idle holds the compressed pose")
		90:
			Input.action_release("crouch")
		91:
			check(playback.get_current_node() == &"CrouchExit", "release reverses crouch compression")
		97:
			capture("CrouchExit")
		135:
			check(playback.get_current_node() == &"Locomotion", "standing returns to locomotion")
		140:
			Input.action_press("crouch")
		150:
			prior_hips = hips()
			Input.action_release("crouch")
		151:
			print("REVERSAL RELEASE: ", prior_hips, " -> ", hips(), " time=", playback.get_current_play_position())
			check(playback.get_current_node() == &"CrouchExit", "early release reverses transition")
			check(hips().distance_to(prior_hips) < 0.1, "early release preserves transition pose")
		155:
			prior_hips = hips()
			Input.action_press("crouch")
		156:
			print("REVERSAL PRESS: ", prior_hips, " -> ", hips(), " time=", playback.get_current_play_position())
			check(playback.get_current_node() == &"CrouchEnter", "re-press reverses transition")
			check(hips().distance_to(prior_hips) < 0.1, "re-press preserves transition pose")
		205:
			Input.action_press("jump")
		206:
			check(playback.get_current_node() == &"JumpStart", "jump interrupts crouch immediately")
			check(absf(player.velocity.y - 10) < 0.01, "normal jump physics preserved")
			check(character_model.transform == original_model_transform, "no model root motion")
			Input.action_release("jump")
			Input.action_release("crouch")
		270:
			Input.action_press("move_forward")
		300:
			Input.action_press("crouch")
		302:
			Input.action_release("move_forward")
		365:
			check(saw_settle and not saw_slide and playback.get_current_node() == &"CrouchIdle",
				"holding crouch through a full slide settles in crouch idle")
			Input.action_release("crouch")
			print("CROUCH ANIMATION RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED (%d)" % failures)
			get_tree().quit(0 if failures == 0 else 1)
