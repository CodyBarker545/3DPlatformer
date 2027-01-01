extends "res://Tests/VillageLevelCheck.gd"

# Drives the real frog through the bay greybox: the land from wharf to lighthouse, every water route both ways, the iceberg
# climb and the lighthouse. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayLevelCheck.gd -- Water
# The water routes run from BayWaterCheck.gd and BayWaterBCheck.gd. "route=WharfToIceberg" drives one water route. Places come from the scene that Tools/build_bay.py writes.
# map(x, y, height) is a place on the map in Docs/BayChallenges.md: x to the right, y down.
# "Hooks" runs only when asked for: "Street" in BayChallengeCheck.gd makes the same swings and also checks the lamps.
const BAY := ["Land", "Roofs", "Berg", "Tower"]

func level_path() -> String:
	return "res://Scenes/Levels/Bay.tscn"

func parts() -> Array:
	return ["Hooks"] if "Hooks" in OS.get_cmdline_user_args() else BAY

func map(x: float, y: float, height := 0.0) -> Vector3: # As run_along wants it.
	return Vector3(x - 100, 100 - y, height)

func spot_on(x: float, y: float, height := 0.0) -> Vector3:
	return Vector3(x - 100, height, y - 100)

func land_part() -> void:
	await settle(spot("Start"))
	check(player.global_position.y > 19.8, "starts up on the hill, in the gap in the rocks")
	await run_along([map(-36, 239, 20), map(-16, 224, 12), map(1, 207, 12), map(14, 195.5, 7), map(22, 188, 7), map(42, 192, 7), map(64, 202, 7), map(90, 207, 7), map(120, 206, 7), map(148, 198, 7), map(172, 184, 7), map(186, 162, 7), map(196, 146, 7), map(214, 124, 7), map(230, 104, 7), map(246, 86, 7), map(262, 70, 7)],
		"start through town to the boss")
	await settle(spot("Beach"))
	await run_along([map(75, 156), map(52, 143), map(41, 122), map(36.8, 104.5), map(42, 95, 0.06), map(60, 90.3, 0.06), map(69, 86, 0.07)], "beach to the wharf")
	await settle(spot_on(41, 112))
	await run_along([map(36.5, 103.5), map(20, 97, 7), map(8, 97, 7), map(-6, 104, 7)], "beach up to the farms")
	await settle(spot("Beach"))
	await run_along([map(130, 154), map(147, 140), map(155, 118), map(157, 113), map(163.5, 96.5, 7), map(166, 84, 7), map(164.5, 71, 10.5), map(164.5, 58, 10.5), map(167, 46, 7), map(160, 41, 7), map(157, 32, 7), map(160.5, 23.5, 7)],
		"beach over the arch to the lighthouse")
	await settle(spot("Beach"))
	await run_along([map(103, 163), map(103, 181.5, 7), map(104, 200, 7), map(112, 207, 7), map(112, 225, 7), map(112, 240, 12), map(74, 250, 12), map(74, 262, 12), map(71, 286, 20)], "beach through the square and up the hill")
	await settle(spot_on(22, 190, 7))
	await run_along([map(21, 201, 7), map(21, 216, 12), map(22, 234, 12), map(34, 245, 12), map(52, 250, 12), map(74, 250, 12), map(112, 242, 12), map(150, 243, 12), map(180, 233, 12), map(212, 206, 12), map(246, 191, 12), map(241, 174, 7), map(240, 166, 7), map(228, 154, 7), map(221, 151, 7), map(214, 124, 7)],
		"church, upper town, party green and gardens")
	await settle(spot_on(172, 184, 7))
	await run_along([map(178, 200, 7), map(185, 216, 12), map(180, 233, 12), map(198, 243, 12), map(207, 266, 20)], "east lane and up to the sawmill")
	await settle(spot_on(229.5, 46))
	await run_along([map(234, 50), map(252, 50, 7), map(266, 56, 7.06)], "from the broken bridge up to the boss")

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
	for house in ["Red", "Blue"]:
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

