extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/StyleSwitcherCheck.gd
# The style test may only change how things look, and going round to the first look must put everything back.
var failed := 0

func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	failed += 0 if ok else 1

func looks(level: Node) -> Dictionary:
	var found := {}
	for n in level.find_children("*", "GeometryInstance3D", true, false):
		var list := [n.visible, n.material_override, n.material_overlay]
		if n is MeshInstance3D and n.mesh:
			for i in n.mesh.get_surface_count(): list.append(n.get_surface_override_material(i))
		elif n is CSGPrimitive3D: list.append(n.get("material"))
		found[n] = list
	for n in level.find_children("*", "Light3D", true, false): found[n] = [n.light_color, n.light_energy]
	for n in level.get_node("Shore").get_children():
		if n.name.begins_with("Cliff") or n.name.begins_with("FarShed"): found[str(n.name)] = [n.transform]
	found["sky"] = [level.get_node("WorldEnvironment").environment]
	found["ink"] = [load("res://Assets/Materials/Ink.tres").get_shader_parameter("pixels"), load("res://Assets/Characters/Frog/EdgeLight.tres").get_shader_parameter("strength")]
	return found

func solids(level: Node) -> Array:
	var found := []
	for n in level.find_children("*", "CollisionObject3D", true, false) + level.find_children("*", "CSGShape3D", true, false):
		if n is StaticBody3D or n is CSGShape3D: found.append([n, n.global_transform])
	return found

func inked(material: Material) -> bool:
	while material:
		if material is ShaderMaterial and material.shader.resource_path.ends_with("/Ink.gdshader"): return true
		material = material.next_pass
	return false

# A look with its own paint: the frog keeps his outline, robots and scenery have none.
func outlines(level: Node, look: String) -> void:
	var lined := []
	var frog := 0
	for n in level.find_children("*", "MeshInstance3D", true, false):
		if n.mesh == null or not n.is_visible_in_tree(): continue
		var line := inked(n.material_overlay) or inked(n.material_override)
		for i in n.mesh.get_surface_count(): line = line or inked(n.get_active_material(i))
		if level.get_node("Player").is_ancestor_of(n): frog += 1 if line else 0
		elif line: lined.append(str(level.get_path_to(n)))
	check(frog > 0, "%s: the frog keeps his outline (%d parts)" % [look, frog])
	var robots := lined.filter(func(path): return path.contains("Clocker") or path.contains("Stamper") or path.contains("Lookout"))
	check(robots.is_empty(), "%s: the robots, in worn enamel, have no ink line %s" % [look, robots.slice(0, 8)])
	var scenery := lined.filter(func(path): return path.begins_with("Wharf/") or path.begins_with("Shore/"))
	check(scenery.is_empty(), "%s: no scenery is outlined %s" % [look, scenery.slice(0, 8)])

func _initialize() -> void: go.call_deferred()
func go() -> void:
	var level = load("res://Scenes/Levels/StyleTest.tscn").instantiate()
	level.process_mode = Node.PROCESS_MODE_DISABLED # Robots and buoys hold still, so only the switch can move anything.
	root.add_child(level)
	await process_frame
	var switcher = level.get_node("StyleSwitcher")
	var before := looks(level)
	var standing := solids(level)
	check(standing.size() > 50, "%d solid things to compare" % standing.size())
	for i in range(1, switcher.Styles.size() + 1):
		switcher.Show(i)
		await process_frame
		var now := looks(level)
		var different := 0
		for k in before: different += 0 if now[k] == before[k] else 1
		if switcher.Styles[i - 1].InkOff: # Only the lines go. Light, sky and shore must stay exactly as they are.
			var kept := true
			for k in before:
				if (k is Light3D or (k is String and k != "ink")) and now[k] != before[k]: kept = false
			check(different > 40 and kept and is_equal_approx(now["ink"][0], switcher.Styles[i - 1].OutlineRobots), "style %d takes ink off %d things, keeps the characters' outline and nothing else changes" % [i, different])
		else:
			check(different > 150, "style %d changes %d things" % [i, different])
		if switcher.Styles[i - 1].OwnPaint != "": outlines(level, switcher.Styles[i - 1].Title)
		var moved := []
		for pair in standing:
			if not pair[0].global_transform.is_equal_approx(pair[1]): moved.append(str(level.get_path_to(pair[0])))
		check(moved.is_empty(), "style %d moves nothing solid %s" % [i, moved.slice(0, 12)])
	for i in range(1, switcher.Skies.size() + 1):
		switcher.ShowSky(i)
		await process_frame
		var air: Environment = level.get_node("WorldEnvironment").environment
		check(air != before["sky"][0] and air.sky.sky_material.get_shader_parameter("dark") == switcher.Skies[i - 1].Dark, "sky %d is up" % i)
	switcher.ShowSky(0)
	switcher.Show(0)
	await process_frame
	var after := looks(level)
	var left := []
	for k in before:
		if after[k] != before[k]: left.append(k)
	check(left.is_empty(), "everything is put back %s" % [left.slice(0, 5)])
	level.free()
	print("STYLE_SWITCHER ", "PASS" if failed == 0 else "FAIL")
	quit(1 if failed else 0)
