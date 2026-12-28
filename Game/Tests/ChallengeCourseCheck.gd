extends "res://Tests/TutorialLevelCheck.gd"

# Godot .NET --headless --path Game --script res://Tests/ChallengeCourseCheck.gd -- 3
# Drives the real frog through each challenge course from the start to the star in one go, without being put back
# anywhere, then tries the obvious skips. Give course numbers to run only those. "at=Checkpoint" starts the
# route there while working on it, and "route" leaves out the skips.
# Places and sizes are read from the scenes that Tools/build_challenges.py writes.
const COURSES := ["Challenge1_SteppingStones", "Challenge2_SkippingStone", "Challenge3_AllChange",
 "Challenge4_RobotRun", "Challenge5_Corkscrew", "Challenge6_WholeKettle"]

var broken := false # After the first failure on a route the rest of it would mean nothing.
var routing := true
var tracing := false
var course := 0
var begun := 0
var begin_at := ""
var times: Array[String] = []

func check(ok: bool, label: String) -> bool:
 if broken:
  return false
 broken = routing and not ok
 return super(ok, "%d  %s" % [course, label])

# ---------------------------------------------------------------- places

func size_of(path: String) -> Vector3:
 var thing := node(path)
 return thing.size if thing is CSGBox3D else thing.get_node("DeckCollision").shape.size

func top(path: String, offset := Vector3.ZERO) -> Vector3:
 return node(path).global_position + Vector3.UP * size_of(path).y * 0.5 + offset

# Metres from the frog to the edge of what he stands on, along a direction.
func room(path: String, way: Vector2) -> float:
 var half := flat(size_of(path)) * 0.5
 var from := flat(player.global_position - node(path).global_position)
 var best := INF
 for axis in 2:
  if absf(way[axis]) > 0.001:
   best = minf(best, (half[axis] * signf(way[axis]) - from[axis]) / way[axis])
 return best

# Allows for his speed, as a player does, so he settles on small things instead of swinging about.
func steer(target: Vector3, strength := 1.0) -> void:
 var away := flat(target - player.global_position)
 var push := (away - flat(player.velocity) * 0.1) * 0.8
 # Pushing back on the ground is a skid, and a long jump cannot be turned round. Letting go stops him sooner.
 if push.dot(flat(player.velocity)) < 0.0 and (player.is_on_floor() or int(player.get("GameplayState")) == 3):
  push = Vector2.ZERO if away.dot(flat(player.velocity)) > 0.0 or player.velocity.length() > 4.0 else push
 stick(push.limit_length(strength))

func way_to(target: Vector3) -> Vector2:
 return flat(target - player.global_position).normalized()

# How far off centre a landing may be.
func reach_of(path: String) -> float:
 return flat(size_of(path)).length() * 0.5 + 0.3

# ---------------------------------------------------------------- moves

func go(target: Vector3, limit := 500) -> void:
 if not broken:
  await walk_to(target, limit)

func pass_checkpoint(name: String) -> void:
 if not broken:
  await reaches_checkpoint(name)

# Run off one thing and jump to the next.
func hop(from: String, to: String, offset := Vector3.ZERO, edge := 0.4) -> void:
 if broken:
  return
 for frame in 200:
  var way := way_to(top(to, offset))
  if room(from, way) < edge:
   break
  stick(way)
  await frames()
 press("jump")
 await land(func(): return top(to, offset), NAN, "%s to %s" % [from, to], reach_of(to))

# Long jumps along a row. Shift stays down, so he slides out of each landing and into the next jump.
func skip_along(places: Array, slope := false) -> void:
 if broken:
  return
 for i in places.size() - 1:
  var from: String = places[i]
  var to: String = places[i + 1]
  for frame in 300:
   var way := way_to(top(to))
   if not slope or i > 0:
    if room(from, way) < 1.0:
     break
   elif room(from, way) < 1.2:
    break
   stick(way)
   await frames()
  Input.action_press("crouch")
  if i == 0:
   await frames(2)
  press("jump")
  await frames(3)
  if not check(int(player.get("GameplayState")) == 3, "%s: long jump starts" % from):
   return
  var last := i == places.size() - 2
  if last:
   Input.action_release("crouch")
   await land(func(): return top(to), NAN, "%s to %s, long jump" % [from, to], reach_of(to))
  else:
   for frame in 150:
    stick(way_to(top(to)) if room(to, way_to(top(places[i + 2]))) > size_of(to).z * 0.5 else way_to(top(places[i + 2])))
    await frames()
    if player.is_on_floor() or player.global_position.y < top(to).y - 3.0:
     break
   check(player.is_on_floor(), "%s to %s, long jump into a slide" % [from, to])

