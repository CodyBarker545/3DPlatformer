extends SceneTree

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/LobsterBossRuntimeCheck.gd
# The real frog against the real lobster on a plain round floor: each attack, the way out of it, the opening, the rounds and the reset.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const BOSS = preload("res://Scenes/Enemies/LobsterBoss.tscn")
const COURSE = preload("res://Scenes/Levels/playground.tscn")
const PLATFORM = preload("res://Scripts/Levels/SmashPlatform.cs")
const SPOT := Vector3(0, 0.05, 14)
const MOVES := ["move_left", "move_right", "move_forward", "move_backward"]
var world: Node3D
var player: CharacterBody3D
var boss: Node3D
var beaten := 0
var slipped := 0
var failures := 0
var rng := RandomNumberGenerator.new()
var age := {}
var was := {}
var press := 0
var stopped := 0
var noisy := true
var tally := {}

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("LOBSTER: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1

func ticks(count: int) -> void:
	for i in count:
		await physics_frame

func let_go() -> void:
	Input.action_release("jump")
	for move in MOVES:
		Input.action_release(move)

# The camera looks along -Z, so these are floor directions.
func steer(way: Vector3) -> void:
	for move in MOVES:
		Input.action_release(move)
	if way.length() < 0.05:
		return
	Input.action_press("move_right" if way.x > 0 else "move_left", absf(way.x))
	Input.action_press("move_backward" if way.z > 0 else "move_forward", absf(way.z))

func platform(at: Vector3, size: Vector3, from_round := 0, unbreakable := false) -> Node3D:
	var body: Node3D = PLATFORM.new()
	body.Size = size
	body.FromRound = from_round
	body.Unbreakable = unbreakable
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	body.position = at
	world.add_child(body)
	return body

func setup(at := SPOT, faster := true) -> void:
	let_go()
	if is_instance_valid(world):
		world.free()
	world = Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = CylinderShape3D.new()
	shape.shape.radius = 23.0
	shape.shape.height = 1.0
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	world.add_child(floor_body)
	boss = BOSS.instantiate()
	boss.Seed = 1 # Before he enters: he rolls his dice in _Ready, and some rolls drop two pots, not three.
	world.add_child(boss)
	player = PLAYER.instantiate()
	player.position = at
	world.add_child(player)
	if faster:
		boss.RestTime = 0.2
		boss.DoubleSlams = 0.0
	beaten = 0
	slipped = 0
	boss.Destroyed.connect(func(): beaten += 1)
	player.Knocked.connect(func(): print("LOBSTER: knocked during %s %.2f at %s" % [boss.MoodName if is_instance_valid(boss) else "-", boss.Progress if is_instance_valid(boss) else 0.0, player.position]))
	player.get_node("TongueGrapple").SlippedOff.connect(func(): slipped += 1)

func until(mood: String, limit := 1500, heal := false) -> void:
	for i in limit:
		if heal and player.Health < 3:
			player.Revive()
		if boss.MoodName == mood:
			return
		await physics_frame
	check(false, "never reached " + mood)

func put(at: Vector3) -> void:
	player.ResetTongueGrapple()
	player.position = at
	player.velocity = Vector3.ZERO
	player.Revive()

# Skips to a round the short way. The real way is checked on its own below.
func round_of(hits: int) -> void:
	while boss.Hits < hits:
		await until("Stuck")
		boss.BeHit()
		put(SPOT)

func shoot(at: Vector3) -> void:
	player.get_node("TongueGrapple").Fire(at, (at - player.global_position - Vector3.UP * 1.2).normalized())

func flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)

func wave() -> Node3D:
	for child in boss.get_node("Litter").get_children():
		if child.has_method("IsSheltered"):
			return child
	return null

