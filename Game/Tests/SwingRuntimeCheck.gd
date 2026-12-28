extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --path Game --script res://Tests/SwingRuntimeCheck.gd
# The real frog, keys, camera and reticle under real hooks: the catch, the swing, letting go, chains, and every other
# way a swing can end.
const HIGH := Vector3(0, 7, -5)
var failures := 0
var checks := 0

func check(ok: bool, message: String) -> bool:
	checks += 1
	print("SWING: %s %s" % ["ok" if ok else "FAIL", message])
	if not ok:
		failures += 1
	return ok

# His speed if he were back at the height he was caught at. Climbing slows him as in any jump, so only this must not drop.
func worth(height: float) -> float:
	return sqrt(maxf(0.0, player.velocity.length_squared() + 2.0 * player.SwingGravity * (player.global_position.y - height)))

func on_hook(kind := "run", at := HIGH) -> Node3D:
	await fresh(Vector3(0, 0.05, 0.4 if kind == "stand" else 9.0))
	var ring := hook(at)
	await frames(2)
	check(await enter(kind, ring), "%s: the tongue sticks" % kind)
	return ring

func until_angle(ring: Node3D, angle: float, limit := 240) -> void:
	for i in limit:
		if not player.IsSwinging or ahead(ring) >= angle:
			return
		await frames()

func catch_and_cross() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var ring := hook(HIGH)
	hold("move_forward")
	while player.global_position.z > 0.7:
		await frames()
	await tap("jump")
	await frames(7)
	await shoot(ring.global_position)
	let_go_all() # Nothing is held from here on.
	var before := speed()
	var last := player.global_position
	var step := 0.0
	while not player.IsSwinging:
		before = speed()
		last = player.global_position
		await frames()
	var caught := player.global_position.y
	var lowest := INF
	var crossed := 0
	var furthest := 0.0
	for i in 600:
		step = maxf(step, player.global_position.distance_to(last))
		last = player.global_position
		if ahead(ring) < 0 and crossed == 0:
			lowest = minf(lowest, worth(caught))
		elif crossed == 0:
			crossed = i
		if i > 360:
			furthest = maxf(furthest, absf(ahead(ring)))
		await frames()
	check(lowest > before - 0.3, "no speed lost at the catch or on the way down, height counted (%.1f, then never under %.1f)" % [before, lowest])
	check(crossed > 0 and crossed < 60, "he passes under the hook by himself in %.2f s" % (crossed / 60.0))
	check(step < 0.36, "no teleport: %.2f m is the biggest step" % step)
	check(player.IsSwinging, "ten seconds later he still swings, with nothing held")
	check(furthest > 40 and furthest < 82, "and still at a useful size (%.0f degrees)" % furthest)
	check(absf(player.global_position.x) < 0.1, "in a straight line")

func long_jump() -> float:
	await fresh(Vector3(0, 0.05, 9), false)
	hold("move_forward")
	while player.global_position.z > 0:
		await frames()
	hold("crouch")
	await frames(2)
	hold("jump")
	var from: float = player.global_position.z
	await frames(4)
	while not player.is_on_floor():
		await frames()
	let_go_all()
	return from - player.global_position.z

func leaping() -> void:
	var long: float = await long_jump()
	for kind in ["stand", "run"]:
		var early: Dictionary = await swing(kind, HIGH, 15)
		var good: Dictionary = await swing(kind, HIGH, 45)
		var late: Dictionary = await swing(kind, HIGH, 75)
		check(good.down > long + 3.0, "%s, let go at a good moment: lands %.1f m past the edge, a long jump goes %.1f" % [kind, good.down, long])
		check(minf(early.down, late.down) > long, "%s, early and late still beat it: %.1f and %.1f" % [kind, early.down, late.down])

	var ring: Node3D = await on_hook()
	await until_angle(ring, 40)
	var held := speed()
	await tap("jump")
	check(not player.IsSwinging and speed() >= held - 0.5, "Space lets go with his speed (%.1f, was %.1f)" % [speed(), held])
	check(player.velocity.y > 6.0, "and he goes up, even with a short tap")
	var flat := Vector2(player.velocity.x, player.velocity.z).length()
	hold("move_forward")
	await frames(20)
	check(Vector2(player.velocity.x, player.velocity.z).length() > maxf(flat - 1.5, 9.0), "holding forward keeps that speed")
	check(tongue.CanFire, "the tongue is ready")
	await tap("air_dash")
	check(int(player.get("GameplayState")) == 9, "the dash is ready")

