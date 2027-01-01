extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/TutorialLevelCheck.gd
# Drives the real player through every beat of the tutorial level: the easy route, most hard
# routes, and the shortcuts that must stay closed. Every shot must also leave half
# a metre of tongue to spare, so none sits at the limit. Add "-- 7 8" to run only some beats.
const LEVEL = preload("res://Scenes/Levels/TutorialLevel.tscn")
const HANG := 5 # LedgeHang

var level: Node3D
var player: CharacterBody3D
var tongue: Node3D
var camera: Camera3D
var reticle: Control
var mouth: Node3D
var failures: Array[String] = []
var checks := 0
var spare := 0.0 # Metres of tongue each shot must leave over. Set in run(), so the checks built on this one keep 0.

func tongue_range() -> float:
 return 8.5

func _initialize() -> void:
 run.call_deferred()

func frames(count := 1) -> void:
 for frame in count:
  await physics_frame

func check(ok: bool, label: String) -> bool:
 checks += 1
 print("TUTORIAL CHECK: ", "PASS " if ok else "FAIL ", label, " position=", player.global_position.snappedf(0.01))
 if not ok:
  failures.append(label)
  push_error("TUTORIAL: %s (state=%s velocity=%s)" % [label, player.get("GameplayState"), player.velocity])
 return ok

# ---------------------------------------------------------------- input

func stick(direction: Vector2) -> void:
 for pair in [["move_right", direction.x], ["move_left", -direction.x], ["move_backward", direction.y], ["move_forward", -direction.y]]:
  if pair[1] > 0.01:
   Input.action_press(pair[0], minf(pair[1], 1.0))
  elif Input.is_action_pressed(pair[0]):
   Input.action_release(pair[0])

func flat(v: Vector3) -> Vector2:
 return Vector2(v.x, v.z)

func steer(target: Vector3, strength := 1.0) -> void:
 stick((flat(target - player.global_position) * 0.5).limit_length(strength))

func release_all() -> void:
 stick(Vector2.ZERO)
 for action in ["jump", "crouch", "air_dash"]:
  if Input.is_action_pressed(action):
   Input.action_release(action)

# Press once, as a tap that lasts long enough to be a full jump unless it is released sooner.
func press(action: String) -> void:
 Input.action_release(action)
 Input.action_press(action)

func tap_event(action: String) -> void: # Ledge climbing listens for the key event itself.
 for pressed in [true, false]:
  var event := InputEventAction.new()
  event.action = action
  event.pressed = pressed
  Input.parse_input_event(event)
  Input.flush_buffered_events()

func settle(at: Vector3) -> void:
 release_all()
 player.ResetTongueGrapple()
 player.global_position = at + Vector3.UP * 0.04
 player.velocity = Vector3.ZERO
 # A fall leaves the camera facing the way on. These runs steer as if W is north.
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 await frames(8)

func node(path: String) -> Node3D:
 return level.get_node(path)

# ---------------------------------------------------------------- moves

func walk_to(target: Vector3, limit := 400) -> void:
 for frame in limit:
  if flat(target - player.global_position).length() < 0.25:
   break
  steer(target)
  await frames()
 stick(Vector2.ZERO)
 await frames(6)

func aim_of(target) -> Vector3:
 return target.call() if target is Callable else target

# Steer toward the target until the frog stands on something. Climbs if he catches a ledge.
func land(target, top: float, label: String, reach := 2.5, limit := 200) -> bool:
 for frame in limit:
  steer(aim_of(target))
  await frames()
  if int(player.get("GameplayState")) == HANG:
   tap_event("move_forward")
  if frame > 5 and player.is_on_floor() and not tongue.IsAttached and int(player.get("GameplayState")) == 0:
   break
 stick(Vector2.ZERO)
 Input.action_release("jump")
 var goal := aim_of(target)
 var ok: bool = player.is_on_floor() and absf(player.global_position.y - (goal.y if is_nan(top) else top)) < 0.2 \
  and flat(goal - player.global_position).length() < reach
 return check(ok, label)

# Run at the target, jump at the takeoff point and land.
func leap(takeoff: Vector3, target, label: String, reach := 2.0, top := NAN) -> bool:
 for frame in 200:
  var way := flat(aim_of(target) - player.global_position).normalized()
  if flat(takeoff - player.global_position).dot(way) < 0.2:
   break
  stick((flat(takeoff - player.global_position)).normalized())
  await frames()
 press("jump")
 return await land(target, top, label, reach)

func long_jump(direction: Vector2, target: Vector3, label: String) -> bool:
 stick(direction)
 Input.action_press("crouch")
 await frames(2)
 press("jump")
 await frames(4)
 check(int(player.get("GameplayState")) == 3, label + ": long jump starts")
 Input.action_release("crouch")
 return await land(target, NAN, label)

func to_wall(direction: Vector2, label: String, keep := Vector3.INF, limit := 90) -> bool:
 for frame in limit:
  if player.IsWallSliding and player.get_wall_normal().dot(Vector3(direction.x, 0, direction.y)) < -0.8:
   return true
  var along := Vector2.ZERO
  if keep.is_finite(): # Hold the place along the wall.
   var side := Vector2(absf(direction.y), absf(direction.x))
   along = (flat(keep - player.global_position) * side * 0.4).limit_length(0.6)
  stick(direction + along)
  await frames()
 return check(false, label + ": reaches the wall")

