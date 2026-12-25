extends "res://Tests/ChallengeCourseCheck.gd"

# The routes and skips of the six courses that Tools/build_retro_challenges.py writes. Run one while working on it:
#   Godot .NET --headless --path Game --script res://Tests/RetroChallenges.gd -- 3
# RetroChallengesACheck.gd (1 and 6), BCheck (2 and 4) and CCheck (3 and 5) let run_checks.py do them side by side.
# "at=Checkpoint", "route" and "trace" work as in ChallengeCourseCheck.gd.
const SCENES := ["Retro1_WhompsFortress", "Retro2_RiccoHarbor", "Retro3_ClickClockWood", "Retro4_PinnaPark",
 "Retro5_HillsideCave", "Retro6_TickTockClock"]

func scene_of(number: int) -> String:
 return SCENES[number - 1]

# ---------------------------------------------------------------- places on things that turn

func size_of(path: String) -> Vector3:
 var thing := node(path)
 if thing is CSGShape3D:
  return thing.size
 var shape: Shape3D = thing.get_node("DeckCollision").shape
 return Vector3(shape.height, shape.radius * 2.0, shape.radius) if shape is CylinderShape3D else shape.size

func room(path: String, way: Vector2) -> float:
 var thing := node(path)
 if thing.get("Axis") == Vector3.RIGHT: # A roller spins under him, but its top stays where it is.
  var from := player.global_position - thing.global_position
  return (size_of(path).z * 0.5 * signf(way.y) - from.z) / way.y if absf(way.y) > 0.01 else INF
 var away := thing.to_local(player.global_position)
 var along := thing.global_basis.inverse() * Vector3(way.x, 0, way.y)
 var half := size_of(path) * 0.5
 var best := INF
 for axis in [0, 2]:
  if absf(along[axis]) > 0.001:
   best = minf(best, (half[axis] * signf(along[axis]) - away[axis]) / along[axis])
 return best

# Degrees round its wheel, growing as it turns. A car at 90 is on top.
func angle_of(path: String) -> float:
 var car := node(path)
 var out: Vector3 = car.position - (starts[path] + car.Pivot)
 return fposmod(rad_to_deg(atan2(out.y, out.x if absf(car.Axis.z) > 0.5 else out.z)), 360.0)

func car_between(prefix: String, count: int, low: float, high: float) -> String:
 for i in count:
  if fposmod(angle_of(prefix + str(i + 1)) - low, 360.0) < high - low:
   return prefix + str(i + 1)
 return ""

# ---------------------------------------------------------------- moves

# Through a place without stopping there.
func run_to(target: Vector3, close := 0.8, limit := 400) -> void:
 for frame in limit:
  if broken or flat(target - player.global_position).length() < close:
   return
  stick(way_to(target))
  await frames()

# Holds his place on something that moves.
func stay(path: String, offset: Vector3, until: Callable, label: String, limit := 900) -> void:
 for frame in limit:
  if broken or until.call():
   break
  steer(top(path, offset))
  await frames()
  if frame == limit - 1:
   check(false, label + ": waited too long")
 if not broken:
  check(player.is_on_floor(), label)

# Until a ride has just reached one end of its travel.
func fresh(path: String, far := false) -> void:
 await wait_for(func(): return not dock(path, far), path)
 await wait_for(func(): return dock(path, far), path)

# Shoot the edge of something and climb on when he gets there.
func grab(path: String, spot_on: Callable, label := "") -> void:
 if broken or not await shoot(spot_on.call(), label if label else path):
  return
 await land(func(): return top(path), NAN, "climbs onto " + (label if label else path), reach_of(path) + 0.5)

# Jump on the spot and shoot near the top of it.
func hop_shot(wait := 14) -> void:
 if not broken:
  press("jump")
  await frames(wait)

# Shoot a plate that faces any way, slide on it and kick off.
func bounce_off(path: String, normal: Vector3, offset := Vector3.ZERO) -> void:
 if broken:
  return
 stick(Vector2.ZERO)
 var thing := node(path)
 var thick := absf((thing.global_basis.inverse() * normal).dot(size_of(path)))
 if not await shoot(thing.global_position + normal * (thick * 0.5 + 0.02) + offset, path):
  return
 for frame in 80:
  if player.IsWallSliding:
   break
  await frames()
 if not check(player.IsWallSliding, path + ": slides on the wall"):
  return
 await frames(5)
 if await kick(path):
  await frames(8)

func off_floor(label: String, low: float) -> void:
 if not broken:
  check(player.is_on_floor() and player.global_position.y > low, label)

# ---------------------------------------------------------------- skips

# From his mouth to the nearest point of a block.
func gap_from(path: String) -> float:
 var thing := node(path)
 var at := thing.to_local(mouth.global_position)
 var half := size_of(path) * 0.5
 return at.distance_to(at.clamp(-half, half))

