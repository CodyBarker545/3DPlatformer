extends "res://Tests/VillageLevelCheck.gd"

# Drives the real frog up the outport village's lighthouse, part by part and once in a row, down the line to the wharf,
# back up after a miss, and tries to skip up the outside. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/VillageLighthouseCheck.gd -- Weights
# "trace" prints him every tick, "release=25" lets go of the rings that early, "village" runs it in the whole village.
# Places come from the scene that Tools/build_village_lighthouse.py writes. here(angle, distance, height) is a place on the tower:
# 0 is east, 90 north, the height counts from the grass.
const ALONE := "res://Scenes/Levels/VillageLighthouse.tscn"
const TOWER_PARTS := ["Stairs", "Weights", "Swings", "Gears", "Lamp", "Whole", "Misses", "Closed", "View"]
const DOOR := 11.0
const WINDOW := 20.0
const GEARS := 26.5
const LAMP := 34.8
var scene_path := ALONE
var began := 0

func here(angle: float, far: float, high: float) -> Vector3:
 return node("Lighthouse").global_position + Vector3(cos(deg_to_rad(angle)) * far, high, -sin(deg_to_rad(angle)) * far)

func height() -> float:
 return player.global_position.y - node("Lighthouse").global_position.y

func angle() -> float:
 var off := player.global_position - node("Lighthouse").global_position
 return fposmod(rad_to_deg(atan2(-off.z, off.x)), 360.0)

func part(name: String) -> String:
 return "Lighthouse/" + name

func state() -> int:
 return int(player.get("GameplayState"))

func start_name() -> String:
 return "Start" if scene_path == ALONE else "Island"

func clock(label: String) -> void:
 if not broken:
  print("VILLAGE: %s took %.1f s" % [label, (Engine.get_physics_frames() - began) / 60.0])
 began = Engine.get_physics_frames()

# Follows places round the tower, on foot.
func walk_round(places: Array) -> void:
 for place: Vector3 in places:
  await run_to(here(place.x, place.y, place.z), 0.9)

# Flies to a place and stands there, climbing if he catches the edge.
func up_on(target: Callable, label: String, reach := 3.0, limit := 200) -> void:
 if not broken:
  await land(target, NAN, label, reach, limit)

func riding(name: String) -> Callable:
 return func(): return top(part(name))

# ---------------------------------------------------------------- A

func stairs_up() -> void:
 await run_to(here(150, 12.4, 0), 0.8)
 for i in 4:
  if broken:
   return
  if player.global_position.y < top(part("Step%d" % (i + 1))).y - 0.3:
   press("jump")
  await up_on(func(): return top(part("Step%d" % (i + 1))), "step %d" % (i + 1), 1.6)
 var pink := node(part("HoldPink"))
 await run_to(here(181.5, 10.7, 2.4), 0.5)
 press("jump")
 await frames(8)
 if await shoot(pink.global_position + pink.global_basis.z * 0.31 + Vector3.UP * 0.15, "the broken stair"):
  await up_on(func(): return top(part("Hold")), "climbs onto the broken stair", 2.6)
 await run_to(here(224, 10.7, 6.4), 0.5)
 press("jump")
 await up_on(func(): return here(246.5, 10.7, 8.5), "hops to the metal shelf", 1.8)
 await run_to(here(249, 10.7, 8.5), 0.5)
 press("jump")
 await up_on(func(): return here(266, 10.7, DOOR), "climbs onto the first balcony", 3.0)
 await walk_round([Vector3(275, 10.7, DOOR)])
 await pass_checkpoint("Door")

func stairs_part() -> void:
 await settle(spot(start_name()))
 began = Engine.get_physics_frames()
 await stairs_up()
 clock("A, the stairs,")
 check(player.Health == player.MaxHealth, "without a hit or a fall")

# ---------------------------------------------------------------- B

func onto_weight() -> void:
 await run_to(here(285, 6.0, DOOR), 0.8)
 await wait_for(func(): return dock(part("Weight1")), "the first weight comes down")
 var low := top(part("Weight1"))
 await run_to(low + flat3(player.global_position - low).normalized() * 2.6, 0.5)
 press("jump")
 await up_on(riding("Weight1"), "onto the first weight", 2.4)

func flat3(v: Vector3) -> Vector3:
 return Vector3(v.x, 0, v.z)

func kick_wall() -> Vector3: # The place on the wall across from the second weight.
 return here(108, 7.8, 16.0)

