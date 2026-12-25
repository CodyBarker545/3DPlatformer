extends "res://Tests/SwingBench.gd"

# Measures how far and how high the real frog gets, with real inputs, for Docs/LevelCheatSheet.md:
# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/ReachBench.gd -- jumps|gaps|dash|high|tongue|across
# Distances run from the edge he leaves to where the middle of his body comes down, so a gap that wide just works.
const HEIGHTS := [3.0, 2.0, 1.5, 1.0, 0.0, -2.0, -5.0, -10.0]
const LEDGE := [4, 5, 6]

var made: Array[Node] = []

func deck() -> void:
	await fresh(Vector3(0, 0.05, 12))
	for body in world.get_children():
		if body is StaticBody3D:
			body.free()
	block(Vector3(0, -10, 15), Vector3(30, 20, 30))
	block(Vector3(0, -20.5, -40), Vector3(80, 1, 200))

func clear() -> void:
	for body in made:
		body.free()
	made.clear()

func wall(top: float, face: float, deep := 4.0) -> void:
	made.append(block(Vector3(0, top - 20.0, -face - deep / 2), Vector3(14, 40, deep)))

func put(at: Vector3) -> void:
	let_go_all()
	tongue.Reset()
	player.global_position = at
	player.velocity = Vector3.ZERO
	arm.rotation_degrees = Vector3(-10, 0, 0)
	await frames(15)

func caught(top: float) -> bool:
	return LEDGE.has(int(player.GameplayState)) or (player.is_on_floor() and absf(player.global_position.y - top) < 0.3)

# Leaves the deck at z = 0 heading for -z. A dash fires that many ticks after the jump.
func leave(kind: String, dash := -1) -> void:
	await put(Vector3(0, 0.05, 0.2 if kind == "stand" else 9.0))
	if kind == "flip":
		hold("move_forward")
		await frames(4)
		player.global_position.z = 0.6
		player.velocity = Vector3.ZERO
		let_go_all()
		hold("move_backward")
		await frames(24)
		hold("move_backward", false)
		hold("move_forward")
		await frames(5)
		player.global_position.z = 0.1
	else:
		hold("move_forward")
		for i in 160:
			if kind == "stand" or player.global_position.z < (0.75 if kind == "long" else 0.35):
				break
			await frames()
		if kind == "long":
			hold("crouch")
			await frames(2)
	hold("jump")
	await frames(2)
	if dash >= 0:
		await frames(dash)
		hold("air_dash")
		await frames(2)

func path(limit := 200) -> Array:
	var points := []
	for i in limit:
		points.append(Vector2(-player.global_position.z, player.global_position.y))
		if player.is_on_floor() and i > 5:
			break
		await frames()
	return points

func far(points: Array, height: float) -> float:
	for i in range(1, points.size()):
		if points[i].y <= height and points[i - 1].y > height:
			return points[i].x
	return NAN

func show_row(label: String, points: Array) -> void:
	var top := -99.0
	for p in points:
		top = maxf(top, p.y)
	var cells := ""
	for height in HEIGHTS:
		cells += " %6.1f" % far(points, height)
	print("%-16s top %5.2f |%s" % [label, top, cells])
	if "paths" in OS.get_cmdline_user_args(): # For Tools/draw_reach.py.
		print("PATH %s: %s" % [label, " ".join(points.map(func(p): return "%.2f,%.2f" % [p.x, p.y]))])

func jumps() -> void:
	await deck()
	print("move                       |     +3     +2   +1.5     +1      0     -2     -5    -10")
	for kind in ["stand", "run", "long", "flip"]:
		await leave(kind)
		show_row(kind, await path())
		var best := []
		for dash in ([] if kind == "flip" else [4, 12, 20, 26, 32, 38]):
			await leave(kind, dash)
			var points := await path()
			if best.is_empty() or far(points, 0.0) > far(best, 0.0):
				best = points
		if not best.is_empty():
			show_row(kind + " + dash", best)
	for up in [6.5, 12.5]:
		await put(Vector3(0, 0.05, 2))
		player.global_position = Vector3(0, 0.3, 0)
		player.velocity = Vector3(0, -3, -10)
		hold("move_forward")
		player.BounceUp(up)
		show_row("bounce %.1f" % up, await path())
	# A kick off a wall behind him, steering away from it.
	await put(Vector3(0, 0.05, 2))
	made.append(block(Vector3(0, 0, 0.9), Vector3(14, 60, 1)))
	player.global_position = Vector3(0, 12.0, -3)
	player.velocity = Vector3(0, 0, 3)
	await frames(12) # Long enough in the air that the jump is not a late one off the deck.
	hold("move_backward")
	for i in 60:
		await frames()
		if player.IsWallSliding:
			break
	print("on the wall: ", player.IsWallSliding)
	var from := player.global_position
	await tap("jump")
	hold("move_backward", false)
	hold("move_forward")
	var kick := (await path()).map(func(p): return p - Vector2(-from.z, from.y))
	show_row("wall kick", kick)
	clear()