# Leaps from an edge and keeps steering for a place until he is well below it. He must never get within a tongue's
# length of it, wherever he would have fired.
# On a narrow beam there is no room to run up that way, so there he starts at full speed.
func no_way(edge: Vector3, path: String, label: String, narrow := false) -> void:
 var goal := node(path).global_position
 var way := flat(goal - edge).normalized()
 var closest := INF
 for style in ["long jump", "jump and dash"]:
  await settle(edge - Vector3(way.x, 0, way.y) * (0.2 if narrow else (1.0 if style == "long jump" else 3.0)))
  if narrow:
   player.velocity = Vector3(way.x, 0, way.y) * 10.0
  stick(way)
  if style == "long jump":
   Input.action_press("crouch")
   await frames(2)
  else:
   await wait_until(func(): return flat(edge - player.global_position).dot(way) < 0.25, label, 60)
  press("jump")
  for frame in 150:
   await frames()
   closest = minf(closest, gap_from(path))
   if style == "jump and dash" and frame == 20:
    Input.action_press("air_dash")
   if frame > 5 and (player.is_on_floor() or player.global_position.y < minf(goal.y, edge.y) - 8.0):
    break
  release_all()
 check(closest > tongue.Range, "%s: out of reach (%.1f m at best)" % [label, closest])

# The same for something overhead: a jump on the spot.
func too_high(from: Vector3, path: String, label: String) -> void:
 await settle(from)
 press("jump")
 var closest := INF
 for frame in 50:
  await frames()
  closest = minf(closest, gap_from(path))
 release_all()
 check(closest > tongue.Range, "%s: too high (%.1f m at best)" % [label, closest])

func slips(path: String, from: Vector3) -> void:
 await settle(from)
 var thing := node(path)
 var half := size_of(path) * 0.5
 var target := thing.to_global(thing.to_local(mouth.global_position).clamp(-half, half))
 tongue.Fire(target, (target - mouth.global_position).normalized())
 check(gap_from(path) < tongue.Range and not await attached(), "the tongue slips off " + path)

# ---------------------------------------------------------------- 1. Whomp's Fortress

func route1() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(11, 0, -9.5))
   await fresh("B1/Shove")
   await run_to(Vector3(11, 0, -20))
   await run_to(Vector3(11, 3, -33))
   await pass_checkpoint("Shoves"),
  "Shoves": func():
   await go(Vector3(7.7, 3, -39))
   await fresh("B2/Shove1")
   await run_to(Vector3(2.4, 3, -39))
   await go(Vector3(2.2, 3, -39))
   await wait_for(func(): return dock("B2/Shove2", true), "second")
   await go(Vector3(-3.25, 3, -39))
   await wait_for(func(): return dock("B2/Shove3"), "third")
   await run_to(Vector3(-9, 3, -39))
   await pass_checkpoint("Stamp"),
  "Stamp": func():
   var robot: Node3D = live("Stampers1")[0]
   await go(Vector3(-11.8, 3, -36))
   await wait_for(func(): return robot.Mood in [1, 2], "he starts")
   await dodge_wave("B3/Landing", "Stampers1", Vector3(-0.8, 0, -4))
   await run_to(Vector3(-13.2, 3, -32), 0.6)
   await run_to(Vector3(-13.2, 3, -28), 0.6)
   await run_to(Vector3(-11, 6.6, -19))
   await pass_checkpoint("Steps"),
  "Steps": func():
   await go(Vector3(-9, 6.6, -17.4))
   await fresh("B4/Step1")
   await wait_for(func(): return node("B4/Step1").position.z > starts["B4/Step1"].z + 3.6, "steps")
   await hop("B3/Corner", "B4/Step1")
   await hop("B4/Step1", "B4/Step2")
   await hop("B4/Step2", "B4/Step3")
   await hop("B4/Step3", "B4/Corner")
   await pass_checkpoint("Top"),
  "Top": func():
   await go(Vector3(11.2, 0, -20.6))
   await fresh("B5/Shove1")
   await run_to(Vector3(11.2, 0, -27.0))
   await go(Vector3(11.2, 0, -27.7))
   await wait_for(func(): return dock("B5/Shove2", true), "second")
   await run_to(Vector3(11.2, 0, -37))
   await go(top("B5/Corner", Vector3(-1, 0, 0)))
   await hop("B5/Corner", "B5/Step1")
   await hop("B5/Step1", "B5/Step2")
   await hop("B5/Step2", "Goal/Deck", Vector3(0, 0, -6)),
 }