func weights_up() -> void:
 await onto_weight()
 var wall := kick_wall()
 var edge := func(): return top(part("Weight1")) + flat3(wall - top(part("Weight1"))).normalized() * 1.0
 for frame in 900:
  if broken or dock(part("Weight1"), true):
   break
  steer(edge.call())
  await frames()
 await up_and_over(wall)
 await up_on(riding("Weight2"), "kicks off the wall and catches the second weight", 2.8)
 await stay(part("Weight2"), Vector3.ZERO, func(): return top(part("Weight2")).y - node("Lighthouse").global_position.y > 19.6, "rides it up")
 if await_jump(here(303, 6.4, WINDOW)):
  await up_on(func(): return here(303, 6.4, WINDOW), "over to the window", 3.0)
 await walk_round([Vector3(303, 9.0, WINDOW)])
 await pass_checkpoint("Window")

func await_jump(_target: Vector3) -> bool:
 if broken:
  return false
 press("jump")
 return true

# From the first weight to the wall, and off it.
func up_and_over(wall: Vector3) -> void:
 if broken:
  return
 press("jump")
 for frame in 90:
  if player.IsWallSliding:
   break
  stick(way_to(wall))
  await frames()
 if not check(player.IsWallSliding, "reaches the wall"):
  return
 await frames(4)
 await kick("the wall")
 await frames(2)

func weights_part() -> void:
 for late_by in [0, 45, 90, 135, 180]: # Whatever the weights are doing when he comes in.
  await settle(spot("Door"))
  await frames(late_by)
  began = Engine.get_physics_frames()
  await weights_up()
  clock("B, the weights,")
 # He keeps the first weight's speed when he jumps off it.
 await settle(spot("Door"))
 await onto_weight()
 await wait_for(func(): return dock(part("Weight1")), "it comes down")
 await wait_for(func(): return top(part("Weight1")).y - node("Lighthouse").global_position.y > 12.8, "it is halfway up")
 var from := player.global_position.y
 press("jump")
 var most := 0.0
 for frame in 60:
  await frames()
  most = maxf(most, player.global_position.y - from)
 check(most > 2.4, "a jump off a rising weight goes higher, %.1f m" % most)

# ---------------------------------------------------------------- C

func swings_up() -> void:
 var cradle := top(part("Cradle"))
 var hook1 := part("Hook1")
 var hook2 := part("Hook2")
 await run_to(here(316, 11.2, WINDOW), 0.7)
 await swing_on(here(324.5, 11.9, WINDOW), hook1)
 await let_go(hook1, 40, cradle - ring(hook1))
 await up_on(func(): return cradle, "lands on the painter's cradle", 2.8, 260)
 var goal := here(103, 10.9, GEARS)
 var way := flat3(ring(hook2) - cradle).normalized()
 await go(cradle - way * 1.2)
 await swing_on(cradle + way * 1.8, hook2)
 await let_go(hook2, 45, goal - ring(hook2))
 await up_on(func(): return goal, "swings on to the third balcony", 5.0, 260)
 await pass_checkpoint("Gears")

func swings_part() -> void:
 await settle(spot("Window"))
 began = Engine.get_physics_frames()
 await swings_up()
 clock("C, the swings,")
 check(player.Health == player.MaxHealth, "without a hit or a fall")

# ---------------------------------------------------------------- D

func gear_top(name: String) -> Vector3:
 return top(part(name))

# Hops from where he is to a gear when one of its arms, or the space over it, is in reach.
func hop_gear(to: String, label: String, reach: float) -> void:
 if broken:
  return
 var from := player.global_position
 press("jump")
 await up_on(func(): return arm_near(to, from), label, reach)

# The middle of the arm that points most nearly at a place.
func arm_near(name: String, from: Vector3) -> Vector3:
 var gear := node(part(name))
 var best := gear_top(name)
 if name != "Gear2":
  return best
 var off := flat3(from - gear.global_position).normalized()
 var most := -2.0
 for i in 4:
  var arm: Vector3 = gear.global_basis * Vector3(cos(i * PI / 2), 0, sin(i * PI / 2))
  if arm.dot(off) > most:
   most = arm.dot(off)
   best = gear_top(name) + arm * 2.3
 return best

func arm_faces(name: String, from: Vector3) -> float: # How well an arm points at him, 1 is straight.
 var gear := node(part(name))
 return flat3(arm_near(name, from) - gear.global_position).normalized().dot(flat3(from - gear.global_position).normalized())

func toward_from(name: String, to: Vector3, far: float) -> Vector3:
 return gear_top(name) + flat3(to - gear_top(name)).normalized() * far

