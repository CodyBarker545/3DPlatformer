extends "res://Tests/BigPlayground.gd"

# Drives the real frog through the outport village: the lanes, the way from the beach to the roofs, the rope bridge, the
# rooftop chain from the red house to the yellow one, and the ways round the chain that must stay closed. One part:
#   Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/VillageLevelCheck.gd -- Chain
# "trace" prints him every tick, "release=25" lets go of every ring that early.
# Places come from the scene that Tools/build_village.py writes. on(x, y, height) is a place on the map: x east, y north.
const VILLAGE := "res://Scenes/Levels/Village.tscn"
var late := -1 # "late=15" waits that many ticks with the last shot of the chain.
const PARTS := ["Lanes", "Roofs", "Bridge", "Chain", "Poles", "Places", "Closed"]

func check(ok: bool, label: String) -> bool:
 if broken:
  return false
 broken = routing and not ok
 checks += 1
 var p := player.global_position
 print("VILLAGE: ", "PASS " if ok else "FAIL ", area, ": ", label, " at x %.1f y %.1f height %.1f" % [p.x, -p.z, p.y])
 if not ok:
  failures.append(area + ": " + label)
  push_error("VILLAGE %s: %s (state=%s velocity=%s)" % [area, label, player.get("GameplayState"), player.velocity])
 return ok

func on(x: float, y: float, height := 0.0) -> Vector3:
 return Vector3(x, height, -y)

func heading(degrees: float) -> Vector3: # As on the map: 0 is east, 90 north.
 return Vector3(cos(deg_to_rad(degrees)), 0, -sin(deg_to_rad(degrees)))

# Houses are a walls piece and a roof piece; the marker Top is the middle of the ridge.
func top(path: String, offset := Vector3.ZERO) -> Vector3:
 return node(path + "/Top").global_position + offset if path.begins_with("Houses/") else super(path, offset)

func reach_of(path: String) -> float:
 return 7.0 if path.begins_with("Houses/") else super(path)

# Runs through places without a jump. Each is x, y and the height of the ground there.
func run_along(places: Array, label: String) -> void:
 if broken:
  return
 var since := Engine.get_physics_frames()
 for place: Vector3 in places:
  var target := on(place.x, place.y, place.z)
  for frame in 400:
   if flat(target - player.global_position).length() < 0.9:
    break
   stick(way_to(target))
   await frames()
  if not check(flat(target - player.global_position).length() < 0.9 and player.is_on_floor() and absf(player.global_position.y - place.z) < 0.45,
    "%s: runs to %.0f, %.0f" % [label, place.x, place.y]):
   return
 stick(Vector2.ZERO)
 print("VILLAGE: %s took %.1f s" % [label, (Engine.get_physics_frames() - since) / 60.0])
 await frames(20)

# Jump from where he is, or from an edge, and come down standing at a height.
func jump_to(edge: Vector3, target: Vector3, label: String, reach := 2.5, slack := 0.5) -> void:
 if broken:
  return
 await run_to(edge, 0.5, 200)
 press("jump")
 for frame in 200:
  steer(target)
  await frames()
  if int(player.get("GameplayState")) == HANG:
   tap_event("move_forward")
  if frame > 5 and player.is_on_floor() and int(player.get("GameplayState")) == 0:
   break
 stick(Vector2.ZERO)
 Input.action_release("jump")
 check(player.is_on_floor() and absf(player.global_position.y - target.y) < slack and flat(target - player.global_position).length() < reach, label)
 await frames(6)

