extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/CrookedShapesCheck.gd
# Bending may never move a top he lands on, and going round to straight must put everything back.
# WharfLevelCheck.gd runs the whole route on the bent shapes.
var failed := 0

func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	failed += 0 if ok else 1

func shapes(level: Node) -> Dictionary:
	var found := {}
	for n in level.find_children("*", "MeshInstance3D", true, false): found[n] = n.mesh
	for n in level.find_children("*", "CollisionShape3D", true, false): found[n] = n.shape
	return found

func top(n: MeshInstance3D) -> AABB: return n.global_transform * n.get_aabb()

func _initialize() -> void: go.call_deferred()
func go() -> void:
	var level = load("res://Scenes/Levels/StyleTest.tscn").instantiate()
	level.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(level)
	await process_frame
	var bender = level.get_node("CrookedShapes")
	var loaded := shapes(level)
	bender.Show(0)
	var differs := 0
	for n in loaded:
		if n.get("mesh" if n is MeshInstance3D else "shape") != loaded[n]: differs += 1
	check(bender.StartAmount == 1.0 and differs > 40, "the wharf loads already bent, %d shapes" % differs)
	var before := shapes(level)
	var tops := {}
	for n in before:
		if n is MeshInstance3D and n.mesh is ArrayMesh and (level.get_node("Climb").is_ancestor_of(n) or level.get_node("Tubs").is_ancestor_of(n)): tops[n] = top(n).end.y
	check(tops.size() > 10, "%d props to compare" % tops.size())
	for i in range(1, bender.Amounts.size() + 1):
		bender.Show(i)
		await process_frame
		var now := shapes(level)
		var bent := 0
		var solid := 0
		for k in before:
			if now[k] != before[k]:
				if k is MeshInstance3D: bent += 1
				else: solid += 1
		check(bent > 40 and solid == 5, "step %d bends %d models and %d solid shapes: big shed, its legs, wheelhouse, two far sheds" % [i, bent, solid])
		var moved := []
		for n in tops:
			if absf(top(n).end.y - tops[n]) > 0.02: moved.append(str(level.get_path_to(n)))
		check(moved.is_empty(), "step %d leaves every prop's top at its height %s" % [i, moved])
	bender.Show(0)
	await process_frame
	check(shapes(level) == before, "straight puts everything back")
	level.free()
	print("CROOKED_SHAPES ", "PASS" if failed == 0 else "FAIL")
	quit(1 if failed else 0)
