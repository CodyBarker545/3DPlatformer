extends "res://Tests/RetroChallenges.gd"

# Drives the real frog through every area of the big playground: the main route from its first pad to its squeezebox and
# home, then the shortcuts that must stay closed. Run one while working on it:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/BigPlayground.gd -- Swings
# "at=Checkpoint" starts there, "route" leaves out the skips, "skips" does only them, "trace" prints him every tick.
# BigPlaygroundCheck.gd and BigPlaygroundBCheck.gd each do half, so run_checks.py can run them side by side.
# Places come from the scene that Tools/build_big_playground.py writes. at(area, x, y, z) is a place in that area's frame.
const SCENE := "res://Scenes/Levels/BigPlayground.tscn"
const AREAS := ["Yard", "Stones", "Swings", "Works", "Climb", "Robots", "West", "East", "South", "Meeting"]

var area := ""
var release := 0.0 # "release=25" lets go of every ring that early, to see how much room there is.

func mine() -> Array:
 return AREAS

func check(ok: bool, label: String) -> bool:
 if broken:
  return false
 broken = routing and not ok
 checks += 1
 print("BIG PLAYGROUND: ", "PASS " if ok else "FAIL ", area, ": ", label, " position=", player.global_position.snappedf(0.01))
 if not ok:
  failures.append(area + ": " + label)
  push_error("BIG PLAYGROUND %s: %s (state=%s velocity=%s)" % [area, label, player.get("GameplayState"), player.velocity])
 return ok

# ---------------------------------------------------------------- places

func at(frame: String, x: float, y: float, z: float) -> Vector3:
 return node(frame).global_transform * Vector3(x, y, z)

func along(frame: String, x: float, z: float) -> Vector3: # A direction, or an offset.
 return node(frame).global_basis * Vector3(x, 0, z)

func polar(turn: float, r: float, y := 0.0) -> Vector3:
 return Vector3(-sin(deg_to_rad(turn)) * r, y, -cos(deg_to_rad(turn)) * r)

func size_of(path: String) -> Vector3:
 var thing := node(path)
 return Vector3(12, thing.height, 12) if thing is CSGCylinder3D else super(path)

# ---------------------------------------------------------------- moves

# Run to an edge and jump there, toward a ledge.
func leap_to(edge: Vector3, to: String, offset := Vector3.ZERO, dash := false) -> void:
 if broken:
  return
 var way := flat(top(to, offset) - edge).normalized()
 for frame in 300:
  if flat(edge - player.global_position).dot(way) < 0.25:
   break
  stick(flat(edge - player.global_position).normalized() if flat(edge - player.global_position).length() > 1.5 else way)
  await frames()
 press("jump")
 if dash:
  await frames(20)
  Input.action_press("air_dash")
  await frames(2)
  Input.action_release("air_dash")
 await land(func(): return top(to, offset), NAN, "leaps to " + to, reach_of(to))

func ring(path: String) -> Vector3:
 return node(path).global_position

# Run at a ring, jump at the edge and shoot it.
func swing_on(edge: Vector3, path: String, wait := 9) -> void:
 if broken:
  return
 var way := flat(ring(path) - edge).normalized()
 for frame in 300:
  if flat(edge - player.global_position).dot(way) < 0.5:
   break
  stick(flat(ring(path) - player.global_position).normalized())
  await frames()
 press("jump")
 await frames(wait)
 Input.action_release("jump")
 for frame in 20:
  if mouth.global_position.distance_to(ring(path)) < 7.9:
   break
  await frames()
 await catch_ring(path)

func catch_ring(path: String) -> void:
 if broken or not await shoot(ring(path), path):
  return
 for frame in 10:
  if player.IsSwinging:
   break
  await frames()
 check(player.IsSwinging, path + ": swings")

# Lets go at an angle past straight down, or as he turns back if he never gets that far.
func let_go(path: String, angle: float, way: Vector3) -> void:
 if broken:
  return
 angle = release if release > 0.0 else angle
 var last := -999.0
 for frame in 240:
  var now: float = player.SwingAngle * signf(flat(player.global_position - ring(path)).dot(flat(way)))
  if now >= angle or (now > 8.0 and now < last):
   break
  last = now
  await frames()
 stick(Vector2.ZERO)
 press("jump")
 await frames(2)
 Input.action_release("jump")
 check(not player.IsSwinging, path + ": lets go")

