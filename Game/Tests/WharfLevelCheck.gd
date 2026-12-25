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
 await leap(Vector3(15.6, 0, 62.4), Vector3(18.6, 1.8, 60), "1 rope coil", 2.0)
 await leap(Vector3(20.2, 0, 59.4), Vector3(24, 3, 58.2), "1 first fish box")
 await leap(Vector3(29.8, 0, 58), Vector3(35, 3, 57.3), "1 second box, 3 m gap", 2.5)
 await leap(Vector3(40.8, 0, 58), Vector3(47, 3, 59), "1 third box, 4 m gap", 2.5)
 await leap(Vector3(52.8, 0, 57.8), Vector3(59, 4, 56.5), "1 low lobster pot, 4.5 m gap", 2.5)
 await settle(Vector3(58.4, 4, 56.5))
 if await shoot(Vector3(61.46, 7.65, 56.5), "1 pink tag"):
  await land(Vector3(63, 8, 56.5), 8.0, "1 tongue pull onto the high pot")
 await reaches_checkpoint("Pots")
 await walk_to(Vector3(65, 8, 54))
 await walk_to(Vector3(65, 7.6, 34.5))
 check(absf(player.global_position.y - 7.7) < 0.25, "1 the plank walks to the boat's rail")
 await walk_to(Vector3(65, 5.6, 30.5))
 check(absf(player.global_position.y - 5.6) < 0.25, "1 and he drops onto the deck")
 await reaches_checkpoint("Boat")

# 2. Boat to the top of the tubs.
func part2() -> void:
 await settle(spot("Boat"))
 await walk_to(Vector3(62, 5, 31.8))
 await walk_to(Vector3(48, 5, 31.6))
 await walk_to(Vector3(36, 5, 31))
 await walk_to(Vector3(32.6, 6, 28.5))
 await leap(Vector3(32.2, 0, 27.6), Vector3(30.9, 7.6, 27), "2 box at the stern", 1.0)
 await leap(Vector3(30.6, 0, 25.9), Vector3(23, 5, 23), "2 over the stern rail to the boxes", 2.5)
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
 await leap(Vector3(36.3, 0, 14.4), func(): return on_ride("Buoys/SwingBuoy", Vector3.ZERO, 0.9), "3 swinging buoy", 1.7)
 var hoist := func(): return on_ride("Shed/Hoist")
 await frames(420)
 check(absf(hoist.call().y - 19.0) < 0.05, "3 the hoist waits for him")
 await wait_until(func(): return at_start("Buoys/SwingBuoy"), "3 swinging buoy comes round")
 await leap(player.global_position + Vector3(0.9, 0, 0), hoist, "3 onto the hoist", 3.6)
 await wait_until(func(): return hoist.call().y > 26.95, "3 hoist reaches the loft")
 await frames(240)
 check(hoist.call().y > 26.95, "3 and stays until he steps off")
 await walk_to(Vector3(48.5, 27, 2))
 await walk_to(Vector3(48.5, 27, -1))
 check(absf(player.global_position.y - 27.0) < 0.2, "3 walks into the loft")
 await reaches_checkpoint("Loft")
 await walk_to(Vector3(48, 27, -9))
 await collected("Star", "3 the star")

# 4. The flume home, and the plank it shakes loose.
func part4() -> void:
 await settle(Vector3(47, 27, 0))
 var started := Engine.get_physics_frames()
 await walk_to(Vector3(45.6, 27, 2.6))
 await walk_to(Vector3(44.6, 27, 5.5))
 await walk_to(Vector3(8, 21.8, 5.5), 700)
 await walk_to(Vector3(6.5, 21.8, 8), 200)
 check(not node("Shortcut/LoosePlank").visible, "4 the plank is missing at first")
 await leap(Vector3(6.5, 0, 23.6), Vector3(6.5, 18.4, 32.5), "4 first gap", 3.0, flume_top(32.5))
 await leap(Vector3(6.5, 0, 37.6), Vector3(6.5, 16.2, 47.5), "4 second gap", 3.0, flume_top(47.5))
 stick(Vector2.DOWN)
 await wait_until(func(): return player.global_position.z > 57.0, "4 runs off the end of the flume", 700)
 await land(Vector3(6.5, 0, 62), 0.0, "4 drops to the start", 8.0)
 print("WHARF: flume took %.1f s" % ((Engine.get_physics_frames() - started) / 60.0))
 check(node("Shortcut/LoosePlank").visible, "4 the plank has fallen into place")
 await settle(Vector3(14.5, 0, 55))
 await walk_to(Vector3(14.5, 0, 27), 400)
 check(absf(player.global_position.y) < 0.1, "4 and bridges the missing boards")
 # The way back up to the tub shaft from the west deck.
 await settle(Vector3(9.1, 0, 23)) # The first step is so low that he may carry on to the second.
 await leap(Vector3(9.1, 0, 23), Vector3(15.2, 3.3, 23), "4 back steps 1 and 2")
 await leap(Vector3(16.4, 0, 23), Vector3(19, 5, 23), "4 back step 3")