# Long jump off the top of a slope. The target may be another slope.
func launch(from: String, to: String, landing: Vector3, reach := 4.0, up := false) -> void:
 if broken:
  return
 var lip := node(from).global_position + node(from).global_basis * Vector3(0, 0.3, -node(from).size.z * 0.5)
 for frame in 300:
  if flat(lip - player.global_position).length() < 1.2:
   break
  stick(way_to(lip))
  await frames()
 Input.action_press("crouch")
 await frames(2)
 press("jump")
 await frames(4)
 check(int(player.get("GameplayState")) == 3, "%s: long jump starts" % from)
 Input.action_release("crouch")
 for frame in 200:
  stick(way_to(landing) if up else (flat(landing - player.global_position) * 0.5).limit_length(1.0))
  await frames()
  if frame > 5 and player.is_on_floor():
   break
 stick(Vector2.ZERO)
 check(player.is_on_floor() and flat(landing - player.global_position).length() < reach, "%s to %s, launched" % [from, to])

# The real camera and reticle, pulled in front of any wall behind him, as the spring arm does.
func shoot(target: Vector3, label: String) -> bool:
 if broken:
  return false
 var rest := camera.transform
 var head := player.global_position + Vector3.UP * 1.6
 var behind := head - target
 behind.y = 0.0
 behind = behind.normalized() if behind.length() > 0.1 else Vector3.BACK
 var eye := head + behind * 4.0 + Vector3.UP * 0.5
 var ray := PhysicsRayQueryParameters3D.create(head, eye, 1, [player.get_rid()])
 var wall := player.get_world_3d().direct_space_state.intersect_ray(ray)
 if wall:
  eye = head + (wall.position - head) * 0.8
 camera.global_position = eye
 camera.look_at(target)
 var screen_point := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
 var local := camera.project_local_ray_normal(screen_point)
 camera.rotate_object_local(Vector3.RIGHT, -atan2(local.y, -local.z))
 var aim: Vector3 = tongue.GetAimPoint(camera)
 var clear := aim.distance_to(target) < 0.6
 if clear:
  tongue.FireAtReticle(aim, camera)
 camera.transform = rest
 check(clear, "%s: clear shot (%.1f m from the mouth)" % [label, mouth.global_position.distance_to(target)])
 return clear and check(await attached(), label + ": tongue sticks")

# Shoot a pink panel, slide on its wall and kick off again.
func stick_and_kick(path: String, normal: Vector2, offset := Vector3.ZERO) -> void:
 if broken:
  return
 var out := Vector3(normal.x, 0, normal.y)
 var size := size_of(path)
 stick(Vector2.ZERO)
 if not await shoot(node(path).global_position + out * absf(out.dot(size)) * 0.5 + offset, path):
  return
 for frame in 80:
  if player.IsWallSliding:
   break
  await frames()
 if not check(player.IsWallSliding, path + ": slides on the wall"):
  return
 await frames(5) # A tenth of a second to react, out of a quarter.
 if not await kick(path):
  return
 stick(Vector2.ZERO)
 await frames(16)

func kick_up(sides: Array, keep: Vector3, height: float, label: String, most := 9) -> int:
 if broken:
  return -1
 return await climb_shaft(sides, keep, func(): return caught_or_above(height), label, most)

# Ends on a wall-side ledge that he may have to grab.
func arrive(path: String, offset := Vector3.ZERO, label := "") -> void:
 if not broken:
  await land(func(): return top(path, offset), NAN, label if label else "lands on " + path, reach_of(path))

func dead(robot) -> bool:
 return not is_instance_valid(robot) or robot.IsDying

func holds(robot: Node3D) -> Vector3: # Where to aim.
 return (robot.global_position + robot.TonguePerch) * 0.5

# In the air already: zip along the robots, or bounce on them with Space held, then hand back at the last one.
func chain(robots: Array, zip := true) -> void:
 if broken:
  return
 var next := 0
 var shots := 0
 if not zip:
  Input.action_press("jump")
 for frame in 420:
  while next < robots.size() and dead(robots[next]):
   next += 1
  if next == robots.size() or player.is_on_floor():
   break
  var robot: Node3D = robots[next]
  if zip:
   steer(robot.global_position)
   if tongue.CanFire and player.velocity.y < 2.0 and mouth.global_position.distance_to(holds(robot)) < 6.5:
    tongue.Fire(holds(robot), (holds(robot) - mouth.global_position).normalized())
    shots += 1
  else: # Ease off early, as a player does.
   var ahead := flat(robot.global_position - player.global_position - player.velocity * 0.12)
   stick((ahead * 1.2).limit_length(1.0))
  await frames()
 check(next == robots.size(), "%s along %d robots (%d reached, %d shots)" % ["zips" if zip else "bounces", robots.size(), next, shots])
 await frames(1)

func live(parent: String) -> Array:
 return node(parent).get_children().filter(func(n): return n is CharacterBody3D)

# Stand by the wall, let a Clocker come, stomp him with Space held and steer for the ledge above.
func springboard(clockers: String, ledge: String, wait_at: Vector3, offset := Vector3.ZERO) -> void:
 if broken:
  return
 var robot: Node3D
 for frame in 900:
  robot = null
  for one in live(clockers):
   if not dead(one) and (robot == null or gap_to(one) < gap_to(robot)):
    robot = one
  if robot and gap_to(robot) < 2.8 and flat(player.global_position - wait_at).length() < 3.0: # On the run: stopped, they reach him first.
   break
  # Nobody has noticed him yet: go closer, then lead him back.
  if robot and robot.Mood == 0 and gap_to(robot) > 5.0:
   steer(robot.global_position)
  else:
   steer(wait_at)
  await frames()
 # They come in pairs, and either one will do.
 var pair := live(clockers).filter(func(one): return not dead(one))
 press("jump")
 for frame in 60:
  await frames()
  if pair.any(dead):
   break
  steer(robot.global_position)
 check(pair.any(dead), "stomps a Clocker")
 await arrive(ledge, offset, "springs off him to " + ledge)

