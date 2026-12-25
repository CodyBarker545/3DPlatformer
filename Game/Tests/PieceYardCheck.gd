extends "res://Tests/SwingBench.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/PieceYardCheck.gd
# Drives the real frog over every Newfoundland piece in PieceYard.tscn: what he sees is what he stands on, he can stand on every
# top, walk the lighthouse, use the arch, the slide and the teal roof, swing from each hook, the metal sheds his tongue, and
# a minute of random keys round each big piece never leaves him stuck.
const YARD = preload("res://Scenes/Levels/PieceYard.tscn")
var failures := 0
var checks := 0
var slips := 0
var sticks := 0

func check(ok: bool, message: String) -> bool:
	checks += 1
	print("PIECE YARD: %s %s   at %s" % ["ok" if ok else "FAIL", message, player.global_position.snappedf(0.01)])
	if not ok:
		failures += 1
	return ok

func put(at: Vector3, wait := 20) -> void:
	let_go_all()
	player.ResetTongueGrapple()
	player.global_position = at
	player.velocity = Vector3.ZERO
	await frames(wait)

func floor_under(at: Vector3, mask := 1) -> Dictionary:
	return world.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 60, mask, [player.get_rid()]))

func piece(name: String) -> Node3D:
	return world.get_node("Pieces/" + name)

# --- Seen and solid tops agree ---
func matches(name: String, half: Vector2, from: float, allowed: float) -> void:
	var at := piece(name)
	var bodies: Array[Node] = []
	for mesh: MeshInstance3D in at.find_children("*", "MeshInstance3D", true, false):
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = mesh.mesh.create_trimesh_shape()
		body.collision_layer = 1 << 20
		body.collision_mask = 0
		body.add_child(shape)
		at.add_child(body)
		body.global_transform = mesh.global_transform
		bodies.append(body)
	await frames(2)
	var off := []
	var worst := [0.0, Vector3.ZERO]
	for i in 40:
		for j in 40:
			var top := at.global_position + Vector3(lerpf(-half.x, half.x, i / 39.0), from, lerpf(-half.y, half.y, j / 39.0))
			var seen := floor_under(top, 1 << 20)
			var solid := floor_under(top)
			if seen.is_empty() or solid.is_empty() or seen.normal.y < 0.72 or seen.position.y < 0.3:
				continue
			var gap: float = solid.position.y - seen.position.y
			off.append(absf(gap))
			if absf(gap) > absf(worst[0]):
				worst = [gap, seen.position - at.global_position]
	for body in bodies:
		body.free()
	off.sort()
	var usual: float = off[int(off.size() * 0.9)]
	check(usual < allowed, "%s: feet and paint agree within %.2f m on 9 of 10 spots of %d (worst %+.2f at %s)" % [name, usual, off.size(), worst[0], worst[1].snappedf(0.1)])

# --- Standing ---
func stands(name: String, at: Vector3, least: float, label: String) -> void:
	var spot := piece(name).global_position + at
	var under := floor_under(spot + Vector3.UP * 0.5)
	if not check(not under.is_empty(), "%s: something to stand on, %s" % [name, label]):
		return
	await put(under.position + Vector3.UP * 0.25, 45)
	var rested := player.global_position
	await frames(45)
	check(player.is_on_floor() and player.global_position.y > least and rested.distance_to(player.global_position) < 0.12, "%s: stands %s" % [name, label])

# --- Walking a route with the real camera and keys ---
func walk(points: Array, near := 0.7, limit := 240, keys: Array = []) -> bool:
	for target: Vector3 in points:
		var got := false
		for i in limit:
			var way := target - player.global_position
			if Vector2(way.x, way.z).length() < near:
				got = true
				break
			arm.global_rotation.y = atan2(-way.x, -way.z)
			hold("move_forward")
			for key in keys:
				hold(key)
			await frames()
		if not got:
			let_go_all()
			print("   lost on the way to %s, at %s" % [target.snappedf(0.1), player.global_position.snappedf(0.1)])
			return false
	let_go_all()
	return true

