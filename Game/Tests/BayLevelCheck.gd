extends "res://Tests/VillageLevelCheck.gd"

# Drives the real frog through the bay greybox: the land from wharf to lighthouse, every water route both ways, the iceberg
# climb and the hooks behind the houses. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayLevelCheck.gd -- Water
# The water routes run from BayWaterCheck.gd and BayWaterBCheck.gd. "route=WharfToIceberg" drives one water route. Places come from the scene that Tools/build_bay.py writes.
# map(x, y, height) is a place on the map in Docs/VillageLevel.md: x to the right, y down.
const BAY := ["Land", "Roofs", "Berg", "Hooks", "Tower"]

func level_path() -> String:
	return "res://Scenes/Levels/Bay.tscn"

func parts() -> Array:
	return BAY

func map(x: float, y: float, height := 0.0) -> Vector3: # As run_along wants it.
	return Vector3(x - 100, 100 - y, height)

func spot_on(x: float, y: float, height := 0.0) -> Vector3:
	return Vector3(x - 100, height, y - 100)

func land_part() -> void:
	await settle(spot("Start"))
	await run_along([map(75, 156), map(52, 143), map(41, 122), map(36.8, 104.5), map(42, 95, 0.06), map(60, 90.3, 0.06), map(69, 86, 0.07)], "beach to the wharf")
	await settle(spot_on(41, 112))
	await run_along([map(36.5, 103.5), map(20, 97, 7)], "beach up to the wharf side houses")
	await settle(spot("Start"))
	await run_along([map(130, 154), map(147, 140), map(155, 118), map(157, 113), map(163.5, 96.5, 7), map(166, 84, 7), map(164.5, 71, 10.5), map(164.5, 58, 10.5), map(167, 46, 7), map(160, 41, 7), map(157, 32, 7), map(160.5, 23.5, 7)],
		"beach over the arch to the lighthouse")
	await settle(spot("Start"))
	await run_along([map(103, 163), map(103, 183, 7), map(100, 190, 7), map(70, 191, 7), map(52, 184, 7), map(38, 176, 7), map(31, 180, 7), map(20, 191, 12), map(24, 204, 12)], "beach through the square to the church")
	await settle(spot("Village"))
	await run_along([map(124, 191, 7), map(141, 187, 7), map(157, 175, 7), map(163, 176, 7), map(176, 187, 12), map(160, 208, 12), map(152, 224, 12), map(166, 246, 20), map(120, 248, 20)], "main street, upper town and up the hill")
	await settle(spot("Village"))
	await run_along([map(103, 200, 7), map(103, 214, 12), map(80, 212, 12), map(70, 232, 12), map(60, 249, 20)], "up the high street and over the west of the hill")
	await settle(spot_on(30, 168, 7))
	await run_along([map(25, 152, 7), map(14, 134, 7), map(0, 118, 7), map(-8, 108, 7)], "west to the farms")
	await settle(spot_on(158, 174, 7))
	await run_along([map(164, 154, 7), map(181, 142, 7), map(203, 128, 7)], "east to the gardens")

# Slowly, and stops there, so that he does not run off a small rock.
func creep_to(target: Vector3) -> void:
	for frame in 150:
		if broken or flat(target - player.global_position).length() < 0.4:
			break
		stick(way_to(target) * 0.4)
		await frames()
	stick(Vector2.ZERO)
	await frames(8)

