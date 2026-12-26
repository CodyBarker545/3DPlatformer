extends "res://Tests/VillageLevelCheck.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/VillageDressingCheck.gd
# Houses and props over the greybox village (Tools/art/build_dressing.py): on every roof his feet are where the roof looks to be,
# the company's shiny wall is where the tongue slips, and nothing he can bump into or stand on is only a picture.
const EXPECTED := 53 # A script error skips checks without failing them.
const ROUTE := {"Store": "Store", "Shed1": "Shed1", "Orange": "Orange", "Blue": "Blue", "Shed2": "HouseOrange", "TealLong": "TealLong", "Red": "Red", "Yellow": "Yellow"} # Grey house: what is seen there.
const OWN := ["YellowSmall", "RedLong", "HouseTall", "HouseWhite", "HousePorch", "HouseHalves", "StageRed", "ShedTeal", "Church", "Spruce1"] # Solid by themselves.
const PROPS := ["FishBox", "Pot1", "Pot2", "Pot4", "Boot", "Barrel1", "Barrel2", "Barrel3", "Crate1", "Anchor", "Post1", "Dory1", "Dory2", "Barrow", "Woodpile", "Fence1", "Fence2", "Fence3",
	"Flake1", "Flake2", "Flake3", "Pole1", "Pole2", "Pole3", "Pole4", "Pole5", "Pole6"]

func hits(from: Vector3, to: Vector3) -> Dictionary:
	return player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1, [player.get_rid()]))

# The first place where this one thing is solid. Neighbours in the way do not count for it, nor hide a hole in it.
func own_hit(from: Vector3, to: Vector3, owner: Node) -> Dictionary:
	var past: Array[RID] = [player.get_rid()]
	for tries in 24:
		var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, 1, past))
		if hit.is_empty() or owner.is_ancestor_of(hit.collider):
			return hit
		past.append(hit.rid)
	return {}

# Everything of one thing that can be seen, as triangles in the world.
func seen(name: String, part := "") -> TriangleMesh:
	var faces := PackedVector3Array()
	for mesh: MeshInstance3D in node("Dressing/" + name).find_children("*" + part, "MeshInstance3D", true, false):
		if mesh.is_visible_in_tree():
			faces.append_array(mesh.global_transform * mesh.mesh.get_faces())
	var all := TriangleMesh.new()
	all.create_from_faces(faces)
	return all

func box_of(name: String) -> AABB:
	var box := AABB()
	for mesh: MeshInstance3D in node("Dressing/" + name).find_children("*", "MeshInstance3D", true, false):
		var own := mesh.global_transform * mesh.get_aabb()
		box = own if box.size == Vector3.ZERO else box.merge(own)
	return box

# The grey house's own roof, point by point, against the boards above it.
func roof_check(name: String) -> void:
	var look := seen(ROUTE[name])
	var house := node("Houses/" + name)
	var asked := 0
	var bad := 0
	var worst := 0.0
	var place := Vector3.ZERO
	for i in range(-14, 15):
		for j in range(-14, 15):
			var p: Vector3 = house.global_transform * Vector3(i * 0.5, 0, j * 0.5)
			var there := hits(Vector3(p.x, 40, p.z), Vector3(p.x, 0, p.z))
			var ridge: float = top("Houses/" + name).y
			if there.is_empty() or there.position.y < ridge - 0.9 or there.position.y > ridge + 0.15 or there.normal.y < 0.7:
				continue # Beside the roof, or a chimney on it.
			if not house.is_ancestor_of(there.collider) and not node("Dressing/" + ROUTE[name]).is_ancestor_of(there.collider):
				continue # The roof of the next house, or a ramp up to this one.
			asked += 1
			var off := 9.0 # The nearest board within 10 cm: a ray falls through the thin gaps between them, his feet do not.
			for beside: Vector3 in [Vector3.ZERO, Vector3(0.1, 0, 0), Vector3(-0.1, 0, 0), Vector3(0, 0, 0.1), Vector3(0, 0, -0.1)]:
				var up := look.intersect_ray(Vector3(p.x, 40, p.z) + beside, Vector3.DOWN)
				if not up.is_empty():
					off = minf(off, absf(up.position.y - there.position.y))
			if off > 0.10:
				bad += 1
				print("   roof off ", name, " ", house.to_local(there.position).snappedf(0.01), " by ", snappedf(off, 0.01))
			if off > worst:
				worst = off
				place = there.position
	print("VILLAGE: roof %s, %d places, %d off by more than 10 cm, the worst %.2f m" % [name, asked, bad, worst])
	check(asked > 30 and bad <= asked * 0.02, "%s: he stands on the roof he sees (%d of %d off, the worst %.2f m at x %.1f y %.1f)" % [name, bad, asked, worst, place.x, -place.z])