func gap_to(robot: Node3D) -> float:
 return flat(robot.global_position - player.global_position).length()

func wait_for(condition: Callable, label: String, limit := 1300) -> void:
 if not broken:
  await wait_until(condition, label, limit)

func open_to_hits(robot: Node3D) -> bool:
 return robot.Mood in [3, 5] and robot.Progress < 0.35 # Just slammed, or just resting: time to act.

func dock(path: String, far := false) -> bool:
 return node(path).position.distance_to(starts[path] + (node(path).Travel if far else Vector3.ZERO)) < 0.05

# ---------------------------------------------------------------- courses. Each part runs from one checkpoint to the next.

func route1() -> Dictionary:
 return {
  "Start": func():
   await hop("B1/StartDeck", "B1/Stone1")
   await hop("B1/Stone1", "B1/Stone2")
   await hop("B1/Stone2", "B1/Stone3")
   await hop("B1/Stone3", "B1/Rest")
   await hop("B1/Rest", "B2/Stone1")
   await hop("B2/Stone1", "B2/Stone2")
   await hop("B2/Stone2", "B2/Stone3")
   await hop("B2/Stone3", "B2/Rest")
   await pass_checkpoint("Stairs"),
  "Stairs": func():
   await hop("B2/Rest", "B3/Step1")
   for i in [1, 2, 3]:
    await hop("B3/Step%d" % i, "B3/Step%d" % (i + 1))
   await hop("B3/Step4", "B3/Rest")
   await pass_checkpoint("LongJumps"),
  "LongJumps": func():
   await skip_along(["B3/Rest", "B4/Island1"])
   await skip_along(["B4/Island1", "B4/Island2"])
   await skip_along(["B4/Island2", "B4/Island3"])
   await hop("B4/Island3", "B5/Drop1")
   await hop("B5/Drop1", "B5/Drop2")
   await hop("B5/Drop2", "B5/Rest")
   await pass_checkpoint("TwoWays"),
  "TwoWays": func():
   var from := "B5/Rest"
   for i in [1, 2, 3, 4]:
    await hop(from, "B6/Small%d" % i)
    from = "B6/Small%d" % i
   await hop(from, "B6/Rest")
   await pass_checkpoint("LastRun"),
  "LastRun": func():
   var from := "B6/Rest"
   for i in [1, 2, 3, 4, 5]:
    await hop(from, "B7/Stone%d" % i)
    from = "B7/Stone%d" % i
   await hop(from, "Goal/Deck"),
 }

func skips1() -> void:
 # The other way across the split.
 await settle(top("B5/Rest", Vector3(3, 0, 3)))
 await skip_along(["B5/Rest", "B6/Quick"])
 await go(top("B6/Quick", Vector3(0, 0, -1.6)))
 await skip_along(["B6/Quick", "B6/Rest"])
 await cannot_skip(top("B1/Rest", Vector3(4, 0, 0)), Vector3(24.5, 5.9, -22), "first rest to the goal")
 await cannot_skip(top("B2/Rest", Vector3(4, 0, 0)), Vector3(24.5, 5.9, -24), "second rest to the goal")
 await cannot_skip(top("B6/Rest", Vector3(-5.7, 0, 0)), Vector3(32.5, 5.9, -18), "last rest to the goal")

func route2() -> Dictionary:
 return {
  "Start": func():
   await skip_along(["B1/StartDeck", "B1/Deck1"])
   await skip_along(["B1/Deck1", "B1/Deck2"])
   await launch("B2/Ramp", "B2/Rest", top("B2/Rest", Vector3(0, 0, 1)), 7.0)
   await pass_checkpoint("Skips"),
  "Skips": func():
   await skip_along(["B2/Rest", "B3/Stone1", "B3/Stone2", "B3/Stone3", "B3/Rest"])
   await pass_checkpoint("Ramps"),
  "Ramps": func():
   await launch("B4/Ramp1", "B4/Ramp2", node("B4/Ramp2").global_position, 5.5)
   await launch("B4/Ramp2", "B4/Rest", top("B4/Rest"), 7.0)
   await pass_checkpoint("Downhill"),
  "Downhill": func():
   await go(Vector3(52, 10.6, -126))
   await launch("B5/Road1", "B5/Road2", node("B5/Road2").global_position, 6.5)
   await launch("B5/Road2", "B5/Rest", top("B5/Rest"), 9.0)
   await pass_checkpoint("LastLaunch"),
  "LastLaunch": func():
   await skip_along(["B5/Rest", "B6/Stone", "B6/RunUp"])
   await launch("B6/Ramp", "Goal/Deck", top("Goal/Deck"), 7.0),
 }