func skips1() -> void:
 await fall_from("Shoves", Vector3(0, 2, -45), "off the ledge")
 # The blocks do push.
 await settle(Vector3(5, 3, -39.5))
 await wait_until(func(): return player.global_position.y < 1.0, "a block shoves him off", 400)
 await settle(top("B1/Yard", Vector3(-8, 0, -9)))
 await slips("B3/Corner", player.global_position)
 await wait_until(func(): return dock("B4/Step1", true), "steps")
 await slips("B4/Step1", Vector3(-4.6, -1.4, -15))
 await settle(Vector3(-4, -1.4, -14.5))
 press("jump")
 await land(func(): return Vector3(-4, 0, -11.5), NAN, "climbs out of the moat")
 await settle(top("B4/Corner"))
 await slips("Goal/Deck", player.global_position)
 # Nor can he get up there on his legs: highest is a side somersault into a grab, 5.4 m.
 for pair in [["B1/Yard", "B3/Corner"], ["B1/Moat", "B4/Step1"], ["B3/Corner", "B4/Corner"], ["B4/Corner", "Goal/Deck"]]:
  var up := top(pair[1]).y - top(pair[0]).y
  var across := 0.0 if up > 5.4 else flat(top(pair[1]) - top(pair[0])).length() - flat(size_of(pair[1])).x * 0.5 - flat(size_of(pair[0])).x * 0.5
  check(up > 5.4 or across > 10.4, "%s to %s: too far for his legs (%.1f m up, %.1f across)" % [pair[0], pair[1], up, across])

# ---------------------------------------------------------------- 2. Ricco Harbor

func route2() -> Dictionary:
 return {
  "Start": func():
   await hop("B1/Quay", "B1/Raft", Vector3(-3, 0, 8))
   await go(Vector3(-1, 0, -10.6))
   await grab("B1/Crate1", func(): return Vector3(-1, 4.8, -13.97))
   await go(top("B1/Crate1", Vector3(1.2, 0, -1.2)))
   await grab("B1/Crate2", func(): return Vector3(3.6, 10.2, -18.97))
   await go(top("B1/Crate2", Vector3(1.2, 0, -1)))
   await grab("B1/Cab", func(): return Vector3(9.48, 14.7, -24))
   await pass_checkpoint("Beams"),
  "Beams": func():
   await go(Vector3(15, 0, -25.4))
   await hop("B1/Cab", "B2/Beam1", Vector3(-4, 0, 0))
   await hop("B2/Beam1", "B2/Beam2", Vector3(-3.5, 0, 0))
   await hop("B2/Beam2", "B2/Hook", Vector3(-3, 0, 0))
   await pass_checkpoint("Hook"),
  "Hook": func():
   await go(Vector3(54.2, 0, -25))
   await wait_for(func(): return node("B3/Crate").global_position.x < 59.0, "crate")
   await hop("B2/Hook", "B3/Crate")
   await stay("B3/Crate", Vector3(0.4, 0, 0), func(): return node("B3/Crate").global_position.x > 67.6, "rides the crate")
   await hop("B3/Crate", "B3/Pier", Vector3(0, 0, 4))
   await pass_checkpoint("Throw"),
  "Throw": func():
   await hop("B3/Pier", "B4/Pier", Vector3(0, 0, 3))
   await go(Vector3(75.5, 0, -47.2))
   await wait_for(func(): return node("B4/Crate").global_position.z > -52.0, "crate")
   await hop("B4/Pier", "B4/Crate")
   await stay("B4/Crate", Vector3(0, 0, -0.6), func(): return node("B4/Crate").global_position.z < -60.8, "rides the second")
   await hop_shot()
   await grab("B4/Stack", func(): return Vector3(player.global_position.x, 21.1, -68.77))
   await pass_checkpoint("Crane"),
  "Crane": func():
   await go(top("B4/Stack", Vector3(-3, 0, 0)))
   await hop("B4/Stack", "B5/Jib1", Vector3(3, 0, 0))
   await hop("B5/Jib1", "B5/Jib2", Vector3(3, 0, 0))
   await run_to(Vector3(51.3, 0, -72.8), 0.4)
   press("jump")
   await arrive("B5/Jib2", Vector3(-3.4, 0, 0), "over the pulley")
   await hop("B5/Jib2", "B5/Jib3", Vector3(3, 0, 0))
   await hop("B5/Jib3", "Goal/Deck"),
 }

