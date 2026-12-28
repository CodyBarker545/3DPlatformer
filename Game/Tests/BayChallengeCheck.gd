extends "res://Tests/BayLevelCheck.gd"

# Drives the real frog through the bay's five challenges. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayChallengeCheck.gd -- Slide
# "Street" takes angle= and dash, as Hooks in BayLevelCheck.gd does.

func parts() -> Array:
	return ["Street", "Slide", "Race", "Mitts", "Secret"]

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
	await hooks_part()
	check(lights.IsDone and lights.Lit == lights.Total, "all lit in one go, and they stay lit on the ground")
	check(not asleep(prize), "the squeezebox turned up in the square")

func way_between(i: int) -> Vector2:
	return flat(ring("Poles/Light%d" % (i + 2)) - ring("Poles/Light%d" % (i + 1))).normalized()

func slide_part() -> void:
	var run := node("Slide")
	var prize := node("Motes/Slide") as Node3D
	var path_a := (node("Chutes/Chute1Path") as Path3D).curve
	var path_b := (node("Chutes/Chute2Path") as Path3D).curve
	await settle(spot_on(174.2, 240.3, 24.2))
	check(player.is_on_floor() and asleep(prize), "on the stage at the top")
	await settle(spot_on(166.5, 247, 20))
	await jump_to(spot_on(168.6, 245.2, 20), spot_on(171, 243.6, 22.1), "up the step", 2.5)
	await jump_to(spot_on(171.6, 243, 22.1), spot_on(174.2, 240.3, 24.2), "onto the stage", 4.5)
	var goal := path_a.sample_baked(4)
	var most := 0.0
	var jumped := false
	var fell := false
	for frame in 1500:
		var a := path_a.get_closest_offset(player.global_position)
		var on_first := a < path_a.get_baked_length() - 1.0 and not jumped
		if on_first:
			goal = path_a.sample_baked(a + 5.0)
			if a > path_a.get_baked_length() - 2.5:
				press("jump")
				jumped = true
		else:
			goal = path_b.sample_baked(path_b.get_closest_offset(player.global_position) + 5.0)
		stick(way_to(goal))
		await frames()
		most = maxf(most, player.velocity.length())
		if tracing and frame % 15 == 0:
			print("SLIDE %s speed %.1f chute %s" % [player.global_position.snappedf(0.1), player.velocity.length(), player.IsOnChute])
		if run.IsDone or (run.Elapsed > 0.5 and not run.IsRunning):
			break
	stick(Vector2.ZERO)
	Input.action_release("jump")
	print("VILLAGE: slide took %.1f s, fastest %.1f m/s" % [run.Elapsed, most])
	check(run.IsDone and not asleep(prize), "down the slide in one go, over the gap")

func race_part() -> void:
	var race := node("Race")
	var body := node("Race/Body") as Node3D
	var prize := node("Motes/Race") as Node3D
	await settle(race.global_position + Vector3(-1.8, 0.1, 0))
	for frame in 300:
		await frames()
		if race.Now == 2:
			break
	check(race.Now == 2, "standing by the puffin starts the race")
	var since := Engine.get_physics_frames()
	for frame in 1600: # He stands still: it has to get there and win.
		await frames()
		if race.Now == 3:
			break
	print("VILLAGE: the puffin took %.1f s" % [(Engine.get_physics_frames() - since) / 60.0])
	check(race.Now == 3 and not race.IsDone and asleep(prize), "standing still loses it")
	check(body.global_position.distance_to(spot("Lighthouse")) < 6, "the puffin is at the lighthouse")
	for frame in 500: # 4 s of rest, then the countdown.
		await frames()
		if race.Now == 2:
			break
	check(race.Now == 2 and body.global_position.distance_to(race.global_position) < 2, "it comes back and starts again")
	await run_along([map(130, 154), map(147, 140), map(155, 118), map(157, 113), map(163.5, 96.5, 7), map(166, 84, 7), map(164.5, 71, 10.5), map(164.5, 58, 10.5), map(167, 46, 7), map(160, 41, 7), map(157, 32, 7), map(160, 25, 7)],
		"race by land")
	await frames(5)
	print("VILLAGE: raced in %.1f s" % race.Elapsed)
	check(race.IsDone and not asleep(prize), "the frog beats it by land")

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
	check(player.is_on_floor(), "stands in front of the door")
	for frame in 90:
		stick(way_to(node("Secret/Door").global_position))
		await frames()
		if door.IsInside:
			break
	stick(Vector2.ZERO)
	await frames(30)
	check(door.IsInside and player.is_on_floor() and player.global_position.y > 590, "through the door into the room")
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
