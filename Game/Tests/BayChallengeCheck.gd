extends "res://Tests/BayLevelCheck.gd"

# Drives the real frog through the bay's challenges. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayChallengeCheck.gd -- Slide
# "Street" takes angle= and dash, as Hooks in BayLevelCheck.gd does.

func parts() -> Array:
	if "Leaps" in OS.get_cmdline_user_args(): # Only when asked for.
		return ["Leaps"]
	return ["Street", "Slide", "Race", "Mitts", "Secret", "Dash", "Bell", "Cut"]

# Slides and doors turn the camera, and the keys go by the camera. Ways here are the level's own.
func stick(direction: Vector2) -> void:
	super(direction.rotated((player.get_node("CameraPivot/SpringArm3D") as Node3D).global_rotation.y) if is_instance_valid(player) else direction)

func asleep(prize: Node3D) -> bool:
	return not prize.visible

func street_part() -> void:
	var lights := node("Poles")
	var prize := node("Motes/Poles") as Node3D
	check(asleep(prize) and lights.Total > 5 and level.has_node("Poles/Light%d" % lights.Total) and not level.has_node("Poles/Light%d" % (lights.Total + 1)), "all lamps dark and no squeezebox yet")
	var first := ring("Poles/Light1")
	await settle(Vector3(first.x, 7, first.z) - Vector3(way_between(0).x, 0, way_between(0).y) * 9.0)
	await swing_on(Vector3(first.x, 7, first.z) - Vector3(way_between(0).x, 0, way_between(0).y) * 5.0, "Poles/Light1")
	await frames(5)
	check(lights.Lit == 1, "swinging on the first lights it")
	await let_go("Poles/Light1", 10, ring("Poles/Light2") - first)
	for frame in 200:
		await frames()
		if player.is_on_floor():
			break
	await frames(3)
	check(lights.Lit == 0 and not lights.IsDone, "touching the ground puts it out")
	await hooks_part(4)
	await frames(3)
	check(lights.Lit == 4 and lights.Kept == 2, "past the first house, two lamps are kept")
	await let_go("Poles/Light4", 10, ring("Poles/Light5") - ring("Poles/Light4"))
	for frame in 200:
		await frames()
		if player.is_on_floor():
			break
	await frames(3)
	check(lights.Lit == 2 and lights.Kept == 2, "a fall now puts out only the lamps since that house")
	await hooks_part()
	check(lights.IsDone and lights.Lit == lights.Total, "all lit in one go, and they stay lit on the ground")
	check(not asleep(prize), "the squeezebox turned up")
	check(prize.global_position.distance_to(node("Houses/EastC").global_position * Vector3(1, 0, 1) + Vector3(0, prize.global_position.y, 0)) < 1.0, "on the roof of the teal house")
	for frame in 120:
		if prize.IsCollected:
			break
		stick(way_to(prize.global_position))
		await frames()
	stick(Vector2.ZERO)
	check(prize.IsCollected, "takes it there")

func way_between(i: int) -> Vector2:
	return flat(ring("Poles/Light%d" % (i + 2)) - ring("Poles/Light%d" % (i + 1))).normalized()

