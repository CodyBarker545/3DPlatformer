extends SceneTree
# Every repainted Meshy prop still has its baked shade. An open Godot editor once saved old copies over these files and dropped it.

const FOLDER := "res://Assets/Materials/"
const AS_IS := ["BoatPainted.tres"] # Left without it on purpose: Tools/paint_wharf_props.py, AS_IS.

func _initialize() -> void:
	var failed := 0
	var seen := 0
	for file in DirAccess.get_files_at(FOLDER):
		if not file.ends_with("Painted.tres"):
			continue
		var paint := load(FOLDER + file) as ShaderMaterial
		if paint == null or paint.shader.resource_path != FOLDER + "PaintedModel.gdshader" or file in AS_IS:
			continue
		seen += 1
		if paint.get_shader_parameter("shade") == null:
			failed += 1
			print("FAIL %s lost its baked shade. Run Tools/paint_wharf_props.py with Godot closed." % file)
	if seen < 10:
		failed += 1
		print("FAIL only %d painted props found" % seen)
	print("PAINTED MATERIALS CHECK %s (%d props)" % ["FAILED" if failed else "PASSED", seen])
	quit(1 if failed else 0)