# --- Random keys. Stuck means no key moves him for two seconds. ---
func wander(name: String, starts: Array, radius: float, seconds: float) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = name.hash()
	var middle := piece(name).global_position
	var stuck_at := Vector3.INF
	for start: Vector3 in starts:
		await put(middle + start)
		var last := player.global_position
		var still := 0
		for i in int(seconds * 60 / starts.size() / 12):
			let_go_all()
			arm.global_rotation.y = dice.randf_range(-PI, PI)
			hold("move_forward")
			if dice.randf() < 0.35:
				hold("jump")
			if dice.randf() < 0.12:
				hold("crouch")
			await frames(12)
			if player.global_position.distance_to(last) < 0.1:
				still += 1
			else:
				still = 0
				last = player.global_position
			if still > 14:
				stuck_at = player.global_position - middle
				still = 0
				await put(middle + start)
			if Vector2(player.global_position.x - middle.x, player.global_position.z - middle.z).length() > radius:
				await put(middle + start)
			if player.global_position.y < -0.5:
				stuck_at = player.global_position - middle
				await put(middle + start)
	let_go_all()
	check(stuck_at == Vector3.INF, "%s: %d s of random keys, never stuck or through the floor %s" % [name, seconds, "" if stuck_at == Vector3.INF else str(stuck_at.snappedf(0.1))])

func tongue_at(target: Vector3) -> void:
	slips = 0
	sticks = 0
	await shoot(target)
	await frames(24)
	player.ResetTongueGrapple()