func gears_up() -> void:
 await run_to(here(116, 6.4, GEARS), 0.8)
 var one := gear_top("Gear1")
 await run_to(toward_from("Gear1", player.global_position, 3.4), 0.5)
 press("jump")
 await up_on(func(): return gear_top("Gear1"), "onto the first gear", 2.4)
 var wait_at := toward_from("Gear1", gear_top("Gear2"), 1.6)
 for frame in 900:
  if broken or frame > 20 and arm_faces("Gear2", player.global_position) > 0.985:
   break
  steer(wait_at)
  await frames()
 await hop_gear("Gear2", "hops onto an arm of the second gear", 3.0)
 # In to the middle, then out along an arm to the third gear when it points there.
 for frame in 900:
  var arm := arm_near("Gear2", gear_top("Gear3"))
  var faces := arm_faces("Gear2", gear_top("Gear3"))
  if broken or faces > 0.97 and flat(player.global_position - arm).length() < 0.7:
   break
  steer(arm if faces > 0.8 else gear_top("Gear2"))
  await frames()
 await hop_gear("Gear3", "hops onto the third gear", 2.0)
 var out := here(rim_angle(), 8.2, LAMP)
 await frames(6)
 press("jump")
 await up_on(func(): return out, "climbs out beside the lamp", 3.5)
 await pass_checkpoint("Lamp")

func rim_angle() -> float: # The edge nearest the third gear.
 var off := gear_top("Gear3") - node("Lighthouse").global_position
 return fposmod(rad_to_deg(atan2(-off.z, off.x)), 360.0)

func gears_part() -> void:
 for late_by in [0, 70, 140, 210, 280]:
  await settle(spot("Gears"))
  await frames(late_by)
  began = Engine.get_physics_frames()
  await gears_up()
  clock("D, the gears,")

# ---------------------------------------------------------------- E

func lamp_up() -> void:
 var lamp := node(part("Lamp"))
 if not broken:
  check(lamp.Lit == 0.0, "the lamp is dark")
 await walk_round([Vector3(225, 8.7, LAMP)])
 await lights("Light")
 await frames(120)
 var beam: Node3D = lamp.get_node("Beam")
 var turned := beam.rotation.y
 await frames(30)
 check(lamp.Lit == 1.0 and beam.visible and absf(wrapf(beam.rotation.y - turned, -PI, PI)) > 0.1, "the lamp glows and its beam turns")

func line_down() -> void:
 await walk_round([Vector3(170, 8.7, LAMP), Vector3(140, 8.7, LAMP), Vector3(110, 8.7, LAMP), Vector3(85, 8.7, LAMP)])
 began = Engine.get_physics_frames()
 await run_to(top(part("Raft")), 0.5)
 var farthest := 0.0
 for frame in 700:
  if broken or dock(part("Raft"), true):
   break
  steer(top(part("Raft")))
  await frames()
  farthest = maxf(farthest, absf(player.global_position.y - top(part("Raft")).y))
 check(player.is_on_floor() and farthest < 0.3, "rides the line all the way down (%.2f m off it at most)" % farthest)
 await run_to(on(-26.5, -11.4, 0.06), 0.6)
 check(player.is_on_floor() and absf(player.global_position.y - 0.06) < 0.1, "steps off onto the wharf")
 clock("the line")
 await pass_checkpoint("Wharf")

func lamp_part() -> void:
 await settle(spot("Lamp"))
 began = Engine.get_physics_frames()
 await lamp_up()
 await line_down()
 check(player.Health == player.MaxHealth, "without a hit or a fall")
 # The raft goes back up and waits there, for the next time.
 await wait_for(func(): return dock(part("Raft")), "the raft goes back up")
 # Jumping off halfway keeps its speed and does no harm.
 await settle(top(part("Raft")))
 await wait_for(func(): return node(part("Raft")).position.distance_to(starts[part("Raft")]) > 20.0, "halfway down")
 var speed := flat(player.velocity).length()
 press("jump")
 await frames(6)
 Input.action_release("jump")
 check(flat(player.get_real_velocity()).length() > 3.0, "jumping off it he keeps its speed, %.1f m/s" % flat(player.get_real_velocity()).length())

func whole_part() -> void:
 await settle(spot(start_name()))
 var first := Engine.get_physics_frames()
 await stairs_up()
 await weights_up()
 await swings_up()
 await gears_up()
 await lamp_up()
 await line_down()
 check(player.Health == player.MaxHealth, "without a hit or a fall")
 if not broken:
  print("VILLAGE: the whole climb and the line down took %.1f s" % ((Engine.get_physics_frames() - first) / 60.0))

# ---------------------------------------------------------------- a miss