func skips2() -> void:
 await no_way(top("B1/Quay", Vector3(5.7, 0, -4.7)), "Goal/Deck", "quay to the lantern")
 await no_way(top("B1/Raft", Vector3(9, 0, -10.2)), "Goal/Deck", "raft to the lantern")
 await no_way(top("B1/Raft", Vector3(9.2, 0, 0)), "B3/Barge", "raft to the barge")
 await no_way(top("B1/Cab", Vector3(3, 0, -2.7)), "Goal/Deck", "dive from the cab")
 await no_way(top("B2/Beam1", Vector3(0, 0, -0.4)), "Goal/Deck", "dive from the first beam", true)
 await no_way(top("B2/Beam2", Vector3(-4, 0, -0.4)), "Goal/Deck", "dive from the second beam", true)
 await no_way(top("B2/Hook", Vector3(-4, 0, -2.7)), "Goal/Deck", "dive from the hook deck")
 await no_way(top("B4/Pier", Vector3(0, 0, -5)), "B4/Stack", "pier to the last crate")
 await no_way(top("B4/Stack", Vector3(-3.7, 0, 0)), "Goal/Deck", "dive from the last crate")
 await too_high(Vector3(9, -0.8, -21), "B1/Cab", "raft to the cab")
 await too_high(Vector3(46, -0.8, -21.5), "B2/Hook", "barge to the hook deck")
 # He falls off the crate, lands on the barge and rides back up.
 await settle(Vector3(63.5, 12, -28))
 await wait_until(func(): return player.is_on_floor(), "lands on the barge", 200)
 check(player.Health == player.MaxHealth, "a fall to the barge costs nothing")
 var since := Engine.get_physics_frames()
 await go(top("B3/Lift", Vector3(1.0, 0, 0)))
 await wait_until(func(): return dock("B3/Lift", true), "lift")
 await run_to(top("B2/Hook", Vector3(0, 0, 1)))
 check(player.global_position.y > 14.9, "the lift takes him back in %.1f s" % ((Engine.get_physics_frames() - since) / 60.0))

# ---------------------------------------------------------------- 3. Click Clock Wood

func inward(theta: float) -> Vector3:
 return Vector3(-sin(deg_to_rad(theta)), 0, -cos(deg_to_rad(theta)))

func round_trunk(path: String) -> float: # 0 south, 90 east.
 var at := node(path).global_position
 return fposmod(rad_to_deg(atan2(at.x, at.z + 18.0)), 360.0)

func route3() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(4.5, 0, -8.6))
   await hop("B1/StartDeck", "B1/Shelf1")
   await hop("B1/Shelf1", "B1/Shelf2")
   await hop("B1/Shelf2", "B1/Shelf3")
   await go(top("B1/Shelf3"))
   await wait_for(func(): return round_trunk("B2/Leaf") < 143.0, "leaf")
   await hop("B1/Shelf3", "B2/Leaf")
   await stay("B2/Leaf", Vector3.ZERO, func(): return round_trunk("B2/Leaf") > 151.0, "rides the leaf")
   await hop("B2/Leaf", "B2/Nest")
   await pass_checkpoint("Hollow"),
  "Hollow": func():
   await run_to(Vector3(0, 0, -26.5))
   await run_to(Vector3(0, 0, -11))
   await pass_checkpoint("Trees"),
  "Trees": func():
   await go(Vector3(-3.4, 0, -6.4))
   await hop_shot(8)
   await bounce_off("B3/Pink1", inward(-34))
   await arrive("B3/Shelf1")
   await hop("B3/Shelf1", "B3/Shelf2")
   await go(top("B3/Shelf2") - inward(-61) * 1.8)
   await hop_shot()
   await bounce_off("B3/Pink2", inward(-85))
   await arrive("B3/West")
   await pass_checkpoint("Leaves"),
  "Leaves": func():
   await hop("B3/West", "B4/Step")
   await go(top("B4/Step") - inward(-114) * 1.6)
   var leaf := ""
   for frame in 600:
    leaf = ""
    for i in 4:
     if absf(angle_difference(deg_to_rad(round_trunk("B4/Leaf%d" % (i + 1))), deg_to_rad(251.0))) < 0.06:
      leaf = "B4/Leaf%d" % (i + 1)
    if leaf:
     break
    await frames()
   await hop("B4/Step", leaf)
   await stay(leaf, Vector3.ZERO, func(): return round_trunk(leaf) < 187.5, "rides past the back")
   press("jump")
   await frames(3)
   await arrive(leaf, Vector3.ZERO, "hops the branch")
   await stay(leaf, Vector3.ZERO, func(): return round_trunk(leaf) < 105.0, "rides on")
   await hop(leaf, "B5/East")
   await hop("B5/East", "B5/Step")
   await go(top("B5/Step"))
   press("jump")
   await arrive("Goal/Deck", Vector3(2, 0, 0)),
 }

