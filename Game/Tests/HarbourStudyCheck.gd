extends "res://Tests/VillageLevelCheck.gd"

# The harbour land study: the real frog runs up the road and over the fields, climbs the ledges to the top of the cliff by jumping,
# and houses, loose rock and plants are measured against the ground. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/HarbourStudyCheck.gd -- Climb
# Places are x east and y north, as in Tools/art/harbour_land_v2.py.
const LEDGES := [Vector3(-20.6, 50.2, 12.5), Vector3(-26.2, 49.3, 13.9), Vector3(-32.1, 48.2, 15.4), Vector3(-32.6, 52.7, 18.2), Vector3(-26.9, 53.8, 19.7),
	Vector3(-21.0, 55.1, 21.2), Vector3(-20.6, 59.3, 24.0), Vector3(-15.2, 61.0, 25.5), Vector3(-18.6, 64.9, 28.3)]

func level_path() -> String:
	return "res://Scenes/Levels/HarbourStudy.tscn"

func parts() -> Array:
	return ["Road", "Fields", "Climb", "Top", "Resting", "Level", "Yards", "Sea", "Spine", "West"]

func road(y: float) -> float:
	return -13 + 4.6 * sin((y - 10) * 0.125) + 0.11 * (y - 15) - 1.7 * exp(-pow((y - 17) / 6.0, 2))

func under(at: Vector3, up := 1.0, down := 3.0, only := "") -> Dictionary: # only: looks past everything that is not this body.
	var query := PhysicsRayQueryParameters3D.create(at + Vector3.UP * up, at + Vector3.DOWN * down, 1)
	var past: Array[RID] = [player.get_rid()]
	for i in 12:
		query.exclude = past
		var hit := player.get_world_3d().direct_space_state.intersect_ray(query)
		if hit.is_empty() or only == "" or hit.collider.name == only:
			return hit
		past.append(hit.rid)
	return {}

func ground(x: float, y: float) -> Vector3: # As run_along wants it.
	var hit := under(Vector3(x, 0, -y), 60, 10, "Ground")
	return Vector3(x, y, hit.position.y if hit else -99.0)

# Runs to each place over whatever ground lies between, and must stand on the ground there, at the height that is seen.
func run_over(places: Array, label: String) -> void:
	if broken: return
	var hops := 0
	for p: Vector2 in places:
		var target := on(p.x, p.y, 0)
		for again in 3: # A hop up a bank can carry him past the place. Then he walks back to it.
			var still := 0
			for frame in 500:
				if flat(target - player.global_position).length() < 0.9: break
				stick(way_to(target))
				still = still + 1 if Vector2(player.velocity.x, player.velocity.z).length() < 1.0 and frame > 20 else 0
				if still == 8 or still == 60: # A loose rock in his way: he jumps over it, as a player would.
					press("jump")
					hops += 1
				await frames()
			release_all()
			for frame in 60: # Out of a jump, or off a rock.
				if player.is_on_floor(): break
				await frames()
			if flat(target - player.global_position).length() < 1.5: break
		var at := player.global_position
		var hit := under(at)
		if not check(flat(target - at).length() < 1.5 and not hit.is_empty() and player.is_on_floor() and absf(at.y - hit.position.y) < 0.3, "%s: runs to %.0f, %.0f" % [label, p.x, p.y]): return
	stick(Vector2.ZERO)
	print("VILLAGE: %s, jumped over %d rocks" % [label, hops])
	await frames(20)

func route(places: Array) -> Array:
	return places.map(func(p): return ground(p.x, p.y))

func road_part() -> void:
	await settle(spot("Road"))
	var way := []
	for y in range(12, 72, 4): way.append(Vector2(road(y), y))
	await run_along(route(way), "up the road from the shore to the saddle")
	way.reverse()
	await run_along(route(way), "and back down")

