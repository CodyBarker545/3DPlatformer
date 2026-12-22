extends SceneTree
## Builds the frog's arm-sway idle from the last pose of his Landing clip.
##   <godot console exe> --headless --path Game --script ../Tools/build_idle_animation.gd
## Overwrites Game/Assets/Characters/Frog/IdleAnimations.tres. Tune the constants and rerun.

const MODEL := "res://Assets/Characters/Frog/FrogHero.glb"
const OUTPUT := "res://Assets/Characters/Frog/IdleAnimations.tres"
const LENGTH := 4.8        # Two swings; the second is a little lazier.
const SWINGS := 2
const KEYS_PER_SECOND := 15.0

const ARM_SWING := 26.0    # Degrees forward and back at the shoulder.
const ARM_OUT := 9.0       # Degrees away from the sweater, so hands clear it.
const ELBOW_BEND := 14.0   # Extra bend on the forward swing.
const TORSO_TWIST := 7.0
const TORSO_LEAN := 2.0
const HEAD_TILT := 3.0
const HIP_SHIFT := 0.014   # Metres side to side, before the scene's 1.25 scale.
const HIP_DIP := 0.008

var skeleton: Skeleton3D

func _initialize() -> void:
	build.call_deferred()

func bone(label: String) -> int:
	var index := skeleton.find_bone("mixamorig_" + label)
	assert(index >= 0, "Missing bone " + label)
	return index

## Rotate a bone around an axis in model space, about its own joint.
func turn(index: int, axis: Vector3, degrees: float) -> void:
	aim(index, Basis(axis, deg_to_rad(degrees)) * skeleton.get_bone_global_pose(index).basis)

func aim(index: int, model_basis: Basis) -> void:
	var parent := skeleton.get_bone_parent(index)
	var parent_basis := skeleton.get_bone_global_pose(parent).basis if parent >= 0 else Basis.IDENTITY
	skeleton.set_bone_pose_rotation(index,
		(parent_basis.orthonormalized().inverse() * model_basis.orthonormalized()).get_rotation_quaternion())

func origin(index: int) -> Vector3:
	return skeleton.get_bone_global_pose(index).origin

## Swing one bone so the joint after it lands on a point.
func point_at(index: int, child: int, target: Vector3) -> void:
	var from := (origin(child) - origin(index)).normalized()
	var to := (target - origin(index)).normalized()
	aim(index, Basis(Quaternion(from, to)) * skeleton.get_bone_global_pose(index).basis)

## Bend the leg so the ankle returns to where it started, keeping the knee's direction.
func plant(side: String, ankle: Transform3D) -> void:
	var thigh := bone(side + "UpLeg")
	var shin := bone(side + "Leg")
	var foot := bone(side + "Foot")
	var hip := origin(thigh)
	var upper := hip.distance_to(origin(shin))
	var lower := origin(shin).distance_to(origin(foot))
	var reach := ankle.origin - hip
	var distance := clampf(reach.length(), absf(upper - lower) + 0.001, upper + lower - 0.001)
	var along := reach.normalized()
	var pole := origin(shin) - hip
	pole = (pole - along * pole.dot(along)).normalized()
	var forward := (upper * upper - lower * lower + distance * distance) / (2.0 * distance)
	var knee := hip + along * forward + pole * sqrt(maxf(upper * upper - forward * forward, 0.0))
	point_at(thigh, shin, knee)
	point_at(shin, foot, ankle.origin)
	aim(foot, ankle.basis)

