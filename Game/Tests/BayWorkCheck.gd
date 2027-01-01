extends "res://Tests/BayChallengeCheck.gd"

# The bay's newer challenges, driven with the real frog. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayWorkCheck.gd -- Thief
func parts() -> Array:
	return ["Lights", "Thief", "Boss", "Coins", "Caplin", "CaplinLate", "Spots"]

# A shot at something that does not hold the tongue.
func strike(target: Vector3, label: String) -> void:
	var rest := camera.transform
	var head := player.global_position + Vector3.UP * 1.6
	var behind := head - target
	behind.y = 0.0
	camera.global_position = head + behind.normalized() * 4.0 + Vector3.UP * 0.5
	camera.look_at(target)
	var local := camera.project_local_ray_normal(reticle.get_global_transform_with_canvas() * (reticle.size * 0.5))
	camera.rotate_object_local(Vector3.RIGHT, -atan2(local.y, -local.z))
	var aim: Vector3 = tongue.GetAimPoint(camera)
	check(aim.distance_to(target) < 1.3, "%s: clear shot (%.1f m from the mouth)" % [label, mouth.global_position.distance_to(target)])
	tongue.FireAtReticle(aim, camera)
	camera.transform = rest
	await frames(12)

func said() -> String:
	return (level.get_node("HUD/Challenge") as Label).text

func lights_part() -> void:
	var site := node("LightsOut")
	var prize := node("Motes/LightsOut") as Node3D
	var middle := site.global_position
	check(asleep(prize) and site.Alarms == 0, "lights on, no squeezebox")
	await settle(site.to_global(site.Spot(1)) + Vector3.UP * 0.1)
	for frame in 90:
		stick(way_to(site.to_global(site.Spot(1))))
		await frames()
		if site.Alarms > 0:
			break
	stick(Vector2.ZERO)
	check(site.Alarms == 1 and site.RobotCount == 2, "seen in the light: %d robots come" % site.RobotCount)
	await frames(60)
	for robot in site.get_children():
		if robot.has_signal("Destroyed"):
			check(robot.global_position.y > 6.5, "%s stands on the ground" % robot.name)
	await load_level()
	site = node("LightsOut")
	prize = node("Motes/LightsOut")
	# Over the lights: crate, high table, two hooks, high table, office.
	await settle(node("Pieces/Crate285").global_position + Vector3(0, 1.0, 0))
	check(player.is_on_floor(), "up on a crate")
	var table := node("Pieces/Table315").global_position + Vector3.UP * 2.25
	var side := (player.global_position - table) * Vector3(1, 0, 1)
	press("jump")
	await frames(10)
	await shoot(table + side.normalized() * 1.95 + Vector3.DOWN * 0.35, "the high table's edge")
	for frame in 150:
		stick(way_to(table))
		if frame % 8 == 0 and int(player.get("GameplayState")) == HANG:
			tap_event("move_forward")
		await frames()
		if player.is_on_floor() and player.global_position.y > table.y - 0.3:
			break
	release_all()
	check(player.is_on_floor() and player.global_position.y > table.y - 0.3, "from the crate up to the high table")
	var way := (ring("CraneHooks/Hook1") - table) * Vector3(1, 0, 1)
	await swing_on(table + way.normalized() * 1.6, "CraneHooks/Hook1")
	stick(way_to(ring("CraneHooks/Hook2")))
	await let_go("CraneHooks/Hook1", 40, way)
	await fly_to_ring("CraneHooks/Hook2")
	await let_go("CraneHooks/Hook2", 35, way)
	await come_down(node("Pieces/Table135").global_position + Vector3.UP * 2.25, "over the middle on the crane hooks", 7.5)
	check(site.Alarms == 0, "and no light saw him")
	var door := node("LightsOut/Office").global_position
	await run_to(door + Vector3(-6, 0, 11), 1.0, 300)
	await run_to(door + Vector3(0, 0, 9), 0.6, 200)
	for frame in 400:
		var gate: Vector3 = site.to_global(site.Spot(5))
		var here := player.global_position
		# Waits for the light at the door, then goes.
		var close := here.z < door.z + 9.5 and here.z > door.z + 5.0
		if close and absf(gate.x - door.x) < 5.5:
			stick(Vector2.ZERO)
		else:
			stick(way_to(door))
		await frames()
		if site.IsDone:
			break
	stick(Vector2.ZERO)
	print("VILLAGE: seen %d times on the way in: %s" % [site.Alarms, said()])
	check(site.IsDone and not asleep(prize), "into the office, and the squeezebox is there")

func edge_toward(target: Vector3) -> Vector3: # Where the roof he is on ends.
	var on := (target - player.global_position) * Vector3(1, 0, 1)
	on = on.normalized()
	var at := player.global_position
	for i in 60:
		if standing(at + on * 0.25).y < player.global_position.y - 1.2:
			break
		at += on * 0.25
	return at