func slide_part() -> void:
	var cave := node("Cave")
	await settle(node("Cave/Outside").global_position)
	check(player.is_on_floor(), "on top of the iceberg")
	await into_cave()
	check(cave.IsInside and player.is_on_floor() and player.global_position.y > 1150, "down the hole into the ice cave")
	player.global_position += Vector3(30, 0, 0)
	var since := Engine.get_physics_frames()
	for frame in 500:
		await frames()
		if player.is_on_floor():
			break
	await frames(30)
	check(player.is_on_floor() and flat(player.global_position).length() < 8 and player.global_position.y > 1199, "a fall goes back to the top of the slide")
	check(Engine.get_physics_frames() - since < 130, "within two seconds")
	look_north()
	player.call("Revive")
	for frame in 90:
		stick(way_to(node("Cave/WayOut").global_position))
		await frames()
		if not cave.IsInside:
			break
	stick(Vector2.ZERO)
	await frames(20)
	check(not cave.IsInside and player.is_on_floor() and player.global_position.y > 28, "the door behind him goes back to the top of the iceberg")
	await into_cave()

	var pieces: Array[Curve3D] = []
	while level.has_node("Cave/Room/Slide%dPath" % (pieces.size() + 1)):
		pieces.append((node("Cave/Room/Slide%dPath" % (pieces.size() + 1)) as Path3D).curve)
	var lead := 9.0
	for word in OS.get_cmdline_user_args():
		lead = float(word.trim_prefix("lead=")) if word.begins_with("lead=") else lead
	since = Engine.get_physics_frames()
	var most := 0.0
	for i in pieces.size():
		var path := pieces[i]
		var long := path.get_baked_length()
		var next := pieces[i + 1].sample_baked(0) if i + 1 < pieces.size() else Vector3.INF
		var gap := flat(next - path.sample_baked(long)).length() if i + 1 < pieces.size() else 0.0
		for frame in 2400:
			var at := path.get_closest_offset(player.global_position)
			most = maxf(most, player.velocity.length())
			if at > long - (2.0 if gap > 1.0 else 0.6):
				break
			if i == 0 and frame == 420:
				var view := -(player.get_node("CameraPivot/SpringArm3D") as Node3D).global_basis.z
				check(rad_to_deg(absf(flat(view).angle_to(flat(player.velocity)))) < 40, "the camera swings round behind him in the corkscrew")
			stick(way_to(path.sample_baked(at + lead) if at + lead < long else path.sample_baked(long) + (path.sample_baked(long) - path.sample_baked(long - 2.0)) * 3.0))
			await frames()
			if tracing and frame % 15 == 0:
				print("SLIDE piece %d at %.0f of %.0f %s speed %.1f chute %s" % [i + 1, at, long, player.global_position.snappedf(0.1), player.velocity.length(), player.IsOnChute])
			if player.global_position.y < path.sample_baked(at).y - 6 or player.global_position.y > 1199 and at > 60:
				break
		if not check(player.global_position.y > path.sample_baked(long).y - 2 and flat(path.sample_baked(long) - player.global_position).length() < 5, "slide %d, to its end" % (i + 1)):
			return
		if gap > 1.0:
			press("jump")
			await frames(2)
			Input.action_release("jump")
			if gap > 15:
				stick(way_to(next))
				await fly_to_ring("Cave/Room/Ring1")
				stick(way_to(next))
				await let_go("Cave/Room/Ring1", 40, next - ring("Cave/Room/Ring1"))
			for frame in 120:
				steer(next + (next - path.sample_baked(long)).normalized() * 5.0)
				await frames()
				if player.is_on_floor():
					break
			check(player.IsOnChute or player.is_on_floor() and player.global_position.y > next.y - 8, "over the gap of %.0f m, %.0f m past the edge" % [gap, flat(player.global_position - next).length()])
	print("VILLAGE: slide took %.1f s, fastest %.1f m/s" % [(Engine.get_physics_frames() - since) / 60.0, most])
	var prize := node("Cave/Room/Prize") as Node3D
	await run_to(prize.global_position, 0.8, 200)
	await frames(5)
	check(prize.IsCollected, "takes the squeezebox at the bottom")
	for frame in 200:
		stick(way_to(node("Cave/Exit").global_position))
		await frames()
		if not cave.IsInside:
			break
	stick(Vector2.ZERO)
	await frames(30)
	check(not cave.IsInside and player.is_on_floor() and flat(player.global_position - spot("Iceberg")).length() < 2, "and out on the iceberg's shore")

func look_north() -> void: # The runs steer as if W is north; a door turns the camera.
	player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)

func into_cave() -> void:
	look_north()
	for frame in 120:
		stick(way_to(node("Cave/Door").global_position))
		await frames()
		if node("Cave").IsInside:
			break
	stick(Vector2.ZERO)
	await frames(30)
	look_north()