# The widest gap he can cross when he may catch the far lip with his hands.
func gaps(kinds: Array) -> void:
	await deck()
	print("gap with a grab: far lip at   +3     +2     +1      0     -2")
	for kind in kinds:
		var row := ""
		for top in [3.0, 2.0, 1.0, 0.0, -2.0]:
			var best := NAN
			var misses := 0
			var gap := 2.0
			while misses < 3 and gap < 16.0:
				var ok := false
				for dash in ([12, 24, 34] if kind == "run dash" else [-1]):
					clear()
					wall(top, gap)
					await leave(kind.get_slice(" ", 0), dash)
					for i in 110:
						await frames()
						ok = caught(top) and player.global_position.z < 0.0 and -player.global_position.z > gap - 0.8
						if ok or player.global_position.y < top - 3.0:
							break
					if ok:
						break
				if ok:
					best = gap
					misses = 0
				elif not is_nan(best) or gap > 15.0:
					misses += 1
				gap += 0.25
			row += " %6.2f" % best
		print("%-26s%s" % [kind, row])
	clear()

func highest(label: String, first: float, last: float, go: Callable) -> void:
	var best := NAN
	var misses := 0
	var top := first
	while top <= last and misses < 4:
		var ok: bool = await go.call(top)
		if ok:
			best = top
			misses = 0
		else:
			misses += 1
		top += 0.1
	clear()
	print("%-34s %.1f m" % [label, best])

func high() -> void:
	await deck()
	await highest("jump, grab a ledge", 2.5, 5, func(top):
		clear()
		wall(top, 1.0)
		await put(Vector3(0, 0.05, -0.4 + 0.6))
		hold("move_forward")
		hold("jump")
		return await wait_caught(top))
	await highest("jump on top, no hands", 1.5, 3, func(top):
		clear()
		wall(top, 1.0)
		await put(Vector3(0, 0.05, 0.6))
		hold("jump")
		await frames(12)
		hold("move_forward")
		for i in 60:
			await frames()
			if LEDGE.has(int(player.GameplayState)):
				return false
			if player.is_on_floor():
				return player.global_position.y > top - 0.1
		return false)
	for away in [2.5, 3.0, 3.5]:
		await highest("somersault, grab, %.1f m off" % away, 4.4, 6.5, func(top):
			clear()
			wall(top, away)
			await leave("flip")
			return await wait_caught(top))
	for up in [6.5, 12.5]:
		await highest("bounce %.1f, grab, above his feet" % up, 2.0 if up < 7 else 4.0, 6, func(top):
			clear()
			wall(top, 1.5)
			await put(Vector3(0, 0.05, 0.4))
			hold("move_forward")
			player.BounceUp(up)
			return await wait_caught(top))
	for step in [0.2, 0.25, 0.3, 0.35, 0.4]:
		clear()
		wall(step, -0.5)
		await put(Vector3(0, 0.05, 3.0))
		hold("move_forward")
		await frames(30)
		print("walks up a %.2f m step: %s" % [step, player.global_position.z < 0.0 and player.global_position.y > step - 0.05])
	clear()
	for angle in [35, 40, 44, 46, 50]:
		var ramp := block(Vector3(0, 0, -8), Vector3(10, 1, 24))
		ramp.rotation_degrees.x = angle
		ramp.position = Vector3(0, sin(deg_to_rad(angle)) * 12 - 0.5 * cos(deg_to_rad(angle)), 3 - cos(deg_to_rad(angle)) * 12)
		made.append(ramp)
		await put(Vector3(0, 0.05, 6))
		hold("move_forward")
		await frames(110)
		print("runs up %d degrees: %s (%.1f m up)" % [angle, player.global_position.y > 4.0, player.global_position.y])
		clear()

func wait_caught(top: float) -> bool:
	for i in 100:
		await frames()
		if caught(top) and player.global_position.z < 0.35:
			return true
	return false

func tongue_up(top: float, off: float, jump: bool) -> bool:
	clear()
	wall(top, 1.0)
	await put(Vector3(0, 0.05, off - 1.0))
	if jump:
		await tap("jump")
		await frames(20)
	var mouth: Vector3 = player.global_position + Vector3.UP * 1.25
	var flat := off
	var rise := sqrt(maxf(0.0, 8.3 * 8.3 - flat * flat))
	await shoot(Vector3(0, minf(top - 0.15, mouth.y + rise), -1.0))
	for i in 130:
		await frames()
		if LEDGE.has(int(player.GameplayState)):
			return true
	return false

func tongue_reach() -> void:
	await deck()
	for jump in [false, true]:
		for off in [2.0, 6.0, 7.0, 8.0]:
			await highest("tongue%s, grab, %.1f m from the wall" % [" after a jump" if jump else "", off], 3 if off < 3 else 6, 14, func(top):
				return await tongue_up(top, off, jump))
	clear()

# The farthest wall he can stick to across a pit, shooting level.
func tongue_across() -> void:
	await deck()
	for kind in ["stand", "run", "long", "flip"]:
		var best := NAN
		var gap := 7.0
		var misses := 0
		while misses < 3 and gap < 26.0:
			var ok := false
			for wait in [4, 12, 20, 28, 34]:
				clear()
				wall(12, gap)
				await leave(kind)
				await frames(wait)
				await shoot(Vector3(0, player.global_position.y + 1.25, -gap))
				for i in 14:
					if tongue.IsAttached:
						ok = true
						break
					await frames()
				if ok:
					break
			if ok:
				best = gap
				misses = 0
			else:
				misses += 1
			gap += 0.25
		print("%-8s then tongue: sticks to a wall %.2f m away" % [kind, best])
	clear()

func run() -> void:
	match OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args() else "jumps":
		"jumps": await jumps()
		"gaps": await gaps(["stand", "run", "long", "flip"])
		"dash": await gaps(["run dash"])
		"high": await high()
		"tongue": await tongue_reach()
		"across": await tongue_across()
	let_go_all()
	world.free()
	quit(0)