func pose(time: float, start: Array[Transform3D], ankles: Dictionary) -> void:
	for index in start.size():
		skeleton.set_bone_pose(index, start[index])
	var phase := TAU * SWINGS * time / LENGTH
	var ease_off := 1.0 - 0.12 * (1.0 - cos(TAU * time / LENGTH))
	var swing := sin(phase) * ease_off
	var late := sin(phase - 0.45) * ease_off  # Forearms and head trail the body.

	var hips := bone("Hips")
	var shift := Vector3(HIP_SHIFT * swing, -HIP_DIP * (0.5 + 0.5 * cos(2.0 * phase)), 0)
	# The hips' parent carries the model's axis conversion, so move in model space.
	var hips_pose := skeleton.get_bone_global_pose(hips)
	hips_pose.origin += shift
	skeleton.set_bone_global_pose(hips, hips_pose)
	for side in ["Left", "Right"]:
		plant(side, ankles[side])

	turn(bone("Spine"), Vector3.UP, TORSO_TWIST * 0.4 * swing)
	turn(bone("Spine1"), Vector3.UP, TORSO_TWIST * 0.6 * swing)
	turn(bone("Spine1"), Vector3.BACK, TORSO_LEAN * swing)
	# The head stays mostly forward while the shoulders turn under it.
	turn(bone("Head"), Vector3.UP, -TORSO_TWIST * 0.7 * swing)
	turn(bone("Head"), Vector3.BACK, -HEAD_TILT * late)

	for side in ["Left", "Right"]:
		var sign_x := 1.0 if origin(bone(side + "Arm")).x > 0.0 else -1.0
		# Positive forward: the arm opposite the turning shoulder leads.
		var forward := -swing * sign_x
		var trailing := -late * sign_x
		turn(bone(side + "Arm"), Vector3.BACK, ARM_OUT * sign_x)
		turn(bone(side + "Arm"), Vector3.RIGHT, -ARM_SWING * forward)
		turn(bone(side + "ForeArm"), Vector3.RIGHT, -ELBOW_BEND * (0.5 + 0.5 * trailing))
		turn(bone(side + "Hand"), Vector3.RIGHT, -8.0 * trailing)

func build() -> void:
	var model: Node3D = load(MODEL).instantiate()
	root.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = model.get_node("AnimationPlayer")
	var landing := player.get_animation("Landing")
	player.play("Landing")
	player.seek(landing.length, true)
	player.pause()

	var start: Array[Transform3D] = []
	for index in skeleton.get_bone_count():
		start.append(skeleton.get_bone_pose(index))
	var ankles := {}
	for side in ["Left", "Right"]:
		ankles[side] = skeleton.get_bone_global_pose(bone(side + "Foot"))

	var sway := Animation.new()
	sway.resource_name = "Sway"
	sway.length = LENGTH
	sway.loop_mode = Animation.LOOP_LINEAR
	var path := str(model.get_path_to(skeleton)) + ":"
	var rotations := {}
	var hips_name := "mixamorig_Hips"
	var hips_track := sway.add_track(Animation.TYPE_POSITION_3D)
	sway.track_set_path(hips_track, path + hips_name)
	for index in skeleton.get_bone_count():
		var track := sway.add_track(Animation.TYPE_ROTATION_3D)
		sway.track_set_path(track, path + skeleton.get_bone_name(index))
		rotations[index] = track

	var slide := 0.0
	var count := int(LENGTH * KEYS_PER_SECOND)
	for key in count + 1:
		var time := LENGTH * key / count
		pose(fmod(time, LENGTH), start, ankles)
		sway.position_track_insert_key(hips_track, time, skeleton.get_bone_pose_position(bone("Hips")))
		for index in rotations:
			sway.rotation_track_insert_key(rotations[index], time, skeleton.get_bone_pose_rotation(index))
		for side in ankles:
			slide = maxf(slide, ankles[side].origin.distance_to(origin(bone(side + "Foot"))))
	# Bones that never move need only one key.
	for index in rotations:
		var track: int = rotations[index]
		var first: Quaternion = sway.track_get_key_value(track, 0)
		var still := true
		for key in sway.track_get_key_count(track):
			still = still and first.angle_to(sway.track_get_key_value(track, key)) < 0.0005
		if still:
			for key in range(sway.track_get_key_count(track) - 1, 0, -1):
				sway.track_remove_key(track, key)

	var library := AnimationLibrary.new()
	library.add_animation("Sway", sway)
	var error := ResourceSaver.save(library, OUTPUT)
	print("Saved %s: error=%d, greatest foot slide=%.5f m" % [OUTPUT, error, slide])
	quit(error if error != OK else int(slide > 0.002))