func skips3() -> void:
 for from in [Vector3(0, 0, -4.4), Vector3(4.6, 0, -5.4)]:
  await too_high(from, "B3/Porch", "start to the porch")
 await too_high(top("B1/Shelf1", Vector3(-0.6, 0, 1.4)), "B3/Porch", "first shelf to the porch")
 var rise: float = node("B4/Leaf1").global_position.y - 0.25 - (top("B3/Porch").y + 2.1 + 1.3)
 check(rise > tongue.Range, "porch to a leaf: too high (%.1f m at best)" % rise)
 await no_way(top("B1/StartDeck", Vector3(-5.7, 0, 4)), "B2/Nest", "straight to the nest")
 await no_way(top("B1/Shelf2", Vector3(2, 0, -1)), "B2/Nest", "second shelf to the nest")
 await slips("B3/Shelf1", Vector3(-3, 13.5, -6))
 await slips("B3/West", top("B3/Shelf2"))
 await fall_from("Trees", Vector3(-17, 14, -14), "off the neighbour")
 await fall_from("Leaves", Vector3(-15, 25, -28), "off a leaf")
 # A miss on the first tree lands on the start deck and costs only the climb.
 await settle(Vector3(-5, 16, -3))
 await wait_until(func(): return player.is_on_floor(), "lands at the start", 200)
 check(player.Health == player.MaxHealth, "a fall to the start deck costs nothing")

# ---------------------------------------------------------------- 4. Pinna Park

func route4() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(0, 0, -12.2))
   var car := [""]
   await wait_for(func():
    car[0] = car_between("B1/Car", 5, 252, 260)
    return car[0] != "", "car")
   await hop("B1/StartDeck", car[0])
   await stay(car[0], Vector3.ZERO, func(): return angle_of(car[0]) > 72 and angle_of(car[0]) < 90, "rides to the top")
   await hop(car[0], "B1/Exit", Vector3(0, 0, 3.5))
   await pass_checkpoint("Coaster"),
  "Coaster": func():
   await run_to(Vector3(0, 0, -30))
   await over_cart("B2/Cart1", "B2/Track1")
   await hop("B2/Track1", "B2/Track2", Vector3(-1.6, 0, 9))
   await go(Vector3(-1.7, 0, -68.6))
   await fresh("B2/Cart3")
   await run_to(Vector3(-1.7, 0, -75.5))
   await run_to(Vector3(1.8, 0, -81), 1.0)
   await hop("B2/Track2", "B2/Rest", Vector3(0, 0, 2))
   await pass_checkpoint("Wheels"),
  "Wheels": func():
   await go(Vector3(-4.4, 0, -97))
   var car := [""]
   await wait_for(func():
    car[0] = car_between("B3/Low", 6, 308, 316)
    return car[0] != "", "low car")
   await grab(car[0], func(): return node(car[0]).global_position + Vector3(1.72, 0.1, 0))
   await stay(car[0], Vector3.ZERO, func(): return angle_of(car[0]) > 118 and angle_of(car[0]) < 200, "rides over the top")
   var next := car_between("B3/High", 6, 330, 380)
   await hop(car[0], next)
   await stay(next, Vector3.ZERO, func(): return angle_of(next) > 118 and angle_of(next) < 200, "rides over the second")
   await hop(next, "B3/Rest", Vector3(3, 0, 0))
   await pass_checkpoint("Runaway"),
  "Runaway": func():
   await go(Vector3(-56, 0, -101.4))
   var car := [""]
   await wait_for(func():
    car[0] = car_between("B4/Fast", 4, 303, 314)
    return car[0] != "", "fast car")
   await grab(car[0], func(): return node(car[0]).global_position + Vector3(0, 0.1, 1.82))
   await stay(car[0], Vector3(0, 0, 0.8), func(): return angle_of(car[0]) > 84 and angle_of(car[0]) < 180, "rides it up")
   await hop(car[0], "Goal/Deck", Vector3(0, 0, 3)),
 }

# Run at a low cart and jump it as it comes.
func over_cart(cart: String, track: String) -> void:
 for frame in 300:
  if broken:
   return
  var gap := player.global_position.z - node(cart).global_position.z
  if gap < 4.0 + slide(cart, 2) * 0.25:
   break
  stick(Vector2.UP)
  await frames()
 press("jump")
 await frames(6)
 for frame in 90:
  stick(Vector2.UP)
  await frames()
  if player.is_on_floor():
   break
 check(player.is_on_floor() and player.global_position.z < node(cart).global_position.z and player.global_position.y < top(track).y + 0.3, "jumps the cart")