func skips2() -> void:
 await cannot_skip(top("B2/Rest", Vector3(5, 0, 0)), Vector3(47, -1.3, -65), "second deck across to the last")
 await cannot_skip(top("B6/RunUp", Vector3(0, 0, 3.5)), Vector3(52, 4.7, -13), "past the last slope")
 await cannot_skip(top("B3/Stone1", Vector3(0, 0, -3.5)), Vector3(0, 2.1, -124), "two skips in one")

func route3() -> Dictionary:
 return {
  "Start": func():
   await go(top("B1/Ferry"))
   await wait_for(func(): return dock("B1/Ferry", true), "ferry crosses")
   await go(top("B1/Rest"))
   await pass_checkpoint("Crossing"),
  "Crossing": func():
   # Step out as each one comes past the middle.
   await go(top("B1/Rest", Vector3(0, 0, -3)))
   var from := "B1/Rest"
   for i in [1, 2, 3]:
    var to := "B2/Slider%d" % i
    await wait_for(func(): return absf(player.global_position.x - (node(to).global_position.x + slide(to) * 0.35)) < 1.4, to)
    await hop(from, to)
    if i < 3:
     await go_with(to, Vector3(0, 0, -1.2))
    from = to
   await wait_for(func(): return absf(node(from).global_position.x) < 3.0, "third slider")
   await hop(from, "B2/Rest", Vector3(0, 0, 2))
   await pass_checkpoint("Throw"),
  "Throw": func():
   await go(top("B3/Lift", Vector3(0, 0, -0.3)))
   await wait_for(func(): return node("B3/Lift").position.y > starts["B3/Lift"].y + 4.4, "lift")
   press("jump")
   await frames(12)
   await arrive("B3/Tower", Vector3(0, 0, 4), "thrown up to the ledge")
   await pass_checkpoint("Hurdles"),
  "Hurdles": func():
   var train := "B4/Train"
   await go(top(train, Vector3(0, 0, 1.4)))
   await hurdle(1, 1.4, 1.4)
   await hurdle(2, 1.4, -1.4)
   await hurdle(3, -1.4, -1.4)
   await hurdle(4, -1.4, -1.0)
   await wait_for(func(): return dock(train, true), "train")
   check(player.is_on_floor() and player.global_position.y > 10.0, "still aboard after four hurdles")
   await go(top("B4/Rest", Vector3(-3.5, 0, 0)))
   await pass_checkpoint("Lifts"),
  "Lifts": func():
   await go(top("B4/Rest", Vector3(-0.2, 0, 4.4)))
   await wait_for(func(): return not dock("B5/Lift1"), "lift 1")
   await wait_for(func(): return dock("B5/Lift1"), "lift 1")
   await go(top("B5/Lift1"))
   await wait_for(func(): return dock("B5/Lift1", true) and dock("B5/Lift2", true), "lifts meet")
   await hop("B5/Lift1", "B5/Lift2")
   await wait_for(func(): return dock("B5/Lift2"), "lift 2")
   await go(top("B5/Rest", Vector3(0, 0, -3)))
   await pass_checkpoint("Express"),
  "Express": func():
   await go(top("B5/Rest", Vector3(0, 0, 3.8)))
   await wait_for(func(): return not dock("B6/Train1"), "train 1")
   await wait_for(func(): return dock("B6/Train1"), "train 1")
   await go(top("B6/Train1", Vector3(0, 0, 0.8)))
   await wait_for(func(): return dock("B6/Train1", true) and dock("B6/Train2", true), "trains meet")
   await hop("B6/Train1", "B6/Train2")
   await go(top("B6/Train2", Vector3(-1.0, 0, 0)), 40)
   await wait_for(func(): return dock("B6/Train2"), "train 2")
   await wait_for(func(): return absf(node("B6/Small").global_position.z + slide("B6/Small", 2) * 0.4 - player.global_position.z) < 1.0, "small one")
   await hop("B6/Train2", "B6/Small")
   await wait_for(func(): return node("B6/Small").global_position.z < -22.0, "small one", 400)
   await hop("B6/Small", "Goal/Deck"),
 }

var _last_at := {}
# Speed of a ride along an axis, from how far it moved in the last tick.
func slide(path: String, axis := 0) -> float:
 var at := node(path).global_position[axis]
 var before: Array = _last_at.get(path, [at, 0])
 _last_at[path] = [at, Engine.get_physics_frames()]
 return (at - before[0]) * 60.0 if Engine.get_physics_frames() - before[1] == 1 else 0.0

func go_with(path: String, offset: Vector3) -> void:
 for frame in 60:
  if broken or flat(top(path, offset) - player.global_position).length() < 0.3:
   break
  steer(top(path, offset))
  await frames()
 stick(Vector2.ZERO)

