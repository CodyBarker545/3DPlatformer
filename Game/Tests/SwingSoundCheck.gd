extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/SwingSoundCheck.gd
# The sounds of real swings: the catch, the tongue letting out, the air and creaks, the leap off, the chain's notes,
# and every way the loops must stop. It cannot say how anything sounds.
const HIGH := Vector3(0, 7, -5)

class PhysicsObserver extends Node:
	signal stepped
	func _physics_process(_delta: float) -> void:
		stepped.emit()

var observer: PhysicsObserver
var heard: Array = [] # [sound, tick]
var failures := 0
var checks := 0

func check(ok: bool, message: String) -> bool:
	checks += 1
	print("SWINGSOUND: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1
	return ok

# Waits until after every node's tick, so what was played this tick is already known.
func seen() -> void:
	await observer.stepped

func count(sound: String) -> int:
	return heard.filter(func(entry): return entry[0] == sound).size()

func sounds() -> Node:
	return player.get_node("FrogSounds")

func one(sound: String) -> AudioStreamPlayer:
	return sounds().get_node(sound)

func loop(sound: String) -> AudioStreamPlayer:
	return sounds().get_node(sound + "_loop")

func listen() -> void:
	heard.clear()
	sounds().Played.connect(func(sound): heard.append([str(sound), Engine.get_physics_frames()]))

func on_hook(kind := "run", at := HIGH) -> Node3D:
	await fresh(Vector3(0, 0.05, 0.4 if kind == "stand" else 9.0))
	var ring := hook(at)
	await frames(2)
	listen()
	check(await enter(kind, ring), "%s: the tongue sticks" % kind)
	return ring

func until_angle(ring: Node3D, angle: float, limit := 240) -> void:
	for i in limit:
		if not player.IsSwinging or ahead(ring) >= angle:
			return
		await frames()

func quiet() -> bool:
	return not loop("swing_whoosh").playing and not loop("swing_stretch").playing

func catch_and_swing() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var ring := hook(HIGH)
	await frames(2)
	listen()
	hold("move_forward")
	while player.global_position.z > 0.7:
		await frames()
	await tap("jump")
	await frames(7)
	await shoot(ring.global_position)
	let_go_all()
	var stuck_at := -1
	for i in 20:
		await seen()
		if player.IsSwinging:
			stuck_at = Engine.get_physics_frames()
			break
	var catches := heard.filter(func(entry): return entry[0] == "swing_catch")
	check(catches.size() == 1 and absi(catches[0][1] - stuck_at) <= 1 and count("swing_twang") == 1,
		"the catch slaps and twangs on the tick it sticks (played %d, stuck %d)" % [catches[0][1] if catches else -1, stuck_at])
	check(count("tongue_stick") == 0, "and is not the wall's sound")

	var from: float = player.global_position.distance_to(HIGH - Vector3.UP * 0.9)
	var stretched := 0
	var first_stretch := -1
	var last_stretch := -1
	var pitches := []
	var levels := [] # [speed, whoosh dB, pitch]
	for i in 600:
		await seen()
		if loop("swing_stretch").playing:
			if first_stretch < 0:
				first_stretch = i
			last_stretch = i
			stretched += 1
			pitches.append(loop("swing_stretch").pitch_scale)
		var air := loop("swing_whoosh")
		levels.append([player.SwingVelocity.length(), air.volume_db if air.playing else -80.0, air.pitch_scale])
	var to: float = player.global_position.distance_to(HIGH - Vector3.UP * 0.9)
	# It lets out once he has flown in under the ring, not from the moment it sticks.
	check(from < 6.0 and stretched > 5 and first_stretch < 30 and last_stretch < 50,
		"the tongue lets out from %.1f m, and stretches while it does (%d ticks, from tick %d to %d, now %.1f m)" % [from, stretched, first_stretch, last_stretch, to])
	check(pitches.size() > 1 and pitches[-1] > pitches[0], "rising in pitch (%.2f to %.2f)" % [pitches[0] if pitches else 0.0, pitches[-1] if pitches else 0.0])
	check(count("swing_catch") == 1, "one catch in ten seconds of hanging")

	var fast := levels.filter(func(row): return row[0] > 10.0)
	var slow := levels.filter(func(row): return row[0] < 3.0)
	var mean := func(rows: Array, column: int) -> float:
		var total := 0.0
		for row in rows:
			total += row[column]
		return total / maxi(rows.size(), 1)
	var loud: float = mean.call(fast, 1)
	var soft: float = mean.call(slow, 1)
	check(fast.size() > 30 and slow.size() > 30 and loud > soft + 14.0,
		"the air follows his speed (%.0f dB fast, %.0f dB at the turns)" % [loud, soft])
	check(mean.call(fast, 2) > mean.call(slow, 2) + 0.25, "and so does its pitch (%.2f, %.2f)" % [mean.call(fast, 2), mean.call(slow, 2)])
	var early := -80.0
	var late := -80.0
	for i in range(60, 300):
		early = maxf(early, levels[i][1])
	for i in range(480, 600):
		late = maxf(late, levels[i][1])
	check(late < early - 4.0, "it sits back on a long hang (%.1f dB, then %.1f)" % [early, late])
	check(count("swing_creak") >= 5 and count("swing_creak") <= 8, "a creak at each turn-around (%d in 10 s)" % count("swing_creak"))
	var gaps := []
	var creaks := heard.filter(func(entry): return entry[0] == "swing_creak")
	for i in range(1, creaks.size()):
		gaps.append(creaks[i][1] - creaks[i - 1][1])
	check(gaps.size() > 0 and gaps.min() > 60, "never doubled (closest %d ticks apart)" % (gaps.min() if gaps else 0))
	check(not loop("tongue_pull").playing and count("swing_release") == 0, "no pull creak and no release while he hangs")

func release(angle: float, kind := "run") -> Array:
	var ring: Node3D = await on_hook(kind)
	if kind == "stand": # Without steering, a hop is too small a swing to get there.
		hold("move_forward")
	await until_angle(ring, angle)
	await frames(1)
	var jumps := count("jump") # The one that took him off the deck.
	hold("jump")
	var left := -1
	for i in 6:
		await seen()
		if not player.IsSwinging:
			left = Engine.get_physics_frames()
			break
	hold("jump", false)
	var released := heard.filter(func(entry): return entry[0] == "swing_release")
	check(released.size() == 1 and absi(released[0][1] - left) <= 1, "let go at %.0f degrees: one boing on that tick" % angle)
	var speed_now := speed()
	var boing := one("swing_release").volume_db
	var fly := one("swing_fly").volume_db
	await frames(20)
	check(count("swing_release") == 1 and count("swing_fly") == 1 and count("jump") == jumps, "once, and not the jump's sound")
	check(quiet(), "and the loops have stopped")
	return [speed_now, boing, fly]

func releases() -> void:
	# Let go at the top of a swing is slow; a long jump let go low is fast.
	var fast: Array = await release(5.0, "long")
	var slow: Array = await release(75.0, "stand")
	check(fast[0] > slow[0] + 3.0 and fast[1] > slow[1] + 1.0 and fast[2] > slow[2] + 4.0,
		"faster is bigger (%.1f m/s: boing %.1f dB, air %.1f; %.1f m/s: %.1f and %.1f)" % [fast[0], fast[1], fast[2], slow[0], slow[1], slow[2]])

func swing_to(rings: Array, i: int) -> bool:
	await until_angle(rings[i], 35)
	await tap("jump")
	for frame in 40:
		if (player.global_position + Vector3.UP * 1.4).distance_to(rings[i + 1].global_position) < 7.8 and tongue.CanFire:
			await shoot(rings[i + 1].global_position)
			return await stuck()
		await frames()
	return false

func chain() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var rings := []
	for i in 8:
		rings.append(hook(Vector3(0, 7, -5 - 10 * i)))
	await frames(2)
	listen()
	check(await enter("run", rings[0]), "chain: first ring")
	var notes := [one("swing_twang").pitch_scale]
	for i in 7:
		if not check(await swing_to(rings, i), "chain: ring %d" % (i + 2)):
			return
		await frames(2)
		notes.append(one("swing_twang").pitch_scale)
	var semitones := notes.map(func(pitch): return roundi(12.0 * log(pitch) / log(2.0)))
	var exact := range(notes.size()).all(func(i): return absf(12.0 * log(notes[i]) / log(2.0) - semitones[i]) < 0.01)
	check(semitones == [0, 2, 4, 7, 9, 12, 12, 12] and exact, "the catch climbs a pentatonic step each ring and holds at the top: %s" % [semitones])
	check(count("swing_catch") == 8 and count("swing_release") == 7, "one catch and one release each (%d, %d)" % [count("swing_catch"), count("swing_release")])

	# Down to the floor of the pit, then up and at a ring again.
	for i in 200:
		if player.is_on_floor():
			break
		if player.IsSwinging:
			await tap("jump")
		await frames()
	check(player.is_on_floor(), "he lands")
	var low := hook(player.global_position + Vector3(0, 5.5, -4))
	await frames(20)
	await shoot(low.global_position)
	check(await stuck(), "and catches again")
	await frames(2)
	check(is_equal_approx(one("swing_twang").pitch_scale, 1.0), "from the bottom note, after landing")

func endings() -> void:
	await on_hook()
	await frames(10)
	check(loop("swing_whoosh").playing, "swinging is heard")
	check(player.KnockBack(Vector3(3, 6, 6)), "a hit lands")
	await frames(12)
	check(quiet() and count("swing_release") == 0, "a hit stops the loops, with no release")

	await on_hook()
	await frames(10)
	player.ResetTongueGrapple()
	player.velocity = Vector3.ZERO
	player.global_position = Vector3(0, 0.05, 2)
	await frames(8)
	check(quiet() and count("swing_release") == 0, "a respawn stops them")

	var ring: Node3D = await on_hook()
	await frames(10)
	ring.queue_free()
	await frames(14)
	check(quiet() and count("swing_release") == 0, "so does a ring that disappears")

	ring = await on_hook()
	await until_angle(ring, 50)
	block(player.global_position + Vector3(0, -1.6, 0), Vector3(10, 1, 3))
	for i in 120:
		await frames()
		if player.is_on_floor():
			break
	await frames(12)
	check(not player.IsSwinging and quiet() and count("swing_release") == 0, "and landing off the ring")

func hanging_still() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	var ring := hook(Vector3(0, 9, 0))
	await frames(2)
	listen()
	# Straight up from just under the ring, with no help and no letting out, so he only dangles.
	player.set("SwingAssist", 0.0)
	player.set("SwingLength", 2.0)
	player.global_position = Vector3(0, 3.5, 0)
	player.velocity = Vector3.ZERO
	await frames(1)
	tongue.Fire(ring.global_position, Vector3.UP)
	if not check(await stuck(), "hanging: sticks"):
		return
	await frames(90)
	check(player.IsSwinging and player.SwingVelocity.length() < 2.5, "he hangs nearly still (%.1f m/s, %.0f degrees)" % [player.SwingVelocity.length(), player.SwingAngle])
	var creaks := count("swing_creak")
	var loudest := -80.0
	for i in 90:
		await seen()
		var air := loop("swing_whoosh")
		if air.playing:
			loudest = maxf(loudest, air.volume_db)
	check(loudest < -30.0, "and the air is silent, or nearly (%.0f dB)" % loudest)
	check(count("swing_creak") == creaks, "with no creaking")

# A shot from close by lets out furthest, so it stretches longest and highest.
func close_shot() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	var ring := hook(Vector3(0, 8, 0))
	await frames(2)
	listen()
	player.global_position = Vector3(0, 4.0, 1)
	player.velocity = Vector3.ZERO
	await frames(1)
	tongue.Fire(ring.global_position, Vector3.UP)
	if not check(await stuck(), "close: sticks"):
		return
	var from: float = player.global_position.distance_to(ring.global_position - Vector3.UP * 0.9)
	var ticks := 0
	var low := INF
	var high := 0.0
	for i in 90:
		await seen()
		if loop("swing_stretch").playing:
			ticks += 1
			low = minf(low, loop("swing_stretch").pitch_scale)
			high = maxf(high, loop("swing_stretch").pitch_scale)
	check(ticks >= 12 and ticks <= 45 and high > low + 0.2, "from %.1f m it stretches for %d ticks, %.2f up to %.2f" % [from, ticks, low, high])
	check(not loop("swing_stretch").playing, "and stops once it is out")

func walls() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	block(Vector3(0, 2, -5), Vector3(4, 4, 1))
	await frames(2)
	listen()
	await shoot(Vector3(0, 1.5, -4.5))
	await frames(10)
	check(count("tongue_stick") == 1 and count("swing_catch") == 0 and count("swing_twang") == 0 and quiet(),
		"a wall still sounds like a wall")

func run() -> void:
	observer = PhysicsObserver.new()
	observer.process_physics_priority = 100
	root.add_child(observer)
	await catch_and_swing()
	await releases()
	await chain()
	await endings()
	await close_shot()
	await hanging_still()
	await walls()
	print("SWINGSOUND: %d checks, %d failures" % [checks, failures])
	let_go_all()
	world.free()
	quit(1 if failures else 0)
