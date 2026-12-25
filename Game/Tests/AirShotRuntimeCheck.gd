extends "res://Tests/SwingBench.gd"

# One tongue shot each time he is in the air, and what gives it back.
# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/AirShotRuntimeCheck.gd
var checks := 0
var failures := 0

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		printerr("  FAILED: ", message)

func fire(at: Vector3) -> bool:
	var before: int = tongue.ShotCount
	tongue.Fire(at, (at - player.global_position).normalized())
	return tongue.ShotCount > before

func ready_again() -> void:
	for i in 90:
		if tongue.CanFire:
			return
		await frames()

func in_the_air() -> void:
	await fresh(Vector3(0, 0.05, 5), false)
	await frames(20)
	await tap("jump")
	await frames(4)
	check(tongue.HasShot, "a jump starts with a shot")
	check(fire(player.global_position + Vector3(0, 3, -3)), "the first shot in the air fires")
	await ready_again()
	check(not player.is_on_floor(), "he is still in the air")
	var empty: int = tongue.EmptyCount
	check(not fire(player.global_position + Vector3(0, 3, -3)), "a second shot does not")
	check(tongue.EmptyCount == empty + 1, "the empty try is announced once")
	for i in 120:
		if player.is_on_floor():
			break
		await frames()
	await frames(3)
	check(tongue.HasShot, "landing gives it back")
	for i in 3:
		check(fire(player.global_position + Vector3(0, 3, -3)), "shots from the ground are free")
		await ready_again()

# Shooting higher and higher up one wall was the spam this rule ends.
func up_a_wall() -> void:
	await fresh(Vector3(0, 0.05, 3), false)
	block(Vector3(0, 15, -1), Vector3(8, 30, 1))
	await frames(20)
	var highest := 0.0
	var pulls := 0
	for i in 400:
		if tongue.CanFire and fire(player.global_position + Vector3(0, 5, -6)):
			pulls += 1
		await frames()
		highest = maxf(highest, player.global_position.y)
	check(pulls > 2, "he can try again from the ground")
	check(highest < 8.5, "shooting alone climbs %.1f m, one pull's worth" % highest)
	# The kick is what earns the next one.
	await fresh(Vector3(0, 0.05, 3), false)
	block(Vector3(0, 15, -1), Vector3(8, 30, 1))
	await frames(20)
	fire(player.global_position + Vector3(0, 5, -6))
	for i in 90:
		if player.IsWallSliding:
			break
		await frames()
	check(player.IsWallSliding and not tongue.HasShot, "a pull to a wall uses the shot, even from the ground")
	await tap("jump")
	check(tongue.HasShot and not player.is_on_floor(), "a wall kick gives it back")

# Shooting from the top of one pad to the next must not wait for his feet.
func onto_a_pad() -> void:
	await fresh(Vector3(0, 0.05, 3), false)
	block(Vector3(0, 1.0, -4), Vector3(3, 2, 3))
	await frames(20)
	var aim := Vector3(0, 2, -3.6)
	await tap("jump")
	await frames(12)
	check(fire(aim), "he shoots the top of a pad")
	for i in 60:
		if tongue.IsAttached:
			break
		await frames()
	check(tongue.IsAttached, "the tongue holds the top")
	while tongue.IsAttached:
		await frames()
	check(tongue.HasShot, "being set down on it gives the shot back at once")

func from_a_ring() -> void:
	await fresh(Vector3(0, 0.05, 1), false)
	var ring := hook(Vector3(0, 7, -5))
	await frames(20)
	await tap("jump")
	check(fire(ring.global_position), "he shoots the ring in the air")
	for i in 40:
		if player.IsSwinging:
			break
		await frames()
	check(player.IsSwinging, "he swings")
	await frames(20)
	await tap("jump")
	check(not player.IsSwinging and tongue.HasShot, "a swing gives the shot back")

func off_an_enemy_and_back() -> void:
	await fresh(Vector3(0, 0.05, 5), false)
	await frames(20)
	await tap("jump")
	fire(player.global_position + Vector3(0, 3, -3))
	await frames(6)
	check(not tongue.HasShot, "the shot is used")
	player.BounceUp(10.0)
	check(tongue.HasShot, "a bounce off an enemy gives it back")
	await ready_again()
	fire(player.global_position + Vector3(0, 3, -3))
	check(not tongue.HasShot, "and it can be used again")
	tongue.Reset()
	check(tongue.HasShot, "a respawn gives it back")
	tongue.AirShots = 0.0
	for i in 3:
		check(fire(player.global_position + Vector3(0, 3, -3)), "0 takes the limit off")
		tongue.Reset()

func run() -> void:
	await in_the_air()
	await up_a_wall()
	await onto_a_pad()
	await from_a_ring()
	await off_an_enemy_and_back()
	let_go_all()
	world.free()
	print("AIRSHOT: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
