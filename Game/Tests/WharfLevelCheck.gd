extends "res://Tests/TutorialLevelCheck.gd"

# Godot .NET --headless --path Game --script res://Tests/WharfLevelCheck.gd
# Drives the real frog along the whole wharf, then tries the shortcuts that must stay closed.
# The robots are taken out, so this is only about the route. Add "-- 3" to run one part.
const WHARF = preload("res://Scenes/Levels/WharfLevel.tscn")

func tick_to(z_or_x: Callable, limit := 200) -> void:
 for frame in limit:
  if z_or_x.call():
   return
  await frames()

# 1. Boot to boat, in one go from the start.
func part1() -> void:
 await settle(spot("Start"))
 await leap(Vector3(15.6, 0, 62.4), Vector3(18.6, 2, 60), "1 rope coil", 2.0)
 await leap(Vector3(20.2, 0, 59.4), Vector3(24, 3, 58.2), "1 first fish box")
 await leap(Vector3(29.8, 0, 58), Vector3(35, 3, 57.3), "1 second box, 3 m gap", 2.5)
 await leap(Vector3(40.8, 0, 58), Vector3(47, 3, 59), "1 third box, 4 m gap", 2.5)
 await leap(Vector3(52.8, 0, 57.8), Vector3(59, 4, 56.5), "1 low lobster pot, 4.5 m gap", 2.5)
 await settle(Vector3(58.4, 4, 56.5))
 if await shoot(Vector3(61.46, 7.65, 56.5), "1 pink tag"):
  await land(Vector3(63, 8, 56.5), 8.0, "1 tongue pull onto the high pot")
 await reaches_checkpoint("Pots")
 await walk_to(Vector3(65, 8, 54))
 await walk_to(Vector3(65, 5, 30.5))
 check(absf(player.global_position.y - 5.0) < 0.15, "1 the plank walks down to the boat")
 await reaches_checkpoint("Boat")

# 2. Boat to the top of the tubs.
func part2() -> void:
 await settle(spot("Boat"))
 await walk_to(Vector3(56, 5, 31.5))
 await walk_to(Vector3(46, 5, 25))
 await walk_to(Vector3(40, 5, 26.5))
 await walk_to(Vector3(31, 5, 23))
 await leap(Vector3(28.2, 0, 23), Vector3(23, 5, 23), "2 hop to the boxes, 3 m gap", 2.5)
 await reaches_checkpoint("Tubs")
 for south in [true, false]:
  await settle(Vector3(22.4, 5, 23))
  var first := Vector2.DOWN if south else Vector2.UP
  var kicks: int = await climb_shaft([first, -first], Vector3(22.4, 0, 23), func(): return caught_or_above(17.0), "2 tub shaft", 10)
  var side := 26.1 if (kicks % 2 == 0) == south else 19.9
  await land(Vector3(22.4, 17, side), 17.0, "2 tubs climbed in %d kicks" % kicks, 3.0)
 # The tongue must slip off a tub.
 await settle(Vector3(22.4, 5, 23))
 tongue.Fire(Vector3(22.4, 9, 21), (Vector3(22.4, 9, 21) - mouth.global_position).normalized())
 check(not await attached(), "2 the tongue slips off a wet tub")
 # The shelf is a rest half way.
 await settle(Vector3(22.4, 5, 23))
 var n := 0
 press("jump")
 while n < 6 and player.global_position.y < 11.6:
  if not await to_wall([Vector2.DOWN, Vector2.UP][n % 2], "2 shelf", Vector3(20.8, 0, 23)):
   break
  await frames(2)
  await kick("2 shelf")
  n += 1
  for i in 12:
   await frames()
 await land(Vector3(18.9, 11, 23), 11.0, "2 the shelf is reachable half way")

