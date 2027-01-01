extends "res://Tests/BayWorkCheck.gd"

# The two rides against the clock in the bay: the cod and the sawmill, won and lost. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BayRideCheck.gd -- Cod
func parts() -> Array:
	return ["Adrift", "Cod", "Saw", "Late"]

func adrift_part() -> void:
	var ride := node("BigOne")
	var raft := node("BigOne/Raft") as Node3D
	var cod := node("BigOne/Cod") as Node3D
	var prize := node("Motes/BigOne") as Node3D
	await settle(node("BigOne/Dock").global_position)
	await jump_to(player.global_position, raft.global_position + Vector3.UP * 0.25, "from the wharf onto the lid", 2.0, 0.4)
	check(player.global_position.y > -0.2, "the lid carries him")
	await strike(cod.global_position, "the cod")
	check(ride.IsRiding, "hooked")
	for frame in 3000: # He just stands there.
		await frames()
		if not ride.IsRiding:
			break
	print("VILLAGE: standing still, the cod got away or tired: ", said())
	check(not ride.IsDone and asleep(prize), "standing still loses it")
	await frames(120)
	check(raft.position.distance_to(ride.Point(0.0)) < 0.1, "the lid is back at the wharf")

func cod_part() -> void:
	var ride := node("BigOne")
	var raft := node("BigOne/Raft") as Node3D
	var cod := node("BigOne/Cod") as Node3D
	var prize := node("Motes/BigOne") as Node3D
	await settle(raft.global_position + Vector3.UP * 0.35)
	await frames(20)
	await strike(cod.global_position, "the cod")
	check(ride.IsRiding, "hooked")
	var health: int = player.Health
	var since := Engine.get_physics_frames()
	var buoys: PackedVector2Array = ride.Buoys
	var logs: PackedFloat32Array = ride.Logs
	var before: float = ride.Along
	var least := 99.0
	var held := 0
	for frame in 3600:
		var speed: float = (ride.Along - before) * 60.0
		before = ride.Along
		var want := 0.0
		for buoy in buoys:
			if buoy.x > ride.Along - 2.0 and buoy.x < ride.Along + 16.0:
				want = buoy.y - signf(buoy.y) * 3.6
				break
		var right: Vector3 = ride.Right(ride.Along)
		stick(Vector2(right.x, right.z) * signf(want - ride.Side) if absf(want - ride.Side) > 0.5 else Vector2.ZERO)
		for at in logs:
			if at - ride.Along > 0 and at - ride.Along < speed * 0.25 and held <= 0:
				press("jump")
				held = 20
		held -= 1
		if held == 0:
			Input.action_release("jump")
		await frames()
		least = minf(least, player.global_position.y)
		if tracing and frame % 30 == 0:
			print("COD at %.0f side %.1f want %.1f speed %.1f health %d off %s floor %s" % [ride.Along, ride.Side, want, speed, player.Health, (player.global_position - raft.global_position).snappedf(0.1), player.is_on_floor()])
		if not ride.IsRiding:
			break
	release_all()
	print("VILLAGE: the ride took %.1f s over %.0f m, health %d of %d, lowest %.1f: %s" % [(Engine.get_physics_frames() - since) / 60.0, ride.Length, player.Health, health, least, said()])
	check(ride.IsDone and not asleep(prize), "landed the big one")
	check(player.Health >= health - 1, "steering and jumping keeps him nearly dry")
	await frames(10)
	await jump_to(player.global_position, spot_on(155.5, 80), "off the lid onto the shore", 4.0, 0.6)