func thief_part() -> void:
	var chase := node("Thief")
	var gull := node("Thief/Gull") as Node3D
	var prize := node("Motes/Thief") as Node3D
	await settle(top("Steps/Perch"))
	check(chase.Now == 0 or chase.Now == 1, "the gull waits on the first roof")
	await jump_to(player.global_position, roof("Perch"), "up to the gull", 4.0, 0.8)
	await frames(120)
	check(chase.At == 1 and chase.Now == 2, "off it goes to the yellow roof")
	await settle(roof("Yellow") + Vector3(0, 0.3, 0)) # The swing there is driven in "Roofs".
	for frame in 200:
		await frames()
		if chase.Now == 3:
			break
	check(chase.At == 2 and chase.Now == 3, "it laughs on the red one")
	await frames(460)
	check(chase.Snatches == 0 and chase.At == 2, "still ahead of him")
	var stops := ["Red", "Blue", "Small", "White", "Plum", "Perch"]
	for i in stops.size():
		var to := roof(stops[i])
		var edge := edge_toward(to)
		if stops[i] == "Perch": # Too far to jump: the tongue finds the wall under the eave.
			await run_to(edge, 0.5, 200)
			press("jump")
			await frames(14)
			var from := player.global_position + Vector3.UP * 1.2
			var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, Vector3(to.x, to.y - 1.0, to.z), 1, [player.get_rid()]))
			for frame in 20:
				if hit and mouth.global_position.distance_to(hit.position) < 8.2:
					break
				steer(to)
				await frames()
			await shoot(hit.position, "the wall of " + stops[i])
			for frame in 150:
				stick(way_to(to))
				if frame % 8 == 0 and int(player.get("GameplayState")) == HANG:
					tap_event("move_forward")
				await frames()
				if frame > 5 and player.is_on_floor() and player.global_position.y > to.y - 1.5:
					break
			Input.action_release("jump")
			stick(Vector2.ZERO)
			check(player.is_on_floor() and player.global_position.y > to.y - 1.5, "tongue over to the roof of " + stops[i])
		else:
			await jump_to(edge, to, "jumps to the roof of " + stops[i], 6.0, 1.6)
		if player.global_position.y < 10.0:
			await settle(to + Vector3(0, 0.3, 0))
		var had: int = chase.Snatches
		if stops[i] in ["Red", "White", "Perch"]:
			for frame in 240:
				if chase.Now == 3 and gull.global_position.distance_to(mouth.global_position) < 7.5:
					break
				if chase.Now == 3:
					stick(way_to(gull.global_position))
				await frames()
			stick(Vector2.ZERO)
			await strike(gull.global_position, "the gull on " + stops[i])
			check(chase.Snatches == had + 1, "snatch %d" % (had + 1))
		else:
			await frames(60)
	check(chase.IsDone and not asleep(prize), "the hat is back and the squeezebox is in the yard")

func boss_part() -> void:
	var gate := node("Boss")
	var prize := node("Motes/Boss") as Node3D
	await settle(spot_on(258, 82, 7.1))
	await frames(60)
	check(gate.Fighter == null and asleep(prize), "no boss before the office is broken into")
	await settle(node("LightsOut/Office").global_position + Vector3(0, -1.4, 0.5))
	await frames(10)
	check(node("LightsOut").IsDone and gate.Fighter != null, "breaking in brings him")
	check(not level.has_node("CraneHooks"), "the crane hooks make room for him")
	var hits := [0, 0]
	gate.Fighter.Slammed.connect(func(): hits[0] += 1)
	gate.Fighter.HitPlayer.connect(func(): hits[1] += 1)
	player.CannotBeHurt = true
	await settle(spot_on(276, 73, 7.2))
	for frame in 900:
		await frames()
		if hits[0] > 1:
			break
	check(hits[0] > 1, "he wakes and slams, %d hits" % hits[1])
	check(player.global_position.y > 6.5, "nobody goes through the floor")
	gate.Fighter.emit_signal("Destroyed") # The fight itself is driven in LobsterBossRuntimeCheck.gd.
	await frames(5)
	check(gate.IsDone and not asleep(prize), "beating him wakes the squeezebox")

func coins_part() -> void:
	var prize := node("Motes/AllCoins") as Node3D
	check(asleep(prize), "asleep at the start")
	for coin in node("Motes").get_children():
		if not coin.get_script() or not coin.has_method("_on_none") and coin.get_script().resource_path.ends_with("LanternReward.cs"):
			continue
		player.global_position = coin.global_position - Vector3.UP * 0.9
		player.velocity = Vector3.ZERO
		await frames(4)
	print("VILLAGE: coins %d of %d" % [level.CollectedMarkers, level.TotalMarkers])
	check(level.CollectedMarkers == level.TotalMarkers and node("AllCoins").IsDone and not asleep(prize), "all coins wake the squeezebox")