func dash_comes_back() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var ring := hook(Vector3(0, 7, -11))
	hold("move_forward")
	while player.global_position.z > 0.7:
		await frames()
	hold("jump")
	await frames(14)
	await tap("air_dash")
	await frames(8)
	await shoot(ring.global_position)
	if not check(await stuck(), "dash, then shoot: sticks"):
		return
	await until_angle(ring, 30)
	await tap("jump")
	await frames(3)
	await tap("air_dash")
	check(int(player.get("GameplayState")) == 9, "a dash used before the swing is back after it")

func one_press() -> void:
	var ring: Node3D = await on_hook("run", Vector3(0, 5.5, -5))
	block(Vector3(0, -0.5, -25), Vector3(20, 1, 30))
	await until_angle(ring, 30)
	await tap("jump")
	check(not player.WantsHighBounce, "the Space that lets go is not also a bounce tap")
	while not player.is_on_floor() and player.global_position.y > -2:
		await frames()
	await frames(2)
	check(player.is_on_floor(), "and does not jump again when he lands")

func chain() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var rings := []
	for i in 4:
		rings.append(hook(Vector3(0, 7, -5 - 10 * i)))
	await frames(2)
	check(await enter("run", rings[0]), "chain: first hook")
	for i in 3:
		await until_angle(rings[i], 35)
		await tap("jump")
		# Clicks at once, while the tongue is still on its way home.
		var clicked := false
		for frame in 40:
			if (player.global_position + Vector3.UP * 1.4).distance_to(rings[i + 1].global_position) < 7.8 and tongue.CanFire:
				await shoot(rings[i + 1].global_position)
				clicked = true
				break
			await frames()
		if not check(clicked and await stuck(), "chain: hook %d" % (i + 2)):
			return
		var fast := speed()
		var began: float = player.global_position.z
		var height: float = player.global_position.y
		var back := began
		var slowest := INF
		for frame in 25:
			await frames()
			back = maxf(back, player.global_position.z)
			slowest = minf(slowest, worth(height))
		check(back < began + 0.2 and player.velocity.z < 0 and slowest > fast - 1.0,
			"chain: hook %d carries him on forward (%.1f in, never under %.1f)" % [i + 2, fast, slowest])

func walls_and_floors() -> void:
	var ring: Node3D = await on_hook()
	var wall := block(Vector3(0, 2, -9), Vector3(10, 12, 1))
	var worst := 0.0
	var flips := 0
	var way := 0.0
	var deepest := 0.0
	for i in 420:
		await frames()
		deepest = minf(deepest, player.global_position.z)
		if absf(player.velocity.z) > 1.0:
			if way != 0.0 and signf(player.velocity.z) != way:
				flips += 1
			way = signf(player.velocity.z)
		worst = maxf(worst, player.global_position.distance_to(HIGH))
	check(deepest > -8.2, "a wall stops him (%.2f, its face is at -8.5)" % deepest)
	check(player.IsSwinging and flips >= 3 and flips <= 16, "he swings off it again without jitter (%d turns in 7 s)" % flips)
	check(worst < 9.0, "and the tongue does not stretch")
	wall.free()

	ring = await on_hook()
	await until_angle(ring, 50)
	block(player.global_position + Vector3(0, -1.6, 0), Vector3(10, 1, 3)) # He comes down on it as he swings back.
	for i in 120:
		await frames()
		if player.is_on_floor():
			break
	await frames(3)
	check(player.is_on_floor() and not player.IsSwinging, "landing on a floor ends the swing")
	await frames(20)
	check(tongue.CanFire, "and the tongue comes home")

	await fresh(Vector3(0, 0.05, 1), false)
	ring = hook(Vector3(0, 5.5, -4))
	await frames(2)
	await shoot(ring.global_position)
	check(await stuck(), "from the ground: sticks")
	await until_angle(ring, 30)
	check(player.IsSwinging and player.global_position.y > 0.3 and ahead(ring) >= 29, "from the ground: he lifts off and swings across")

func hits_and_resets() -> void:
	await on_hook()
	await frames(10)
	check(player.KnockBack(Vector3(3, 6, 6)), "a hit lands")
	await frames(2)
	check(not player.IsSwinging and not tongue.IsAttached, "and ends the swing")

	await on_hook()
	await frames(10)
	player.ResetTongueGrapple()
	player.velocity = Vector3.ZERO
	player.global_position = Vector3(0, 0.05, 2)
	await frames(10)
	check(not player.IsSwinging and player.is_on_floor() and tongue.CanFire, "respawning ends the swing")
	check(player.global_position.distance_to(Vector3(0, 0, 2)) < 0.2, "and he stays where he was put")

	var ring: Node3D = await on_hook()
	await frames(10)
	ring.queue_free()
	await frames(20)
	check(not player.IsSwinging and tongue.CanFire, "a hook that disappears lets him go")