func kick(label: String) -> bool:
 press("jump")
 await frames(3)
 Input.action_release("jump")
 return player.velocity.y > 8.0 or check(false, label + ": wall kick launches")

# Aim the real camera so the reticle sits on the target, then fire exactly as a click does.
func shoot(target: Vector3, label: String) -> bool:
 var rest := camera.transform
 var behind := player.global_position - target
 behind.y = 0.0
 camera.global_position = player.global_position + behind.normalized() * 4.0 + Vector3.UP * 2.1
 camera.look_at(target)
 var screen_point := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
 var ray := camera.project_local_ray_normal(screen_point)
 camera.rotate_object_local(Vector3.RIGHT, -atan2(ray.y, -ray.z))
 var aim: Vector3 = tongue.GetAimPoint(camera)
 var clear := aim.distance_to(target) < 0.6
 if clear:
  tongue.FireAtReticle(aim, camera)
 camera.transform = rest
 var reach := mouth.global_position.distance_to(target)
 var ok := check(clear, "%s: clear shot (%.1f m from the mouth)" % [label, reach])
 if spare > 0.0:
  check(reach <= tongue.Range - spare, "%s: %.1f m of tongue to spare" % [label, spare])
 return ok and check(await attached(), label + ": tongue sticks")

func attached(limit := 14) -> bool:
 for frame in limit:
  await frames()
  if tongue.IsAttached:
   return true
 return false

func wait_until(condition: Callable, label: String, limit := 1300) -> bool:
 for frame in limit:
  if condition.call():
   return true
  await frames()
 return check(false, label + ": waited too long")

func collected(path: String, label: String) -> void:
 await frames(2)
 check(node("Motes/" + path).IsCollected, label + ": mote collected")

func reaches_checkpoint(checkpoint: String) -> void:
 await walk_to(node("Checkpoints/" + checkpoint).global_position)
 await frames(3)
 check(str(level.get("ActiveCheckpoint")) == checkpoint, "checkpoint %s activates" % checkpoint)

func spot(path: String, offset := Vector3.ZERO) -> Vector3:
 return node("Checkpoints/" + path).global_position + offset

# The top of a moving platform, optionally off centre.
func on_ride(path: String, offset := Vector3.ZERO, thick := 0.6) -> Vector3:
 return node(path).global_position + Vector3.UP * thick * 0.5 + offset

func at_start(path: String) -> bool:
 return node(path).position.distance_to(starts[path]) < 0.02

var starts := {}
# One leap (long jump, or a running jump plus air dash) with the tongue fired at its best moment.
func cannot_skip(edge: Vector3, target: Vector3, label: String) -> void:
 var way := flat(target - edge).normalized()
 var back := Vector3(way.x, 0, way.y)
 var closest := INF
 for style in ["long jump", "jump and dash"]:
  for wait in ([18, 22, 26, 30, 34, 38] if style == "long jump" else [24, 28, 32, 36, 40]):
   await settle(edge - back * (1.0 if style == "long jump" else 3.0))
   stick(way)
   if style == "long jump":
    Input.action_press("crouch")
    await frames(2)
   else:
    await wait_until(func(): return flat(edge - player.global_position).dot(way) < 0.25, label, 60)
   press("jump")
   for frame in wait:
    await frames()
    if style == "jump and dash" and frame == 20:
     Input.action_press("air_dash")
   closest = minf(closest, mouth.global_position.distance_to(target))
   tongue.Fire(target, (target - mouth.global_position).normalized())
   if await attached():
    # Catching something on the way is only a skip if it is the target itself.
    if tongue.Tip.distance_to(target) < 1.0:
     check(false, "%s: %s plus tongue skips the beat" % [label, style])
     return
 release_all()
 check(true, "%s: no leap plus tongue skips it (best was %.1f m away)" % [label, closest])

# ---------------------------------------------------------------- beats

func beat1() -> void:
 await settle(Vector3(-40, 0, 45))
 await leap(Vector3(-40, 0, 38.8), Vector3(-40, 1.0, 36.9), "1 step up 1 m")
 await leap(Vector3(-40, 0, 34.8), Vector3(-40, 2.5, 32), "1 step up 1.5 m")
 await leap(Vector3(-40, 0, 30.8), Vector3(-40, 4.2, 27), "1 step up 1.7 m")
 await leap(Vector3(-40, 0, 24.2), Vector3(-40, 4.2, 18), "1 gap of 3 m")
 await leap(Vector3(-40, 0, 15.2), Vector3(-40, 4.2, 8), "1 gap of 4 m")
 await leap(Vector3(-40, 0, 5.2), Vector3(-40, 2.2, -3), "1 gap of 5 m")
 await reaches_checkpoint("TonguePull")
 for ramp in [[Vector3(-35.8, 0, 28.5), Vector3(-35.8, 4.2, 17.6), Vector3(-40, 4.2, 17)], [Vector3(-35.8, 0, 10.5), Vector3(-35.8, 2.2, -0.5), Vector3(-40, 2.2, -2.5)]]:
  await settle(ramp[0])
  await walk_to(ramp[1])
  await walk_to(ramp[2])
  check(absf(player.global_position.y - ramp[2].y) < 0.15, "1 ramp walks back up from the floor")