func fields_part() -> void:
	await settle(spot("Road"))
	await run_over([Vector2(-20, 14), Vector2(-33, 14.2), Vector2(-44.5, 19), Vector2(-50, 30), Vector2(-47, 37), Vector2(-36, 37), Vector2(-26, 41), Vector2(-14, 44)], "round the west field")
	await run_over([Vector2(-10, 36), Vector2(-8.5, 25.5), Vector2(3, 25.2), Vector2(10, 28.5), Vector2(16, 30), Vector2(21.5, 25), Vector2(26.4, 25), Vector2(26.6, 36.4), Vector2(27, 39.4), Vector2(24, 38), Vector2(44, 40), Vector2(52, 28), Vector2(48, 14), Vector2(28, 12), Vector2(24.5, 19.5), Vector2(19.5, 24.6), Vector2(4, 24), Vector2(-9, 24)], "round the east field")

func climb_part() -> void:
	await settle(spot("Climb"))
	var since := Engine.get_physics_frames()
	var here := on(-19.5, 46.3, 11.1)
	for i in LEDGES.size():
		var to := on(LEDGES[i].x, LEDGES[i].y, LEDGES[i].z)
		var way := flat(to - here).normalized()
		var edge := here + Vector3(way.x, 0, way.y) * (0.4 if i == 0 else 0.3 if to.y - here.y > 2.2 else 1.5)
		await jump_to(edge, to, "ledge %d, %.1f m up" % [i + 1, to.y - here.y], 3.4, 0.12) # He may come down on the rim.
		await run_to(to, 0.7, 60)
		await frames(4)
		check(player.is_on_floor() and flat(to - player.global_position).length() < 1.2 and absf(player.global_position.y - to.y) < 0.06, "stands in the middle of ledge %d" % (i + 1))
		here = to
	check(player.Health == player.MaxHealth, "without a fall")
	print("VILLAGE: the climb took %.1f s" % ((Engine.get_physics_frames() - since) / 60.0))

func top_part() -> void:
	await settle(spot("Top"))
	await run_over([Vector2(-22, 68), Vector2(-30, 66), Vector2(-40, 62), Vector2(-50, 62), Vector2(-56, 64)], "from the last ledge to the highest point")

func level_part() -> void: # What he lands on is flat and where it looks.
	await settle(spot("Climb"))
	for i in LEDGES.size():
		var worst := 0.0
		for u in range(-3, 4):
			for v in range(-2, 3):
				var hit := under(on(LEDGES[i].x + u * 0.5, LEDGES[i].y + v * 0.5, LEDGES[i].z))
				if hit.is_empty():
					worst = 9.0
					continue
				# The turf that is seen there, not the plain block he stands on.
				var high := seen_turf(hit.position)
				if absf(high - hit.position.y) > 0.025: print("VILLAGE: %s is %.3f off at %.1f, %.1f of ledge %d" % [hit.collider.name, high - hit.position.y, u * 0.5, v * 0.5, i + 1])
				worst = maxf(worst, maxf(absf(hit.position.y - LEDGES[i].z), absf(high - hit.position.y)))
		check(worst < 0.025, "ledge %d: what he stands on and what he sees agree to %.1f cm" % [i + 1, worst * 100])
	for y in range(10, 70, 2):
		var a := ground(road(y), y)
		var b := ground(road(y + 0.5), y + 0.5)
		if absf(b.z - a.z) > 0.3: check(false, "a step in the road at %d" % y)
	check(true, "no step in the road")