# From one ring to the next in flight, steering for it.
func next_ring(path: String) -> void:
 for frame in 70:
  if broken or mouth.global_position.distance_to(ring(path)) < 7.6:
   break
  stick(way_to(ring(path)))
  await frames()
 await catch_ring(path)

# Shoot a pink edge from the air or the ground, and climb on.
func grab_lip(path: String, onto: String, offset := Vector3.ZERO) -> void:
 if broken:
  return
 var aim := node(path)
 var half := size_of(path) * 0.5
 var from := aim.to_local(mouth.global_position)
 var point := from.clamp(-half + Vector3(0.3, 0.3, 0), half - Vector3(0.3, 0.3, 0))
 if await shoot(aim.to_global(point), path):
  await land(func(): return top(onto, offset), NAN, "climbs onto " + onto, reach_of(onto))

# Kicks from wall to wall until he holds the ledge, or is over it and on his way there. The ledge is opposite the first wall.
func kick_between(first: Vector3, keep: Vector3, height: float, label: String, most := 7) -> void:
 if broken:
  return
 press("jump")
 var side := flat(first).normalized()
 var ledge := -side
 var done := func(way: Vector2): return int(player.get("GameplayState")) in [4, 5, 6] or (way == ledge and player.global_position.y > height)
 for kicks in most + 1:
  for frame in 90:
   if done.call(side) or (player.IsWallSliding and flat(player.get_wall_normal()).dot(side) < -0.8):
    break
   var off := flat(keep - player.global_position)
   stick(side + ((off - side * off.dot(side)) * 0.4).limit_length(0.6))
   await frames()
  if done.call(side):
   check(true, "%s: %d kicks" % [label, kicks])
   return
  if not check(player.IsWallSliding, label + ": reaches the wall"):
   return
  await frames(3)
  if not await kick(label):
   return
  side = -side
 check(false, label + ": too many kicks")

func throw_from(lift: String, ledge: String, offset: Vector3, rise := 4.4) -> void:
 await wait_for(func(): return node(lift).position.y > starts[lift].y + rise, lift)
 if broken:
  return
 press("jump")
 await frames(12)
 await arrive(ledge, offset, "%s throws him to %s" % [lift, ledge])

func lights(name: String) -> void:
 var prize := node("Motes/" + name)
 for frame in 240:
  if broken or prize.IsCollected:
   break
  steer(prize.global_position)
  await frames()
 stick(Vector2.ZERO)
 check(prize.IsCollected, "the squeezebox wakes")

# Flies until he stands on something.
func come_down(target: Vector3, label: String, low: float, limit := 300) -> void:
 if broken:
  return
 for frame in limit:
  steer(target)
  await frames()
  if frame > 6 and player.is_on_floor():
   break
 stick(Vector2.ZERO)
 check(player.is_on_floor() and player.global_position.y > low, label)

func leap_far(edge: Vector3, target: Vector3) -> void: # A long jump off an edge.
 if broken:
  return
 var way := flat(target - edge).normalized()
 for frame in 300:
  if flat(edge - player.global_position).dot(way) < 0.9:
   break
  stick(way_to(target))
  await frames()
 Input.action_press("crouch")
 await frames(2)
 press("jump")
 await frames(4)
 check(int(player.get("GameplayState")) == 3, "long jump starts")
 Input.action_release("crouch")

# ---------------------------------------------------------------- the areas