# Rides toward a hurdle at one side and passes it. The low ones are jumped, the high ones dodged beforehand.
func hurdle(number: int, side: float, next_side: float) -> void:
 if broken:
  return
 var block := node("B4/Hurdle%d" % number)
 var low: bool = block.size.y < 2.0
 for frame in 500:
  steer(top("B4/Train", Vector3(-0.5, 0, side)))
  var gap := block.global_position.x - player.global_position.x
  if gap < (1.9 if low else -1.2):
   break
  await frames()
 if low:
  press("jump")
  await frames(6)
 for frame in 90:
  steer(top("B4/Train", Vector3(-0.5, 0, next_side if player.global_position.x > block.global_position.x + 1.0 else side)))
  await frames()
  if player.is_on_floor() and player.global_position.x > block.global_position.x + 1.0:
   break
 check(player.is_on_floor() and player.global_position.y > 10.0, "hurdle %d passed" % number)

# A miss high up costs one health and goes back to the last checkpoint he touched.
func fall_from(checkpoint: String, over: Vector3, label: String) -> void:
 await settle(spot(checkpoint))
 await frames(5)
 player.global_position = over
 var began := Engine.get_physics_frames()
 await wait_until(func(): return player.global_position.distance_to(spot(checkpoint)) < 1.0, label, 240)
 check(player.Health == player.MaxHealth - 1, "%s: a fall costs one health and %.1f s" % [label, (Engine.get_physics_frames() - began) / 60.0])

func skips3() -> void:
 # The throw works from early to late in the rise.
 for height in [4.0, 4.8, 5.4]:
  await settle(top("B2/Rest", Vector3(0, 0, -2)))
  await wait_for(func(): return dock("B3/Lift"), "lift")
  await go(top("B3/Lift", Vector3(0, 0, -0.3)))
  await wait_for(func(): return node("B3/Lift").position.y > starts["B3/Lift"].y + height, "lift")
  press("jump")
  await frames(12)
  await arrive("B3/Tower", Vector3(0, 0, 4), "thrown to the ledge from %.1f m up" % height)
 # Ways back from the two low floors.
 await settle(Vector3(4.7, -3, -13))
 await go(Vector3(4.7, -3, -15.4))
 press("jump")
 await arrive("B1/WayBack")
 await hop("B1/WayBack", "B1/WayBackLedge")
 await settle(top("B5/Catch", Vector3(-3, 0, -1)))
 await hop("B5/Catch", "B4/Rest", Vector3(-3, 0, 4))
 await fall_from("Hurdles", Vector3(20, 9, -70), "off the train")
 await fall_from("Express", Vector3(30, 19, -30), "between trains")
 await settle(top("B2/Rest", Vector3(0, 0, -2)))
 await wait_for(func(): return dock("B3/Lift"), "lift")
 # The ledge above the lift needs the throw.
 await settle(top("B2/Rest", Vector3(0, 0, -2)))
 await go(top("B3/Lift", Vector3(0, 0, -0.3)))
 await wait_for(func(): return dock("B3/Lift", true), "lift")
 await frames(20)
 press("jump")
 var held := false
 for frame in 50:
  stick(Vector2.UP)
  await frames()
  held = held or int(player.get("GameplayState")) == HANG
 check(not held, "a jump from the lift at rest does not reach the ledge")
 release_all()
 await settle(top("B4/Rest", Vector3(0, 0, 4.4)))
 await cannot_skip(top("B3/Tower", Vector3(4.5, 0, 0)), Vector3(37.4, 9.9, -70), "train")
 await cannot_skip(top("B5/Rest", Vector3(-5, 0, 4)), Vector3(8.5, 20.3, -26), "trains")
 await cannot_skip(top("B2/Rest", Vector3(5, 0, 0)), Vector3(37.4, 9.9, -66), "crossing deck to the lifts")

func route4() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(0, 0, -6))
   await springboard("Clockers1", "B1/Ledge", Vector3(0, 0, -21.8), Vector3(0, 0, 3.5))
   await pass_checkpoint("Stairs"),
  "Stairs": func():
   var lamps := live("Lookouts1")
   await run_off("B1/Ledge", lamps[0].global_position)
   await chain(lamps, false)
   await arrive("B2/Rest", Vector3(0, 0, 2))
   await pass_checkpoint("Stamp"),
  "Stamp": func():
   await go(top("B2/Rest", Vector3(4.5, 0, 0)))
   await dodge_wave("B2/Rest", "Stampers1", Vector3(4.5, 0, 0), 3.3)  # A step below him, so jump early.
   await zip_stamper("Stampers1", "B3/Tower", Vector3(-3.5, 0, 0))
   await pass_checkpoint("Zigzag"),
  "Zigzag": func():
   var lamps := live("Lookouts2")
   await run_off("B3/Tower", lamps[0].global_position)
   await chain(lamps)
   await arrive("B4/Rest", Vector3(0, 0, -5))
   await pass_checkpoint("Everyone"),
  "Everyone": func():
   await springboard("Clockers2", "B5/Ledge", Vector3(22, 20, -18.2), Vector3(0, 0, -2))
   await go(top("B5/Ledge"))
   var lamps := live("Lookouts3")
   await run_off("B5/Ledge", lamps[0].global_position)
   await chain(lamps)
   await arrive("B5/Island", Vector3(2.2, 0, 0))
   await dodge_wave("B5/Island", "Stampers2", Vector3(2.2, 0, 0))
   await zip_stamper("Stampers2", "Goal/Deck", Vector3(2.5, 0, 0)),
 }