func drops(label: String, floor_height: float) -> void:
 for frame in 240:
  stick(Vector2.ZERO)
  await frames()
  if frame > 5 and player.is_on_floor() and height() < floor_height + 0.3:
   break
 check(player.is_on_floor() and absf(height() - floor_height) < 0.2 and player.Health == player.MaxHealth, label)

func misses_part() -> void:
 # B: he misses the second weight, lands on the floor of the same room and starts again.
 await settle(spot("Door"))
 await onto_weight()
 player.global_position = top(part("Weight2")) + flat3(here(100, 7, 0) - here(0, 0, 0)).normalized() * 3.2
 player.velocity = Vector3.ZERO
 began = Engine.get_physics_frames()
 await drops("a miss at the weights lands on the floor of that room", DOOR)
 await weights_up()
 clock("back up to the window after a miss")
 # D: off the third gear.
 await settle(spot("Gears"))
 player.global_position = here(rim_angle() + 60, 5.0, 33.0)
 player.velocity = Vector3.ZERO
 began = Engine.get_physics_frames()
 await drops("a miss at the gears lands on the floor under them", GEARS)
 await gears_up()
 clock("back up to the lamp after a miss")
 # And from the lamp's floor through the hole.
 await settle(here(340, 5.6, LAMP))
 await drops("off the lamp's floor he lands under the gears", GEARS)
 # A: onto the grass, C: into the sea and back to the window.
 await settle(here(200, 10.7, 5.0))
 await drops("a miss at the stairs lands on the grass", 0.0)
 routing = false
 for place in [here(340, 12.6, 19), here(0, 12, 19), here(15, 13.2, 21), here(50, 13.5, 22), here(70, 12.6, 23), here(85, 12.5, 24), here(330, 10.5, 18)]:
  await fall_from("Window", place, "a miss at the swings")

# ---------------------------------------------------------------- skips up the outside

func closed_part() -> void:
 routing = false
 var wall := node(part("Wall"))
 # Everything he can stand on outside, and the tongue as high as it goes from there: straight up, and round the corner.
 var spots := {"the grass": [Vector3(150, 10.9, 0), Vector3(200, 11.5, 0), Vector3(250, 11, 0), Vector3(120, 11.4, 0)],
  "the broken stair": [Vector3(221, 10.7, 6.4)], "the metal shelf": [Vector3(246, 10.7, 8.5)],
  "the first balcony": [Vector3(265, 10.7, DOOR), Vector3(297, 11.7, DOOR)], "the second balcony": [Vector3(322, 11.5, WINDOW), Vector3(296, 11.5, WINDOW)],
  "the painter's cradle": [Vector3(30, 13.6, 22.8)], "the third balcony": [Vector3(98, 11.5, GEARS), Vector3(134, 11.5, GEARS)]}
 for label in spots:
  for place: Vector3 in spots[label]:
   var most := place.z
   for shot in 14:
    await settle(here(place.x, place.y, place.z))
    if shot >= 7: # Run at the wall first and kick off it, then shoot.
     press("jump")
     for frame in 40:
      stick(way_to(here(place.x, 0, 0)))
      await frames()
      if player.IsWallSliding:
       press("jump")
       await frames(14)
       break
    else:
     press("jump")
     await frames(18)
    # The highest dry thing in reach: tries every way up from here.
    var aim := highest_dry(shot % 7)
    tries = ["%s, try %d" % [label, shot]]
    if aim.is_finite():
     fire_at(aim)
    for frame in 170:
     # Pulled up, he kicks whatever he can and steers back in for another go.
     if player.IsWallSliding:
      tries.append("kick %.1f" % height())
      press("jump")
      await frames(16)
      var next := highest_dry(shot % 7)
      if next.is_finite() and tongue.CanFire:
       fire_at(next)
     stick(way_to(here(angle(), 0, 0)))
     await frames()
     if state() == HANG:
      tap_event("move_forward")
     if height() > most:
      most = height()
      best_try = " / ".join(tries)
     if frame > 20 and player.is_on_floor() and not tongue.IsAttached:
      break
   # The next floor of the climb over this one. Where the next step is meant to be in reach, it does not count.
   var next_floor: float = {"the grass": DOOR, "the broken stair": WINDOW, "the metal shelf": WINDOW, "the first balcony": WINDOW, "the second balcony": GEARS,
    "the painter's cradle": LAMP, "the third balcony": LAMP}[label]
   check(most < next_floor - 0.1, "from %s at %.0f degrees no shot or kick gets him to %.1f m (%.1f at most)" % [label, place.x, next_floor, most])
   if most >= next_floor - 0.1:
    print("VILLAGE:   how: ", best_try)
 check(wall.is_in_group("tongue_slick"), "the tower's metal refuses the tongue")
 for place in [Vector3(200, 11.5, 0), Vector3(297, 11.0, DOOR), Vector3(98, 11, GEARS)]:
  await settle(here(place.x, place.y, place.z))
  var target := here(place.x, 9.0, place.z + 4.0)
  tongue.Fire(target, (target - mouth.global_position).normalized())
  check(not await attached(), "the tongue slips off the wall at %.0f degrees, %.0f m up" % [place.x, place.z + 4.0])
 # Inside: from the floors, the tongue finds nothing above but the ceiling.
 for floor_height in [DOOR, GEARS]:
  for turn in range(0, 360, 30):
   await settle(here(turn, 4.5, floor_height))
   var aim := highest_dry(turn / 30)
   check(not aim.is_finite() or aim.y < here(0, 0, floor_height).y + 0.5 or aim.y > here(0, 0, floor_height).y + 14.0, "nothing to shoot from the room at %.1f m, at %d degrees" % [floor_height, turn])