func yard() -> Dictionary:
 return {
  "Start": func():
   # The range: three in reach from the line, one not.
   for i in [1, 2, 3, 4]:
    var target: Vector3 = ring("Yard/Range%d" % i)
    await settle(at("Yard", node("Yard/Range%d" % i).position.x, 0, -54))
    var far := mouth.global_position.distance_to(target)
    check(far < tongue.Range if i < 4 else far > tongue.Range + 3.0, "range target %d is %.1f m from the mouth" % [i, far])
    if i < 4:
     await shoot(target, "range target %d" % i)
     await frames(30)
   await settle(spot("Start"))
   await go(at("Yard", -12.5, 0, -61))
   await leap_to(at("Yard", -14, 0, -58), "Yard/Step")
   await leap_to(at("Yard", -14, 0, -53), "Yard/Ledge")
   await go(at("Yard", -14, 0, -47.5))
   await kick_between(along("Yard", -1, 0), at("Yard", -14, 0, -47.5), 13, "house wall")
   await arrive("Yard/House", along("Yard", -1, 0), "up on the house")
   await go(top("Yard/House", along("Yard", -0.5, -2)))
   await leap_to(at("Yard", -8.5, 0, -44.5), "Yard/Arch", along("Yard", -7.5, 0), true)
   await lights("Yard")
   await go(at("Yard", 0, 0, -34.2))
   await swing_on(at("Yard", 0, 0, -31.5), "Yard/HomeHook")
   await let_go("Yard/HomeHook", 40, along("Yard", 0, 1))
   await come_down(at("Yard", 0, 8, -9), "home on the Tower's foot", 7.9),
 }

func yard_skips() -> void:
 await slips("Yard/Arch", at("Yard", -11.8, 3.4, -37.3))



func stones() -> Dictionary:
 return {
  "Stones": func():
   await leap_to(at("Stones", -8, 0, -30), "Stones/Hop1")
   for i in [1, 2, 3, 4, 5, 6]:
    await hop("Stones/Hop%d" % i, "Stones/Hop%d" % (i + 1))
   await hop("Stones/Hop7", "Stones/Meet", along("Stones", 3, 2))
   # The fast way over the same ground.
   await settle(at("Stones", -1.5, 0, -16))
   await launch("Stones/Slope", "Stones/Skip1", top("Stones/Skip1", along("Stones", 1.5, 1)), 5.5)
   await skip_along(["Stones/Skip1", "Stones/Meet"])
   await pass_checkpoint("StonesMeet"),
  "StonesMeet": func():
   await go(at("Stones", -13, 0, -62))
   await launch("Stones/Climb1", "Stones/Climb2", node("Stones/Climb2").global_position, 5.5)
   await launch("Stones/Climb2", "Stones/High", top("Stones/High"), 6.0)
   await lights("Stones")
   await pass_checkpoint("StonesHigh")
   await run_to(at("Stones", 31.4, 0, -58.6), 1.0)
   await launch("Stones/Road1", "Stones/Road2", node("Stones/Road2").global_position, 7.0)
   await launch("Stones/Kicker", "Tower/Foot", at("Stones", 3.5, 8, -9), 4.0),
 }

func stones_skips() -> void:
 await no_way(at("Stones", 14, -1, -62), "Stones/High", "pool to the squeezebox")
 await no_way(top("Stones/Meet", along("Stones", 6.5, 0)), "Stones/High", "meeting deck to the squeezebox")

func swings() -> Dictionary:
 return {
  "Swings": func():
   var out := along("Swings", 0, -1)
   await swing_on(at("Swings", -9, 0, -30), "Swings/Ring1")
   await let_go("Swings/Ring1", 40, out)
   await arrive("Swings/Rest1")
   await go(at("Swings", -14, 0, -46.5))
   await swing_on(at("Swings", -13.6, 0, -51), "Swings/Ring2")
   await let_go("Swings/Ring2", 40, out)
   await next_ring("Swings/Ring3")
   await let_go("Swings/Ring3", 40, along("Swings", 0.8, -0.6))
   await next_ring("Swings/Ring4")
   await let_go("Swings/Ring4", 40, along("Swings", 1, 0))
   await arrive("Swings/Rest2")
   await pass_checkpoint("SwingsTurn"),
  "SwingsTurn": func():
   await go(at("Swings", 14.5, 0, -70))
   await swing_on(at("Swings", 14.5, 0, -65), "Swings/Ring5")
   await let_go("Swings/Ring5", 45, along("Swings", 0, 1))
   await arrive("Swings/Rest3")
   await go(at("Swings", 15.5, 0, -50))
   # Off when it is about to be back down.
   await fresh("Swings/Lift", true)
   await frames(30)
   await swing_on(at("Swings", 10.5, 0, -50), "Swings/Ring6")
   await let_go("Swings/Ring6", 40, along("Swings", -1, 0))
   await arrive("Swings/Lift")
   await stay("Swings/Lift", Vector3.ZERO, func(): return dock("Swings/Lift", true), "rides the lift up")
   await hop_shot()
   await grab_lip("Swings/Lip", "Swings/High", along("Swings", 0, 2))
   await lights("Swings")
   await pass_checkpoint("SwingsHigh"),
  "SwingsHigh": func():
   var home := along("Swings", 0, 1)
   await go(at("Swings", -8, 0, -63))
   await swing_on(at("Swings", -8, 0, -58.5), "Swings/Home1")
   for i in [2, 3, 4]:
    await let_go("Swings/Home%d" % (i - 1), 40, home)
    await next_ring("Swings/Home%d" % i)
   await let_go("Swings/Home4", 40, home)
   await come_down(top("Tower/West1"), "home on the Tower", 7.9),
 }