# The fish on the sand of one sort that is nearest to him.
func fish_ashore(run: Node, bad: bool) -> Node3D:
	var best: Node3D = null
	for fish in run.get_children():
		if fish is StaticBody3D and "IsAshore" in fish and fish.IsAshore and (int(fish.Is) == 2) == bad:
			if best == null or fish.global_position.distance_to(player.global_position) < best.global_position.distance_to(player.global_position):
				best = fish
	return best

func caplin_part() -> void:
	var run := node("Caplin")
	var prize := node("Motes/Caplin") as Node3D
	var buddy := node("Caplin/Buddy") as Node3D
	# On foot: down the new slope from the farm, along the sand to the buddy.
	await settle(spot_on(-2, 97, 7.1))
	await run_along([map(-1, 89, 7), map(4, 73, 0), map(-10, 76, 0), map(-24, 80, 0)], "from the farm down to the caplin beach")
	await frames(10)
	check(said().contains("sculpins") and not run.IsRunning and asleep(prize), "the buddy tells the rules and waits")
	await strike(buddy.global_position, "the buddy")
	check(run.IsRunning, "a tap with the tongue starts it")
	var since := Engine.get_physics_frames()
	var shots := 0
	var took_bad := false
	while run.IsRunning and shots < 90 and Engine.get_physics_frames() - since < 3700:
		var want_bad: bool = not took_bad and run.Score >= 4
		var fish := fish_ashore(run, want_bad)
		if fish == null:
			fish = fish_ashore(run, false)
		if fish == null:
			stick(Vector2.ZERO)
			await frames()
			continue
		if fish.global_position.distance_to(player.global_position) > 7.0:
			stick(way_to(fish.global_position))
			await frames()
			continue
		stick(Vector2.ZERO)
		var before: int = run.Score
		var bad := int(fish.Is) == 2
		await quiet_strike(fish.global_position)
		shots += 1
		if bad and run.Score < before:
			took_bad = true
			check(run.Score == maxi(0, before + int(run.SculpinPoints)), "a sculpin takes points away: %d to %d" % [before, run.Score])
	release_all()
	print("VILLAGE: caplin: %d points in %.1f s with %d shots: %s" % [run.Score, (Engine.get_physics_frames() - since) / 60.0, shots, said()])
	check(took_bad and run.IsDone and not asleep(prize), "enough caplin before the time is up, and there is the squeezebox")
	await frames(60)
	var left := 0
	for fish in run.get_children():
		if "IsAshore" in fish:
			left += 1
	check(left == 0, "the beach is empty again")

func quiet_strike(target: Vector3) -> void:
	var rest := camera.transform
	var head := player.global_position + Vector3.UP * 1.6
	var behind := (head - target) * Vector3(1, 0, 1)
	camera.global_position = head + behind.normalized() * 4.0 + Vector3.UP * 0.5
	camera.look_at(target)
	tongue.FireAtReticle(target, camera)
	camera.transform = rest
	await frames(30) # About two shots a second, as a good player would.

func caplinlate_part() -> void:
	var run := node("Caplin")
	run.Seconds = 8.0
	var buddy := node("Caplin/Buddy") as Node3D
	await settle(buddy.global_position + Vector3(0, -0.9, -4))
	await frames(5)
	await strike(buddy.global_position, "the buddy")
	check(run.IsRunning, "it starts")
	var health: int = player.Health
	# Into the sea in the middle of it: back beside the buddy, a health less, and it goes on.
	player.global_position = spot_on(-28, 66, 0.5)
	await frames(150)
	check(run.IsRunning and player.Health <= health and player.global_position.distance_to(buddy.global_position) < 5, "out of the water he is back beside the buddy")
	await frames(400)
	check(not run.IsRunning and not run.IsDone and asleep(node("Motes/Caplin")), "too few: no squeezebox")
	await strike(buddy.global_position, "the buddy again")
	check(run.IsRunning and run.Score == 0, "and he can go again")

# Every numbered place of the F4 menu: he can stand there, and nothing has started yet.
func spots_part() -> void:
	var count := 0
	for marker in get_nodes_in_group("playground_station"):
		if not String(marker.name).left(2).is_valid_int():
			continue
		count += 1
		var at: Vector3 = marker.global_position
		await settle(at + Vector3.UP * 0.1)
		await frames(40)
		check(player.is_on_floor() and player.global_position.distance_to(at) < 1.0, "%s: stands there" % marker.name)
		for one in level.get_children():
			if "IsRunning" in one and one.IsRunning:
				check(false, "%s: %s has already started" % [marker.name, one.name])
	check(count == 12, "twelve numbered places, found %d" % count)