func run() -> void:
	world = YARD.instantiate()
	root.add_child(world)
	player = world.get_node("Player")
	tongue = player.get_node("TongueGrapple")
	arm = player.get_node("CameraPivot/SpringArm3D")
	camera = arm.get_node("Camera3D")
	reticle = player.get_node("TongueAimHUD/Center/Reticle")
	tongue.SlippedOff.connect(func() -> void: slips += 1)
	tongue.Struck.connect(func(_at: Vector3, _normal: Vector3, _what: Node3D, stuck_on: bool) -> void: sticks += int(stuck_on))
	await frames(20)

	await matches("HouseRed", Vector2(4, 4), 20, 0.12)
	await matches("HouseYellow", Vector2(6.5, 5), 20, 0.15)
	await matches("HouseTeal", Vector2(4.5, 10), 20, 0.15)
	await matches("CellarRound", Vector2(4.6, 4), 20, 0.2)
	await matches("CellarSteps", Vector2(4.8, 5), 20, 0.3)
	await matches("Lighthouse", Vector2(1.7, 1.7), 40, 0.2) # Its lamp roof. The stairs are walked below.
	await matches("IcebergArch", Vector2(8.5, 9), 30, 0.25)
	await matches("IcebergSlide", Vector2(10, 10), 30, 0.25)

	await stands("HouseRed", Vector3(-2, 10.5, 0), 8.5, "on the roof")
	await stands("HouseRed", Vector3(0, 11, -1), 10.4, "on the ridge")
	await stands("HouseRed", Vector3(1.2, 13, 2.05), 11.5, "on the chimney")
	await stands("HouseRed", Vector3(1.5, 1, 1.5), -0.1, "underneath")
	await stands("HouseYellow", Vector3(0, 11, 1.4), 8, "on the roof")
	await stands("HouseYellow", Vector3(0, 11, 0), 9, "on the ridge")
	await stands("HouseYellow", Vector3(-5, 5, 0), 3.7, "on the porch roof")
	await stands("HouseYellow", Vector3(2.4, 5, 3.4), 4.2, "on the landing")
	await stands("HouseYellow", Vector3(-4.6, 1.5, 2.5), 0.6, "on the porch")
	await stands("HouseTeal", Vector3(0, 9.5, -1.7), 8, "on the ridge")
	await stands("HouseTeal", Vector3(3.3, 5, 4.3), 1.8, "on the barrel")
	await stands("HouseTeal", Vector3(-0.2, 6, 5), 2, "on the long back roof")
	await stands("CellarRound", Vector3(0, 6, 0), 4.2, "on top")
	await stands("CellarRound", Vector3(-4.3, 5, 0), 2, "on the wall")
	await stands("CellarSteps", Vector3(0, 6, -1), 3.8, "on top")
	await stands("CellarSteps", Vector3(0, 5, 2.1), 3.5, "on the door beam")
	await stands("CellarSteps", Vector3(0, 1.5, 0), -0.1, "in the room")
	await stands("Lighthouse", Vector3(0, 29, 0.6), 26, "on the lamp roof")
	await stands("IcebergArch", Vector3(1.5, 16, -0.5), 11, "on the top slope")
	await stands("IcebergArch", Vector3(2.3, 9, 6.0), 6.5, "on the high shelf")
	await stands("IcebergSlide", Vector3(-4.2, 9, 3.7), 6.4, "on the ledge")
	await stands("IcebergSlide", Vector3(-1.3, 6, 6.0), 3, "on the low ledge")
	await stands("IcebergSlide", Vector3(-0.5, 12, -2.6), 8.3, "at the top of the slide")
	await stands("Wheelbarrow", Vector3(0, 2, 0), 0.8, "on it")

	# The lighthouse from the ground to the lamp, with no jump.
	var light := piece("Lighthouse").global_position
	await put(light + Vector3(-7.2, 0.05, -1.5))
	var way := []
	for t in range(200, 800, 14):
		var r := lerpf(6.6, 5.0, clampf((t - 420) / 180.0, 0, 1)) if t > 300 else (6.8 if t < 250 else 6.0)
		if t > 640 and t < 740:
			r = 4.8
		way.append(light + Vector3(r * cos(deg_to_rad(t)), 0, -r * sin(deg_to_rad(t))))
	var up := await walk(way, 0.9, 120)
	check(up and player.global_position.y > 21.5, "walks the lighthouse stairs to the lamp without a jump")
	var round_it := []
	for t in range(80, 360, 30):
		round_it.append(light + Vector3(3.1 * cos(deg_to_rad(t)), 0, -0.93 - 3.1 * sin(deg_to_rad(t))))
	check(await walk(round_it, 0.7, 120) and player.global_position.y > 21.5, "and round the lamp room")

	var arch := piece("IcebergArch").global_position
	await put(arch + Vector3(-3.5, 1.7, 5.5))
	check(await walk([arch + Vector3(0, 0, 0.7), arch + Vector3(3.2, 0, -4.0)]), "runs through the arch")
	check(await walk([arch + Vector3(0, 0, 0.7), arch + Vector3(-3.5, 0, 5.5)]), "and back")
	await put(arch + Vector3(-3.5, 0.05, 11.5))
	hold("move_forward")
	arm.global_rotation.y = 0
	await frames(6)
	hold("jump")
	await walk([arch + Vector3(-3.4, 0, 6.5)])
	await frames(20)
	check(player.is_on_floor() and player.global_position.y > 1.1, "one jump gets him onto the ice")

	var berg := piece("IcebergSlide").global_position
	var slide := [Vector3(4.15, 0, 9.5), Vector3(4.3, 0, 7.2), Vector3(4.4, 0, 5.8), Vector3(4.1, 0, 4.5), Vector3(3.2, 0, 3.4), Vector3(2.0, 0, 2.5), Vector3(0.8, 0, 1.5), Vector3(0, 0, 0.4), Vector3(-0.4, 0, -1.2), Vector3(-0.6, 0, -2.6)]
	var there := []
	for p: Vector3 in slide:
		there.append(berg + p)
	await put(berg + Vector3(4.1, 0.2, 13))
	check(await walk(there) and player.global_position.y > 8.3, "runs up the slide")
	there.reverse()
	check(await walk(there + [berg + Vector3(4.1, 0, 12.5)]) and player.global_position.y < 1.2, "runs down the slide")
	await put(there[1] + Vector3.UP * 9.6)
	hold("move_forward")
	var began := player.global_position.y
	arm.global_rotation.y = PI
	await frames(12)
	check(await walk(there.slice(2) + [berg + Vector3(4.1, 0, 10.3)], 1.0, 240, ["crouch"]), "slides down on his belly from %.1f m" % began)

	var teal := piece("HouseTeal").global_position
	await put(teal + Vector3(-0.2, 0.05, 12.5))
	check(await walk([teal + Vector3(-0.2, 0, 6), teal + Vector3(-0.2, 0, 1), teal + Vector3(-0.2, 0, -1.6)], 0.3) and player.global_position.y > 8, "runs up the teal back roof to the ridge")
	var yellow := piece("HouseYellow").global_position
	await put(yellow + Vector3(-4.8, 0.05, 7.5))
	check(await walk([yellow + Vector3(-4.6, 0, 3.6), yellow + Vector3(-3.6, 0, 3.2), yellow + Vector3(-2, 0, 3.15), yellow + Vector3(1, 0, 3.2), yellow + Vector3(2.4, 0, 3.2)], 0.5) and player.global_position.y > 4.2, "walks up to the yellow house's landing")
	var cellar := piece("CellarSteps").global_position
	await put(cellar + Vector3(3.2, 0.05, 6.5))
	check(await walk([cellar + Vector3(3.2, 0, 3.6), cellar + Vector3(3.5, 0, 2.1), cellar + Vector3(3.7, 0, 0.9), cellar + Vector3(3.6, 0, -0.1), cellar + Vector3(2.95, 0, -0.6), cellar + Vector3(2.0, 0, -0.95), cellar + Vector3(0.8, 0, -1.07)], 0.6) and player.global_position.y > 3.7, "walks up the cellar's stone steps")
	await put(cellar + Vector3(0, 0.05, 6))
	check(await walk([cellar + Vector3(0, 0, 2), cellar + Vector3(0, 0, -2.5)]), "goes into the cellar")
	check(await walk([cellar + Vector3(0, 0, 6)]), "and out again")
	var red := piece("HouseRed").global_position
	await put(red + Vector3(1.5, 0.05, 7))
	check(await walk([red + Vector3(1.5, 0, -6)]), "runs under the red house")

	for item in [["JiggerHook", -16.0], ["PulleyHook", 0.0], ["KillickHook", 16.0], ["SwingHook", 32.0]]:
		var ring: Node3D = world.get_node("Hooks/" + item[0])
		await put(Vector3(item[1], 0.05, -3.5))
		arm.rotation_degrees = Vector3(-15, 0, 0)
		hold("move_forward")
		for i in 120:
			if player.global_position.z <= -6.5:
				break
			await frames()
		hold("jump")
		await frames(9)
		hold("jump", false)
		await shoot(ring.global_position)
		if not check(await stuck(), "%s: the tongue holds" % item[0]):
			continue
		var best := -99.0
		for i in 200:
			best = maxf(best, ahead(ring))
			if best > 40:
				break
			await frames()
		await tap("jump")
		var highest := player.global_position.y
		for i in 200:
			await frames()
			highest = maxf(highest, player.global_position.y)
			if player.is_on_floor():
				break
		let_go_all()
		check(best > 35 and player.global_position.z < -20, "%s: swings to %.0f degrees, flies %.1f m up and lands %.1f m past the hook" % [item[0], best, highest, -12 - player.global_position.z])

	var shed := 0
	var panels := world.get_node("Metal").find_children("*", "StaticBody3D", true, false).filter(func(n: Node) -> bool: return n.is_in_group("tongue_slick"))
	for panel: Node3D in panels:
		var up_there: float = panel.global_position.y
		var spots := [Vector3.ZERO, Vector3(0.3, 0.6, 0), Vector3(-0.35, -0.6, 0)]
		for spot: Vector3 in spots:
			var target := panel.global_position + spot + Vector3.BACK * 0.09
			await put(Vector3(target.x, 0.05, -36 + (4.5 if up_there < 4 else 3.4)), 6)
			await tongue_at(target)
			shed += int(slips == 1 and sticks == 0)
	check(shed == panels.size() * 3, "the tongue slips off all %d metal panels (%d of %d shots)" % [panels.size(), shed, panels.size() * 3])
	await put(Vector3(-21, 0.05, -31), 6)
	await tongue_at(Vector3(-21, 3, -36))
	check(sticks == 1 and slips == 0, "and sticks to the old boards beside them")

	await wander("HouseRed", [Vector3(2, 0.1, 2), Vector3(-5, 0.1, 3), Vector3(0, 11.3, -1)], 12, 45)
	await wander("HouseYellow", [Vector3(-5, 1.2, 3), Vector3(2.4, 5, 3.4), Vector3(0, 10, 1), Vector3(-5, 5, 0), Vector3(1, 0.1, 5)], 12, 60)
	await wander("HouseTeal", [Vector3(3.3, 3, 4.3), Vector3(0, 9.3, -1.7), Vector3(-3, 0.1, 4), Vector3(4.5, 0.1, 6)], 14, 50)
	await wander("CellarRound", [Vector3(0, 5, 0), Vector3(0, 0.1, 5), Vector3(-4.3, 4, 0)], 10, 40)
	await wander("CellarSteps", [Vector3(0, 0.1, -1), Vector3(0, 5, 0), Vector3(3.4, 1.8, 3), Vector3(-3, 0.1, 5)], 10, 60)
	await wander("Lighthouse", [Vector3(0, 22.6, 2.6), Vector3(-6, 0.1, 6), Vector3(6, 7.5, 0), Vector3(-6, 0.1, -6)], 13, 60)
	await wander("IcebergArch", [Vector3(0, 1.7, 0.7), Vector3(2.3, 8.6, 6), Vector3(-3.5, 1.7, 5.5), Vector3(-6, 7, -4), Vector3(4, 4, 7)], 13, 70)
	await wander("IcebergSlide", [Vector3(-0.5, 10, -2.6), Vector3(4, 3, 5), Vector3(-1.3, 4, 6), Vector3(-4.2, 8, 3.7), Vector3(0, 1.2, 8.3), Vector3(0, 1.2, -8.5)], 14, 80)

	print("PIECE YARD: %d checks, %d failures" % [checks, failures])
	world.free()
	quit(1 if failures else 0)