func lanes_part() -> void:
 await settle(spot("Start"))
 await run_along([Vector3(72.4, 4, 18), Vector3(60, 12, 14), Vector3(50, 19, 14), Vector3(36, 16, 9), Vector3(33, 13.4, 9), Vector3(19, 9, 4), Vector3(14, 6, 4),
  Vector3(4, 6, 4), Vector3(-14, 7, 4), Vector3(-25.5, -0.4, 4), Vector3(-26.8, -3, 4), Vector3(-30.5, -11.6, 0.06), Vector3(-24, -13, 0.06), Vector3(-7, -26.5, 0.06)],
  "start to the end of the wharf")
 await pass_checkpoint("Wharf")
 await run_along([Vector3(-30.5, -11.6, 0.06), Vector3(-26.8, -3, 4), Vector3(-25.5, -0.4, 4), Vector3(-14, 7, 4), Vector3(-16, 24, 9), Vector3(4, 20, 9), Vector3(28, 18.4, 9), Vector3(36, 16, 9),
  Vector3(50, 19, 14), Vector3(60, 12, 14), Vector3(72.4, 4, 18)], "wharf back up to the start by the upper lane")
 await settle(on(36, 16, 9))
 await run_along([Vector3(28, 18.4, 9), Vector3(4, 20, 9), Vector3(-16, 24, 9), Vector3(-34, 36, 9), Vector3(-26, 47, 9)], "upper lane to the hayfield")
 await settle(on(50, 19, 14))
 await run_along([Vector3(50.5, 25, 14)], "off the road to the church")
 await settle(on(-25.5, -0.4, 4))
 await run_along([Vector3(-30, -0.9, 4), Vector3(-42, -4, 4), Vector3(-53, -6, 0), Vector3(-43, -26, 0)], "lower lane to the point")
 await settle(on(4, 6, 4))
 await run_along([Vector3(10, 5.6, 4), Vector3(9, -3, 0)], "lane to the beach")
 await settle(on(50, -28, 0))
 await run_along([Vector3(40, -16, 0)], "along the beach")

func store_step(number: int) -> Vector3:
 return top("Steps/Store%d" % number)

func roofs_part() -> void:
 await settle(spot("Beach"))
 var one := store_step(1)
 var two := store_step(2)
 await jump_to(one + Vector3(-2.6, 0, 0.4), one, "from the beach onto the store's first step")
 await run_to(one + heading(-100) * 1.0, 0.4, 100)
 await jump_to(one + heading(80) * 0.7, two, "and the second")
 await run_to(two + heading(170) * 1.0, 0.4, 100)
 var store := node("Houses/Store").global_position
 await jump_to(two + heading(-10) * 0.7, store + heading(170) * 5.0 + heading(80) * 1.9 + Vector3.UP * 9.8, "onto the store's roof")
 await run_along([Vector3(19, -4.2, 9.75)], "along the store")
 await jump_to(on(16.2, -2.6), top("Houses/Shed1"), "to the little teal shed")
 await jump_to(on(12.7, 3.5), on(10, 13, 10.2), "over the lane to the orange roof", 3.0)
 await run_along([Vector3(6.5, 13.4, 10.2)], "along the orange roof")
 await jump_to(on(4.4, 13.2), top("Houses/Blue"), "down to the blue roof", 3.5)
 await run_to(on(-3.6, 13), 0.4)
 await jump_to(on(-5.9, 13.2), top("Houses/Shed2"), "to the plum shed")
 await jump_to(on(-11.7, 13.5), on(-20.5, 18.5, 13.4), "over the lane to the teal roof", 3.5)
 await run_along([Vector3(-26.4, 14.4, 13.4)], "along the teal roof")
 await jump_to(on(-26.8, 12.6), on(-29.5, 6.5, 16.3), "up to the red roof")
 await pass_checkpoint("Roofs")
 # The quick way back up after a miss: from the lane under the chain.
 await settle(on(-9.5, 7.5, 4))
 var since := Engine.get_physics_frames()
 var foot := node("Houses/TealLong").global_position + heading(118) * 12.6
 await run_along([Vector3(-14, 7, 4), Vector3(-16, 24, 9), Vector3(foot.x + 0.6, -foot.z + 0.8, 9), Vector3(-26.4, 14.9, 13.4)], "from the lane up the teal roof")
 await jump_to(on(-26.8, 12.6), on(-29.5, 6.5, 16.3), "and up to the red roof")
 print("VILLAGE: back up from the lane took %.1f s" % ((Engine.get_physics_frames() - since) / 60.0))

