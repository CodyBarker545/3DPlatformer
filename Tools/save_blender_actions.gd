extends SceneTree
## Second half of Tools/convert_blender_actions.py. Turns its samples into ActionAnimations.tres.
const SAMPLES := "../Temp/blender_actions.json"
const MODEL := "res://Assets/Characters/Frog/FrogNewfie.glb"
const OUTPUT := "res://Assets/Characters/Frog/ActionAnimations.tres"
const FACES := "res://Assets/Characters/Frog/FaceAnimations.tres"
const TOLERANCE := 0.01 # Radians, and metres for the hips.

func _initialize() -> void:
	build.call_deferred()

func build() -> void:
	var path := ProjectSettings.globalize_path("res://").path_join(SAMPLES).simplify_path()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var model: Node3D = load(MODEL).instantiate()
	root.add_child(model)
	var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var prefix := str(model.get_path_to(skeleton)) + ":"

	var library := AnimationLibrary.new()
	var problems := 0
	for action in data.names:
		var clip := make_clip(data.clips[action], skeleton, prefix)
		problems += int(clip == null)
		if clip == null:
			continue
		clip.resource_name = data.names[action].name
		clip.loop_mode = Animation.LOOP_LINEAR if data.names[action].loop else Animation.LOOP_NONE
		library.add_animation(data.names[action].name, clip)
	var original: Animation = model.get_node("AnimationPlayer").get_animation(data.reference)
	var copy := make_clip(data.clips[data.reference], skeleton, prefix)
	var difference := INF if copy == null else greatest_difference(copy, original)
	print("%s converted from Blender differs from the model's by at most %.5f" % [data.reference, difference])
	if problems > 0 or difference > TOLERANCE:
		push_error("Conversion does not match the model. Nothing saved.")
		quit(1)
		return
	if data.get("ground", false):
		quit(ResourceSaver.save(library, "res://Assets/Characters/Frog/GroundAnimations.tres"))
		return
	var faces := AnimationLibrary.new()
	for face in data.faces:
		faces.add_animation(face, make_face(data.faces[face], skeleton, prefix))
	var face_error := ResourceSaver.save(faces, FACES)
	print("Saved %s: error=%d, faces=%d" % [FACES, face_error, faces.get_animation_list().size()])
	var error := ResourceSaver.save(library, OUTPUT)
	print("Saved %s: error=%d, clips=%s" % [OUTPUT, error, library.get_animation_list()])
	quit(maxi(error, face_error))

func make_clip(samples: Dictionary, skeleton: Skeleton3D, prefix: String) -> Animation:
	var clip := Animation.new()
	clip.length = samples.length
	var hips := clip.add_track(Animation.TYPE_POSITION_3D)
	clip.track_set_path(hips, prefix + "mixamorig_Hips")
	var count: int = samples.hips.size()
	for key in count:
		var p: Array = samples.hips[key]
		clip.position_track_insert_key(hips, clip.length * key / (count - 1), Vector3(p[0], p[1], p[2]))
	for source in samples.rotations:
		var bone: String = source.replace(":", "_")
		if skeleton.find_bone(bone) < 0:
			push_error("The model has no bone " + bone)
			return null
		var values: Array[Quaternion] = []
		var still := true
		for q in samples.rotations[source]:
			var value := Quaternion(q[0], q[1], q[2], q[3]).normalized()
			if not values.is_empty() and values[-1].dot(value) < 0.0:
				value = -value
			values.append(value)
			still = still and values[0].angle_to(value) < 0.0005
		var track := clip.add_track(Animation.TYPE_ROTATION_3D)
		clip.track_set_path(track, prefix + bone)
		for key in 1 if still else count:
			clip.rotation_track_insert_key(track, clip.length * key / (count - 1), values[key])
	return clip

## Keeps bones that stay still, so one face fully replaces another.
func make_face(samples: Dictionary, skeleton: Skeleton3D, prefix: String) -> Animation:
	var clip := Animation.new()
	clip.length = samples.length
	for bone in samples["keys"]:
		assert(skeleton.find_bone(bone) >= 0)
		var turn := clip.add_track(Animation.TYPE_ROTATION_3D)
		var place := clip.add_track(Animation.TYPE_POSITION_3D)
		clip.track_set_path(turn, prefix + bone)
		clip.track_set_path(place, prefix + bone)
		var keys: Array = samples["keys"][bone]
		var last := Quaternion.IDENTITY
		for frame in keys.size():
			var k: Array = keys[frame]
			var value := Quaternion(k[0], k[1], k[2], k[3]).normalized()
			if frame > 0 and last.dot(value) < 0.0:
				value = -value
			last = value
			var time: float = clip.length * frame / (keys.size() - 1)
			clip.rotation_track_insert_key(turn, time, value)
			clip.position_track_insert_key(place, time, Vector3(k[4], k[5], k[6]))
	return clip

func greatest_difference(copy: Animation, original: Animation) -> float:
	var worst := absf(copy.length - original.length)
	var compared := 0
	for track in original.get_track_count():
		var type := original.track_get_type(track)
		var match_track := copy.find_track(original.track_get_path(track), type)
		if match_track < 0:
			continue
		compared += 1
		for step in 9:
			var time := original.length * step / 8.0
			if type == Animation.TYPE_ROTATION_3D:
				worst = maxf(worst, original.rotation_track_interpolate(track, time).angle_to(
					copy.rotation_track_interpolate(match_track, time)))
			elif type == Animation.TYPE_POSITION_3D:
				worst = maxf(worst, original.position_track_interpolate(track, time).distance_to(
					copy.position_track_interpolate(match_track, time)))
	return worst if compared >= 20 else INF