# A house of its own shape: seen from eight sides and above, what is solid lies where it looks.
func house_check(name: String) -> void:
	var look := seen(name)
	var box := box_of(name)
	var middle := box.get_center()
	var bad := 0
	var asked := 0
	for i in 24:
		for high: float in [0.25, 0.45, 0.65, 0.8, 0.9]:
			var way := heading(i * 15.0)
			var from := Vector3(middle.x, box.position.y + box.size.y * high, middle.z) + way * 14.0
			var there := look.intersect_ray(from, -way)
			if there.is_empty():
				continue
			asked += 1
			var solid := own_hit(from, from - way * 30.0, node("Dressing/" + name))
			if solid.is_empty() or solid.position.distance_to(there.position) > 0.45:
				bad += 1
				print("   off ", name, " ", node("Dressing/" + name).to_local(there.position).snappedf(0.1), " solid ", Vector3.INF if solid.is_empty() else node("Dressing/" + name).to_local(solid.position).snappedf(0.1))
	check(asked > 50 and bad <= asked * 0.12, "%s is as solid as it looks (%d of %d off)" % [name, bad, asked])

func prop_check(name: String) -> void:
	var box := box_of(name)
	var c := box.get_center()
	var found := 0
	for i in 8: # Walking up to it from every side, at a third of its height, or a metre for a tall one.
		var high := box.position.y + minf(box.size.y * 0.4, 1.0) if not name.begins_with("Flake") else box.end.y - 0.15
		high = maxf(high, node("Dressing/" + name).global_position.y + minf(box.size.y * 0.2, 0.4)) # A mooring post goes on under the deck.
		var way := heading(i * 45.0 + 10)
		if not hits(Vector3(c.x, high, c.z) + way * 5.0, Vector3(c.x, high, c.z) - way * 0.4).is_empty():
			found += 1
	if found < 5: print("   ", name, " middle ", c, " box ", box)
	check(found >= 5, "%s is solid (from %d of 8 sides)" % [name, found])

func run() -> void:
	await load_level()
	area = "Dressing"
	routing = false
	for name in ROUTE:
		roof_check(name)
	for name in OWN:
		house_check(name)
	for name in PROPS:
		prop_check(name)
	# The company's metal and the wall his tongue slips on are the same place.
	var metal := seen("Yellow", "Metal")
	var wet := node("Houses/Yellow/Wet")
	var middle := top("Houses/Yellow")
	for side in 4:
		var way := heading(-16.0 + side * 90.0)
		var from := Vector3(middle.x, 15.0, middle.z) + way * 12.0
		var hit := hits(from, from - way * 12.0)
		var plate := metal.intersect_ray(from, -way)
		if plate.is_empty(): # Through a crack between two plates.
			plate = metal.intersect_ray(from + Vector3(0.1, 0.1, 0.1), -way)
		check(not hit.is_empty() and hit.collider == wet and wet.is_in_group("tongue_slick") and not plate.is_empty() and plate.position.distance_to(hit.position) < 0.3,
			"the yellow house is clad in metal where the tongue slips, side %d" % side)
	var shiny := []
	for mesh: MeshInstance3D in node("Dressing").find_children("*", "MeshInstance3D", true, false):
		if mesh.material_override and mesh.material_override.resource_path.ends_with("VillageMetal.tres") and not "Metal" in mesh.name:
			shiny.append(mesh.name)
	check(shiny.is_empty(), "nothing else wears that metal %s" % [shiny])
	check(node("Checkpoints/Roofs").is_visible_in_tree(), "the roof checkpoint can be seen")
	# In front of the camera a house stays a house.
	var loose := []
	for name in ROUTE.values() + OWN.slice(0, 9):
		for mesh: MeshInstance3D in node("Dressing/" + name).find_children("*", "MeshInstance3D", true, false):
			if not mesh.get_parent() is StaticBody3D:
				loose.append(name)
	check(loose.is_empty(), "no house is turned clear by the camera %s" % [loose])
	check(checks == EXPECTED - 1, "all %d checks ran (%d)" % [EXPECTED, checks + 1])
	print("VILLAGE DRESSING VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
	quit(0 if failures.is_empty() else 1)
