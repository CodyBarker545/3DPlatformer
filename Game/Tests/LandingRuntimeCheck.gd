extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/LandingRuntimeCheck.gd
# A landing on the move melts into the run; one on the spot plays in full.
var player: CharacterBody3D
var playback
var skeleton: Skeleton3D
var hip: int
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	print("LANDING CHECK: ", "PASS " if ok else "FAIL ", label)
	if not ok:
		failures += 1

func steps(count: int) -> void:
	for i in count:
		await physics_frame

# Jumps, then reports the ticks until the run or idle takes over and until the hips reach full stride height, which only the run does.
func land(push_after: int, hold_crouch := false) -> Dictionary:
	Input.action_release("move_forward")
	await steps(60)
	if push_after == 0:
		Input.action_press("move_forward")
	await steps(40)
	Input.action_press("jump")
	await steps(10)
	while not player.is_on_floor():
		await physics_frame
	Input.action_release("jump")
	if hold_crouch:
		Input.action_press("crouch")
	var result := {"out": 99, "up": 99, "cut": false, "lowest": 9.0}
	for tick in 40:
		if tick == push_after and tick > 0:
			Input.action_press("move_forward")
		await physics_frame
		var state := str(playback.get_current_node())
		var height := skeleton.to_global(skeleton.get_bone_global_pose(hip).origin).y - player.global_position.y
		result.lowest = minf(result.lowest, height)
		if state != "Landing" and result.out == 99:
			result.out = tick
			result.state = state
			result.cut = playback.get_fading_from_node() == &""
		if result.lowest < 0.6 and height > 0.78 and result.up == 99:
			result.up = tick
	Input.action_release("crouch")
	Input.action_release("move_forward")
	return result

func run() -> void:
	var world := Node3D.new()
	root.add_child(world)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(600, 1, 600)
	floor_body.add_child(shape)
	floor_body.position.y = -0.5
	world.add_child(floor_body)
	player = load("res://Scenes/Player/PlayerController.tscn").instantiate()
	world.add_child(player)
	skeleton = player.find_children("*", "Skeleton3D", true, false)[0]
	hip = skeleton.find_bone("mixamorig_Hips")
	playback = player.get_node("AnimationTree").get("parameters/Movement/playback")

	var running := await land(0)
	print(running)
	check(running.out <= 6 and running.state == "Locomotion", "a running landing gives way to the run at once")
	check(not running.cut, "and blends rather than cutting")
	check(running.lowest < 0.6, "his knees still give")
	check(running.up <= 17, "he is in full stride about a quarter of a second after landing")
	var still := await land(-1)
	print(still)
	check(still.out >= 18, "a landing on the spot plays in full")
	var late := await land(6)
	print(late)
	check(late.out > 6 and late.out <= 14, "pushing off mid-landing joins the run early")
	var crouched := await land(0, true)
	print(crouched)
	check(crouched.state == "CrouchEnter", "a held crouch still goes to the crouch")
	print("LANDING RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
	quit(0 if failures == 0 else 1)