# 3. Buoys, hoist, loft and star.
func part3() -> void:
 await settle(Vector3(20, 17, 20))
 await leap(Vector3(23.8, 0, 19.6), Vector3(28.4, 17, 19), "3 first buoy", 1.5)
 await leap(Vector3(29.5, 0, 18.2), Vector3(35, 18, 14.4), "3 second buoy", 1.5)
 await leap(Vector3(36.3, 0, 13.9), Vector3(42, 19, 11.6), "3 third buoy", 1.5)
 var hoist := func(): return on_ride("Shed/Hoist")
 await wait_until(func(): return hoist.call().y > 22.0, "3 hoist leaves")
 await wait_until(func(): return hoist.call().y < 19.05, "3 hoist comes back")
 await leap(Vector3(43.3, 0, 11.4), hoist, "3 onto the hoist", 3.5)
 await walk_to(Vector3(52, 0, 11))
 await wait_until(func(): return hoist.call().y > 26.95, "3 hoist reaches the loft")
 await walk_to(Vector3(56, 27, 5))
 check(absf(player.global_position.y - 27.0) < 0.2, "3 walks into the loft")
 await reaches_checkpoint("Loft")
 await walk_to(Vector3(58, 27, 3.6))
 await collected("Star", "3 the star")

# 4. The flume home, and the plank it shakes loose.
func part4() -> void:
 await settle(Vector3(54, 27, 5.5))
 var started := Engine.get_physics_frames()
 await walk_to(Vector3(8, 21.8, 5.5), 700)
 await walk_to(Vector3(6.5, 21.8, 8), 200)
 check(not node("Shortcut/LoosePlank").visible, "4 the plank is missing at first")
 stick(Vector2.DOWN)
 await wait_until(func(): return player.global_position.z > 57.0, "4 runs off the end of the flume", 700)
 await land(Vector3(6.5, 0, 62), 0.0, "4 drops to the start", 8.0)
 print("WHARF: flume took %.1f s" % ((Engine.get_physics_frames() - started) / 60.0))
 check(node("Shortcut/LoosePlank").visible, "4 the plank has fallen into place")
 await settle(Vector3(14.5, 0, 55))
 await walk_to(Vector3(14.5, 0, 27), 400)
 check(absf(player.global_position.y) < 0.1, "4 and bridges the missing boards")
 # The way back up to the tub shaft from the west deck.
 await settle(Vector3(9.1, 0, 23)) # From standing: with a run he clears the first step.
 await leap(Vector3(9.1, 0, 23), Vector3(11.6, 1.6, 23), "4 back step 1")
 await leap(Vector3(13.0, 0, 23), Vector3(15.2, 3.3, 23), "4 back step 2")
 await leap(Vector3(16.4, 0, 23), Vector3(19, 5, 23), "4 back step 3")

# 5. Shortcuts that must stay closed.
func part5() -> void:
 if node("Shortcut/LoosePlank").visible:
  node("Shortcut/LoosePlank").visible = false
  node("Shortcut/LoosePlank").use_collision = false
 await cannot_skip(Vector3(14.5, 0, 52), Vector3(14.5, -0.4, 30), "5 missing boards")
 await cannot_skip(Vector3(45, 0, 52), Vector3(45, 4.8, 34), "5 open water to the boat")
 for shot in [["red shed", Vector3(60, 0, 11), Vector3(60, 5, 8)], ["flume", Vector3(20, 17, 20), Vector3(15, 21.6, 5.5)]]:
  await settle(shot[1])
  tongue.Fire(shot[2], (shot[2] - mouth.global_position).normalized())
  check(not await attached(), "5 the tongue does not hold the %s" % shot[0])
 # From the highest things nearby, the underside of a buoy stays out of reach.
 for buoy in [[Vector3(31, 5, 21.5), Vector3(28.4, 16.1, 19)], [Vector3(35, 0, 13), Vector3(35, 17.1, 14.4)]]:
  await settle(buoy[0])
  press("jump")
  var nearest := INF
  for i in 40:
   await frames()
   nearest = minf(nearest, mouth.global_position.distance_to(buoy[1]))
  Input.action_release("jump")
  check(nearest > tongue.Range + 0.4, "5 a buoy can't be caught from below (%.1f m away)" % nearest)
 # Falling in the harbour.
 await settle(spot("Boat"))
 await frames(5)
 player.global_position = Vector3(45, 2, 44)
 await frames(90)
 check(player.global_position.distance_to(spot("Boat")) < 1.5, "5 the water returns him to the checkpoint")

func run() -> void:
 level = WHARF.instantiate()
 level.get_node("Robots").free()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 player.get_node("CameraPivot").rotation = Vector3.ZERO # W runs north.
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 await frames(10)
 var only := OS.get_cmdline_user_args()
 for part in range(1, 6):
  if only.is_empty() or only.has(str(part)):
   await call("part%d" % part)
 release_all()
 print("WHARF LEVEL VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failu