func swings_skips() -> void:
 # The hard way over: the ring on its trolley.
 await settle(top("Swings/Rest1", along("Swings", 0, 2.5)))
 await fresh("Swings/Trolley")
 await swing_on(at("Swings", -8.5, 0, -44.8), "Swings/Trolley/Ring")
 var far := func(): return dock("Swings/Trolley", true)
 await wait_until(far, "trolley", 300)
 await let_go("Swings/Trolley/Ring", 35, along("Swings", 1, 0))
 await arrive("Swings/Rest3")
 await fall_from("SwingsTurn", at("Swings", 2, 2, -57), "into the canyon")
 await no_way(top("Swings/Rest1", along("Swings", 3, -2)), "Swings/Lip", "first island to the squeezebox")
 await no_way(at("Swings", -8, 0, -30), "Swings/Lip", "green to the squeezebox")
 await no_way(top("Swings/Rest3", along("Swings", -4, -2)), "Swings/Lip", "third island to the squeezebox")


func works() -> Dictionary:
 return {
  "Works": func():
   await go(top("Works/Lift1"))
   await throw_from("Works/Lift1", "Works/Shed", along("Works", 0, 2.5))
   await go(top("Works/Shed", along("Works", 3, 0)))
   await wait_for(func(): return car("Works/Car", 6, 186, 200) != "", "a car")
   var ride := car("Works/Car", 6, 186, 200)
   await hop("Works/Shed", ride)
   await stay(ride, Vector3.ZERO, func(): return angle_of(ride) < 62.0, "rides over the top")
   await hop(ride, "Works/Loft", along("Works", -1, 0))
   await pass_checkpoint("WorksLoft"),
  "WorksLoft": func():
   await go(top("Works/Loft", along("Works", 1, -2.5)))
   await fresh("Works/Drawer1")
   await wait_for(func(): return node("Works/Drawer1").position.x < starts["Works/Drawer1"].x - 4.6, "drawers")
   await hop("Works/Loft", "Works/Drawer1")
   await hop("Works/Drawer1", "Works/Drawer2")
   await hop("Works/Drawer2", "Works/Drawer3")
   await hop("Works/Drawer3", "Works/Desk", along("Works", 0, 1))
   await go(top("Works/Desk", along("Works", -3.2, 0)))
   # As it swings in, not as it is about to leave.
   await wait_for(func(): return points_at("Works/Hand", player.global_position) < 0.95, "the hand to go")
   await wait_for(func(): return points_at("Works/Hand", player.global_position) > 0.985, "the hand")
   await hop("Works/Desk", "Works/Hand", along("Works", 7, 0))
   await run_to(at("Works", 3, 0, -64), 1.0)
   await ride_hand("Works/Hand", top("Works/Shelf"), 7.0)
   await hop("Works/Hand", "Works/Shelf", along("Works", 1.5, 0))
   await pass_checkpoint("WorksThrow"),
  "WorksThrow": func():
   await go(top("Works/Lift2"))
   await throw_from("Works/Lift2", "Works/High", along("Works", 0, -2))
   await lights("Works")
   await go(top("Works/Home"))
   await stay("Works/Home", Vector3.ZERO, func(): return dock("Works/Home", true), "rides home through the air", 600)
   await hop("Works/Home", "Tower/East")
   await pass_checkpoint("TowerEast"),
 }