func bridge_part() -> void:
 await settle(spot("Point"))
 await run_to(node("Bridge/Plank1").global_position, 0.5)
 var way := node("Island/Top").global_position
 var far := node("Bridge/Plank12").global_position
 await jump_to(node("Bridge/Plank7").global_position + (node("Bridge/Plank7").global_position - node("Bridge/Plank6").global_position) * 0.1, far, "jumps the hole in the bridge", 2.0)
 await run_to(node("Bridge/Plank18").global_position, 0.6)
 check(player.is_on_floor() and player.global_position.y > -0.3, "runs to the end of the bridge")
 await jump_to(on(-31.2, -44, 0), on(-28.5, -45.4, 1), "up onto the island")
 await pass_checkpoint("Island")
 check(player.Health == player.MaxHealth, "without a hit or a fall")
 # And back.
 await run_to(node("Bridge/Plank18").global_position, 0.5)
 await jump_to(far + (far - node("Bridge/Plank13").global_position) * 0.1, node("Bridge/Plank7").global_position, "jumps back over the hole", 2.0)
 # Rock to rock, from the end of the wharf.
 await settle(on(-13, -21.5, 0.06))
 await jump_to(on(-11, -26.6), on(-12.5, -32.6, 0.1), "from the wharf to the first rock", 2.2)
 await jump_to(on(-13.4, -33.6), on(-17, -36.6, 0.1), "to the second rock", 2.2)
 await jump_to(on(-18.2, -37.4), on(-23.5, -42.5, 1), "to the island", 3.5, 1.2)
 check(player.Health == player.MaxHealth, "rock to rock without a fall")
 routing = false
 await fall_from("Point", on(-37.3, -37.4, 0.5), "through the hole")

# Early, middle and late: the angle he lets go of both hooks at, and how many ticks he waits with the last shot once it is in reach.
const TIMINGS := [[40, 0], [20, 0], [60, 0], [40, 8], [40, 20], [20, 15], [60, 15]]

func chain_part() -> void:
 for timing in TIMINGS if release == 0.0 and late < 0 else [[release if release else 40.0, maxi(late, 0)]]:
  await over_the_chain(timing[0], timing[1])
 await lights("Washing")
 # A late one: he falls past the hook's reach, shoots the chimney ahead of him, climbs up and takes the hook from there.
 await to_the_robots(40)
 var pink := node("Chain/Pink")
 var out := pink.global_basis.x.normalized()
 for frame in 24:
  stick(way_to(pink.global_position))
  await frames()
 if await shoot(pink.global_position + out * 0.3 + Vector3.UP * 0.7, "the chimney's top edge"):
  await jump_up_to(top("Chain/StackTop"))
 await off_the_chimney("after a late shot")
 # The short way back in after a miss: from the orange roof over two roofs to the plum shed, and up to the first robot.
 await settle(on(9.5, 13.6, 10.4))
 var since := Engine.get_physics_frames()
 await run_along([Vector3(6.5, 13.4, 10.2)], "after a miss, along the orange roof")
 await jump_to(on(4.4, 13.2), top("Houses/Blue"), "down to the blue roof", 3.5)
 await run_to(on(-3.6, 13), 0.4)
 await jump_to(on(-5.9, 13.2), top("Houses/Shed2"), "to the plum shed")
 await go(top("Houses/Shed2") + heading(-80) * 0.8)
 var lamps := lamps_in_order()
 press("jump")
 await frames(16)
 await chain(lamps)
 if not broken:
  print("VILLAGE: from the orange roof back into the chain took %.1f s" % ((Engine.get_physics_frames() - since) / 60.0))
 await frames(6)
 await straight_to_hook(0)
 await let_go("Chain/Hook2", 40, top("Houses/Yellow") - ring("Chain/Hook2"))
 await come_down(porch(), "lands on the yellow house from there", 17.8)
 # He misses the last hook altogether: a roof catches him, not the lane.
 await to_the_robots(40)
 for frame in 200:
  stick(way_to(ring("Chain/Hook2")))
  await frames()
  if frame > 5 and player.is_on_floor():
   break
 check(player.global_position.y > 7.5 and player.Health == player.MaxHealth, "a miss at the last hook lands on a roof")