func run() -> void:
	setup(Vector3(0, 0.05, 20))
	await ticks(90)
	check(boss.MoodName == "Waiting", "waits while the frog stands 20 m out")

	# Slam. Standing still is hit. Running off once the mark stops is safe in every direction, and the joint is in reach from there.
	for at in [SPOT, Vector3(0, 0.05, 4.5), Vector3(0, 0.05, 21.5)]:
		setup()
		await ticks(3)
		player.position = at
		await until("Stuck")
		await ticks(2)
		check(player.Health == 2, "slam hits a frog who stands still %.1f m out" % at.z)
		await ticks(70)
		check(player.Health == 2 and player.position.y > -0.5, "and one mistake costs one health, not a swim too (%.1f m out)" % flat(player.position).length())
	for way in [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
		setup()
		while not boss.TargetLocked:
			await physics_frame
		await ticks(14) # Time to notice.
		steer(way)
		await ticks(30)
		let_go()
		await until("Stuck")
		await ticks(5)
		check(player.Health == 3, "slam misses a frog who runs %s" % way)
		var far: float = player.global_position.distance_to(boss.JointPosition)
		shoot(boss.JointPosition)
		await ticks(50)
		check(boss.Hits == 1 and player.Health == 3, "and a real shot from %.1f m zips him onto the joint" % far)

	# From round 2 the mark runs ahead of him. Running on in a circle is hit. Turning back or stopping is safe.
	for way in ["runs on", "turns back", "stops"]:
		setup()
		await round_of(1)
		boss.RestTime = 1.0
		boss.PotRobot = null
		boss.Pot = null # Nothing in his way.
		await until("Sweep", 1500, true)
		await until("Rest", 1500, true)
		put(Vector3(-4, 0.05, 11)) # Early, so his safe time is over when the claw lands.
		await until("Aim")
		steer(Vector3.RIGHT)
		while not boss.TargetLocked:
			await physics_frame
		await ticks(15)
		if way == "turns back":
			steer(Vector3.LEFT)
		elif way == "stops":
			let_go()
		await until("Stuck")
		await ticks(2)
		check(player.Health == (2 if way == "runs on" else 3), "round 2 slam, a running frog %s: %s" % [way, "hit" if player.Health < 3 else "missed"])

	# The double slam: the first one hurts but does not jam.
	setup()
	boss.DoubleSlams = 1.0
	boss.RestTime = 1.0
	await round_of(1)
	await until("Sweep", 1500, true)
	await until("Rest", 1500, true)
	put(SPOT)
	await until("Bounce")
	await ticks(2)
	check(player.Health == 2 and not boss.get_node("Joint").visible, "the first of two slams hits and shows no joint")
	await until("Slam")
	await until("Stuck", 30)
	check(boss.get_node("Joint").visible, "and the second one jams")

	# He answers a hit at once.
	setup()
	for hits in [1, 2]:
		await until("Stuck", 1500, true)
		boss.BeHit()
		put(SPOT)
		while boss.MoodName == "Hurt":
			await physics_frame
		check(boss.MoodName == ["SnapWarn", "SweepWarn"][hits - 1], "hit %d is answered with %s" % [hits, boss.MoodName])

	# A stomp counts without the tongue.
	setup()
	await until("Stuck")
	await ticks(3)
	put(boss.JointPosition + Vector3.UP * 1.5)
	await ticks(30)
	check(boss.Hits == 1, "a stomp on the joint counts too")

	# Nothing else opens him.
	setup(Vector3(0, 0.05, 7))
	await until("Aim")
	shoot(Vector3(0, 2, 1))
	var held := false
	for i in 30:
		await physics_frame
		held = held or player.get_node("TongueGrapple").IsAttached
	check(slipped == 1 and not held and boss.Hits == 0, "his shell refuses the tongue")
	put(boss.JointPosition + Vector3.UP * 1.5)
	await ticks(30)
	check(boss.Hits == 0, "falling where the joint was does nothing when he is not stuck")
	setup()
	await until("Stuck")
	await ticks(3)
	var joint: Vector3 = boss.JointPosition
	put(Vector3(5, 0.05, 14))
	await until("PullOut")
	await ticks(3)
	shoot(joint)
	await ticks(40)
	check(boss.Hits == 0, "a shot after he tears free does nothing")

	# His middle never holds, hurts or crushes the frog.
	setup()
	await until("Rest")
	put(Vector3(0.5, 0.05, 0.5))
	steer(Vector3.FORWARD)
	await ticks(50)
	check(flat(player.position).length() > 3.6 and player.Health == 3, "a frog inside him is let out unhurt (%.1f m)" % flat(player.position).length())

	# Sweep.
	for at in [4.5, 14.0, 22.0]:
		for way in ["stand", "jump", "climb"]:
			setup()
			boss.StuckTime = 0.3
			if way == "climb":
				platform(Vector3(0, 0.9, at), Vector3(1.6, 1.8, 1.6), 0, true)
			await until("PullOut")
			put(Vector3(0, 1.85 if way == "climb" else 0.05, at))
			await until("Sweep")
			while boss.MoodName == "Sweep":
				if way == "jump" and boss.Progress > (0.27 if at < 6.0 else 0.31): # Close in, the arm is as wide as he is.
					Input.action_press("jump")
				await physics_frame
			check(player.Health == (2 if way == "stand" else 3), "sweep, %s at %.1f m: %s" % [way, at, "hit" if player.Health < 3 else "missed"])
			await ticks(60)
			check(player.position.y > -0.5, "and he is still on the dock")

	# Tail snap.
	for way in ["stand", "jump"]:
		setup()
		boss.StuckTime = 0.3
		boss.RestTime = 1.0
		boss.PotRobot = null # Only the ring may touch him here.
		await round_of(1)
		await until("SnapWarn")
		put(SPOT)
		await until("Snap")
		while wave() == null:
			await physics_frame
		check(boss.BodyPosition.z < -5.0, "tail snap throws him back from the frog")
		var ring := wave()
		for i in 200:
			if not is_instance_valid(ring) or ring.Radius > flat(player.position - ring.global_position).length() + 1.5:
				break
			if way == "jump" and ring.Radius > flat(player.position - ring.global_position).length() - 2.0:
				Input.action_press("jump")
			await physics_frame
		check(player.Health == (2 if way == "stand" else 3), "ring, %s: %s" % [way, "hit" if player.Health < 3 else "missed"])
		check(player.position.y > -0.5, "and he is still on the dock")

	# Pots.
	for way in ["stand", "step off"]:
		setup()
		boss.Wave = null # Only the pots may touch him here.
		await round_of(1)
		await until("PotsWarn", 1500, true)
		put(SPOT)
		await ticks(1)
		var first: Vector3 = boss.get_node("Mark1").position
		var side: Vector3 = flat(boss.get_node("Mark2").position - first).normalized().cross(Vector3.UP)
		if way == "step off":
			await ticks(14)
			steer(side)
			await ticks(22)
			let_go()
		await until("Pots")
		await ticks(80) # They land while he is already winding up the sweep.
		check(boss.MoodName == "SweepWarn", "pots, %s: the sweep is already coming" % way)
		check(player.Health == (2 if way == "stand" else 3), "pots, %s: %s" % [way, "hit" if player.Health < 3 else "missed"])
		if way == "step off":
			check(boss.PotCount == 2, "two pots stay as platforms (%d)" % boss.PotCount)
			check(boss.LitterCount == 3, "and the third spills a robot (%d things: %s)" % [boss.LitterCount, boss.get_node("Litter").get_children() if boss.has_node("Litter") else "-"])

	# Platforms.
	setup()
	var low := platform(Vector3(0, 0.9, 14), Vector3(3, 1.8, 3))
	var hard := platform(Vector3(14, 0.9, 0), Vector3(3, 1.8, 3), 0, true)
	var second := platform(Vector3(-14, 0.9, 0), Vector3(3, 1.8, 3), 1)
	var third := platform(Vector3(0, 0.9, -14), Vector3(3, 1.8, 3), 2)
	put(Vector3(0, 1.85, 14))
	await ticks(5)
	check(low.IsUp and hard.IsUp and not second.IsUp and not third.IsUp, "only the first round's platforms stand at the start")
	await until("Stuck")
	await ticks(2)
	check(not low.IsUp and boss.Target.y < 0.1, "the claw smashes a platform and jams in the floor under it")
	boss.BeHit()
	put(Vector3(-14, 0.05, 0))
	await ticks(90)
	check(second.IsUp and not low.IsUp and not third.IsUp, "round 2 raises its own and leaves the smashed one down")
	check(player.position.y > 1.7 and player.Health == 3, "and carries up a frog standing there (%.2f m)" % player.position.y)
	await until("Aim", 1500, true)
	put(Vector3(14, 1.85, 0))
	await until("Stuck")
	await ticks(2)
	check(hard.IsUp and boss.Target.y > 1.7, "an unbreakable one takes the slam")
	boss.BeHit()
	put(Vector3(8, 0.05, 14))
	await ticks(90)
	check(third.IsUp and second.IsUp and not low.IsUp, "round 3 raises the last ones")

	# Loose claw.
	setup()
	boss.PotRobot = null
	boss.Wave = null
	await round_of(2)
	boss.SnapWarnTime = 30.0 # Holds him still while the claw is tried.
	await until("SnapWarn", 1500, true)
	var claw: Node3D = boss.Loose
	check(claw != null, "the last round shakes a claw loose")
	put(SPOT + Vector3(6, 0, 0))
	for i in 400:
		if player.Health < 3:
			break
		await physics_frame
	check(player.Health == 2 and flat(claw.global_position - player.global_position).length() < 3.0, "it crawls up and pinches a frog who stands still")
	var wall := platform(claw.global_position * Vector3(1, 0, 1) + Vector3(0, 0.9, -3), Vector3(5, 1.8, 1), 0, true)
	put(wall.position + Vector3(0, -0.85, -3.5))
	for i in 360:
		if player.Health < 3:
			break
		await physics_frame
	check(player.Health == 2, "and finds its way round a wall")
	put(claw.global_position + Vector3(4.5, 0.1, 0))
	await ticks(5)
	shoot(claw.global_position + Vector3.UP * 0.6)
	await ticks(30)
	check(claw.IsFlipped and boss.Hits == 2, "the tongue flips it, which does not hurt the boss")
	put(claw.global_position + Vector3(0.9, 0.1, 0))
	await ticks(80)
	check(player.Health == 3, "it is harmless on its back")
	put(claw.global_position + Vector3(5, 0.1, 0))
	await ticks(260)
	check(is_instance_valid(claw) and not claw.IsFlipped, "and it gets up again")

	# Losing starts everything over and leaves nothing behind.
	setup()
	low = platform(Vector3(0, 0.9, 14), Vector3(3, 1.8, 3))
	third = platform(Vector3(0, 0.9, -14), Vector3(3, 1.8, 3), 2)
	var nodes := world.get_child_count()
	await until("Stuck")
	await round_of(2)
	await until("PotsWarn", 1500, true)
	await until("Rest", 1500, true)
	check(boss.LitterCount > 1 and not low.IsUp and third.IsUp, "round 3 is littered (%d things)" % boss.LitterCount)
	put(Vector3(0, 0.05, 21))
	for i in 3:
		player.TakeFall()
	await ticks(70)
	check(player.Health == 3 and boss.Hits == 0 and boss.MoodName == "Waiting", "a defeat starts the fight over")
	check(boss.LitterCount == 0 and world.get_child_count() == nodes and low.IsUp and not third.IsUp, "with the arena as it was")
	check(boss.get_node("ArmLeft/Claw").visible and boss.get_node("ArmRight/Claw").visible, "and both claws back on")

	# Leaving in the middle of a fight must not leave him listening.
	world.remove_child(boss)
	for i in 3:
		player.TakeFall()
	await ticks(70)
	check(player.Health == 3, "a defeat after he is gone is harmless")
	boss.free()

	# A level that swaps its robots for fresh ones after a defeat leaves him to reset himself.
	world.free()
	world = COURSE.instantiate()
	boss = BOSS.instantiate()
	boss.position = Vector3(0, 0, 900)
	world.add_child(boss)
	root.add_child(world) # Its Playground script remembers every robot now.
	player = world.get_node("Player")
	await ticks(5)
	for i in 3:
		player.TakeFall()
	await ticks(70)
	check(player.Health == 3 and is_instance_valid(boss) and boss.is_inside_tree() and boss.get_parent() == world, "a level's robot reset leaves him in place")

	# Whole fights at the real pace. A careful player gets through; one who only circles and shoots does not.
	var wins := {"perfect": 0, "careless": 0}
	for kind in wins:
		for fight_seed in [1, 2, 3, 4]:
			setup(Vector3(0, 0.05, 20), false)
			boss.Seed = fight_seed
			boss.StartOver()
			var result: Array = await bot(kind, fight_seed)
			wins[kind] += 1 if result[0] else 0
			print("LOBSTER: %s player, fight %d: %s in %.0f s, hurt %d times" % [kind, fight_seed, "won" if result[0] else "lost", result[1], result[4]])
			if result[0] and wins[kind] == 1:
				let_go()
				await ticks(60)
				check(boss.LitterCount == 0, "what he left goes with him")
				put(Vector3(0, 0.05, 21))
				await ticks(int(boss.AgainAfter * 60) + 10)
				check(boss.Hits == 0 and boss.MoodName == "Waiting", "and he sets up again after a while")
	check(wins["perfect"] >= 3, "a careful player usually wins (%d of 4)" % wins["perfect"])
	check(wins["careless"] <= 1, "a careless one usually loses (won %d of 4)" % wins["careless"])
	let_go()
	print("LOBSTER: %d failures" % failures)
	quit(1 if failures else 0)

# Ticks since a player noticed something: 0.25 s after it starts, or later when he slips.
func after(key: String, on: bool) -> int:
	if not on:
		age[key] = 0
	else:
		if age.get(key, 0) == 0:
			was[key] = 15 + (12 if noisy and rng.randf() < 0.08 else 0)
		age[key] = age.get(key, 0) + 1
	return age[key] - was.get(key, 15)

# Seconds until the sweeping claw reaches him.
func arm_time() -> float:
	var best := 0.0
	var claw := Vector3.ZERO
	for a in ["ArmLeft/Claw", "ArmRight/Claw"]:
		var c: Node3D = boss.get_node(a)
		var d := flat(c.global_position - boss.BodyPosition)
		if c.visible and c.global_position.y < 1.4 and d.length() > best:
			best = d.length(); claw = d
	if best < 5.5: return 9.0
	var me := flat(player.position - boss.BodyPosition)
	var gap := absf(angle_difference(atan2(claw.x, claw.z), atan2(me.x, me.z)))
	return maxf(0.0, gap - 1.3 / maxf(me.length(), 1.0)) / (deg_to_rad(boss.SweepDegrees) / boss.SweepTime)

func jump_now() -> void:
	if press <= 0: press = 14

# Plays one fight with only what a player can do: run, jump and shoot. Returns won, seconds, health left, hits scored and times hurt.
# careless circles and shoots when he is stuck. careful reacts to each warning, with errors. perfect does the same without errors.
# The rest try to hide: hug his body, camp on a high table, stand under one, stand still.
func bot(kind: String, fight_seed: int) -> Array:
	rng.seed = fight_seed
	age = {}
	was = {}
	press = 0
	stopped = 0
	var side := 1.0 if fight_seed % 2 == 0 else -1.0
	var hurt := [0]
	player.Knocked.connect(func():
		hurt[0] += 1
		var during: String = kind + " " + boss.MoodName
		tally[during] = tally.get(during, 0) + 1)
	noisy = kind != "perfect"
	var lost := [false]
	player.Defeated.connect(func(): lost[0] = true)
	var angle := rng.randf_range(-0.5, 0.5)
	var home := Vector3(sin(angle), 0, cos(angle)) * 11.5
	var start := 0
	var err := 0.0
	var most := 0
	for tick in 60 * 100:
		if lost[0] or beaten > 0: break
		most = maxi(most, boss.Hits)
		var mood: String = boss.MoodName
		if mood != "Waiting": start += 1
		var me := flat(player.position)
		var way := Vector3.ZERO
		var tongue := player.get_node("TongueGrapple")
		var stuck := after("stuck", mood == "Stuck")
		if mood == "Waiting" and kind != "pier":
			way = home - me
		elif stuck > (10 if kind == "careless" else 0) and mood == "Stuck":
			var joint: Vector3 = boss.JointPosition - player.position
			if joint.length() > 6.5 or stuck % 50 > 40: way = flat(joint)
			elif tongue.CanFire: shoot(boss.JointPosition)
		elif kind == "careless":
			var out := me.normalized() if me.length() > 0.5 else Vector3.BACK
			way = out.cross(Vector3.UP) * side + out * clampf(10.8 - me.length(), -1.0, 1.0)
		elif kind == "hug":
			var out := flat(player.position - boss.BodyPosition)
			way = out.normalized() * (4.4 - out.length()) if absf(4.4 - out.length()) > 0.3 else Vector3.ZERO
		elif kind in ["camper", "under", "still"]:
			var nest: Vector3 = {"camper": Vector3(10.96, 4.6, 10.96), "under": Vector3(9.9, 0.05, 9.9), "still": home}[kind]
			if start == 2: player.position = nest
			if kind != "camper" and flat(nest - player.position).length() > 0.6: way = flat(nest - player.position)
		elif kind == "pier":
			way = Vector3(0, 0, 26) - me if boss.MoodName != "Waiting" else Vector3(0, 0, 15) - me
			if way.length() < 0.5: way = Vector3.ZERO
		else:
			way = careful(me, home, mood, side)
		if kind in ["careful", "perfect"]:
			var arm := after("sweep", mood == "Sweep")
			if arm < -10: err = rng.randfn(0.0, 0.045) if noisy else 0.0
			if mood == "Sweep" and player.position.y < 1.0 and arm_time() < 0.21 + err: jump_now()
			var ring := wave()
			if after("ring", ring != null) > 0:
				var gap: float = (flat(player.position - ring.global_position).length() - ring.Radius) / ring.Speed
				if gap > -0.05 and gap < 0.2 + err: jump_now()
		if way.length() > 0.4:
			steer(way.normalized())
			stopped = stopped + 1 if flat(player.velocity).length() < 2.0 else 0
			if stopped > 10: jump_now()
		else:
			steer(Vector3.ZERO)
			stopped = 0
		press -= 1
		if press > 0: Input.action_press("jump")
		else: Input.action_release("jump")
		await physics_frame
	return [beaten > 0, start / 60.0, player.Health if beaten else 0, most, hurt[0]]

func careful(me: Vector3, home: Vector3, mood: String, side: float) -> Vector3:
	var locked: bool = boss.TargetLocked and mood in ["Aim", "Slam"]
	var push := Vector3.ZERO
	if after("lock", locked) > 0:
		var off := flat(player.position - boss.Target)
		if off.length() < boss.SlamRadius + 1.0:
			var along := off if off.length() > 0.6 else Vector3(-me.z, 0, me.x) * side
			push += along.normalized() * 2.0
	elif after("aim", mood == "Aim") > 0:
		push += Vector3(-me.z, 0, me.x).normalized() * side * 0.7 # Already on the move, ready to turn.
	for i in 3:
		var mark: Node3D = boss.get_node("Mark%d" % (i + 1))
		var pots_on: bool = mark.visible and (mood.begins_with("Pots") or "LateLockTime" in boss)
		if after("pot%d" % i, pots_on) > 0:
			var off := flat(player.position - mark.position)
			if off.length() < boss.PotRadius + 0.7:
				push += (off if off.length() > 0.3 else Vector3(-me.z, 0, me.x) * side).normalized() * 1.5
	var tongue := player.get_node("TongueGrapple")
	for thing in boss.get_node("Litter").get_children():
		if thing.has_method("TakeTongueHit") and not (thing == boss.Loose and thing.IsFlipped):
			var d := flat(thing.global_position - player.position)
			if d.length() < 6.5 and tongue.CanFire and push == Vector3.ZERO and mood != "Sweep":
				shoot(thing.global_position + Vector3.UP * 0.7)
			elif d.length() < 4.0:
				push -= d.normalized()
	if push != Vector3.ZERO:
		if stopped > 5: push = push.rotated(Vector3.UP, 1.3 * side) # Slides along what blocks him.
		var out := me + push.normalized() * 2.0
		return push - (me.normalized() * 2.0 if out.length() > 21.0 else Vector3.ZERO)
	if mood in ["Sweep", "SweepWarn"]: return Vector3.ZERO
	return home - me if (home - me).length() > 1.5 else Vector3.ZERO