func skips4() -> void:
 await too_high(Vector3(3, 0, -12.6), "B1/Exit", "start to the first exit")
 await too_high(Vector3(4, -1.2, -16.5), "B1/Exit", "floor to the first exit")
 await no_way(top("B1/Exit", Vector3(-3, 0, -5)), "B2/Track2", "over the first track")
 await no_way(top("B2/Rest", Vector3(-4.7, 0, 0)), "B3/Rest", "past the wheels")
 await no_way(top("B3/Rest", Vector3(0, 0, -4.7)), "Goal/Deck", "past the runaway")
 await fall_from("Wheels", Vector3(-19, 9, -100), "off the wheels")
 await fall_from("Runaway", Vector3(-56, 28, -106), "off the runaway")
 # From the same car standing still, the lantern is out of reach.
 await wait_until(func(): return car_between("B4/Fast", 4, 89, 92) != "", "a car on top")
 var car := car_between("B4/Fast", 4, 88, 93)
 for i in 4:
  node("B4/Fast%d" % (i + 1)).process_mode = Node.PROCESS_MODE_DISABLED
 var lip := top(car, Vector3(0, 0, -1.7))
 for style in ["long jump", "jump and dash"]:
  await settle(lip + Vector3(0, 0, 3.0))
  stick(Vector2.UP)
  if style == "long jump":
   Input.action_press("crouch")
   await frames(2)
  await wait_until(func(): return player.global_position.z < lip.z + 0.3, style, 60)
  press("jump")
  var held := false
  for frame in 100:
   if frame == 20 and style != "long jump":
    Input.action_press("air_dash")
   await frames()
   held = held or int(player.get("GameplayState")) == HANG or (frame > 5 and player.is_on_floor())
   if held or player.global_position.y < 38.0:
    break
  release_all()
  check(not held, "a %s off the stopped wheel falls short" % style)

# ---------------------------------------------------------------- 5. Hillside Cave

# The arms of a bar or a cross, as directions in its own space.
func arms_of(path: String) -> Array:
 return [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD] if node(path).has_node("DeckCollisionCross") else [Vector3.RIGHT, Vector3.LEFT]

# Degrees an arm still has to turn before it points along a direction. Negative once it is past.
func turn_left(path: String, arm: Vector3, way: Vector3) -> float:
 return rad_to_deg((node(path).global_basis * arm).signed_angle_to(way, Vector3.UP)) * signf(node(path).SecondsPerTurn)

func arm_at(path: String, way: Vector3, low: float, high: float) -> Vector3:
 for arm in arms_of(path):
  var left := turn_left(path, arm, way)
  if left > low and left < high:
   return arm
 return Vector3.ZERO

func tip(path: String, arm: Vector3, out: float) -> Vector3:
 return top(path) + node(path).global_basis * arm * out

# Jump to an arm as it comes round to him, from firm ground or from the arm he stands on, then ride toward its far side.
func to_arm(from: String, to: String, lead: float, out: float) -> void:
 await wait_for(func(): return arm_at(to, Vector3.BACK, lead - 6.0, lead + 6.0) != Vector3.ZERO, to, 700)
 if broken:
  return
 var arm := arm_at(to, Vector3.BACK, lead - 8.0, lead + 8.0)
 await hop_off(from, func(): return tip(to, arm, out), "%s to %s" % [from, to])

func hop_off(from: String, target: Callable, label: String, reach := 2.0) -> void:
 for frame in 100:
  if room(from, way_to(target.call())) < 0.45:
   break
  stick(way_to(target.call()))
  await frames()
 press("jump")
 await land(target, NAN, label, reach)

# Out to the end of an arm that is on its way to pointing onward.
func ride_arm(path: String, out: float, until: float) -> void:
 var arm := Vector3.ZERO
 for frame in 90: # By way of the middle.
  if broken or flat(top(path) - player.global_position).length() < 0.7:
   break
  steer(top(path))
  await frames()
 for frame in 500:
  if broken:
   return
  if arm == Vector3.ZERO:
   steer(top(path))
   arm = arm_at(path, Vector3.FORWARD, until + 28.0, until + 75.0)
  else:
   steer(tip(path, arm, out))
   if turn_left(path, arm, Vector3.FORWARD) < until:
    break
  await frames()
 check(player.is_on_floor(), "rides an arm of " + path)