var tries: Array[String] = []
var best_try := ""

func fire_at(aim: Vector3) -> void:
 var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(mouth.global_position, aim + (aim - mouth.global_position).normalized() * 0.2, 1, [player.get_rid()]))
 tries.append("shoots %s at %.1f from %.1f" % [hit.collider.name if hit else &"nothing", aim.y - node("Lighthouse").global_position.y, height()])
 tongue.Fire(aim, (aim - mouth.global_position).normalized())

# The highest thing the tongue sticks to within its reach. sweep picks one of seven fans of directions.
func highest_dry(sweep: int) -> Vector3:
 var from := mouth.global_position
 var space := player.get_world_3d().direct_space_state
 var best := Vector3.INF
 for turn in range(0, 360, 7):
  for lift in range(8, 88, 5):
   var spin := deg_to_rad(turn + sweep)
   var tilt := deg_to_rad(lift + sweep * 0.7)
   var way := Vector3(cos(spin) * cos(tilt), sin(tilt), sin(spin) * cos(tilt))
   var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * tongue.Range, 1, [player.get_rid()]))
   if hit.is_empty() or hit.collider.is_in_group("tongue_slick"):
    continue
   if not best.is_finite() or hit.position.y > best.y:
    best = hit.position
 return best

# ---------------------------------------------------------------- the camera

# Puts the real camera behind him at places on the way, looking the way on, and measures how far back it can stand.
func view_part() -> void:
 routing = false
 var close: Array[String] = []
 var ways := {
  "in at the door": [Vector3(285, 8.0, DOOR), 105.0], "in the middle of the weights room": [Vector3(0, 0.5, DOOR), 105.0],
  "at the first weight": [Vector3(300, 3.0, DOOR), 150.0], "on the first weight, to the wall": [Vector3(121, 4.4, 14.2), 80.0],
  "on the second weight, to the window": [Vector3(29, 1.2, 20.6), 303.0], "on the sill, looking back": [Vector3(303, 6.4, WINDOW), 123.0],
  "at the window": [Vector3(311, 10.6, WINDOW), 25.0], "on the cradle": [Vector3(30, 13.6, 22.8), 95.0],
  "in at the gears": [Vector3(116, 7.4, GEARS), 296.0], "on the first gear": [Vector3(171, 3.5, 28.3), 300.0],
  "on the second gear": [Vector3(17, 3.5, 30.2), 240.0], "on the third gear": [Vector3(276, 4.0, 32.2), 276.0],
  "by the lamp": [Vector3(248, 8.7, LAMP), 150.0], "at the line": [Vector3(80, 8.7, LAMP), 85.0]}
 for label in ways:
  await settle(here(ways[label][0].x, ways[label][0].y, ways[label][0].z))
  var far := await look(ways[label][1])
  print("VILLAGE: camera %s: %.1f m" % [label, far])
  if far < 4.0:
   close.append("%s %.1f" % [label, far])
 check(close.is_empty(), "the camera keeps 4 m or more everywhere on the way %s" % str(close))

func look(degrees: float) -> float:
 var arm := player.get_node("CameraPivot/SpringArm3D")
 arm.LookAlong(heading(degrees))
 var still := player.global_position
 for frame in 3:
  player.global_position = still
  player.velocity = Vector3.ZERO
  await frames()
 return camera.global_position.distance_to(arm.global_position)

func level_path() -> String:
 return trial if trial else scene_path

func parts() -> Array:
 return TOWER_PARTS

func run() -> void:
 if "village" in OS.get_cmdline_user_args():
  scene_path = VILLAGE
 await super()