# The first car in part of its wheel, in degrees. 90 is on top, 180 on the left as he looks outward.
func car(prefix: String, count: int, low: float, high: float) -> String:
 return car_between(prefix, count, low, high)

# 1 when an arm of a clock hand points straight at a place.
func points_at(path: String, place: Vector3) -> float:
 var way := node(path).global_basis.inverse() * (place - node(path).global_position)
 way.y = 0
 way = way.normalized()
 return maxf(absf(way.x), absf(way.z))

# Out along the arm that comes round to a place next, and there with it.
func ride_hand(path: String, place: Vector3, out: float) -> void:
 var hand := node(path)
 var want := flat(place - hand.global_position).normalized()
 var arm := Vector3.ZERO
 for one in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
  var turn := rad_to_deg(want.angle_to(flat(hand.global_basis * one)))
  if turn > 25.0 and turn <= 115.0: # It goes the other way round in this plane.
   arm = one
 for frame in 400:
  if broken or (flat(hand.global_basis * arm).dot(want) > 0.985 and flat(player.global_position - hand.global_position).length() > out - 1.0):
   return
  steer(hand.global_position + hand.global_basis * arm * out)
  await frames()
 check(false, path + ": rides the arm")

func works_skips() -> void:
 await no_way(top("Works/Shed", along("Works", 0, -3.5)), "Works/Shelf", "shed to the last throw")

 await slips("Works/Shed", at("Works", -7, 0, -33))
 await slips("Works/Desk", top("Works/Loft", along("Works", 0, -1.2)), true, 9.0)
 await slips("Works/High", top("Works/Shelf", along("Works", 1, 3.5)), true)

func climb() -> Dictionary:
 return {
  "Climb": func():
   await go(at("Climb", 10.5, 0, -35.5))
   await leap_to(at("Climb", 10, 0, -37), "Climb/Shelf1")
   for i in [1, 2, 3]:
    await hop("Climb/Shelf%d" % i, "Climb/Shelf%d" % (i + 1))
   await hop("Climb/Shelf4", "Climb/Root", along("Climb", 1.5, 0))
   # The wet chimney goes to the same door.
   await settle(at("Climb", -6, 0, -63))
   await kick_between(along("Climb", -1, 0), at("Climb", -6, 0, -63), 7.5, "chimney")
   await arrive("Climb/Root", along("Climb", -1.5, 0), "up the chimney")
   await pass_checkpoint("ClimbDoor"),
  "ClimbDoor": func():
   await go(at("Climb", 0, 7.5, -50))
   await bounce_off("Climb/Pink1", along("Climb", 0, -1))
   await bounce_off("Climb/Pink2", along("Climb", -1, 0))
   await arrive("Climb/Sill", along("Climb", -0.5, 0))
   await pass_checkpoint("ClimbTrees"),
  "ClimbTrees": func():
   for link in [["Climb/TreePink1", "Climb/High1"], ["Climb/TreePink2", "Climb/High3"]]:
    if link[0] == "Climb/TreePink2":
     await hop("Climb/High1", "Climb/High2")
     await go(top("Climb/High2"))
    await go(at("Climb", -12.6, 0, -48.6) if link[0] == "Climb/TreePink1" else top("Climb/High2") + node("Climb/High2").global_basis.z * 1.2)
    await hop_shot(10)
    await bounce_off(link[0], node(link[0]).global_basis * Vector3(0, 0, -1))
    await arrive(link[1])
   await hop("Climb/High3", "Climb/Crown", along("Climb", 0, 2))
   await lights("Climb")
   await run_to(at("Climb", 3, 0, -43), 1.0)
   await run_to(at("Climb", 2.1, 0, -20), 1.0)
   await leap_to(at("Climb", 2, 0, -17.7), "Tower/East")
   await pass_checkpoint("TowerEast"),
 }