func route5() -> Dictionary:
 return {
  "Start": func():
   var from := "B1/StartDeck"
   for i in 5:
    await hop(from, "B1/Plank%d" % (i + 1), Vector3(0, 0, 1.2) if i in [1, 3] else Vector3.ZERO, 0.4 if i in [0, 2, 4] else 0.3)
    from = "B1/Plank%d" % (i + 1)
   await hop(from, "B1/Rest", Vector3(0, 0, 2.5))
   from = "B1/Rest"
   for i in 3:
    await hop(from, "B2/Roller%d" % (i + 1), Vector3.ZERO, 0.35)
    from = "B2/Roller%d" % (i + 1)
   await hop(from, "B2/Rest", Vector3(0, 0, 3), 0.35)
   await pass_checkpoint("Ropes"),
  "Ropes": func():
   for i in 3:
    var bar := "B3/Bar%d" % (i + 1)
    var z := node(bar).global_position.z
    await go(Vector3(0, 0, z + 5.9))
    await wait_for(func(): return clear_of(bar) > 0.0 and was_near, bar)
    await run_to(Vector3(0, 0, z - 3.5))
   await run_to(Vector3(0, 0, -115))
   await go(top("B3/Rest"))
   await go(top("B3/Rest", Vector3(0, 0, -2)))
   await to_arm("B3/Rest", "B4/Cross1", 30.0, 3.4)
   await ride_arm("B4/Cross1", 3.7, 26.0)
   await to_arm("B4/Cross1", "B4/Cross2", 26.0, 3.4)
   await ride_arm("B4/Cross2", 3.9, 14.0)
   await hop_off("B4/Cross2", func(): return top("B4/Rest", Vector3(0, 0, 3)), "off the crosses", 5.0)
   await pass_checkpoint("Plates"),
  "Plates": func():
   await go(top("B4/Rest", Vector3(0.4, 0, -4.5)))
   await hop_shot()
   await bounce_off("B5/Pink1", Vector3.LEFT)
   await drift(Vector3(-2, 0, -171), 4.0)
   await bounce_off("B5/Pink2", Vector3.RIGHT)
   await drift(Vector3(2, 0, -177.5), 4.0)
   await bounce_off("B5/Pink3", Vector3.LEFT)
   await arrive("B5/Rest", Vector3(0, 0, 2))
   await pass_checkpoint("Last"),
  "Last": func():
   await go(top("B5/Rest", Vector3(0, 0, -4)))
   await to_arm("B5/Rest", "B6/Plank", 45.0, 4.2)
   await ride_arm("B6/Plank", 4.6, 16.0)
   await hop_off("B6/Plank", func(): return top("B6/Roller"), "plank to roller", 2.6)
   await hop("B6/Roller", "Goal/Deck", Vector3(0, 0, 3), 0.35),
 }

var was_near := false
# Seconds since the bar's end swung off the bridge, or 0 while it is over it.
func clear_of(bar: String) -> float:
 var arm := node(bar).global_basis.x * Vector3(1, 0, 1)
 var side := signf(-node(bar).global_position.x)
 var lean := absf(arm.x)
 var over := lean > cos(deg_to_rad(42.0)) # An end is over the bridge, or about to be.
 if over:
  was_near = true
  return 0.0
 return 1.0 + 0.0 * side

func skips5() -> void:
 await no_way(top("B1/Rest", Vector3(0, 0, -4)), "B2/Rest", "over the rollers")
 await no_way(top("B2/Rest", Vector3(3.5, 0, -4.5)), "B3/Rest", "past the bridge")
 await no_way(top("B3/Rest", Vector3(0, 0, -2.7)), "B4/Rest", "over the crosses")
 await no_way(top("B4/Rest", Vector3(0, 0, -4.7)), "B5/Rest", "past the plates")
 await no_way(top("B5/Rest", Vector3(0, 0, -4.7)), "Goal/Deck", "over the last two")
 await no_way(top("B4/Rest", Vector3(-3, 0, -4.7)), "B5/Pink3", "straight to the last plate")
 await fall_from("Plates", Vector3(0, 5, -168), "between the plates")
 # The bars do hit: standing on the bridge is not safe.
 await settle(Vector3(1.2, 4.5, -88))
 await wait_until(func(): return player.global_position.y < 4.0, "a bar knocks him off", 500)

# ---------------------------------------------------------------- 6. Tick Tock Clock

# The angle between a hand and a direction, whichever end is nearer.
func hand_off(path: String, way: Vector3) -> float:
 var along := node(path).global_basis.x
 if node(path).has_node("DeckCollisionCross") and absf(along.dot(way.normalized())) < 0.7:
  along = node(path).global_basis.z
 return rad_to_deg(acos(clampf(absf(along.dot(way.normalized())), 0.0, 1.0)))

var _hands := {}
# It is on its way to pointing there and will rest in a moment.
func coming(path: String, way: Vector3) -> bool:
 var off := hand_off(path, way)
 var nearer: bool = off < _hands.get(path, 0.0)
 _hands[path] = off
 return nearer and off < 20.0 and off > 5.0

func level_now(path: String) -> bool:
 return absf(node(path).global_basis.y.y) > 0.999

func onto_flip(from: String, flip: String) -> void:
 await wait_for(func(): return not level_now(flip), flip)
 await wait_for(func(): return level_now(flip), flip)
 await hop(from, flip)

func shoot_weight(path: String, low: float, high: float) -> void:
 await wait_for(func(): return node(path).global_position.y > low and node(path).global_position.y < high, path)
 await hop_shot(10)
 await bounce_off(path, Vector3.RIGHT)