func porch() -> Vector3:
 return top("Chain/Porch", heading(-16) * 0.8)

func lamps_in_order() -> Array:
 var lamps := live("Chain/Robots")
 lamps.sort_custom(func(a, b): return a.global_position.x < b.global_position.x)
 return lamps

# From the red roof over the first hook and both robots, and off the second one with a plain bounce.
func to_the_robots(angle: float) -> void:
 await settle(spot("Roofs"))
 await wait_for(func(): return lamps_in_order().size() == 2, "both robots are there")
 await swing_on(node("Houses/Red").global_position + heading(12) * 3.85, "Chain/Hook1")
 await let_go("Chain/Hook1", angle, lamps_in_order()[0].global_position - ring("Chain/Hook1"))
 await chain(lamps_in_order())
 await frames(6)

func over_the_chain(angle: float, wait: int) -> void:
 await settle(spot("Roofs"))
 begun = Engine.get_physics_frames()
 await to_the_robots(angle)
 await straight_to_hook(wait)
 await let_go("Chain/Hook2", angle, top("Houses/Yellow") - ring("Chain/Hook2"))
 await come_down(porch(), "lands on the yellow house, letting go at %d degrees, last shot %d ticks late" % [angle, wait], 17.8)
 check(player.Health == player.MaxHealth, "without a hit or a fall")
 if not broken:
  print("VILLAGE: the chain took %.1f s" % ((Engine.get_physics_frames() - begun) / 60.0))

# From the second robot straight on to the last hook, as anyone would.
func straight_to_hook(wait: int) -> void:
 var hook := ring("Chain/Hook2")
 for frame in 90:
  if broken or mouth.global_position.distance_to(hook) < tongue.Range - 0.6 and player.velocity.y < 3.0:
   break
  stick(way_to(hook))
  await frames()
 for frame in wait:
  stick(way_to(hook))
  await frames()
 await catch_ring("Chain/Hook2")

func off_the_chimney(label: String) -> void:
 var way := Vector3(ring("Chain/Hook2").x - top("Chain/StackTop").x, 0, ring("Chain/Hook2").z - top("Chain/StackTop").z).normalized()
 await go(top("Chain/StackTop") - way * 0.8)
 await swing_on(top("Chain/StackTop") + way * 1.4, "Chain/Hook2", 4)
 await let_go("Chain/Hook2", 40, top("Houses/Yellow") - ring("Chain/Hook2"))
 await come_down(porch(), "lands on the yellow house from the chimney's top, " + label, 17.8)

func jump_up_to(target: Vector3) -> void:
 for frame in 120:
  steer(target)
  await frames()
  if int(player.get("GameplayState")) == HANG:
   tap_event("move_forward")
  if player.is_on_floor() and int(player.get("GameplayState")) == 0:
   break
 stick(Vector2.ZERO)
 check(player.is_on_floor() and absf(player.global_position.y - target.y) < 0.3, "climbs onto the chimney")
 await frames(10)

func let_go(path: String, angle: float, way: Vector3) -> void:
 if check(player.IsSwinging, path + ": still swings"):
  var caught := Engine.get_physics_frames()
  await super(path, angle, way)
  check(player.global_position.distance_to(ring(path)) < 10.0 and Engine.get_physics_frames() - caught < 230, path + ": lets go in good time")

func poles_part() -> void:
 await settle(spot("Start"))
 await run_to(on(71, -0.4), 0.8)
 await swing_on(on(67.9, 2.9), "Poles/Hook1")
 for i in [2, 3, 4, 5]:
  await let_go("Poles/Hook%d" % (i - 1), 40, ring("Poles/Hook%d" % i) - ring("Poles/Hook%d" % (i - 1)))
  for frame in 60: # Shot from above, a ring only drags him round. Wait until he is well below it.
   if mouth.global_position.y < ring("Poles/Hook%d" % i).y - 1.5:
    break
   steer(ring("Poles/Hook%d" % i))
   await frames()
  await next_ring("Poles/Hook%d" % i)
 await let_go("Poles/Hook5", 35, heading(185))
 await come_down(on(17, 17.6, 9), "from the last hook into the village", 8.5)