func beat1_hard() -> void:
 await settle(Vector3(-42.0, 4.2, 8))
 await long_jump(Vector2.LEFT, Vector3(-53.5, 4.2, 8), "1 hard long jump of 8.5 m")
 await walk_to(Vector3(-54, 4.2, 8))
 await collected("LongJumpMote", "1 hard")

func beat2() -> void:
 # The cliff is too high to jump and grab.
 await settle(Vector3(-40, 2.2, -6))
 stick(Vector2.UP)
 await wait_until(func(): return player.global_position.z < -9.2, "2 run-up", 60)
 press("jump")
 var held := false
 for frame in 60:
  await frames()
  held = held or int(player.get("GameplayState")) == HANG
 check(not held and player.global_position.y < 6.0, "2 a jump alone can't climb the cliff")
 for from in [-9.0, -8.0]:
  await settle(Vector3(-40, 2.2, from))
  if await shoot(Vector3(-40, 6.25, -13.28), "2 panel from %.1f m back" % (from + 9.5)):
   await land(Vector3(-40, 6.6, -14.4), 6.6, "2 tongue pull climbs the cliff")
 # Over the back edge to the courtyard.
 await walk_to(Vector3(-37.5, 6.6, -14.4))
 await walk_to(Vector3(-37.5, 6.6, -19.5))
 await reaches_checkpoint("Shaft")

func beat2_hard() -> void:
 var target := Vector3(-51.5, 9.05, -2.4)
 await settle(Vector3(-42.6, 2.2, -2.4))
 check(mouth.global_position.distance_to(target) > tongue.Range + 1.0, "2 hard target is out of reach from standing (%.1f m)" % mouth.global_position.distance_to(target))
 await settle(Vector3(-39, 2.2, -2.4))
 stick(Vector2.LEFT)
 await wait_until(func(): return player.global_position.x < -42.6, "2 hard run-up", 90)
 press("jump")
 await frames(8)
 await wait_until(func(): return player.velocity.y < 1.0, "2 hard jump", 60)
 if await shoot(target, "2 hard target from the jump"):
  await land(Vector3(-52.6, 9.4, -2.4), 9.4, "2 hard perch reached")
  await walk_to(Vector3(-52.8, 9.4, -2.3))
  await collected("HighPerchMote", "2 hard")
  await leap(Vector3(-51.8, 0, -2.4), Vector3(-41, 2.2, -3), "2 hard perch rejoins the path")

# Kick back and forth. `sides` alternates the two wall directions.
func climb_shaft(sides: Array, keep: Vector3, done: Callable, label: String, most := 8) -> int:
 press("jump")
 var kicks := 0
 while kicks < most:
  var side: Vector2 = sides[kicks % 2]
  for frame in 90:
   if done.call() or (player.IsWallSliding and player.get_wall_normal().dot(Vector3(side.x, 0, side.y)) < -0.8):
    break
   stick(side + (flat(keep - player.global_position) * Vector2(absf(side.y), absf(side.x)) * 0.4).limit_length(0.6))
   await frames()
  if done.call():
   return kicks
  if not player.IsWallSliding:
   check(false, label + ": lost the wall after %d kicks" % kicks)
   return -1
  await frames(3)
  if not await kick(label):
   return -1
  kicks += 1
 return kicks

func caught_or_above(top: float) -> bool:
 return int(player.get("GameplayState")) in [4, 5, 6] or player.global_position.y > top

func beat3() -> void:
 await settle(spot("Shaft"))
 await walk_to(Vector3(-40, 0, -30.2))
 var kicks: int = await climb_shaft([Vector2.LEFT, Vector2.RIGHT], Vector3(-40, 0, -30.2), func(): return caught_or_above(8.0), "3 shaft")
 await land(Vector3(-36.5, 8, -30), 8.0, "3 shaft climbed to the gold edge in %d kicks" % kicks)
 # The rest ledge halfway is a place to stop, reached from the east wall.
 await settle(Vector3(-40, 0, -30.8))
 press("jump")
 if await to_wall(Vector2.RIGHT, "3 rest ledge", Vector3(-40, 0, -30.8)):
  await kick("3 rest ledge")
  await land(Vector3(-40, 4, -32.7), 4.0, "3 rest ledge reached with one kick")
 await settle(Vector3(-37, 8, -30))
 await reaches_checkpoint("Ride")

func beat3_hard() -> void:
 await settle(Vector3(-33.5, 0, -24))
 var kicks: int = await climb_shaft([Vector2(0, -1), Vector2(0, 1)], Vector3(-33.5, 0, -24), func(): return caught_or_above(10.5), "3 hard shaft")
 await land(Vector3(-33.5, 10.5, -20.4), 10.5, "3 hard wide shaft climbed in %d kicks" % kicks)
 await collected("WideShaftMote", "3 hard")
 await leap(Vector3(-35.4, 0, -20.8), Vector3(-37, 8, -28.4), "3 hard shaft rejoins the path")