func race_part() -> void:
	var race := node("Race")
	var body := node("Race/Body") as Node3D
	var prize := node("Motes/Race") as Node3D
	await settle(race.global_position + Vector3(-1.8, 0.1, 0))
	for frame in 300:
		await frames()
		if race.Now == 2:
			break
	check(race.Now == 2, "standing by the ant starts the race")
	var since := Engine.get_physics_frames()
	for frame in 3600: # He stands still: it has to get there and win.
		await frames()
		if race.Now == 3:
			break
	print("VILLAGE: the ant took %.1f s" % [(Engine.get_physics_frames() - since) / 60.0])
	check(race.Now == 3 and not race.IsDone and asleep(prize), "standing still loses it")
	check(body.global_position.distance_to(node("Race/Goal").global_position) < 1, "the ant is at the flagpole")
	check(node("Race/Goal/Flag").position.y < 2, "his flag stays down")
	for frame in 500: # 4 s of rest, then the countdown.
		await frames()
		if race.Now == 2:
			break
	check(race.Now == 2 and body.global_position.distance_to(race.global_position) < 2, "it comes back and starts again")
	# After him round the beach with one long jump after another, the fastest there is by land: that has to lose. Over the water is driven by "Cut".
	var at := 0
	var set_off := Engine.get_physics_frames()
	var lost := false
	for frame in 3600:
		lost = lost or race.Now == 3
		if at >= race.Route.size() or race.IsDone:
			break
		var goal: Vector3 = race.to_global(race.Route[at])
		if flat(goal - player.global_position).length() < 3.5:
			at += 1
			continue
		stick(way_to(goal))
		if tracing and frame % 30 == 0:
			print("RACE %.1f s at %s to %s state %d" % [race.Elapsed, player.global_position.snappedf(0.1), goal.snappedf(0.1), int(player.get("GameplayState"))])
		if player.is_on_floor() and flat(player.velocity).normalized().dot(way_to(goal)) > 0.96 and flat(goal - player.global_position).length() > 6.0: # Runs the bends.
			await race_long()
		await frames()
	release_all()
	print("VILLAGE: long jumps round the beach: point %d of %d after %.1f s, %s" % [at, race.Route.size(), (Engine.get_physics_frames() - set_off) / 60.0, "lost" if lost else "won"])
	check(lost and not race.IsDone, "long jumps round the beach lose")

func mitts_part() -> void:
	var set := node("Mitts")
	var prize := node("Motes/Mitts") as Node3D
	check(set.Total == 5 and asleep(prize), "five mitts to find")
	var flies: int = level.TotalMarkers
	for i in 5:
		var mitt := node("Mitts/Mitt%d" % (i + 1)) as Node3D
		var space := player.get_world_3d().direct_space_state
		var point := PhysicsPointQueryParameters3D.new()
		point.position = mitt.global_position
		check(space.intersect_point(point).is_empty(), "mitt %d is not inside anything" % (i + 1))
		var down := PhysicsRayQueryParameters3D.create(mitt.global_position, mitt.global_position + Vector3.DOWN * 9)
		var hit := space.intersect_ray(down)
		check(not hit.is_empty(), "mitt %d has something to stand on below, %.1f m" % [i + 1, mitt.global_position.y - hit.position.y if not hit.is_empty() else -1.0])
		player.global_position = mitt.global_position - Vector3.UP * 0.7
		player.velocity = Vector3.ZERO
		await frames(4)
		check(set.Found == i + 1, "takes mitt %d" % (i + 1))
	check(set.IsDone and not asleep(prize) and level.CollectedMarkers == 0 and level.TotalMarkers == flies, "all five wake the squeezebox, and none counts as a fly")