func resting_part() -> void:
	await settle(spot("Climb"))
	for house in node("Houses").get_children():
		if house is StaticBody3D: continue
		var low := INF
		var feet := PackedVector3Array()
		for thing: MeshInstance3D in house.find_children("*", "MeshInstance3D", true, false):
			for p in thing.mesh.get_faces():
				var q := thing.global_transform * p
				low = minf(low, q.y)
				feet.append(q)
		var worst := -INF
		for q in feet:
			if q.y < low + 0.12:
				var hit := under(q, 30, 10, "Ground")
				worst = maxf(worst, q.y - hit.position.y if hit else 9.0)
		check(worst < 0.0, "%s stands in the ground, its highest foot %.2f m deep" % [house.name, -worst])
	var grown := node("Land")
	var hanging := 0
	var stones := 0
	for kind: String in grown.places:
		if not kind.begins_with("Kit_"): continue
		var points: PackedVector3Array = grown.shapes[kind].get_faces()
		for at: Transform3D in grown.stands(kind):
			var gap := -INF
			for k in range(0, points.size(), 3):
				if points[k].y > -0.55: continue
				var q := at * points[k]
				var hit := under(q, 30, 20, "Ground")
				gap = maxf(gap, q.y - hit.position.y if hit else 9.0)
			stones += 1
			if gap > 0.0: hanging += 1; print("VILLAGE: %s hangs %.2f m at %s" % [kind, gap, at.origin.snappedf(0.1)])
	check(hanging == 0, "%d loose rocks are sunk into the ground all round, %d are not" % [stones, hanging])
	var bad := 0
	for wall: CollisionShape3D in node("Land/Walls").get_children(): # Every wall's foot is in the ground along its whole length.
		var half: Vector3 = wall.shape.size * 0.5
		for u in [-0.95, -0.5, 0.0, 0.5, 0.95]:
			var foot: Vector3 = wall.global_transform * Vector3(half.x * u, -half.y, 0)
			var hit := under(foot, 30, 10, "Ground")
			if hit.is_empty() or foot.y > hit.position.y: bad += 1; print("VILLAGE: %s stands %.2f m over the ground" % [wall.name, foot.y - hit.position.y if hit else 9.0])
	check(bad == 0, "the dry-stone walls stand in the ground")
	# Before every front door the ground is level with the yard, and nothing stands in the way.
	for door in [["Red", -31.0, 0.2], ["Blue", -1.4, 7.6], ["Orange", 9.0, 8.6], ["TealLong", -31.5, 20.4], ["RedLong", -2.6, 36.6], ["YellowSmall", 35.0, 23.6]]:
		var hit := under(on(door[1], door[2], YARDS[door[0]]), 2.0, 3.0)
		check(not hit.is_empty() and absf(hit.position.y - YARDS[door[0]]) < 0.1, "%s: free level ground before the front" % door[0])
	var loose := 0
	var plants := 0
	for kind: String in grown.places:
		if kind.begins_with("Kit_") or kind.begins_with("Wall_"): continue
		for at: Transform3D in grown.stands(kind):
			plants += 1
			var hit := under(at.origin, 0.25, 0.25)
			if hit.is_empty() and seen_turf(at.origin) < at.origin.y - 0.25: loose += 1; print("VILLAGE: %s has no ground at %s" % [kind, at.origin.snappedf(0.1)]) if loose < 12 else null
	check(loose == 0, "%d plants stand on something, %d do not" % [plants, loose])

# x, y, half width, half depth, turn, top: SPINE in Tools/art/harbour_ground.py, and the yards with the middle of each doorstep or the place before the door.
const SPINE := [Vector3(15.9, 1.6, 1.95), Vector3(19.2, 1.6, 3.4), Vector3(22.2, 5.0, 4.65), Vector3(20.9, 9.2, 5.9), Vector3(23.2, 13.2, 6.8), Vector3(21.0, 17.2, 7.7), Vector3(22.4, 21.2, 8.5), Vector3(20.6, 28.6, 9.1), Vector3(17.6, 32.2, 10.2), Vector3(19.2, 36.0, 11.1)]
const YARDS := {"Red": 4.0, "Blue": 4.0, "Orange": 4.7, "TealLong": 8.3, "RedLong": 10.0, "YellowSmall": 8.0}

func yards_part() -> void: # From the road into every yard by its way in, and in front of every house stays free.
	for way in [["Red", 6.6, [Vector2(-20.5, 6.2), Vector2(-25.6, 4.0)]], ["Blue", 9.8, [Vector2(-8.6, 7.1), Vector2(-3, 6.8)]], ["Orange", 9.8, [Vector2(-8.6, 7.1), Vector2(1.6, 6.8), Vector2(8, 8.3), Vector2(12, 8.3)]],
			["TealLong", 31.0, [Vector2(-15, 31), Vector2(-21.6, 29.8), Vector2(-22.6, 20.6), Vector2(-30, 19.9)]], ["RedLong", 41.0, [Vector2(-8.6, 40), Vector2(-8.4, 36), Vector2(-1, 36)]],
			["YellowSmall", 25.0, [Vector2(0, 25.1), Vector2(9, 24.6), Vector2(18, 25.0), Vector2(27, 23.6), Vector2(35, 23.3)]]]:
		await settle(on(road(way[1]), way[1], ground(road(way[1]), way[1]).z))
		await run_over(way[2], "from the road into the yard of " + way[0])
		check(absf(player.global_position.y - YARDS[way[0]]) < 0.15, "%s: he stands in the yard, %.2f" % [way[0], player.global_position.y])
		broken = false

