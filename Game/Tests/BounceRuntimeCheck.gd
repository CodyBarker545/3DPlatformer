extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/BounceRuntimeCheck.gd
# Jump as he lands on an enemy and he goes high. A tap a little early or late counts. No tap, short bounce.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const ROBOTS := {"Clocker": 2.6, "Lookout": 3.2, "Stamper": 3.4}
var failures := 0
var floor_body: StaticBody3D

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	print("BOUNCE: %s %s" % ["ok" if ok else "FAILED", message])
	if not ok:
		failures += 1

# tap: ticks from the landing to the press. Under 0 is before it. 999 never presses.
func bounce(name: String, tap: int, landing: int) -> Dictionary:
	var player: CharacterBody3D = PLAYER.instantiate()
	var robot: Node3D = load("res://Scenes/Enemies/%s.tscn" % name).instantiate()
	root.add_child(robot)
	player.position = Vector3(0, ROBOTS[name] + 1.5, 0)
	root.add_child(player)
	var hit := [-1, 0.0]
	var tick := 0
	var peak := -100.0
	for i in 170:
		if landing >= 0 and i == landing + tap:
			Input.action_press("jump")
		if landing >= 0 and i == landing + tap + 3:
			Input.action_release("jump")
		await physics_frame
		if hit[0] < 0 and player.velocity.y > 3.0:
			hit = [i, player.global_position.y]
		if hit[0] >= 0:
			peak = maxf(peak, player.global_position.y)
			if player.velocity.y < 0.0 and i > hit[0] + 12:
				break
	Input.action_release("jump")
	player.free()
	if is_instance_valid(robot):
		robot.free()
	await physics_frame
	return {"at": hit[0], "rise": peak - hit[1]}

func jump(held: int) -> float:
	var player: CharacterBody3D = PLAYER.instantiate()
	player.position.y = 0.05
	root.add_child(player)
	for i in 20:
		await physics_frame
	var ground := player.global_position.y
	var top := ground
	Input.action_press("jump")
	for i in 60:
		if i == held:
			Input.action_release("jump")
		await physics_frame
		top = maxf(top, player.global_position.y)
	Input.action_release("jump")
	player.free()
	await physics_frame
	return top - ground

func run() -> void:
	floor_body = StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(60, 1, 60)
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	root.add_child(floor_body)
	var jumps := [await jump(3), await jump(60)]
	check(jumps[0] > 1.95 and absf(jumps[0] - jumps[1]) < 0.05, "a tapped jump is as high as a held one (%.2f and %.2f m)" % jumps)
	for name in ROBOTS:
		var none := await bounce(name, 0, -1)
		check(none.at >= 0 and none.rise > 0.5 and none.rise < 1.1, "%s: no press gives a short bounce (%.2f m)" % [name, none.rise])
		if none.at < 0:
			continue
		var high: Array[float] = []
		for tap in [-10, -4, 0, 5]:
			var got := await bounce(name, tap, none.at)
			high.append(got.rise)
			check(got.rise > 2.6, "%s: a tap %+d ticks from landing goes high (%.2f m)" % [name, tap, got.rise])
		check(high.max() - high.min() < 0.4, "%s: every good tap gives the same height" % name)
		var early := await bounce(name, -20, none.at)
		check(early.rise < 1.1, "%s: a tap far too early does not count (%.2f m)" % [name, early.rise])
		var late := await bounce(name, 14, none.at)
		check(late.rise < 1.2, "%s: a tap far too late does not count (%.2f m)" % [name, late.rise])
	print("Bounce check: %d failures" % failures)
	quit(1 if failures else 0)