func flume_top(z: float) -> float:
 return 21.8 - 6.8 * (z - 9.0) / 47.0

# 6. The hard way: the robot chain over the water.
func part6() -> void:
 await settle(Vector3(55, 0, 57))
 stick(Vector2.UP)
 await tick_to(func(): return player.global_position.z < 52.8)
 press("jump")
 var shots := 0
 var aim := 0
 var robots := node("Chain").get_children() # The developer moves these about; every one there must be usable.
 var count := robots.size()
 for frame in 400:
  await frames()
  while aim < count and (not is_instance_valid(robots[aim]) or robots[aim].IsDying):
   aim += 1
  steer(robots[aim].global_position if aim < count else Vector3(55, 5, 31.4))
  if aim < count and tongue.CanFire and player.velocity.y < 2.0 and mouth.global_position.distance_to(robots[aim].Center) < 6.4:
   tongue.Fire(robots[aim].Center, (robots[aim].Center - mouth.global_position).normalized())
   shots += 1
  if frame > 10 and player.is_on_floor():
   break
 release_all()
 await frames(5)
 check(count > 1 and aim == count and shots == count, "6 one zip after another, all %d robots (%d reached, %d shots)" % [count, aim, shots])
 check(player.is_on_floor() and player.global_position.y > 4.9 and player.global_position.z < 35.0, "6 the chain ends on the boat")

# 5. Shortcuts that must stay closed.
func part5() -> void:
 if node("Shortcut/LoosePlank").visible:
  node("Shortcut/LoosePlank").visible = false
  node("Shortcut/LoosePlank").use_collision = false
 await cannot_skip(Vector3(14.5, 0, 52), Vector3(14.5, -0.4, 30), "5 missing boards")
 await cannot_skip(Vector3(45, 0, 52), Vector3(45, 6.5, 34.8), "5 open water to the boat")
 await settle(Vector3(42, 27, 7.5))
 tongue.Fire(Vector3(37, 27.2, 7.4), (Vector3(37, 27.2, 7.4) - mouth.global_position).normalized())
 check(not await attached(), "5 the tongue does not hold the flume")
 # Dry wood holds the tongue. Only pale, wet things refuse it.
 for dry in [["shed wall", Vector3(42, 27, 6.5), Vector3(42, 28.5, 2.9)], ["loft's back wall", Vector3(46, 27, -6), Vector3(46, 29.5, -11)], ["wheelhouse", Vector3(49.5, 5.4, 27), Vector3(44, 8, 27)]]:
  await settle(dry[1])
  tongue.Fire(dry[2], (dry[2] - mouth.global_position).normalized())
  check(await attached(), "5 the tongue holds the %s" % dry[0])
 # The shed's wet legs, so he can't climb it from the ground.
 for x in [26.0, 42.5, 55.0]:
  await settle(Vector3(x, 0, 6))
  tongue.Fire(Vector3(x, 4, 2), (Vector3(x, 4, 2) - mouth.global_position).normalized())
  check(not await attached(), "5 the tongue slips off the shed's leg at x %d" % x)
 for buoy in [["buoy", Vector3(22, 17, 19), Vector3(27.2, 16.6, 19)], ["swinging buoy", Vector3(36, 18, 14.4), node("Buoys/SwingBuoy").global_position]]:
  await settle(buoy[1])
  tongue.Fire(buoy[2], (buoy[2] - mouth.global_position).normalized())
  check(not await attached(), "5 the tongue slips off the %s" % buoy[0])
 # Falling in the harbour.
 await settle(spot("Boat"))
 await frames(5)
 player.global_position = Vector3(45, 2, 44)
 await wait_until(func(): return not player.visible, "5 he splashes into the water", 90)
 await frames(70)
 check(player.global_position.distance_to(spot("Boat")) < 1.5 and player.visible, "5 the water returns him to the checkpoint")

func run() -> void:
 var only := Array(OS.get_cmdline_user_args())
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
 starts["Buoys/SwingBuoy"] = node("Buoys/SwingBuoy").position
 await frames(10)
 for part in range(1, 7):
  if only.is_empty() or only.has(str(part)):
   await call("part%d" % part)
 release_all()
 print("WHARF LEVEL VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