func sea_part() -> void: # Out of shallow water, without a jump, by the slipway and by the beach.
	for way in [["slipway", Vector2(-19.4, -1.3), [Vector2(-16.5, 5), Vector2(-14.9, 9)]], ["beach", Vector2(-6, -0.6), [Vector2(-6, 2.6)]]]:
		var at: Vector3 = ground(way[1].x, way[1].y)
		check(at.z < -0.1 and at.z > -0.45, "%s: starts in the water, %.2f" % [way[0], at.z])
		await settle(on(at.x, at.y, at.z))
		await run_over(way[2], "out of the sea by the " + way[0])
	# From the beach up the rock to the blue house.
	await hops([Vector3(-7.9, 2.1, 2.3)], Vector2(-9.4, 0.9), "beach step")
	await run_over([Vector2(-7.7, 6.6)], "from the beach step into the blue yard")

func hops(places: Array, from: Vector2, label: String) -> void:
	var here := on(from.x, from.y, ground(from.x, from.y).z)
	await settle(here)
	for i in places.size():
		if broken: return
		var to: Vector3 = on(places[i].x, places[i].y, places[i].z)
		var way := flat(to - here).normalized()
		await jump_to(here + Vector3(way.x, 0, way.y) * (0.1 if i == 0 else 0.9), to, "%s %d, %.1f m up" % [label, i + 1, to.y - here.y], 2.6, 0.12)
		await run_to(to, 0.5, 60)
		await frames(6)
		check(player.is_on_floor() and flat(to - player.global_position).length() < 1.2 and absf(player.global_position.y - to.y) < 0.12, "stands on %s %d" % [label, i + 1])
		here = to

func spine_part() -> void: # The hopping route: from the beach over ten rocks to the upper field.
	var since := Engine.get_physics_frames()
	await settle(on(-4, 2.3, ground(-4, 2.3).z))
	await run_over([Vector2(4, 2.4), Vector2(9, 2.5), Vector2(13.0, 2.4)], "along the shore from the beach to the first rock")
	await hops(SPINE, Vector2(13.0, 2.4), "rock")
	await run_over([Vector2(19.4, 40)], "off the last rock onto the upper field")
	print("VILLAGE: the rocks took %.1f s" % ((Engine.get_physics_frames() - since) / 60.0))
	for i in SPINE.size():
		var worst := 0.0
		for u in [-0.7, 0.0, 0.7]:
			for v in [-0.6, 0.0, 0.6]:
				var hit := under(on(SPINE[i].x + u, SPINE[i].y + v, SPINE[i].z))
				worst = maxf(worst, absf(hit.position.y - SPINE[i].z) if hit else 9.0)
		check(worst < 0.03, "rock %d is level to %.1f cm" % [i + 1, worst * 100])

func west_part() -> void: # The walk: from the red house by the western benches to the field at the foot of the climb.
	await settle(on(-36, 8.6, 4.0))
	await run_over([Vector2(-40, 12.6), Vector2(-44, 17), Vector2(-46, 22), Vector2(-47, 27.5), Vector2(-46, 32), Vector2(-47.5, 39), Vector2(-40, 43), Vector2(-28, 43), Vector2(-20, 45.5)], "by the western benches to the climb")

func seen_turf(at: Vector3) -> float: # The height of the turf cap drawn here.
	var high := -INF
	for turf: MeshInstance3D in node("Land/Turf").find_children("*", "MeshInstance3D", true, false):
		if not (turf.global_transform * turf.get_aabb()).grow(0.5).has_point(at): continue
		var here := at - turf.global_position
		var cut: Variant = turf.mesh.generate_triangle_mesh().intersect_segment(here + Vector3.UP * 0.5, here + Vector3.DOWN * 0.5)
		if cut: high = maxf(high, cut.position.y + turf.global_position.y)
	return high