func places_part() -> void:
 for one in get_nodes_in_group("playground_station") + get_nodes_in_group("enemy_arena"):
  await settle(one.global_position)
  check(player.is_on_floor() and player.global_position.distance_to(one.global_position) < 0.3, "%s has a floor" % one.name)
 for one in get_nodes_in_group("playground_checkpoints"):
  await settle(one.global_position)
  await frames(3)
  check(player.is_on_floor() and str(level.get("ActiveCheckpoint")) == str(one.name), "checkpoint %s works" % one.name)
 var goals := get_nodes_in_group("village_goal")
 check(goals.size() == 3, "three empty places for the goals to come")
 for one in goals:
  await settle(one.global_position)
  check(player.is_on_floor() and player.global_position.distance_to(one.global_position) < 0.4, "%s can be stood on" % one.name)
  var head := player.global_position + Vector3.UP * 2.0
  check(player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(head, head + Vector3.UP * 40.0, 1)).is_empty(), "%s is not inside anything" % one.name)
 check(node("Motes").find_children("*", "", false, false).filter(func(n): return "LightTime" in n).size() == 2, "two squeezeboxes so far")

# Where he can shoot the first robot from without the first hook. From the plum shed is meant: it is the way back in.
func robot_from_the_roofs() -> void:
 for roof in ["Shed2", "TealLong", "Blue"]:
  var lamp: Node3D = lamps_in_order()[0]
  var from := top("Houses/" + roof)
  var way := flat(lamp.global_position - from).normalized()
  await settle(from)
  for frame in 200: # To the edge.
   var ahead := player.global_position + Vector3(way.x, 0, way.y) * 0.6
   if player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(ahead + Vector3.UP, ahead + Vector3.DOWN * 1.5, 1, [player.get_rid()])).is_empty():
    break
   stick(way)
   await frames()
  press("jump")
  var near := INF
  for frame in 45:
   stick(way)
   await frames()
   near = minf(near, mouth.global_position.distance_to(holds(lamp)))
  release_all()
  print("VILLAGE: from the %s roof the first robot is %.1f m from his mouth at best" % [roof, near])
  if roof != "Blue": # From the blue one only a perfect shot would do.
   check(near < tongue.Range - 0.5, "the first robot is in reach from the %s roof" % roof)