func run_off(from: String, target: Vector3) -> void:
 if broken:
  return
 for frame in 200:
  if room(from, way_to(target)) < 0.4:
   break
  stick(way_to(target))
  await frames()
 press("jump")
 await frames(8)

# Waits for the slam, shoots him from where he stands, then bounces high to a ledge.
func zip_stamper(parent: String, ledge: String, offset: Vector3) -> void:
 if broken:
  return
 var robot: Node3D = live(parent)[0]
 var stand := player.global_position
 var ready := false
 for frame in 900:
  steer(stand, 1.0)
  ready = robot.CanBeHurt and robot.Mood == 5
  if ready and player.is_on_floor() and mouth.global_position.distance_to(robot.Center) < 6.8:
   break
  await frames()
 if not check(ready, "waits out the slam"):
  return
 tongue.Fire(robot.Center, (robot.Center - mouth.global_position).normalized())
 if not check(await attached(), "zips to the Stamper"):
  return
 press("jump")
 for frame in 60:
  if dead(robot):
   break
  await frames()
 await arrive(ledge, offset, "bounces off the Stamper to " + ledge)

func skips4() -> void:
 await fall_from("Stairs", Vector3(0, 7, -48), "off the lamp stairs")
 await fall_from("Zigzag", Vector3(22, 17, -46), "off the zigzag")
 await fall_from("Everyone", Vector3(20, 24, -3), "off the last chain")
 # Neither ledge can be had without its robot.
 for spec in [["B1/Ledge", Vector3(0, 0, -22), Vector2.UP], ["B3/Tower", top("B3/Island", Vector3(1.6, 0, 1.6)), Vector2.RIGHT]]:
  for parent in ["Clockers1", "Stampers1"]:
   for robot in live(parent):
    robot.process_mode = Node.PROCESS_MODE_DISABLED
  await settle(spec[1])
  press("jump")
  var held := false
  for frame in 60:
   stick(spec[2])
   await frames()
   held = held or int(player.get("GameplayState")) == HANG
  release_all()
  check(not held, "a jump alone does not reach " + spec[0])
  var side: Vector3 = Vector3(spec[2].x, 0, spec[2].y)
  await settle(spec[1])
  tongue.Fire(player.global_position + side * 6 + Vector3.UP * 4, side)
  check(not await attached(), "the tongue slips off " + spec[0])
 await cannot_skip(top("B1/Ledge", Vector3(0, 0, -5)), Vector3(0, 11.2, -57), "lamp stairs")
 await cannot_skip(top("B3/Tower", Vector3(0, 0, 5.5)), Vector3(22, 19.7, -33.5), "zigzag")

func route5() -> Dictionary:
 return {
  "Start": func():
   await go(Vector3(-2.2, 0, -10.5))
   await stick_and_kick("B1/Pink1", Vector2.RIGHT, Vector3(0, 0, 0.4))
   await arrive("B1/Ledge", Vector3(-3, 0, 0))
   await go(Vector3(5.5, 6, -15.4))
   await go(Vector3(5.5, 4, -20.5))
   await stick_and_kick("B2/Pink1", Vector2.DOWN)
   await stick_and_kick("B2/Pink2", Vector2.LEFT)
   await arrive("B2/Ledge", Vector3(3.5, 0, 0))
   await pass_checkpoint("Chimney"),
  "Chimney": func():
   await go(Vector3(-3.5, 14.8, -28))
   var kicks := await kick_up([Vector2.LEFT, Vector2.RIGHT], Vector3(-3.5, 0, -28), 24.0, "wet chimney")
   await arrive("B3/Ledge", Vector3(-3.5, 0, 0), "chimney climbed in %d kicks" % kicks)
   await pass_checkpoint("Tower"),
  "Tower": func():
   await go(Vector3(3.5, 23.6, -36.8))
   for link in [[1, Vector2.DOWN], [2, Vector2.LEFT], [3, Vector2.UP], [4, Vector2.RIGHT]]:
    await stick_and_kick("B4/Pink%d" % link[0], link[1])
   await arrive("B4/Ledge", Vector3(-3, 0, 3.5))
   await pass_checkpoint("Sign"),
  "Sign": func():
   await go(Vector3(13, 0, -35.2))
   # Any moment works while it is near; take it as it comes past.
   await wait_for(func(): return absf(node("B5/Sign").global_position.x - 13.0) < 1.0, "sliding sign")
   press("jump")
   await frames(16)
   await stick_and_kick("B5/Sign", Vector2.UP)
   await arrive("B5/Ledge", Vector3(0, 0, 2.2))
   await pass_checkpoint("Top"),
  "Top": func():
   await go(Vector3(10.2, 0, -40.3))
   await go(Vector3(6, 0, -39.5))
   await go(Vector3(3.5, 0, -36.8))
   for link in [[1, Vector2.DOWN], [2, Vector2.RIGHT], [3, Vector2.UP]]:
    await stick_and_kick("B6/Pink%d" % link[0], link[1])
   await shoot(node("Goal/Lip").global_position + Vector3(0, 0, 0.3), "the star's ledge")
   await arrive("Goal/Deck", Vector3(0, 0, 2.5)),
 }