func route6() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(-8, 0, -4))
   press("jump")
   await arrive("B1/Shelf1")
   await go(top("B1/Shelf1", Vector3(0.6, 0, -2.2)))
   await wait_for(func(): return coming("B1/Hand", Vector3(-8, 0, 3.4)), "hand")
   await hop("B1/Shelf1", "B1/Hand", Vector3(-6.5, 0, 2.5))
   await stay("B1/Hand", Vector3.ZERO, func(): return coming("B1/Hand", Vector3.RIGHT), "waits on the hand")
   await run_to(Vector3(7.0, 0, -13))
   await hop("B1/Hand", "B1/Shelf2", Vector3(0, 0, 3))
   await go(Vector3(9.5, 0, -20.5))
   await wait_for(func(): return node("B1/Bob").global_position.x > 3.6, "pendulum")
   await hop("B1/Shelf2", "B1/Bob")
   await stay("B1/Bob", Vector3.ZERO, func(): return node("B1/Bob").global_position.x < -3.6, "rides the pendulum")
   await hop("B1/Bob", "B1/Shelf3")
   await go(top("B1/Shelf3", Vector3(0, 0, 1.6)))
   await onto_flip("B1/Shelf3", "B1/Flip1")
   await onto_flip("B1/Flip1", "B1/Flip2")
   await hop("B1/Flip2", "B1/Floor2", Vector3(-7, 0, 5))
   await pass_checkpoint("Weights"),
  "Weights": func():
   await go(Vector3(-4.6, 0, -7.7))
   await shoot_weight("B2/Weight", 17.0, 18.6)
   await arrive("B2/Shelf1")
   await go(top("B2/Shelf1", Vector3(1, 0, -1.6)))
   await wait_for(func(): return coming("B2/Hand", Vector3.BACK), "hand")
   await hop("B2/Shelf1", "B2/Hand", Vector3(0, 0, 6.4))
   await go(Vector3(0, 0, -15.6))
   await stay("B2/Hand", Vector3.ZERO, func(): return coming("B2/Hand", Vector3.FORWARD), "waits on the second hand")
   await run_to(Vector3(-0.3, 0, -21.4))
   await hop("B2/Hand", "B2/Shelf2", Vector3(2.4, 0, 0))
   await go(top("B2/Shelf2", Vector3(-3.6, 0, 0)))
   await onto_flip("B2/Shelf2", "B2/Flip1")
   await onto_flip("B2/Flip1", "B2/Flip2")
   await hop("B2/Flip2", "B2/Floor3", Vector3(-7, 0, -2))
   await pass_checkpoint("Last"),
  "Last": func():
   await go(Vector3(-5.2, 0, -8))
   await fresh("B3/Weight")
   await shoot_weight("B3/Weight", 30.9, 32.0)
   await arrive("B3/Drawer")
   await stay("B3/Drawer", Vector3(1, 0, 0), func(): return dock("B3/Drawer"), "rides the drawer")
   await hop("B3/Drawer", "B3/Shelf1", Vector3(0, 0, 3))
   await go(Vector3(9.2, 0, -18))
   await wait_for(func(): return node("B3/Bob").global_position.x > 5.2, "pendulum")
   await hop("B3/Shelf1", "B3/Bob")
   await stay("B3/Bob", Vector3.ZERO, func(): return node("B3/Bob").global_position.x < 1.0, "rides the pendulum")
   await hop("B3/Bob", "B3/Shelf2")
   await go(Vector3(-4.4, 0, -16.8))
   await shoot_weight("B4/Weight", 38.4, 40.6)
   await arrive("Goal/Deck", Vector3(-3, 0, 0)),
 }

func skips6() -> void:
 await too_high(Vector3(-6, 0, -12), "B1/Floor2", "ground to the second floor")
 await too_high(Vector3(-9, 0, -3), "B2/Weight", "ground to the weight")
 await too_high(Vector3(-5, 13, -10), "B2/Floor3", "second floor to the third")
 await too_high(Vector3(-5, 13, -9), "B3/Weight", "second floor to the last weights")
 await too_high(Vector3(-5.5, 27, -12), "Goal/Deck", "third floor to the lantern")
 await too_high(Vector3(-5.5, 27, -12), "B4/Weight", "third floor to the last weight")
 await wait_until(func(): return level_now("B1/Flip1"), "flat")
 await slips("B1/Flip1", Vector3(-9.6, 0, -11.5))
 await slips("B1/Bob", Vector3(0, 0, -17))
 await slips("B2/Hand", Vector3(0, 13, -12))
 await slips("B3/Drawer", Vector3(-1, 27, -8))
 await slips("B3/Bob", Vector3(3, 27, -15.5))
 await slips("B2/Floor3", Vector3(-7, 21.4, -24.5))
 # Falling down the open side lands on a floor.
 await settle(Vector3(-9, 20, -10))
 await wait_until(func(): return player.is_on_floor(), "lands on a floor", 300)
 check(player.Health == player.MaxHealth, "a fall inside the clock costs nothing")