func climb_skips() -> void:
 await too_high(at("Climb", -10, 0, -42), "Climb/Balcony", "ground to the window")
 await slips("Climb/Balcony", top("Climb/Root", along("Climb", -3, 0)), true)
 await too_high(top("Climb/Balcony", along("Climb", -2.5, 0)), "Climb/Crown", "window to the crown")

func robots() -> Dictionary:
 return {
  "Robots": func():
   await go(at("Robots", -19, 0, -38))
   await springboard("Robots/Clockers", "Robots/Wall", at("Robots", -19, 0, -48.3), along("Robots", 0, 3))
   await pass_checkpoint("RobotsStairs"),
  "RobotsStairs": func():
   var lamps := live("Robots/Stairs")
   await run_off("Robots/Wall", lamps[0].global_position)
   await chain(lamps, false)
   await arrive("Robots/Deck", along("Robots", -1, 0))
   await pass_checkpoint("RobotsRing"),
  "RobotsRing": func():
   await go(top("Robots/Deck", along("Robots", -0.8, -4)))
   await dodge_wave("Robots/Deck", "Robots/Stamper", along("Robots", -0.8, -4), 3.3)
   await zip_stamper("Robots/Stamper", "Robots/Top", along("Robots", -3, 0))
   await pass_checkpoint("RobotsZips"),
  "RobotsZips": func():
   var lamps := live("Robots/Zips")
   await run_off("Robots/Top", lamps[0].global_position)
   await chain(lamps)
   await arrive("Robots/High", along("Robots", 1.5, -1))
   await lights("Robots")
   await go(at("Robots", 9, 0, -34.5))
   await leap_far(at("Robots", 9, 0, -30.5), at("Robots", 2, 0, -9))
   await come_down(at("Robots", 1.5, 8, -9), "dives home to the Tower's foot", 7.9),
 }

func robots_skips() -> void:
 # The hard way over: two high bounces.
 await settle(top("Robots/Deck"))
 var lamps := live("Robots/Ladder")
 await run_off("Robots/Deck", lamps[0].global_position)
 await chain(lamps, false)
 await arrive("Robots/High", along("Robots", 0, -2))
 for parent in ["Robots/Clockers", "Robots/Stamper"]:
  for robot in live(parent):
   robot.process_mode = Node.PROCESS_MODE_DISABLED
 await slips("Robots/Wall", at("Robots", -19, 0, -47))
 await slips("Robots/High", at("Robots", 12, 11.5, -50.4), true, 12.0)
 await legs_only("Robots/Wall", at("Robots", -19, 0, -47))
 await slips("Robots/Top", top("Robots/Deck", along("Robots", 3.5, -4)))



func west() -> Dictionary:
 return {
  "Tower": func():
   await go(polar(100, 8.5))
   await go(polar(60, 8.5))
   await hop_shot(10)
   await bounce_off("Tower/Pink1", polar(60, 1))
   await arrive("Tower/West1")
   await swing_on(top("Tower/West1") + (polar(97, 13.6) - polar(62, 14.3)).normalized() * 2.5, "Tower/Ring1")
   await let_go("Tower/Ring1", 45, polar(130, 16) - polar(62, 14.3))
   await arrive("Tower/West2")
   await go(top("Tower/West2") + polar(148, 1))
   await hop_shot(10)
   await grab_lip("Tower/WestLip", "Tower/West")
   await pass_checkpoint("TowerWest"),
  "TowerWest": func():
   await go(polar(152, 8))
   await swing_on(polar(130, 10), "Tower/High1")
   await let_go("Tower/High1", 35, ring("Tower/High2") - ring("Tower/High1"))
   await next_ring("Tower/High2")
   await let_go("Tower/High2", 35, ring("Tower/High3") - ring("Tower/High2"))
   await next_ring("Tower/High3")
   await let_go("Tower/High3", 35, node("Tower/Thrower").global_position - ring("Tower/High3"))
   await arrive("Tower/Thrower")
   await throw_from("Tower/Thrower", "Tower/Roof", Vector3(0, 0, -4))
   await lights("Tower"),
 }