func skips5() -> void:
 await fall_from("Sign", Vector3(13, 38, -32.5), "past the sliding sign")
 await fall_from("Top", Vector3(-4, 50, -36), "out of a corner of the tower")
 # Wet walls refuse the tongue, and the second pink of the quarter turn is out of reach from the floor.
 for shot in [["chimney", Vector3(-3.5, 14.8, -28), Vector3(-1.3, 18, -28)], ["tower wall", Vector3(3.5, 23.6, -36.5), Vector3(3.5, 26, -41)], ["star's column", Vector3(10.5, 44.8, -41), Vector3(6.6, 48, -41)]]:
  await settle(shot[1])
  tongue.Fire(shot[2], (shot[2] - mouth.global_position).normalized())
  check(not await attached(), "the tongue does not hold the " + shot[0])
 await settle(Vector3(7.5, 4, -20.5))
 press("jump")
 await wait_for(func(): return player.velocity.y < 1.0 and player.global_position.y > 5.0, "jump", 60)
 var low := node("B2/Pink2").global_position - Vector3(0.06, 1.15, 0)
 check(mouth.global_position.distance_to(low) > tongue.Range, "the second pink is too far from the floor (%.1f m)" % mouth.global_position.distance_to(low))
 await cannot_skip(top("B5/Ledge", Vector3(-3.7, 0, -1)), node("Goal/Lip").global_position, "tower ledge to the star")

func route6() -> Dictionary:
 return {
  "Start": func():
   await go(top("B1/StartDeck", Vector3(0, 0, 3)))
   # The slider takes 6.4 s there and back. Set off so that it meets him.
   await wait_for(func(): return not dock("B1/Slider"), "slider")
   await wait_for(func(): return dock("B1/Slider"), "slider")
   await frames(int(slider_delay * 60.0))
   await skip_along(["B1/StartDeck", "B1/Stone1", "B1/Stone2", "B1/Slider"])
   await wait_for(func(): return absf(node("B1/Slider").global_position.x) < 3.0, "slider")
   await hop("B1/Slider", "B1/Rest", Vector3(0, 0, 1.5))
   await pass_checkpoint("Chimney"),
  "Chimney": func():
   await go(top("B2/Ferry"))
   await wait_for(func(): return dock("B2/Ferry", true), "ferry into the chimney")
   await go(Vector3(0, 3, -82.5))
   var kicks := await kick_up([Vector2.LEFT, Vector2.RIGHT], Vector3(0, 0, -82.5), 12.5, "chimney")
   await arrive("B2/Ledge", Vector3(-3, 0, 0), "chimney climbed in %d kicks" % kicks)
   await pass_checkpoint("Lamps"),
  "Lamps": func():
   var lamps := live("Lookouts1")
   await run_off("B2/Ledge", lamps[0].global_position)
   await chain(lamps)
   await drift(Vector3(26.5, 0, -83.5), 1.5)
   await stick_and_kick("B3/Pink", Vector2.DOWN)
   await arrive("B3/Ledge", Vector3(0, 0, -2.5))
   await pass_checkpoint("Splash"),
  "Splash": func():
   var from := "B3/Ledge"
   for i in [1, 2, 3, 4, 5]:
    await dodge_wave(from, "Stampers1")
    await hop(from, "B4/Pad%d" % i)
    from = "B4/Pad%d" % i
   await dodge_wave(from, "Stampers1")
   await hop(from, "B4/Rest", Vector3(0, 0, -4))
   await pass_checkpoint("Launch"),
  "Launch": func():
   var lamps := live("Lookouts2")
   await fly_off("B5/Ramp", lamps[0].global_position)
   await chain(lamps)
   await drift(Vector3(25.0, 0, 4.0), 2.0)
   await stick_and_kick("B5/Pink", Vector2.RIGHT)
   await arrive("Goal/Deck", Vector3(-2.4, 0, 0)),
 }

var slider_delay := 0.6

# Steer in the air until he stops rising.
func drift(target: Vector3, speed: float) -> void:
 for frame in 60:
  if broken or player.velocity.y < speed:
   break
  steer(target)
  await frames()

func fly_off(from: String, target: Vector3) -> void:
 if broken:
  return
 var lip := node(from).global_position + node(from).global_basis * Vector3(0, 0.3, -node(from).size.z * 0.5)
 for frame in 400:
  if flat(lip - player.global_position).length() < 1.2:
   break
  stick(way_to(lip))
  await frames()
 Input.action_press("crouch")
 await frames(2)
 press("jump")
 await frames(4)
 check(int(player.get("GameplayState")) == 3, "%s: long jump starts" % from)
 Input.action_release("crouch")
 stick(way_to(target))
 await frames(10)