# One hop over the water, from the thing he stands on to the next. Runs up from its middle, jumps at the edge, dashes if it is far.
func hop_on(from: Marker3D, reach: float, to: Marker3D, back: float, label: String) -> void:
	var way := flat(to.global_position - from.global_position).normalized()
	var gap := Vector2(to.global_position.x - from.global_position.x, to.global_position.z - from.global_position.z).length() - reach - back
	var edge := from.global_position + Vector3(way.x, 0, way.y) * maxf(reach - 0.35, 0.0)
	var goal := to.global_position - Vector3(way.x, 0, way.y) * maxf(back - 1.6, 0.0)
	await creep_to(from.global_position - Vector3(way.x, 0, way.y) * clampf(reach - 1.2, 0.0, 2.0))
	for frame in 120:
		if flat(edge - player.global_position).dot(way) < 0.2:
			break
		stick(way_to(goal))
		await frames()
	var left := player.global_position
	var state := int(player.get("GameplayState"))
	press("jump")
	for frame in 150:
		steer(goal)
		if frame == 20 and gap > 6.0:
			Input.action_press("air_dash")
		elif frame == 22:
			Input.action_release("air_dash")
		await frames()
		if int(player.get("GameplayState")) == HANG:
			tap_event("move_forward")
		if frame > 5 and player.is_on_floor() and int(player.get("GameplayState")) == 0:
			break
	if tracing:
		print("HOP %s left %s state %d edge %s landed %s goal %s" % [label, left.snappedf(0.1), state, edge.snappedf(0.1), player.global_position.snappedf(0.1), goal.snappedf(0.1)])
	stick(Vector2.ZERO)
	Input.action_release("jump")
	check(player.is_on_floor() and player.global_position.y > -0.5 and flat(player.global_position - to.global_position).length() < (back + 2.5 if back > 0 else 5.0), "%s, a gap of %.1f m" % [label, gap])
	await frames(6)

func routes() -> Array: # Which of the six water routes this file drives.
	return []

func water_part() -> void:
	var only := ""
	for word in OS.get_cmdline_user_args():
		only = word.trim_prefix("route=") if word.begins_with("route=") else only
	for route in node("Routes").get_children():
		if route.name != only if only else route.get_index() not in routes():
			continue
		for turned in [false, true]:
			broken = false
			var stops := route.get_children()
			if turned:
				stops.reverse()
			# Shores are marked by their edge: begin a step inland, on the line of the first hop.
			var first: Marker3D = stops[0]
			var inland := flat(first.global_position - stops[1].global_position).normalized() * ((4.0 if first.global_position.z > 5 else 1.5) if first.get_meta("back" if turned else "on") == 0 else 0.0)
			await settle(standing(first.global_position + Vector3(inland.x, 0, inland.y)))
			var since := Engine.get_physics_frames()
			for i in stops.size() - 1:
				await hop_on(stops[i], stops[i].get_meta("back" if turned else "on"), stops[i + 1], stops[i + 1].get_meta("on" if turned else "back"), "%s%s, hop %d" % [route.name, " back" if turned else "", i + 1])
			print("BAY: %s%s took %.1f s" % [route.name, " back" if turned else "", (Engine.get_physics_frames() - since) / 60.0])
	broken = false

func standing(place: Vector3) -> Vector3: # On top of whatever is solid there.
	var query := PhysicsRayQueryParameters3D.create(place + Vector3.UP * 2, place + Vector3.DOWN * 3, 1)
	query.exclude = [player.get_rid()]
	var hit := player.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.position if hit else place + Vector3.DOWN * 3

func roof(house: String) -> Vector3:
	return top("Houses/" + house)

func roofs_part() -> void:
	await settle(top("Steps/Perch"))
	await jump_to(player.global_position, roof("Perch"), "up onto the house on stilts", 4.0, 0.8)
	var way := flat(ring("Steps/RoofHook") - roof("Perch")).normalized()
	await run_to(roof("Perch") - Vector3(way.x, 0, way.y) * 2.0, 0.5, 100)
	await swing_on(roof("Perch") + Vector3(way.x, 0, way.y) * 3.8, "Steps/RoofHook")
	await let_go("Steps/RoofHook", 35, roof("Yellow") - ring("Steps/RoofHook"))
	await come_down(roof("Yellow"), "swings to the yellow roof", 12.5)
	for house in ["Red", "Plum", "Blue", "Orange", "TealEast"]:
		await creep_to(player.global_position)
		var to := roof(house)
		var on := flat(to - player.global_position).normalized()
		# Runs until the roof ends under him.
		for frame in 120:
			if broken or standing(player.global_position + Vector3(on.x, 0, on.y) * 0.6).y < player.global_position.y - 1.2:
				break
			stick(way_to(to))
			await frames()
		press("jump")
		for frame in 170:
			steer(to)
			if frame == 20:
				Input.action_press("air_dash")
			elif frame == 22:
				Input.action_release("air_dash")
			await frames()
			if int(player.get("GameplayState")) == HANG:
				tap_event("move_forward")
			if frame > 5 and player.is_on_floor() and int(player.get("GameplayState")) == 0:
				break
		Input.action_release("jump")
		stick(Vector2.ZERO)
		check(player.is_on_floor() and player.global_position.y > to.y - 1.5, "on to the roof of " + house)