# Over a wide gap he first swings back and forth to build up speed, as a player does.
const WIDE := 18.5
func build_up(from: String, way: Vector3) -> void:
	var along := flat(way).normalized()
	if flat(way).length() < WIDE:
		return
	var ahead := false
	var peaks := 0
	for frame in 400:
		if broken or not player.IsSwinging:
			break
		var speed := flat(player.velocity).dot(along)
		if ahead and speed < 0:
			peaks += 1
		if peaks >= 2 and speed > 0:
			break
		ahead = speed >= 0
		stick(along if speed >= 0 else -along)
		await frames()
	stick(along)

# Where a pole is missing: lets go, tongues the wall of the tall house and kicks off it toward the next pole.
const KICKS := {2: "KickPier", 5: "KickWest", 9: "TealEast", 12: "EastB"}
var spots := {"KickPier": 0.0, "KickWest": 1.0, "TealEast": 0.0, "EastB": 0.0} # Where along the wall he shoots, from its middle.
func kick_off(from: String, tall: String, next: Vector3, angle: float) -> void:
	var house := node("Houses/" + tall) as Node3D
	var out := house.global_basis.z * signf(house.to_local(ring(from)).z)
	var side := house.global_basis.x * signf(house.to_local(next).x)
	var face: Vector3 = house.global_position + out * 3.5 + side * float(spots[tall])
	await build_up(from, face - ring(from))
	stick(way_to(face))
	await let_go(from, angle, face - ring(from))
	for frame in 90:
		var target := Vector3(face.x, clampf(mouth.global_position.y, 10.0, 18.0), face.z)
		if broken or player.is_on_floor() or mouth.global_position.distance_to(target) < 7.5:
			break
		stick(way_to(face))
		await frames()
	await shoot(Vector3(face.x, clampf(mouth.global_position.y, 10.0, 18.0), face.z), tall)
	for frame in 60:
		if broken or player.IsWallSliding:
			break
		stick(flat(-out).normalized())
		await frames()
	check(player.IsWallSliding, "on the wall of " + tall)
	stick(way_to(next))
	press("jump")
	await frames(2)
	Input.action_release("jump")
	if tracing:
		print("KICK from %s v %s next %s" % [player.global_position.snappedf(0.1), player.velocity.snappedf(0.1), next.snappedf(0.1)])

# All the light poles in one go. "angle=50" lets go of every one there, "dash" dashes between them, "slack" holds no forward while he swings, "from=3" begins under the third.
func hooks_part(last := 0) -> void: # last: stop hanging from that pole.
	var angle := 40.0
	var start := 0
	for word in OS.get_cmdline_user_args():
		start = int(word.trim_prefix("from=")) - 1 if word.begins_with("from=") else start
		angle = float(word.trim_prefix("angle=")) if word.begins_with("angle=") else angle
	var names := []
	while level.has_node("Poles/Light%d" % (names.size() + 1)):
		names.append("Poles/Light%d" % (names.size() + 1))
	names = names.slice(start, last if last else names.size())
	var first := ring(names[0])
	var way := flat(ring(names[1]) - first).normalized()
	var edge := Vector3(first.x, 7, first.z) - Vector3(way.x, 0, way.y) * 5.0
	await settle(edge - Vector3(way.x, 0, way.y) * 4.0)
	await swing_on(edge, names[0])
	var touched := false
	for i in range(1, names.size()):
		var next := ring(names[i])
		stick(Vector2.ZERO if "slack" in OS.get_cmdline_user_args() else flat(next - ring(names[i - 1])).normalized()) # Forward held swings higher.
		var tall: String = KICKS.get(i + start, "")
		if tall:
			await kick_off(names[i - 1], tall, next, angle)
		else:
			await build_up(names[i - 1], next - ring(names[i - 1]))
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
		touched = touched or node("Poles").Lit < i # He brushed the ground on the way to a house.
		if tracing:
			print("REACH %s at %s mouth %.1f m, lit %d kept %d" % [names[i], player.global_position.snappedf(0.1), mouth.global_position.distance_to(next), node("Poles").Lit, node("Poles").Kept])
		await catch_ring(names[i])
	check(not touched, "all %d light poles without touching the ground" % names.size())
	if last:
		return
	await let_go(names[-1], 35, roof("EastC") - ring(names[-1]))
	await come_down(roof("EastC"), "from the last light pole onto the teal roof", 12.5)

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