func secret_part() -> void:
	var door := node("Secret")
	await settle(node("Secret/Outside").global_position)
	check(player.is_on_floor(), "stands on the shore by the arch")
	var star := node("Secret/Star").global_position
	await jump_to(spot_on(157.8, 74.2), spot_on(161.5, 69.2, 0.8), "onto the rock under the arch", 2.0, 0.4)
	press("jump")
	for frame in 60:
		steer(star)
		await frames()
		check(not door.IsInside, "no jumping in") if door.IsInside else null
	Input.action_release("jump")
	await settle(spot_on(161.5, 69.2, 0.9))
	press("jump")
	await frames(14)
	await shoot(star + (player.global_position - star).slide(Vector3.UP).normalized() * 1.4, "the star under the arch")
	Input.action_release("jump")
	await frames(60)
	check(door.IsInside and player.is_on_floor() and player.global_position.y > 590, "the tongue pulls him up into the room")
	var room := "Secret/Room/"
	player.global_position += Vector3(7, 0, 0)
	await frames(120)
	check(player.is_on_floor() and flat(player.global_position).length() < 2, "a fall goes back to the start of the room")
	player.call("Revive")
	await hop_to(Vector3(0, 601, -10.5), Vector3(0, 600, -3.6), "first hop")
	await hop_to(Vector3(3, 602, -17.5), Vector3(0.6, 601, -11.6), "second hop")
	await swing_on(Vector3(2.6, 602, -18.6), room + "Ring1")
	for i in 2:
		stick(Vector2(0, -1)) # Forward is held, to swing higher.
		await let_go(room + "Ring%d" % (i + 1), 40, Vector3(0, 0, -14))
		await fly_to_ring(room + "Ring%d" % (i + 2))
	await let_go(room + "Ring3", 35, Vector3(0, 0, -14))
	await come_down(Vector3(1.5, 602, -79), "onto the half way pad", 5.5)
	var ferry := node(room + "Ferry") as Node3D
	await creep_to(Vector3(1.5, 602, -81))
	for frame in 900:
		await frames()
		if ferry.position.z > -90.3:
			break
	await swing_on(Vector3(1.5, 602, -83.0), room + "Ferry/Ring")
	for frame in 600:
		await frames()
		if ferry.position.z < -115.0:
			break
	await let_go(room + "Ferry/Ring", 30, Vector3(0, 0, -14))
	await come_down(Vector3(1.5, 603, -131), "carried across by the moving ring", 6.0)
	await creep_to(Vector3(1.5, 603, -133))
	press("jump")
	await frames(16)
	Input.action_release("jump")
	await shoot(Vector3(1.5, 609.0, -138.5), "the last wall")
	for frame in 150:
		stick(way_to(Vector3(1.5, 609.5, -141)))
		if frame % 8 == 0 and int(player.get("GameplayState")) == HANG:
			tap_event("move_forward")
		await frames()
		if player.is_on_floor() and player.global_position.y > 609:
			break
	stick(Vector2.ZERO)
	check(player.is_on_floor() and player.global_position.y > 609, "tongue up the last wall")
	await run_to(Vector3(1.5, 609.5, -142.5), 0.8, 200)
	await frames(10)
	check(node("Secret/Room/Prize").IsCollected, "takes the squeezebox")
	for frame in 200:
		stick(way_to(node("Secret/Exit").global_position))
		await frames()
		if not door.IsInside:
			break
	stick(Vector2.ZERO)
	await frames(30)
	check(not door.IsInside and player.global_position.y < 3, "and out by the arch again")

func hop_to(target: Vector3, edge: Vector3, label: String) -> void:
	for frame in 120:
		stick(way_to(edge))
		await frames()
		if flat(edge - player.global_position).length() < 0.4:
			break
	press("jump")
	for frame in 120:
		steer(target)
		await frames()
		if frame > 5 and player.is_on_floor():
			break
	stick(Vector2.ZERO)
	Input.action_release("jump")
	await frames(10)
	check(player.is_on_floor() and player.global_position.y > target.y - 0.3, label)

func fly_to_ring(name: String) -> void:
	for frame in 100:
		var next := ring(name)
		if broken or player.is_on_floor() or (mouth.global_position.distance_to(next) < 7.9 and mouth.global_position.y < next.y + 1.0 and player.velocity.y < 2.0):
			break
		stick(way_to(next))
		await frames()
	await catch_ring(name)