func berg_part() -> void:
	await settle(spot("Iceberg"))
	var middle := spot_on(100, 32)
	for k in range(1, 11):
		var step := node("Berg/Step%02d" % k).global_position + Vector3.UP * 0.6
		var out := flat(step - middle).normalized()
		await jump_to(player.global_position, step + Vector3(out.x, 0, out.y) * 0.3, "iceberg step %d" % k, 8.0, 0.4)
		await creep_to(step)
	await jump_to(player.global_position, spot_on(100, 32, 29), "onto the top", 5.0, 0.6)
	await lights("Berg")

# All the light poles in one go. "angle=50" lets go of every one there, "dash" dashes between them, "slack" holds no forward while he swings.
func hooks_part() -> void:
	var angle := 40.0
	for word in OS.get_cmdline_user_args():
		angle = float(word.trim_prefix("angle=")) if word.begins_with("angle=") else angle
	var names := []
	while level.has_node("Poles/Light%d" % (names.size() + 1)):
		names.append("Poles/Light%d" % (names.size() + 1))
	var first := ring(names[0])
	var way := flat(ring(names[1]) - first).normalized()
	var edge := Vector3(first.x, 7, first.z) - Vector3(way.x, 0, way.y) * 5.0
	await settle(edge - Vector3(way.x, 0, way.y) * 4.0)
	await swing_on(edge, names[0])
	var touched := false
	for i in range(1, names.size()):
		var next := ring(names[i])
		stick(Vector2.ZERO if "slack" in OS.get_cmdline_user_args() else flat(next - ring(names[i - 1])).normalized()) # Forward held swings higher.
		await let_go(names[i - 1], angle, next - ring(names[i - 1]))
		for frame in 100:
			touched = touched or player.is_on_floor()
			if broken or touched or (mouth.global_position.distance_to(next) < 7.9 and mouth.global_position.y < next.y + 1.0 and player.velocity.y < 2.0):
				break
			if frame == 14 and "dash" in OS.get_cmdline_user_args():
				Input.action_press("air_dash")
			elif frame == 16:
				Input.action_release("air_dash")
			stick(way_to(next))
			await frames()
		await catch_ring(names[i])
	check(not touched, "all %d light poles without touching the ground" % names.size())
	await let_go(names[-1], 35, ring(names[-1]) - ring(names[-2]))
	await come_down(player.global_position + Vector3(8, 0, 0), "down from the last light pole", 6.5)

func tower_part() -> void:
	# The climb itself is driven by VillageLighthouseCheck. Here: it came over whole, and the raft lands on the ice.
	await settle(spot("Lighthouse"))
	check(player.is_on_floor() and absf(player.global_position.y - 7) < 0.2, "stands on the grass by the stairs")
	var raft := node("Lighthouse/Raft") as Node3D
	var end: Vector3 = (raft.get_parent() as Node3D).to_global(starts["Lighthouse/Raft"] + raft.Travel)
	var ice := standing(end + Vector3(0, 0, 2.6))
	check(absf(end.y + 0.15 - ice.y) < 0.6 and ice.y > 0.5, "the raft's far end is level with the ice")
	for name in ["LightDoor", "LightWindow", "LightGears", "LightLamp"]:
		await settle(node("Stations/" + name).global_position)
		await frames(20)
		check(player.is_on_floor() and player.global_position.y > 17, name + ": a floor to stand on")
	await settle(raft.global_position + Vector3.UP * 0.2)
	for frame in 1000:
		await frames()
		if raft.position.distance_to(starts["Lighthouse/Raft"] + raft.Travel) < 0.05:
			break
	check(player.is_on_floor() and player.global_position.y < 2 and player.global_position.x < 25, "rides the raft down to the iceberg")