# Ways round the chain that must stay closed. The numbers are the highest a jump and a shot get him, 11.9 m.
func closed_part() -> void:
 await robot_from_the_roofs()
 var pink := node("Chain/Pink").global_position + Vector3.DOWN * 1.0
 for roof in ["Blue", "Orange", "Shed2"]:
  check(minf(pink.y, ring("Chain/Hook2").y) - top("Houses/" + roof).y > 11.9, "%s roof is too low for the chimney's pink and the last hook" % roof)
 for place in [on(27, 8.6, 4), on(37, 3, 9), on(17, -4.6, 9.6), on(17, 5, 4)]:
  await settle(place)
  press("jump")
  await frames(16)
  var roof := top("Houses/Yellow")
  var wet := node("Houses/Yellow/Wet")
  var from := mouth.global_position
  var middle := Vector3(roof.x, 16.5, roof.z)
  var hit := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, middle, 1, [player.get_rid()]))
  if not check(not hit.is_empty() and hit.collider == wet, "sees the yellow house's wet wall"):
   continue
  tongue.Fire(hit.position, (hit.position - from).normalized())
  check(not await attached(), "the tongue slips off it (%.1f m)" % from.distance_to(hit.position))
  release_all()
 # Off the nearest hooks on the road.
 for angle in [35, 50, 65]:
  for number in [4, 5]:
   var from := ring("Poles/Hook%d" % number)
   var way := flat(top("Houses/Yellow") - from).normalized()
   var back := from - Vector3(way.x, 0, way.y) * 6.0 + Vector3.DOWN * 4.0
   await settle(back)
   player.velocity = Vector3(way.x * 12.0, 0, way.y * 12.0)
   if not check(await shoot(from, "hook %d" % number), "hook %d catches" % number):
    continue
   release = angle
   await let_go("Poles/Hook%d" % number, angle, Vector3(way.x, 0, way.y))
   release = 0.0
   var high := false
   for frame in 150:
    steer(top("Houses/Yellow"))
    await frames()
    high = high or int(player.get("GameplayState")) in [4, 5, 6] and player.global_position.y > 15.0
    if frame > 5 and player.is_on_floor():
     break
   check(not high and player.global_position.y < 17.0, "from road hook %d, let go at %d degrees, he does not get onto the yellow roof" % [number, angle])
   release_all()
 # Nobody can stand on the church tower, and dive from there.
 for side in 8:
  await settle(top("Houses/Tower") + heading(side * 45.0) * (2.0 if side % 2 else 1.9) + Vector3.UP * 2.0)
  var stood := false
  for frame in 90:
   await frames()
   stood = stood or player.is_on_floor() and player.global_position.y > 28.0
  check(not stood, "slides off the church tower")
 # A long dive off the church.
 for house in ["Church"]:
  var goal := top("Houses/Yellow")
  var from := top("Houses/" + house) + Vector3.UP * 0.1
  var way := flat(goal - from).normalized()
  # On the ridge he sees: the finished church is lower than the grey one was.
  var ridge := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from + Vector3.UP * 3.0, from + Vector3.DOWN * 8.0, 1, [player.get_rid()]))
  check(not ridge.is_empty() and ridge.position.y > goal.y, "the %s has a roof above the yellow one" % house.to_lower())
  from = ridge.position + Vector3.UP * 0.1
  await settle(from)
  for frame in 200: # To the edge, and off it at the last moment.
   var ahead := player.global_position + Vector3(way.x, 0, way.y) * 0.7
   var floor_ahead := player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(ahead + Vector3.UP, ahead + Vector3.DOWN * 1.5, 1, [player.get_rid()]))
   if floor_ahead.is_empty():
    break
   stick(way)
   await frames()
  print("VILLAGE: dives off the %s at %s" % [house, player.global_position])
  Input.action_press("crouch")
  await frames(2)
  press("jump")
  var reached := false
  for frame in 300:
   stick(way_to(goal))
   await frames()
   if frame > 6 and (player.is_on_floor() or int(player.get("GameplayState")) in [4, 5, 6]):
    reached = player.global_position.y > 15.5
    break
  release_all()
  check(not reached, "a long dive off the %s does not reach the yellow roof" % house.to_lower())
 check(top("Houses/Yellow").y - 0.6 - top("Houses/Store").y > 5.6, "the store is too low for a somersault to the yellow roof")

var trial := ""

func level_path() -> String:
 return trial if trial else VILLAGE

func parts() -> Array:
 return PARTS

func load_level() -> void:
 release_all()
 if is_instance_valid(level):
  level.free()
 broken = false
 level = load(level_path()).instantiate()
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

func run() -> void:
 var words := OS.get_cmdline_user_args()
 tracing = "trace" in words
 for word in words:
  if word.begins_with("scene="): # A trial build somewhere else.
   trial = word.trim_prefix("scene=")
  if word.begins_with("late="):
   late = int(word.trim_prefix("late="))
  if word.begins_with("release="):
   release = float(word.trim_prefix("release="))
 var wanted: Array = parts().filter(func(part): return part in words)
 for part in wanted if wanted else parts():
  area = part
  await load_level()
  routing = part not in ["Places", "Closed"]
  await call(part.to_lower() + "_part")
  release_all()
 print("VILLAGE LEVEL VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