func board(path: String, wait_at: Vector3, offset: Vector3, label: String) -> void:
 await settle(wait_at)
 await wait_until(func(): return not at_start(path), label, 1300)
 await wait_until(func(): return at_start(path), label, 1300)
 await walk_to(on_ride(path, offset))
 check(absf(player.global_position.y - on_ride(path).y) < 0.1, label + ": walks aboard")

func beat4() -> void:
 await board("B4_Ride/Ferry", Vector3(-31, 8, -30), Vector3.ZERO, "4 ferry")
 await wait_until(func(): return node("B4_Ride/Ferry").position.x > -17.82, "4 ferry", 500)
 check(player.is_on_floor() and player.global_position.x > -19.0, "4 ferry carries the standing frog across")
 await reaches_checkpoint("Lift")
 await settle(Vector3(-19, 3.8, -35.6))
 await walk_to(Vector3(-31.5, 8, -35.6))
 check(absf(player.global_position.y - 8.0) < 0.15, "4 ramp walks back to the near dock")

func beat4_hard() -> void:
 await board("B4_Ride/Ferry", Vector3(-31, 8, -30), Vector3(0, 0, -0.8), "4 hard ferry")
 await wait_until(func(): return node("B4_Ride/Ferry").position.x > -24.2, "4 hard ferry", 500)
 await leap(on_ride("B4_Ride/Ferry", Vector3(0, 0, 1.7)), Vector3(-22.8, 9, -21.25), "4 hard side ledge from the passing ferry")
 await collected("SideLedgeMote", "4 hard")
 await leap(Vector3(-21.8, 0, -22.2), Vector3(-13.5, 8, -30), "4 hard ledge rejoins the path", 3.0)

func beat5() -> void:
 await board("B5_Lift/Lift", Vector3(-9.2, 8, -31), Vector3.ZERO, "5 lift")
 await wait_until(func(): return node("B5_Lift/Lift").position.y > 13.68, "5 lift", 300)
 check(player.is_on_floor() and player.global_position.y > 13.9, "5 lift carries the frog up")
 await reaches_checkpoint("TinyPads")

func beat5_hard() -> void:
 # Blocked ways first: the mote is still there afterwards.
 var best := 0.0
 for style in ["jump from the lift at rest", "jump and dash from the lift at rest", "jump from the top deck", "tongue from the lift"]:
  if style == "jump from the top deck":
   await settle(Vector3(-2.6, 14, -31))
   stick(Vector2.LEFT)
   press("jump")
   await frames(40)
  else:
   await board("B5_Lift/Lift", Vector3(-9.2, 8, -31), Vector3.ZERO, "5 lift")
   await wait_until(func(): return node("B5_Lift/Lift").position.y > 13.695, "5 lift", 300)
   if style == "tongue from the lift":
    var goal := node("Motes/LiftMote").global_position
    tongue.Fire(goal, (goal - mouth.global_position).normalized())
    check(not await attached(20), "5 tongue has nothing to hold near the mote")
   else:
    press("jump")
    for frame in 50:
     await frames()
     best = maxf(best, player.global_position.y)
     if frame == 22 and style.contains("dash"):
      stick(Vector2.RIGHT)
      Input.action_press("air_dash")
  release_all()
  check(not node("Motes/LiftMote").IsCollected, "5 mote stays out of reach: " + style)
 # Three moments across the rise, so no single exact frame matters.
 var got := 0
 for height in [11.9, 12.7, 13.3]:
  await board("B5_Lift/Lift", Vector3(-9.2, 8, -31), Vector3.ZERO, "5 lift")
  await wait_until(func(): return node("B5_Lift/Lift").position.y > height, "5 lift", 300)
  press("jump")
  var top := 0.0
  for frame in 45:
   await frames()
   top = maxf(top, player.global_position.y)
  Input.action_release("jump")
  if top > 16.65:
   got += 1
  await frames(20)
  check(player.is_on_floor() and player.global_position.y > 13.0, "5 a miss lands back on the lift (feet reached %.2f)" % top)
 check(got == 3, "5 rising jump is high enough from early, middle and late in the rise (standing best %.2f)" % best)
 await collected("LiftMote", "5 hard rising jump")