func moving_hook() -> void:
	var ring: Node3D = await on_hook()
	for i in 90:
		ring.global_position += Vector3(4.0 / 60, 0, 0)
		await frames()
	check(player.IsSwinging and absf(player.global_position.x - ring.global_position.x) < 1.5, "a moving hook carries him")
	for i in 10:
		ring.global_position += Vector3(4.0 / 60, 0, 0)
		if i == 9:
			hold("jump")
		await frames()
	hold("jump", false)
	check(player.velocity.x > 2.5, "and he leaves with its speed too (%.1f)" % player.velocity.x)

func off_crosshair(ring: Node3D) -> float:
	var point: Vector2 = reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
	return rad_to_deg(camera.project_ray_normal(point).angle_to(ring.global_position - camera.project_ray_origin(point)))

func misses() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	await frames(50) # A jump still held from the test before would put the hook in reach.
	var ring := hook(Vector3(0, 9.5, -5))
	await frames(2)
	await shoot(ring.global_position)
	var stuck_far: bool = await stuck(30)
	check(not stuck_far and tongue.CanFire, "a hook out of reach: the tongue just comes back (swinging %s, tongue home %s, tip %s, mouth to hook %.1f m)" % [stuck_far, tongue.CanFire, tongue.Tip, tongue.Tip.distance_to(ring.global_position)])
	ring.position = Vector3(0, 5.5, -4)
	await frames(2)
	for off in [4.0, 9.0]:
		await shoot(ring.global_position)
		await frames(30)
		player.ResetTongueGrapple()
		player.global_position = Vector3(0, 0.05, 1)
		player.velocity = Vector3.ZERO
		await frames(10)
		await shoot(ring.global_position)
		player.ResetTongueGrapple()
		# Off by what the player sees. Turning the arm moves the eye too, so its own angle depends on the camera's distance.
		for i in 200:
			if off_crosshair(ring) >= off:
				break
			arm.rotation.x -= deg_to_rad(0.25)
			arm.force_update_transform()
		tongue.FireAtReticle(tongue.GetAimPoint(camera), camera)
		var got: bool = await stuck()
		check(got == (off < 5.0), "%.0f degrees off: %s" % [off, "bends onto the hook" if off < 5.0 else "a miss stays a miss"])
	block(Vector3(0, 2, -7), Vector3(8, 4, 1))
	player.ResetTongueGrapple()
	player.global_position = Vector3(0, 0.05, 1)
	await frames(10)
	await shoot(Vector3(0, 1.5, -6.5))
	for i in 20:
		await frames()
		if tongue.IsAttached:
			break
	check(tongue.IsAttached and not player.IsSwinging, "a wall still pulls him in as before")

# As a mouse button or key arrives: an event first, then the held state.
func press(action: String, on := true) -> void:
	var event := InputEventAction.new()
	event.action = action
	event.pressed = on
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func length(ring: Node3D) -> float:
	return (player.global_position + Vector3.UP * 0.9).distance_to(ring.global_position)

func steering() -> void:
	var reach := {}
	for held in ["", "move_forward", "move_backward"]:
		var ring: Node3D = await on_hook()
		await until_angle(ring, 0)
		if held:
			hold(held)
		var most := -90.0
		var back := 90.0
		for i in 60:
			await frames()
			most = maxf(most, ahead(ring))
			back = minf(back, ahead(ring))
		reach[held] = most
		if held == "move_backward":
			check(player.velocity.z > 2.0 or back < -5.0, "holding back turns him round (%.1f m/s)" % player.velocity.z)
	check(reach.move_forward > reach[""] + 3.0, "holding forward swings him higher (%.0f degrees, %.0f with nothing held)" % [reach.move_forward, reach[""]])
	check(reach.move_backward < reach[""] - 8.0, "holding back swings him less high (%.0f degrees)" % reach.move_backward)

	# From a dead hang, and relative to the camera.
	await fresh(Vector3(0, 0.05, -4), false)
	var above := hook(Vector3(0, 6.8, -4))
	await frames(2)
	tongue.Fire(above.global_position, Vector3.UP) # The camera cannot look straight up.
	check(await stuck(), "right under a hook: sticks")
	await frames(120)
	check(player.IsSwinging and player.SwingAngle < 5.0 and speed() < 1.0, "and just hangs there with nothing held (%.0f degrees, %.1f m/s)" % [player.SwingAngle, speed()])
	arm.rotation.y = PI / 2 # Looking to -x.
	arm.force_update_transform()
	hold("move_forward")
	var step := 0.0
	var last := player.velocity
	var far := 0.0
	for i in 240:
		await frames()
		step = maxf(step, player.velocity.distance_to(last))
		last = player.velocity
		far = maxf(far, player.SwingAngle)
	check(far > 35.0 and step < 3.0, "holding forward builds a swing up from there without a jerk (%.0f degrees, %.1f m/s in a tick)" % [far, step])
	var way := Vector2(player.global_position.x - above.global_position.x, player.global_position.z - above.global_position.z)
	check(absf(way.x) > absf(way.y) * 3.0, "along the way the camera looks (%s)" % way)

	# Letting go keeps the way he is really going, also from a bent swing.
	var bent: Node3D = await on_hook()
	hold("move_left")
	await until_angle(bent, 30)
	var before := Vector2(player.velocity.x, player.velocity.z)
	await tap("jump")
	var after := Vector2(player.velocity.x, player.velocity.z)
	check(before.x < -1.0 and rad_to_deg(before.angle_to(after)) < 8.0 and after.length() > before.length() - 1.0, "steered left, he leaves to the left (%s, then %s)" % [before, after])