# Stands in turn on every coin of a stretch, to see that each can be taken; the ground runs are driven in BayLevelCheck.gd "Land".
func dash_part() -> void:
	var dash := node("Dash")
	var prize := node("Motes/Dash") as Node3D
	var places: PackedVector3Array = dash.Places
	check(asleep(prize) and not dash.IsRunning, "nothing runs yet")
	var space := player.get_world_3d().direct_space_state
	var water: int = dash.Counts[0] + dash.Counts[1] + dash.Counts[2] + dash.Counts[3] # The stretch across the water comes after these.
	for i in places.size():
		var at: Vector3 = dash.to_global(places[i])
		var point := PhysicsPointQueryParameters3D.new()
		point.position = at
		point.exclude = [player.get_rid()]
		var hits := space.intersect_point(point)
		if not hits.is_empty():
			check(false, "coin %d at %s is inside %s" % [i + 1, at.snappedf(0.1), hits[0].collider.get_path()])
		var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 12, 1, [player.get_rid()]))
		var up: float = at.y - down.position.y if down else 99.0
		var hop: bool = i >= water and i < water + dash.Counts[4]
		if not hop and up > 1.7 and i != places.size() - 6:
			check(false, "coin %d at %s hangs %.1f m over the ground" % [i + 1, at.snappedf(0.1), up])
	for fly in node("Motes").get_children(): # The level's own coins as well.
		var point := PhysicsPointQueryParameters3D.new()
		point.position = fly.global_position
		var hits := space.intersect_point(point)
		if not hits.is_empty():
			check(false, "%s at %s is inside %s" % [fly.name, fly.global_position.snappedf(0.1), hits[0].collider.get_path()])
	await settle(dash.global_position + Vector3(0, 0.1, 0))
	await frames(5)
	check(dash.IsRunning and dash.Showing == dash.Counts[0], "the pad starts it with the first stretch showing")
	for frame in 1800:
		await frames()
		if not dash.IsRunning:
			break
	check(not dash.IsRunning and dash.Showing == 0 and not dash.IsDone, "standing still runs out of time")
	await frames(30)
	check(not dash.IsRunning, "and it does not start by itself again")
	await settle(dash.global_position + Vector3(5, 0.1, 0))
	await frames(5)
	await settle(dash.global_position + Vector3(0, 0.1, 0))
	await frames(5)
	var first := 0
	for stretch in dash.Counts.size():
		if stretch == 0: # This one he really runs.
			await run_along([map(22, 190, 7), map(21, 201, 7), map(21, 216, 12), map(22, 234, 12), map(34, 245, 12), map(52, 250, 12), map(74, 250, 12), map(112, 242, 12)], "first stretch")
			print("VILLAGE: first stretch in %.1f s, %.1f left" % [dash.Elapsed, dash.Left])
		else:
			for i in range(first, first + dash.Counts[stretch]):
				player.global_position = dash.to_global(places[i]) - Vector3.UP * 0.9
				player.velocity = Vector3.ZERO
				await frames(2)
		first += dash.Counts[stretch]
		check(dash.Stretch == stretch + 1 and dash.Taken == first, "stretch %d, all %d coins" % [stretch + 1, dash.Counts[stretch]])
	check(dash.IsDone and not asleep(prize), "every coin wakes the squeezebox in the square")

func bell_part() -> void:
	var school := node("School")
	var prize := node("Motes/School") as Node3D
	var bell := node("School/Bell") as Node3D
	check(asleep(prize) and school.WaveCount == 3, "three waves waiting")
	await settle(Vector3(bell.global_position.x, 12.1, bell.global_position.z + 4))
	await shoot(bell.global_position + Vector3(0, -0.9, 0.9), "the bell")
	await frames(10)
	check(school.IsRinging, "the tongue rings it")
	for wave in 3:
		for frame in 200:
			await frames()
			if school.Wave == wave + 1 and school.RobotsLeft > 0:
				break
		check(school.Wave == wave + 1 and school.RobotsLeft >= 3, "wave %d: %d robots" % [wave + 1, school.RobotsLeft])
		await frames(60)
		for robot in school.get_children():
			if robot.has_signal("Destroyed"):
				check(robot.global_position.y > 11.5, "%s stands in the yard" % robot.name)
		if wave == 0: # Running away stops it, and it can be rung again.
			await settle(spot("Village"))
			await frames(5)
			check(not school.IsRinging and school.RobotsLeft == 0, "running off sends them home")
			await settle(Vector3(bell.global_position.x, 12.1, bell.global_position.z + 4))
			await shoot(bell.global_position + Vector3(0, -0.9, 0.9), "the bell")
			for frame in 200:
				await frames()
				if school.RobotsLeft > 0:
					break
			check(school.Wave == 1, "and it rings again from the first wave")
		player.global_position = bell.global_position + Vector3(0, 8, 0) # Out of their way.
		for robot in school.get_children():
			if robot.has_signal("Destroyed"):
				robot.emit_signal("Destroyed")
				robot.queue_free()
		await settle(Vector3(bell.global_position.x, 12.1, bell.global_position.z + 4))
	await frames(20)
	check(school.IsDone and not asleep(prize), "beating the last wave wakes the squeezebox")