func beat6() -> void:
 var pads := [Vector3(7.75, 14.3, -31), Vector3(12.75, 14.9, -30), Vector3(18, 15.3, -31.5), Vector3(23, 15.9, -30.5), Vector3(28, 16.3, -31.5), Vector3(34, 16.5, -31)]
 await settle(spot("TinyPads"))
 var from := Vector3(3.7, 14, -31)
 for i in pads.size():
  var way: Vector3 = (pads[i] - from).normalized()
  await leap(from, pads[i], "6 hop %d" % (i + 1), 1.2)
  from = pads[i] + Vector3(0.35, 0, 0)
 await reaches_checkpoint("MovingTarget")
 # Tongue save: miss on purpose from each pad, drop, shoot the post, kick back.
 # Some misses are forward into the gap, others on the far side from the post.
 for i in 5:
  var far_side: bool = i in [1, 3, 4] # Past the last pad there is a deck to land on.
  await settle(pads[i])
  stick(Vector2.RIGHT if not far_side else Vector2(0, 1))
  # From the far side the pad is in the way until he has dropped below it.
  var drop := 1.0 if not far_side else 2.6
  await frames(14)
  for frame in 60:
   if player.global_position.y < pads[i].y - drop:
    break
   if far_side: # Brake, as a player who has just missed would.
    steer(pads[i] + Vector3(0, 0, 1.8))
   await frames()
  stick(Vector2.ZERO)
  var post := 13.0 if i < 2 else 24.0 if i < 4 else 24.6
  if not await shoot(Vector3(post, pads[i].y + (1.8 if not far_side else -2.0), -33.4), "6 save from pad %d" % (i + 1)):
   continue
  await to_wall(Vector2(0, -1), "6 save")
  await frames(3)
  await kick("6 save")
  await land(pads[i], pads[i].y, "6 the post saves a miss from pad %d" % (i + 1), 1.2)
 await cannot_skip(Vector3(3.8, 14, -31), Vector3(32, 16.2, -31), "6 pads")

func beat6_hard() -> void:
 var pads := [Vector3(9.5, 14.3, -25), Vector3(15.5, 14.8, -24), Vector3(21.5, 15.4, -24), Vector3(27.5, 16.0, -25), Vector3(34, 16.5, -27.5)]
 await settle(Vector3(2, 14, -28.5))
 var from := Vector3(3.8, 14, -27.6)
 for i in pads.size():
  await leap(from, pads[i], "6 hard hop %d" % (i + 1), 1.0 if i < 4 else 2.0)
  if i == 2:
   await collected("HardPadsMote", "6 hard")
  from = pads[i] + Vector3(0.2, 0, 0)

func beat7() -> void:
 var sail := "B7_MovingTarget/Sail"
 # A jump, even with a ledge grab, must not reach the shelf.
 await settle(Vector3(35, 16.5, -29))
 await wait_until(func(): return not at_start(sail), "7 sail")
 await wait_until(func(): return at_start(sail), "7 sail")
 stick(Vector2(0, 1))
 await wait_until(func(): return player.global_position.z > -26.2, "7 run-up", 90)
 press("jump")
 var held := false
 for frame in 60:
  await frames()
  held = held or int(player.get("GameplayState")) == HANG
  if player.global_position.z > -24.6:
   stick(Vector2.ZERO)
 check(not held and player.global_position.y < 17.0, "7 a jump can't reach the sail's shelf")
 # Jump and shoot while it moves: on the way out and on the way back, from two distances.
 for part in ["leaving", "arriving"]:
  for back in [-27.3, -26.0]:
   await settle(Vector3(35, 16.5, back))
   if part == "leaving":
    await wait_until(func(): return not at_start(sail), "7 sail")
    await wait_until(func(): return at_start(sail), "7 sail")
    await wait_until(func(): return node(sail).position.x > 35.3, "7 sail")
   else:
    await wait_until(func(): return node(sail).position.x > 43.0, "7 sail")
    await wait_until(func(): return node(sail).position.x < 36.6, "7 sail")
   press("jump")
   await wait_until(func(): return player.velocity.y < 2.0 and not player.is_on_floor(), "7 jump", 60)
   if await shoot(on_ride(sail, Vector3(0, 1.9, 0.6), 0.5), "7 sail while %s, from %.1f" % [part, back]):
    await land(func(): return on_ride(sail, Vector3.ZERO, 0.5), NAN, "7 pulled onto the sail while it is " + part)
 # A shot from the ground may bump the shelf. It must end on the sail or the pier, not in the void.
 await settle(Vector3(35, 16.5, -26.6))
 await wait_until(func(): return not at_start(sail), "7 sail")
 await wait_until(func(): return at_start(sail), "7 sail")
 if await shoot(on_ride(sail, Vector3(0, 1.9, 0.6), 0.5), "7 sail from the ground"):
  await wait_until(func(): return not tongue.IsAttached, "7 ground pull", 90)
  for frame in 150: # He may catch the shelf's edge and climb.
   await frames()
   if int(player.get("GameplayState")) == HANG:
    tap_event("move_forward")
  check(player.is_on_floor() and player.global_position.y > 16.4, "7 a shot from the ground ends somewhere safe")
 # Ride it over.
 await settle(on_ride(sail, Vector3.ZERO, 0.5))
 await wait_until(func(): return node(sail).position.x > 43.98, "7 sail ride")
 check(player.is_on_floor() and player.global_position.y > 20.2, "7 sail carries the frog across")
 await leap(on_ride(sail, Vector3(1.5, 0, 0.1), 0.5), Vector3(50.7, 17.5, -5.6), "7 hop off to the next deck")
 await reaches_checkpoint("KickToRide")
 await cannot_skip(Vector3(36.8, 16.5, -22.7), Vector3(49, 17.2, -7), "7 moving target")

