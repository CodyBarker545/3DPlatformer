extends "res://Tests/HarbourStudyCheck.gd"

# HarbourStudyCliff.tscn: the harbour with the new west cliff, ground, rocks and sea. The old harbour's road, yards, shore and hopping rocks must still
# work in it, and the new rocks must not block him, swallow him or keep him in the sea. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/HarbourCliffCheck.gd -- Shelves

func level_path() -> String:
	return "res://Scenes/Levels/HarbourStudyCliff.tscn"

func parts() -> Array:
	return ["Opens", "Foot", "Beach", "Shelves", "Holes", "Road", "Yards", "Sea", "Spine"]

func opens_part() -> void:
	await frames(10)
	check(player.is_on_floor(), "he stands at the start")
	var solid := node("Surfaces").find_children("*", "CollisionObject3D", true, false)
	check(solid.size() == 1 and solid[0].name == "Rocks", "only the big rocks are solid: blades, leaves and small stones are not")
	check(not node("WestCliff/Wedges").has_node("Fallen slabs") and not node("WestCliff/Wedges").has_node("Solid Fallen slabs"), "the plain slabs are gone, and so is what was solid of them")
	node("WestCliff").show_bare(true)
	check(not node("Surfaces").dressing.visible, "H: grey, without plants")
	node("WestCliff").show_bare(false)
	check(node("Surfaces").dressing.visible, "H again: finished")
	for y in range(3, 70): # The road itself stays clear of the new rocks.
		for side in [-1.7, -0.85, 0.0, 0.85, 1.7]:
			if broken: return
			if not under(on(road(y) + side, y, ground(road(y) + side, y).z), 2.5, 0.2, "Rocks").is_empty(): check(false, "a rock on the road at %.1f, %d" % [road(y) + side, y])
	check(true, "no new rock on the road")

func foot_part() -> void:
	await settle(on(-14.9, 8, ground(-14.9, 8).z))
	var way := []
	for y in range(12, 45, 4): way.append(Vector2(road(y), y))
	await run_over(way + [Vector2(-17.6, 45.6), Vector2(-19.5, 46.3)], "from the start to the cliff's foot")

func beach_part() -> void:
	await settle(on(-14.9, 8, ground(-14.9, 8).z))
	await run_over([Vector2(-16.5, 3.5), Vector2(-15.4, -1.6), Vector2(-11.5, -1.9), Vector2(-6, 1.2), Vector2(-3, 1.0)], "from the start down the slipway and along the water to the beach")
	await run_over([Vector2(3.0, 1.4)], "along the beach")

func shelves_part() -> void:
	var found := 0
	for shelf: MeshInstance3D in node("Surfaces/Rocks").find_children("*", "MeshInstance3D", false, false):
		var label := str(shelf.name).get_slice("_", 0)
		if shelf.global_position.y > 0.0 or label not in ["Skerry", "Slip", "Sound"]: continue
		found += 1
		var box := shelf.global_transform * shelf.get_aabb()
		var middle := box.get_center()
		var out := 0
		for turn in 8: # From every side, out of the water.
			var way := Vector3.FORWARD.rotated(Vector3.UP, turn * TAU / 8)
			var from := middle - way * (maxf(box.size.x, box.size.z) * 0.5 + 0.9)
			var bed := under(Vector3(from.x, 0, from.z), 6, 6)
			if bed.is_empty() or bed.position.y > 0.0 or bed.position.y < -1.0: continue # Land, another rock, or too deep to stand.
			broken = false
			await settle(Vector3(from.x, bed.position.y, from.z))
			var worst := 0.0
			for frame in 240:
				stick(way_to(middle))
				if frame % 50 == 30: press("jump")
				await frames()
				var high := under(player.global_position, 3.0, 0.5, "Rocks")
				if high: worst = maxf(worst, high.position.y - player.global_position.y)
				if high and player.is_on_floor() and absf(high.position.y - player.global_position.y) < 0.12 and player.global_position.y > 0.3:
					out += 1
					break
			release_all()
			check(worst < 0.5, "%s from side %d: never inside it, %.2f" % [label, turn, worst])
		print("VILLAGE: %s, climbs out of the sea from %d sides" % [label, out])
		broken = false
		if label != "Skerry": check(out > 0, "%s: a way out of the sea" % label)
	broken = false
	check(found == 3, "three shelves by the shore")

func holes_part() -> void:
	var holes := 0
	for i in 92:
		for k in 112:
			var hit := under(Vector3(-30.0 + i * 0.5, 0, 3.0 - k * 0.5), 60, 12)
			if hit.is_empty() or hit.position.y < -6.0: holes += 1
	check(holes == 0, "ground everywhere: %d holes in %d places" % [holes, 92 * 112])