# The way to beat the ant: off the end of the wharf and straight over the water, never stopping.
func cut_part() -> void:
	var race := node("Race")
	await settle(race.global_position + Vector3(1.8, 0.1, 0))
	for frame in 300:
		await frames()
		if race.Now == 2:
			break
	for place: Vector3 in [map(71.3, 82, 0.06)]:
		var target := on(place.x, place.y, place.z)
		for frame in 300:
			if flat(target - player.global_position).length() < 1.4:
				break
			stick(way_to(target))
			if player.is_on_floor() and flat(player.velocity).normalized().dot(way_to(target)) > 0.96 and flat(target - player.global_position).length() > 9.0:
				await race_long()
			await frames()
	print("VILLAGE: the race, on the wharf after %.1f s" % race.Elapsed)
	var stops: Array = node("Routes/WharfToTheLighthouse").get_children()
	for i in stops.size() - 1:
		await race_hop(stops[i], stops[i].get_meta("on"), stops[i + 1])
	print("VILLAGE: the race, at the lighthouse's shore after %.1f s" % race.Elapsed)
	for step in ["Rocks1", "Rocks2"]:
		await climb_on(top_of("Island/" + step))
	await climb_on(node("Race/Goal").global_position)
	for frame in 200:
		if race.Now != 2:
			break
		stick(way_to(node("Race/Goal").global_position))
		await frames()
	stick(Vector2.ZERO)
	print("VILLAGE: over the water raced in: ", (level.get_node("HUD/Challenge") as Label).text)
	check(race.IsDone and not asleep(node("Motes/Race")), "the straight line over the water beats the ant")
	await frames(100)
	check(node("Race/Goal/Flag").position.y > 7.5, "the flag is up")

func top_of(path: String) -> Vector3:
	return standing(node(path).global_position + Vector3.UP * 3)

# Runs on and jumps off the edge without stopping, a dash if it is far.
func race_hop(from: Marker3D, reach: float, to: Marker3D) -> void:
	if broken:
		return
	var way := flat(to.global_position - from.global_position).normalized()
	var far := flat(to.global_position - from.global_position).length() - reach - float(to.get_meta("back"))
	for frame in 90:
		if flat(from.global_position - player.global_position).dot(way) + reach < 0.6:
			break
		stick(way_to(to.global_position))
		await frames()
	await race_leap(to.global_position, far > 7.4)
	check(player.is_on_floor() and player.global_position.y > -0.3 and flat(player.global_position - to.global_position).length() < 5.0, "%s: %.1f m without stopping" % [from.name, far])

func climb_on(to: Vector3) -> void:
	if broken:
		return
	for frame in 60:
		if flat(to - player.global_position).length() < 4.5:
			break
		stick(way_to(to))
		await frames()
	await race_leap(to, false)

func race_long() -> void:
	Input.action_press("crouch")
	await frames(2)
	press("jump")
	await frames(3)
	Input.action_release("jump")
	Input.action_release("crouch")

func race_leap(to: Vector3, dash: bool) -> void:
	press("jump")
	for frame in 120:
		stick(way_to(to))
		if frame == 16 and dash:
			Input.action_press("air_dash")
		elif frame == 18:
			Input.action_release("air_dash")
		await frames()
		if int(player.get("GameplayState")) == HANG:
			tap_event("move_forward")
		if frame > 5 and player.is_on_floor() and int(player.get("GameplayState")) == 0:
			break
	Input.action_release("jump")

# How long the ant's own way takes with one long jump after another, and with plain running, over the straight hayfield side of the hill.
func leaps_part() -> void:
	for leaping in [false, true]:
		await settle(spot_on(76, 250, 12))
		var goal := spot_on(150, 243, 12)
		var middle := spot_on(112, 243, 12)
		for frame in 60:
			stick(way_to(middle))
			await frames()
		var from := player.global_position
		var since := Engine.get_physics_frames()
		while flat(player.global_position - goal).length() > 6.0 and Engine.get_physics_frames() - since < 900:
			stick(way_to(goal if player.global_position.x > 8 else middle))
			if leaping and player.is_on_floor():
				Input.action_press("crouch")
				await frames(2)
				press("jump")
				await frames(3)
				Input.action_release("jump")
				Input.action_release("crouch")
			await frames()
		var time := (Engine.get_physics_frames() - since) / 60.0
		print("VILLAGE: %s took %.1f s, %.1f m/s" % ["long jumps" if leaping else "running", time, flat(player.global_position - from).length() / time])
		release_all()