func beat7_hard() -> void:
 var top := 29.6
 var lip := Vector3(35, top - 0.35, -27.5)
 # From a jump right below, even the lip's underside is too far.
 await settle(Vector3(35, 16.5, -28.2))
 press("jump")
 await wait_until(func(): return player.velocity.y < 1.0 and player.global_position.y > 17.5, "7 hard jump", 60)
 check(mouth.global_position.distance_to(Vector3(35, top - 0.7, -27.5)) > tongue.Range, "7 hard lip needs more than a jump (%.1f m)" % mouth.global_position.distance_to(Vector3(35, top - 0.7, -27.5)))
 await settle(Vector3(35, 16.5, -34.5))
 press("jump")
 if not await to_wall(Vector2(0, -1), "7 hard", Vector3(35, 0, 0)):
  return
 await frames(3)
 if not await kick("7 hard"):
  return
 stick(Vector2.ZERO)
 await wait_until(func(): return player.velocity.y < 2.5, "7 hard apex", 60)
 if await shoot(lip, "7 hard lip after one kick"):
  await land(Vector3(35, top, -26.4), top, "7 hard lip climbed")
  await walk_to(Vector3(35, top, -25.4))
  await collected("HighPerchMote7", "7 hard")
  for frame in 60:
   steer(Vector3(35, 16.5, -30.5))
   await frames()
   if not player.is_on_floor():
    break
  await land(Vector3(35, 16.5, -29.5), 16.5, "7 hard perch drops back to the pier")

func beat8() -> void:
 var path := "B8_KickToRide/PassingRide"
 # The ride can't be reached by jumping from the deck or the walkway, even beside it.
 for start in [Vector3(50, 17.5, -2.5), Vector3(56.5, 17.5, 4)]:
  await settle(start)
  await wait_until(func(): return not at_start(path), "8 ride")
  await wait_until(func(): return at_start(path), "8 ride")
  var goal := on_ride(path)
  stick(flat(goal - player.global_position).normalized())
  await wait_until(func(): return (player.global_position.z > -0.4 or start.z > 0.0) and (player.global_position.x < 54.9 or start.x < 54.0), "8 run-up", 60)
  press("jump")
  for frame in 45:
   steer(goal)
   await frames()
  check(not (player.is_on_floor() and player.global_position.y > 21.0), "8 a plain jump can't board the ride")
 # Kick from the wall while it pauses, and again after it has started to move.
 for part in ["paused", "moving"]:
  await settle(Vector3(55.8, 17.5, 4))
  await wait_until(func(): return not at_start(path), "8 ride")
  await wait_until(func(): return at_start(path), "8 ride")
  if part == "moving":
   await frames(80)
  press("jump")
  if not await to_wall(Vector2.RIGHT, "8 side wall", Vector3(0, 0, 4)):
   return
  await frames(4)
  if not await kick("8 side wall"):
   return
  await land(func(): return on_ride(path), NAN, "8 kick lands on the ride while it is " + part)
 await wait_until(func(): return node(path).position.z > 20.98, "8 ride")
 check(player.is_on_floor() and player.global_position.y > 27.0, "8 ride carries the frog up and across")
 await leap(on_ride(path, Vector3(0, 0, 1.7)), Vector3(50, 27.4, 29), "8 hop off to the next deck")
 await reaches_checkpoint("WallGates")
 # A miss: the tray under the lane leads back.
 await settle(Vector3(51, 16, 4))
 await leap(Vector3(53.6, 0, 4), Vector3(55.8, 17.5, 4), "8 catch tray leads back to the walkway")
 await cannot_skip(Vector3(55.7, 17.5, 7.8), Vector3(54, 27.1, 27), "8 passing ride")

func beat8_hard() -> void:
 var path := "B8_KickToRide/HighRide"
 # At different points of its trip: it never needs one exact moment.
 for z in [-4.5, -2.5]:
  await settle(Vector3(55.8, 17.5, -3))
  await wait_until(func(): return at_start(path), "8 hard ride")
  await wait_until(func(): return node(path).position.z > z, "8 hard ride")
  press("jump")
  if not await to_wall(Vector2.RIGHT, "8 hard", Vector3(0, 0, -3)):
   return
  await frames(3)
  if not await kick("8 hard"):
   return
  stick(Vector2.ZERO)
  await frames(20)
  if await shoot(on_ride(path, Vector3(0.1, 2.4, 0)), "8 hard sail at z %.1f" % z):
   await land(func(): return on_ride(path, Vector3(0.8, 0, 0)), NAN, "8 hard kick and pull catch the small ride", 1.9)
 await wait_until(func(): return node("Motes/HighRideMote").IsCollected, "8 hard mote", 300)
 await collected("HighRideMote", "8 hard")