# Waits on a pad until the ring has gone by, hopping it.
func dodge_wave(on: String, parent: String, offset := Vector3.ZERO, lead := 1.8) -> void:
 if broken:
  return
 var robot: Node3D = live(parent)[0]
 Input.action_release("jump")
 for frame in 400:
  var rings := node(parent).get_children().filter(func(n): return "Radius" in n)
  var near := false
  for ring in rings:
   var gap: float = flat(player.global_position - ring.global_position).length() - ring.Radius
   near = near or gap > 0.0
   # A press reaches the frog on the next tick, so it must stay down until then.
   if gap > 0.0 and gap < lead and player.is_on_floor():
    Input.action_press("jump")
  var soon: bool = robot.Mood in [1, 2]
  if player.is_on_floor() and not near and not soon:
   break
  if not near:
   Input.action_release("jump")
  steer(top(on, offset))
  await frames()

func skips6() -> void:
 await fall_from("Lamps", Vector3(20, 13, -83), "off the lamps")
 await fall_from("Splash", Vector3(18, 19, -53), "off the pads")
 await fall_from("Launch", Vector3(26, 25, -8), "short of the last lamps")
 await cannot_skip(top("B2/Ledge", Vector3(4.7, 0, 5)), Vector3(20, 20.5, -78), "lamps")
 await cannot_skip(top("B1/Stone2", Vector3(0, 0, -3.2)), Vector3(0, -0.3, -57.5), "slider")
 await cannot_skip(top("B4/Rest", Vector3(0, 0, 7.5)), Vector3(27.8, 34.9, 0.5), "last flight")
 # From the second lamp, the star's deck is still too high without the pink wall.
 for robot in live("Lookouts2"):
  robot.process_mode = Node.PROCESS_MODE_DISABLED
 await settle(Vector3(26, 32.6, 2.5))
 var held := false
 for frame in 20:
  stick(Vector2.RIGHT)
  await frames()
  held = held or int(player.get("GameplayState")) == HANG
 check(not held, "a high bounce off the last lamp does not reach the star's deck")
 release_all()

# ---------------------------------------------------------------- run

# The skips fall and get hit on purpose. Full health each time, so a defeat never moves him in the middle of one.
func settle(at: Vector3) -> void:
 player.Revive()
 await super(at)

# RetroChallenges.gd drives other scenes with the same moves.
func scene_of(number: int) -> String:
 return COURSES[number - 1]

func all_courses() -> Array[int]:
 return [1, 2, 3, 4, 5, 6]

func load_course(number: int) -> void:
 release_all()
 if is_instance_valid(level):
  level.free()
 course = number
 broken = false
 level = load("res://Scenes/Levels/Challenges/%s.tscn" % scene_of(number)).instantiate()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 player.get_node("CameraPivot").rotation = Vector3.ZERO # W runs north.
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 starts.clear()
 for ride in level.find_children("*", "AnimatableBody3D", true, false):
  starts[str(level.get_path_to(ride))] = ride.position
 await frames(20)

func frames(count := 1) -> void:
 for frame in count:
  await physics_frame
  if tracing and is_instance_valid(player):
   print("TRACE ", player.global_position.snappedf(0.01), " v=", player.velocity.snappedf(0.1), " state=", player.get("GameplayState"), " floor=", player.is_on_floor())

func run() -> void:
 var wanted: Array[int] = []
 var with_skips := true
 for word in OS.get_cmdline_user_args():
  if word.is_valid_int():
   wanted.append(int(word))
  elif word.begins_with("at="):
   begin_at = word.trim_prefix("at=")
  elif word.begins_with("delay="):
   slider_delay = float(word.trim_prefix("delay="))
  elif word == "trace":
   tracing = true
  elif word == "route":
   with_skips = false
 if wanted.is_empty():
  wanted = all_courses()
 for number in wanted:
  routing = true
  await load_course(number)
  var route: Dictionary = call("route%d" % number)
  if begin_at:
   await settle(spot(begin_at))
  begun = Engine.get_physics_frames()
  var active := begin_at.is_empty()
  for part in route:
   active = active or part == begin_at
   if active and not broken:
    var since := Engine.get_physics_frames()
    await route[part].call()
    print("CHALLENGE %d: %s took %.1f s" % [number, part, (Engine.get_physics_frames() - since) / 60.0])
  if not broken:
   for frame in 120:
    if node("Motes/Star").IsCollected:
     break
    steer(node("Motes/Star").global_position)
    await frames()
   check(node("Motes/Star").IsCollected, "the lantern is lit")
   check(level.CollectedMarkers >= level.TotalMarkers * 0.8, "the flies mark the way (%d of %d taken in passing)" % [level.CollectedMarkers, level.TotalMarkers])
   check(player.Health == player.MaxHealth, "without a hit or a fall")
   times.append("%d: %.1f s" % [number, (Engine.get_physics_frames() - begun) / 60.0])
  if with_skips:
   await load_course(number)
   routing = false
   await call("skips%d" % number)
 release_all()
 level.free() # Quitting with a level still loaded crashes Godot now and then.
 await process_frame
 print("CHALLENGE COURSE VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks,
  " times=", times, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
