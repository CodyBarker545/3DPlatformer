extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/GreeterRuntimeCheck.gd
# She greets him once when he comes in, points at the squeezebox, and is quiet once he has it.
const LEVEL = preload("res://Scenes/Levels/WharfLevel.tscn")
const GIRL = preload("res://Scenes/Characters/OrcaGirl.tscn")
var failures := 0
var frog: CharacterBody3D

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error("GREETER: " + message)

func seconds(time: float) -> void:
	for i in int(time * 60.0):
		await physics_frame

func put(at: Vector3) -> void:
	frog.global_position = at
	frog.velocity = Vector3.ZERO

func run() -> void:
	var level := LEVEL.instantiate()
	var girl: Node3D = level.get_node_or_null("OrcaGirl")
	var gift: Node3D = level.get_node("Motes/Star")
	if girl == null:
		girl = GIRL.instantiate()
		girl.position = Vector3(50.7, 27, -5.4)
		girl.rotation.y = deg_to_rad(140)
		girl.Gift = gift
		level.add_child(girl)
	root.add_child(level)
	current_scene = level
	await seconds(0.5)
	frog = get_first_node_in_group("player")
	var moves: AnimationPlayer = girl.get_node("Model/AnimationPlayer")
	var bubble: Control = girl.get_node("Speech/Bubble")
	check(girl.Gift == gift, "she does not know the squeezebox")
	check(not girl.HasGreeted and not bubble.visible, "she talks while he is at the start")

	# Under the loft, on the wharf, she must not see him through the floor.
	put(Vector3(48, 24.5, -4))
	await physics_frame
	await physics_frame
	check(not girl.HasGreeted, "she greets him through the floor")

	put(Vector3(48, 27.1, -0.5))
	await seconds(0.6)
	check(girl.HasGreeted and moves.current_animation == "Wave", "she does not wave when he comes in")
	check(bubble.visible and bubble.get_node("Words").text == "Hey babe, grab this!", "she does not say her line")
	var screen := root.get_visible_rect()
	check(screen.encloses(bubble.get_global_rect()), "the bubble leaves the screen")
	check(bubble.get_global_rect().get_area() < screen.get_area() * 0.05, "the bubble fills the screen")
	await seconds(2.4)
	check(moves.current_animation == "Point", "she does not point after the wave")
	await seconds(0.8)
	# Her right hand side, flat on the floor.
	var to_gift := (gift.global_position - girl.global_position) * Vector3(1, 0, 1)
	check(girl.global_basis.x.normalized().dot(to_gift.normalized()) > 0.9, "she points past the squeezebox")
	await seconds(1.5)
	check(moves.current_animation == "Idle" and not bubble.visible, "she does not settle again")

	put(Vector3(7, 0.1, 70))
	await seconds(0.3)
	check(not girl.HasGreeted, "she would not ask again")
	put(Vector3(48, 27.1, -0.5))
	await seconds(0.3)
	check(bubble.visible, "she does not ask again when he comes back without it")
	put(gift.global_position - Vector3.UP * 0.7)
	await seconds(0.4)
	check(gift.IsCollected and not bubble.visible, "she still asks once he has it")
	put(Vector3(7, 0.1, 70))
	await seconds(0.3)
	put(Vector3(48, 27.1, -0.5))
	await seconds(0.4)
	check(not bubble.visible and not girl.HasGreeted, "she asks for what he already has")
	print("Greeter check: %d failures" % failures)
	quit(1 if failures else 0)