func east() -> Dictionary:
 return {
  "Tower": func():
   await go(polar(90, 8.8))
   await go(polar(55, 8.8))
   await go(top("TowerLift/Lift"))
   await throw_from("TowerLift/Lift", "TowerLift/Shelf", along("TowerLift", -1.8, 0))
   await go(top("TowerLift/Shelf", along("TowerLift", 2, 0)))
   await wait_for(func(): return around_tower("Tower/Sway") > -25.0, "the stone comes over")
   await hop("TowerLift/Shelf", "Tower/Sway")
   await stay("Tower/Sway", Vector3.ZERO, func(): return around_tower("Tower/Sway") < -42.0, "rides it round")
   await hop("Tower/Sway", "Tower/East")
   await pass_checkpoint("TowerEast"),
  "TowerEast": func():
   await go(top("Tower/East") + along("TowerWheel", -0.5, 0) * 0 + polar(-150, 2.2))
   await wait_for(func(): return car("TowerWheel/Car", 5, 236, 250) != "", "a car")
   var ride := car("TowerWheel/Car", 5, 236, 250)
   await hop("Tower/East", ride)
   await stay(ride, Vector3.ZERO, func(): return angle_of(ride) < 100.0, "rides up the Tower")
   await hop(ride, "Tower/Roof", polar(-120, 3))
   await lights("Tower"),
 }

func around_tower(path: String) -> float:
 var place := node(path).global_position
 return rad_to_deg(atan2(-place.x, -place.z))

func south() -> Dictionary:
 return {
  "Tower": func():
   await go(polar(-130, 8.8))
   await go(polar(-105, 9.5))
   await dodge_wave("Tower/Foot", "Tower/Stamper", polar(-105, 9.5), 2.4)
   await zip_stamper("Tower/Stamper", "Tower/South1", polar(-97, -1))
   var lamps := live("Tower/Stairs")
   await run_off("Tower/South1", lamps[0].global_position)
   await chain(lamps, false)
   await arrive("Tower/South")
   await pass_checkpoint("TowerSouth"),
  "TowerSouth": func():
   var lamps := live("Tower/Ladder")
   await go(polar(-155, 9))
   await run_off("Tower/South", lamps[0].global_position)
   await chain(lamps)
   await drift(polar(180, 10.5), 2.0)
   await grab_lip("Tower/RoofLip", "Tower/Roof", polar(180, 3))
   await lights("Tower")
   # And down again.
   await go(polar(90, 4))
   await run_to(polar(90, 6.4), 0.5)
   press("jump")
   await frames(10)
   await come_down(polar(90, 24), "dives off the roof to the green", -0.1),
 }

func tower_skips() -> void:
 # Only the balconies' own ways reach them from the foot, and nothing on them can be shot but the pink.
 for turn in [148, -60, -150]:
  var name: String = {148: "West", -60: "East", -150: "South"}[turn]
  await too_high(polar(turn, 10.3, 8), "Tower/" + name, "foot to the %s balcony" % name)


func west_skips() -> void:
 await tower_skips()
 await slips("Tower/West1", polar(62, 10.6, 8))
 await slips("Tower/West2", polar(130, 11.2, 8), true)
 await slips("Tower/Thrower", polar(-37, 10, 22.5), true)

func east_skips() -> void:
 await slips("TowerLift/Shelf", at("TowerLift", 4, 8, -8), true)
 await slips("Tower/Sway", top("TowerLift/Shelf", along("TowerLift", 2, 0)), true)
 await slips("Tower/East", top("TowerLift/Shelf", along("TowerLift", 2.4, 0)), true)

func south_skips() -> void:
 for robot in live("Tower/Stamper"):
  robot.process_mode = Node.PROCESS_MODE_DISABLED
 await slips("Tower/South1", polar(-97, 10.6, 8))
 await legs_only("Tower/South1", polar(-97, 9, 8))