func beat9() -> void:
 var path := "B9_WallGates/GateRide"
 for part in ["steered", "holding only forward for half a second"]:
  await board(path, Vector3(45.5, 27.4, 32), Vector3(1.5, 0, 0), "9 ride")
  # Low gate: jump it when it comes within reach.
  await wait_until(func(): return player.global_position.x - 35.8 < 2.6, "9 low gate")
  press("jump")
  await land(func(): return Vector3(minf(34.0, on_ride(path).x), 27.4, 32.4), 27.4, "9 low gate jumped, back on the ride", 2.2)
  Input.action_release("jump")
  # High gate: let the front half of the ride slide past it, then hop to the side wall, kick, come down on the same ride.
  for frame in 200:
   if node(path).position.x < 32.3:
    break
   steer(Vector3(33.0, 0, 33.0))
   await frames()
  press("jump")
  if not await to_wall(Vector2(0, 1), "9 side wall"):
   return
  await frames(4)
  if not await kick("9 side wall"):
   return
  if part == "steered":
   for frame in 60: # Forward first, then settle over the deck once past the gate.
    if player.global_position.x < 29.4:
     break
    stick(Vector2(-1, 0.2))
    await frames()
   await land(func(): return on_ride(path, Vector3(-0.8, 0, 0)), 27.4, "9 high gate cleared, landed back on the same ride", 3.6)
  else:
   stick(Vector2.LEFT)
   await frames(28)
   stick(Vector2.ZERO)
   await wait_until(func(): return player.is_on_floor() or player.global_position.y < 26.0, "9 landing", 120)
   check(player.is_on_floor() and player.global_position.x < 30.0, "9 high gate also works " + part)
 await wait_until(func(): return node(path).position.x < 26.12, "9 ride")
 check(player.is_on_floor() and player.global_position.x < 29.8, "9 ride carries the frog to its far end")
 await leap(on_ride(path, Vector3(-3.2, 0, 0)), Vector3(16, 27.4, 32), "9 hop off to the next deck")
 await reaches_checkpoint("Finale")
 # Without the wall: a full jump at the high gate gets nowhere.
 await board(path, Vector3(45.5, 27.4, 32), Vector3(1.5, 0, 0), "9 ride")
 await wait_until(func(): return player.global_position.x - 35.8 < 2.6, "9 low gate")
 press("jump")
 await land(func(): return Vector3(34.0, 27.4, 31.0), 27.4, "9 low gate again", 2.5)
 await wait_until(func(): return node(path).position.x < 33.5, "9 ride")
 stick(Vector2.LEFT)
 press("jump")
 for frame in 50:
  await frames()
 check(player.global_position.x > 30.0, "9 a jump alone can't pass the high gate")
 await cannot_skip(Vector3(44.2, 27.4, 32), Vector3(19, 27.1, 32), "9 wall gates")

func beat9_hard() -> void:
 var path := "B9_WallGates/GateRide"
 await board(path, Vector3(45.5, 27.4, 32), Vector3(1.5, 0, 0), "9 hard ride")
 await wait_until(func(): return player.global_position.x - 35.8 < 2.6, "9 hard low gate")
 press("jump")
 await land(func(): return Vector3(minf(34.2, on_ride(path).x), 27.4, 32.4), 27.4, "9 hard low gate", 2.2)
 press("jump")
 await wait_until(func(): return player.velocity.y < 1.0 and not player.is_on_floor(), "9 hard jump", 60)
 check(39.7 - mouth.global_position.y > tongue.Range, "9 hard hanger needs more than a jump (%.1f m)" % (39.7 - mouth.global_position.y))
 if not await to_wall(Vector2(0, 1), "9 hard", Vector3(33.3, 0, 0)):
  return
 await frames(3)
 if not await kick("9 hard"):
  return
 stick(Vector2.ZERO)
 await wait_until(func(): return player.velocity.y < 4.0, "9 hard apex", 60)
 if await shoot(Vector3(33.3, 39.7, 30.8), "9 hard hanger after one kick"):
  await wait_until(func(): return not tongue.IsAttached, "9 hard pull", 60)
  await collected("GateMote", "9 hard")
  await land(func(): return Vector3(minf(28.6, on_ride(path).x), 27.4, 32.0), 27.4, "9 hard comes down past the high gate, on the ride", 4.0)