func reeling() -> void:
	await fresh(Vector3(0, 0.05, 9))
	var ring := hook(HIGH)
	await frames(2)
	press("tongue_grapple")
	press("swing_reel_in") # One click is both.
	check(await enter("run", ring), "with the shooting button still down: sticks")
	hold("tongue_grapple")
	hold("swing_reel_in")
	await frames(60)
	var full := length(ring)
	check(full > 5.8, "the click that caught the hook does not reel him in (%.1f m)" % full)
	press("swing_reel_in", false)
	await frames(10)
	var shots: int = tongue.ShotCount
	press("swing_reel_in")
	press("tongue_grapple")
	await frames(30)
	var pulled := length(ring)
	check(full - pulled > 1.5 and full - pulled < 3.0, "the next one does (%.1f m in half a second)" % (full - pulled))
	await frames(90)
	check(absf(length(ring) - player.SwingShortestLength) < 0.25, "up to the shortest length (%.2f m)" % length(ring))
	press("swing_reel_in", false)
	press("tongue_grapple", false)
	check(player.IsSwinging and tongue.ShotCount == shots, "without shooting")
	await frames(30)
	var stayed := length(ring)
	check(absf(stayed - player.SwingShortestLength) < 0.35, "he stays at that length (%.2f m)" % stayed)
	press("swing_reel_out")
	await frames(30)
	check(length(ring) - stayed > 1.5, "the other button lets him down (%.1f m)" % (length(ring) - stayed))
	await frames(120)
	press("swing_reel_out", false)
	check(length(ring) < minf(tongue.Range, player.SwingLongestLength) + 0.15 and length(ring) > 8.0, "to the tongue's reach and no further (%.2f m)" % length(ring))

	# A low hook: the floor is the limit.
	await fresh(Vector3(0, 0.05, 1), false)
	ring = hook(Vector3(0, 6.5, -4))
	await frames(2)
	await shoot(ring.global_position)
	await stuck()
	await frames(60)
	press("swing_reel_out")
	var lowest := INF
	for i in 180:
		await frames()
		lowest = minf(lowest, player.global_position.y)
	press("swing_reel_out", false)
	check(player.IsSwinging and lowest > 0.25, "letting himself down stops clear of the floor (%.2f m)" % lowest)

	var click := InputEventMouseButton.new()
	click.pressed = true
	click.button_index = MOUSE_BUTTON_LEFT
	check(click.is_action_pressed("swing_reel_in") and not click.is_action_pressed("swing_reel_out"), "left mouse pulls him up")
	click.button_index = MOUSE_BUTTON_RIGHT
	check(click.is_action_pressed("swing_reel_out") and not click.is_action_pressed("tongue_grapple"), "right mouse lets him down")

# In a row, the ring he just left hangs between the camera and him, right on the crosshair.
func last_ring_keeps_out_of_the_way() -> void:
	await fresh(Vector3(0, 0.05, -6), false)
	var next := hook(Vector3(0, 5, -12))
	await frames(2)
	await shoot(next.global_position)
	player.ResetTongueGrapple()
	player.global_position = Vector3(0, 0.05, -6)
	player.velocity = Vector3.ZERO
	await frames(10)
	var eye := camera.project_ray_origin(tongue.ReticleScreenPoint)
	var behind := hook(eye.lerp(next.global_position, 0.2))
	await frames(2)
	var aim: Vector3 = tongue.GetAimPoint(camera)
	check(aim.distance_to(next.global_position) < 1.0, "a ring between the camera and him does not take the aim (%s)" % aim)

func run() -> void:
	await catch_and_cross()
	await leaping()
	await dash_comes_back()
	await one_press()
	await chain()
	await walls_and_floors()
	await hits_and_resets()
	await moving_hook()
	await misses()
	await steering()
	await reeling()
	await last_ring_keeps_out_of_the_way()
	print("SWING: %d checks, %d failures" % [checks, failures])
	let_go_all()
	world.free()
	quit(1 if failures else 0)