func saw_part() -> void:
	var mill := node("Sawmill")
	var prize := node("Motes/Sawmill") as Node3D
	var rider := node("Sawmill/Rider") as Node3D
	var pad := mill.global_position
	await settle(pad + Vector3.UP * 0.1)
	await frames(5)
	check(mill.IsRunning and asleep(prize), "the pad starts the saw")
	var from := rider.position
	var since := Engine.get_physics_frames()
	var health: int = player.Health
	var stumps := [node("Saw/Stump1").global_position, node("Saw/Stump2").global_position, node("Saw/Stump3").global_position]
	for i in 3:
		stumps[i].y = [31.8, 33.4, 35.0][i]
	await jump_to(pad + Vector3(3.6, 0, 0), stumps[0], "stump 1", 1.8, 0.4)
	for i in [1, 2]:
		await jump_to(edge_toward(stumps[i]), stumps[i], "stump %d" % (i + 1), 1.8, 0.4)
	await jump_to(edge_toward(pad + Vector3(35, 6.6, 0)), pad + Vector3(33.5, 6.6, 0), "onto the foot of the belt", 3.0, 0.4)
	check(mill.Stop == 0, "his place is kept there")
	# A fall costs one and puts him back there.
	player.global_position = pad + Vector3(30, 0.2, 8)
	await frames(40)
	check(player.Health == health - 1 and player.global_position.distance_to(pad + Vector3(35, 6.6, 0)) < 1.5, "a fall puts him back at the belt, for one health")
	player.Revive()
	look_north()
	var held := 0
	var rest := pad + Vector3(59.5, 11.6, -1.5)
	for frame in 500:
		stick(way_to(rest))
		var ahead := node("Sawmill/Log1").global_position.x - player.global_position.x
		if ahead > 0 and ahead < 4.6 and held <= 0 and player.is_on_floor() and player.global_position.y > pad.y + 6.8:
			press("jump")
			held = 20
		await frames()
		held -= 1
		if held == 0:
			Input.action_release("jump")
		if player.global_position.x > rest.x - 0.8 and player.is_on_floor():
			break
	release_all()
	check(player.global_position.y > pad.y + 11 and player.Health == health, "up the belt over the logs, %d hits" % (health - player.Health))
	await creep_to(rest)
	var ferry := node("Saw/Ferry") as Node3D
	var edge := node("Sawmill/Edge") as Node3D
	var dock := pad.z + 8.0
	var was := ferry.position.z
	for frame in 2400: # The deck is coming in, and the saw is at the far end of its way.
		await frames()
		var coming := ferry.position.z < was
		was = ferry.position.z
		if coming and ferry.position.z < dock + 0.8 and edge.global_position.x > pad.x + 61.5:
			break
	await jump_to(pad + Vector3(60.2, 11.6, 1.4), pad + Vector3(60.5, 11.6, 7.5), "past the saw onto the moving deck", 3.0, 0.5)
	check(player.Health == health, "without a scratch")
	for frame in 600:
		stick((flat(ferry.global_position - player.global_position)).limit_length(0.5) if flat(ferry.global_position - player.global_position).length() > 0.6 else Vector2.ZERO)
		await frames()
		if ferry.position.z > dock + 9.8:
			break
	await jump_to(ferry.global_position + Vector3(0, 0.3, 1.3), pad + Vector3(60.5, 11.6, 24.5), "off it onto the corner", 2.5, 0.5)
	check(mill.Stop == 2, "his place is kept at the corner")
	look_north()
	await creep_to(pad + Vector3(59.5, 11.6, 26))
	await swing_on(pad + Vector3(57.4, 11.6, 26), "Saw/Ring1")
	for i in 2:
		stick(Vector2(-1, 0))
		await let_go("Saw/Ring%d" % (i + 1), 40, Vector3(-14, 0, 0))
		await fly_to_ring("Saw/Ring%d" % (i + 2))
	await let_go("Saw/Ring3", 35, Vector3(-14, 0, 0))
	await come_down(pad + Vector3(11, 11.6, 26), "over the saws on three rings", pad.y + 11)
	await creep_to(pad + Vector3(8.5, 11.6, 26))
	check(mill.Stop == 3, "his place is kept before the wall")
	press("jump")
	await frames(16)
	Input.action_release("jump")
	await shoot(pad + Vector3(3, 17.6, 26), "the wall")
	for frame in 150:
		stick(way_to(pad + Vector3(0.5, 18.1, 26)))
		if frame % 8 == 0 and int(player.get("GameplayState")) == HANG:
			tap_event("move_forward")
		await frames()
		if player.is_on_floor() and player.global_position.y > pad.y + 17.8:
			break
	stick(Vector2.ZERO)
	check(player.is_on_floor() and player.global_position.y > pad.y + 17.8, "tongue up the wall")
	check(rider.position.x < from.x - 5, "the animal rides toward the blade")
	await strike(node("Sawmill/Lever").global_position, "the pink lever")
	print("VILLAGE: the sawmill took %.1f s: %s" % [(Engine.get_physics_frames() - since) / 60.0, said()])
	check(mill.IsDone and not asleep(prize), "the saw stops, he is safe, and there is the squeezebox")

func late_part() -> void:
	var mill := node("Sawmill")
	var rider := node("Sawmill/Rider") as Node3D
	var pad := mill.global_position
	var home := rider.position
	await settle(pad + Vector3.UP * 0.1)
	await frames(5)
	check(mill.IsRunning, "the pad starts the saw")
	var nearest := 99.0
	for frame in 6000:
		await frames()
		if not mill.IsRunning:
			break
		nearest = rider.position.x - node("Sawmill/Blade").position.x
	check(nearest > 2.5, "the belt stops before the animal reaches the blade, %.1f m off" % nearest)
	check(not mill.IsDone and asleep(node("Motes/Sawmill")) and rider.position.distance_to(home) < 0.1, "too late: the belt starts over")
	await frames(60)
	check(not mill.IsRunning and player.is_on_floor() and player.global_position.distance_to(pad) < 5, "he stands beside the pad, and it waits for him")
	await run_to(pad, 0.5, 100)
	check(mill.IsRunning, "and starts again when he steps on it")
	# On foot from the town: the slope into the woods.
	await settle(spot_on(222, 262, 20.1))
	await run_along([map(236, 254, 20), map(240, 284, 30), map(240, 294, 30)], "the way up to the sawmill")