func beat10() -> void:
 await settle(spot("Finale"))
 await walk_to(Vector3(8.5, 27.4, 32))
 var kicks: int = await climb_shaft([Vector2(0, -1), Vector2(0, 1)], Vector3(8.0, 0, 32), func(): return caught_or_above(33.4), "10 shaft")
 await land(Vector3(4, 34.4, 32), 34.4, "10 shaft climbed to the rest deck in %d kicks" % kicks)
 await reaches_checkpoint("RestDeck")
 await on_ferry()
 # The ferries pause together at their closest: jump the 5 m gap.
 await wait_until(func(): return node("B10_Finale/Ferry1").position.x < -7.45, "10 ferry 1")
 var f1 := node("B10_Finale/Ferry1").position
 var f2 := node("B10_Finale/Ferry2").position
 check(absf((f1.z - f2.z) - 4.0 - 5.0) < 0.1, "10 ferries pause together 5 m apart")
 await leap(on_ride("B10_Finale/Ferry1", Vector3(0, 0, -1.8)), func(): return on_ride("B10_Finale/Ferry2"), "10 ferry to ferry jump")
 await wait_until(func(): return node("B10_Finale/Ferry2").position.z < 8.02, "10 ferry 2")
 await reaches_checkpoint("LastPads")
 var ferry := 38.3
 var pads := [Vector3(0.4, ferry + 0.3, 3.2), Vector3(6.5, ferry + 0.8, 1.5), Vector3(12.6, ferry + 1.2, 0), Vector3(20.1, ferry + 1.6, -1)]
 var from := Vector3(-5.2, 0, 3.2)
 for i in pads.size():
  await leap(from, pads[i], "10 last hop %d" % (i + 1), 1.2 if i < 3 else 2.5)
  from = pads[i] + Vector3(0.35, 0, 0)
 await reaches_checkpoint("Goal")
 for frame in 200:
  if player.global_position.y < 10.0:
   break
  steer(Vector3(25.5, 39.9, 2))
  await frames()
 stick(Vector2.ZERO)
 await frames(10)
 check(flat(player.global_position - Vector3(-40, 0, 45)).length() < 2.0 and player.global_position.y < 0.5, "10 white pad returns to the start")
 # Save post.
 await settle(pads[1])
 stick(Vector2.RIGHT)
 await wait_until(func(): return player.global_position.y < pads[1].y - 1.0, "10 fall", 60)
 stick(Vector2.ZERO)
 if await shoot(Vector3(6.5, pads[1].y + 1.8, -3.2), "10 save post"):
  await to_wall(Vector2(0, -1), "10 save")
  await frames(3)
  await kick("10 save")
  await land(pads[1], pads[1].y, "10 the post saves a miss", 1.2)
 await cannot_skip(Vector3(11.2, 27.4, 29.0), Vector3(18, 39.0, 4), "10 from the last ground deck")
 await cannot_skip(Vector3(5.2, 34.4, 29.6), Vector3(18, 39.0, 4), "10 from the rest deck")
 await cannot_skip(Vector3(-5.2, 38.3, 2.5), Vector3(18, 39.4, 0), "10 last pads")

# Kick from the rest deck's side wall onto ferry 1.
func on_ferry() -> bool:
 var path := "B10_Finale/Ferry1"
 await settle(Vector3(2.5, 34.4, 32.7))
 await wait_until(func(): return not at_start(path), "10 ferry 1")
 await wait_until(func(): return at_start(path), "10 ferry 1")
 press("jump")
 if not await to_wall(Vector2(0, 1), "10 ferry kick", Vector3(2.5, 0, 0)):
  return false
 await frames(4)
 if not await kick("10 ferry kick"):
  return false
 return await land(func(): return on_ride(path), NAN, "10 kick lands on ferry 1")

func beat10_hard() -> void:
 # Leave early: pull to the pink sail while ferry 2 is still approaching.
 if await on_ferry():
  await walk_to(on_ride("B10_Finale/Ferry1", Vector3(-1.6, 0, -1.7)), 40)
  await wait_until(func(): return mouth.global_position.distance_to(on_ride("B10_Finale/Ferry2", Vector3(-1.7, 1.3, 1.4))) < tongue_range() - spare - 0.3, "10 hard ferry 2")
  if await shoot(on_ride("B10_Finale/Ferry2", Vector3(-1.7, 1.3, 1.4)), "10 hard sail while it approaches"):
   check(node("B10_Finale/Ferry2").position.z < 17.95, "10 hard pull starts before the ferries pause")
   await land(func(): return on_ride("B10_Finale/Ferry2"), NAN, "10 hard pulled onto ferry 2")
 # The tongue ladder beside the pads: each top is over a jump and grab.
 var ferry := 38.3
 await settle(Vector3(-5.4, ferry, 5.2))
 if await shoot(Vector3(-1.2, ferry + 3.85, 7.8), "10 hard target 1"):
  await land(Vector3(-0.5, ferry + 4.2, 8), ferry + 4.2, "10 hard target 1 climbed", 1.2)
 if await shoot(Vector3(3.8, ferry + 8.05, 9.3), "10 hard target 2"):
  await land(Vector3(4.5, ferry + 8.4, 9.5), ferry + 8.4, "10 hard target 2 climbed", 1.2)
  await collected("SmallTargetMote", "10 hard")
 await settle(Vector3(4.7, ferry + 8.4, 9.3))
 await long_jump(flat(Vector3(22, 0, 0) - player.global_position).normalized(), Vector3(22, ferry + 1.6, 0), "10 hard long jump down to the goal")

func run() -> void:
 level = LEVEL.instantiate()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 tongue.Range = tongue_range()
 spare = 0.5
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 player.get_node("CameraPivot").rotation = Vector3.ZERO # W runs north.
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 for ride in ["B4_Ride/Ferry", "B5_Lift/Lift", "B7_MovingTarget/Sail", "B8_KickToRide/PassingRide", "B8_KickToRide/HighRide", "B9_WallGates/GateRide", "B10_Finale/Ferry1", "B10_Finale/Ferry2"]:
  starts[ride] = node(ride).position
 await frames(10)
 var only := OS.get_cmdline_user_args()
 for beat in range(1, 11):
  if only.is_empty() or only.has(str(beat)):
   await call("beat%d" % beat)
   await call("beat%d_hard" % beat)
 release_all()
 print("TUTORIAL LEVEL VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " range=", tongue.Range, " checks=", checks, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