# Shoots at the nearest point of something wet, from a jump if asked. far = he may first leap this many metres.
func slips(path: String, from: Vector3, jump := false, far := 0.0) -> void:
 await settle(from)
 var way := way_to(ring(path))
 if far > 0.0:
  stick(way)
  await frames(6)
 if jump:
  press("jump")
  for frame in 60:
   await frames()
   if player.velocity.y < 1.0 and (far == 0.0 or gap_from(path) < tongue.Range - 0.3):
    break
 var thing := node(path)
 var half := size_of(path) * 0.5
 var target := thing.to_global(thing.to_local(mouth.global_position).clamp(-half, half))
 var reach := gap_from(path)
 tongue.Fire(target, (target - mouth.global_position).normalized())
 var held := await attached()
 release_all()
 check(not held, "no tongue on %s, from %.1f m" % [path, reach])

# The highest his legs reach is a side somersault into a grab, 5.4 m.
func legs_only(path: String, from: Vector3) -> void:
 var up := top(path).y - from.y
 check(up > 5.4, "%s is %.1f m up, over the 5.4 m his legs reach" % [path, up])

func route_of(name: String) -> Dictionary:
 return call(name.to_lower()) if name != "Meeting" else {}

# What the level promises the playground menu.
func meeting() -> void:
 var names: Array = []
 for one in get_nodes_in_group("playground_station"):
  names.append(str(one.name))
  await settle(one.global_position)
  check(player.is_on_floor() and player.global_position.distance_to(one.global_position) < 0.3, "station %s has a floor" % one.name)
 names.sort()
 check(names == ["Climb", "Robots", "Stones", "Swings", "Tower", "Works", "Yard"], "a station for each area: %s" % [names])
 var arena: Array = get_nodes_in_group("enemy_arena")
 if check(arena.size() == 1, "one arena"):
  await settle(arena[0].global_position)
  check(player.global_position.distance_to(arena[0].global_position) < 0.2, "the arena's marker is on its floor")
  # And he can always get out of it.
  await settle(at("Robots", 0, -2.5, -38))
  await go(at("Robots", 0, -2.5, -37))
  stick(way_to(at("Robots", 0, 0, -34)))
  press("jump")
  await land(at("Robots", 0, 0, -34), 0.0, "climbs out of the pen")
 check(node("Motes").find_children("*", "", false, false).filter(func(n): return "LightTime" in n).size() == 7, "seven squeezeboxes")

func load_level() -> void:
 release_all()
 if is_instance_valid(level):
  level.free()
 broken = false
 level = load(SCENE).instantiate()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 starts.clear()
 for ride in level.find_children("*", "AnimatableBody3D", true, false):
  starts[str(level.get_path_to(ride))] = ride.position
 await frames(20)

func run() -> void:
 var wanted: Array = []
 var words := OS.get_cmdline_user_args()
 for word in words:
  if word in AREAS:
   wanted.append(word)
  elif word == "Tower":
   wanted.append_array(["West", "East", "South"])
  elif word.begins_with("at="):
   begin_at = word.trim_prefix("at=")
  elif word.begins_with("release="):
   release = float(word.trim_prefix("release="))
 tracing = "trace" in words
 if wanted.is_empty():
  wanted = mine()
 for name in wanted:
  area = name
  await load_level()
  if name == "Meeting":
   routing = false
   await meeting()
   continue
  routing = true
  var route := route_of(name)
  if "skips" not in words:
   await settle(spot(begin_at if begin_at else route.keys()[0]))
   begun = Engine.get_physics_frames()
   var active := begin_at.is_empty()
   for part in route:
    active = active or part == begin_at
    if active and not broken:
     var since := Engine.get_physics_frames()
     await route[part].call()
     print("BIG PLAYGROUND: %s from %s took %.1f s, health %d" % [name, part, (Engine.get_physics_frames() - since) / 60.0, player.Health])
   check(player.Health == player.MaxHealth, "without a hit or a fall")
   if not broken:
    times.append("%s %.0f s" % [name, (Engine.get_physics_frames() - begun) / 60.0])
  release_all()
  if "route" not in words and has_method(name.to_lower() + "_skips"):
   routing = false
   broken = false
   await call(name.to_lower() + "_skips")
 release_all()
 level.free()
 await process_frame
 print("BIG PLAYGROUND ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " times=", times, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
