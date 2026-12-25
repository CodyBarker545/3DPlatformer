extends "res://Tests/ChallengeCourseCheck.gd"

# Godot .NET --headless --path Game --script res://Tests/BossArenaCheck.gd
# Drives the real frog around the lobster's arena with the boss taken out: in from the pier, onto every piece in
# every round's layout, a lap of each, and off the edge. "Worst" is a round with everything breakable from the
# rounds before smashed. The last part puts the boss back, if the scene has him:
# standing still must be answered everywhere, and losing must start the fight again.
# Places and sizes are read from the scene that Tools/build_boss_arena.py writes.
# Give layout names to run only those: -- round1 round3worst. "-- falls" counts hits just after a fall.
const ARENA := "res://Scenes/Levels/BossArena.tscn"
const LAYOUTS := {"round1": [0, false], "round2": [1, false], "round2worst": [1, true], "round3": [2, false], "round3worst": [2, true]}

var pieces: Array = []
var layout := "start"

func check(ok: bool, label: String) -> bool:
 checks += 1
 print("ARENA CHECK: ", "PASS " if ok else "FAIL ", layout, "  ", label, " position=", player.global_position.snappedf(0.01))
 if not ok:
  failures.append(layout + ": " + label)
 return ok

func open_level(with_boss: bool) -> void:
 if level:
  release_all()
  level.queue_free()
  await frames(2)
 level = load(ARENA).instantiate()
 if not with_boss and level.has_node("Boss"):
  level.get_node("Boss").free()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 player.get_node("CameraPivot").rotation = Vector3.ZERO
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 pieces = level.get_node("Pieces").get_children().filter(func(p): return p.name != "Pier")
 await frames(10)

# What the boss does when the fight starts over and as he is hit.
func show_layout(round_now: int, worst: bool) -> void:
 for piece in level.get_node("Pieces").get_children():
  piece.ShowRound(0, true)
 for next in range(1, round_now + 1):
  await frames(2)
  if worst:
   for piece in pieces:
    piece.Smash()
  for piece in pieces:
   piece.ShowRound(next, false)
  await frames(90)
 await frames(3)

func up() -> Array: # In order around the ring, starting east of the pier.
 var standing := pieces.filter(func(p): return p.IsUp)
 standing.sort_custom(func(a, b): return bearing(a.global_position) < bearing(b.global_position))
 return standing

func bearing(at: Vector3) -> float:
 return fposmod(rad_to_deg(atan2(at.x, at.z)), 360.0)

func ring(degrees: float, out: float, y := 0.0) -> Vector3:
 return Vector3(sin(deg_to_rad(degrees)) * out, y, cos(deg_to_rad(degrees)) * out)

func is_high(piece: Node3D) -> bool:
 return piece.Size.y > 3.0

func crown(piece: Node3D) -> Vector3:
 return piece.global_position + Vector3.UP * piece.Size.y * 0.5

func reach_on(piece: Node3D) -> float:
 return Vector2(piece.Size.x, piece.Size.z).length() * 0.5 + 0.3

# Metres from a point to the side of a piece, seen from above.
func side_gap(at: Vector3, piece: Node3D) -> float:
 var local: Vector3 = piece.to_local(at)
 return Vector2(maxf(absf(local.x) - piece.Size.x * 0.5, 0.0), maxf(absf(local.z) - piece.Size.z * 0.5, 0.0)).length()

func clear_line(from: Vector3, to: Vector3, piece: Node3D) -> bool:
 for side in [-0.5, 0.0, 0.5]:
  var across: Vector3 = (to - from).normalized().cross(Vector3.UP) * side
  var ray := PhysicsRayQueryParameters3D.create(from + across, to + across, 1, [player.get_rid(), piece.get_rid()] if piece else [player.get_rid()])
  if player.get_world_3d().direct_space_state.intersect_ray(ray):
   return false
 return true

# A place on the floor with a clear run at a piece, outside the boss's middle.
func run_up(piece: Node3D, distance: float, from_rim := false) -> Vector3:
 for turn in [90, -90, 0, 180, 45, -45, 135, -135]:
  var way: Vector3 = piece.global_basis * Vector3(0, 0, 1).rotated(Vector3.UP, deg_to_rad(turn))
  var edge := 0.0
  while side_gap(piece.global_position + way * edge, piece) < distance:
   edge += 0.1
  var at: Vector3 = piece.global_position + way * edge
  at.y = 0.0
  var out := flat(at).length()
  if out > 10.5 and out < 22.0 and clear_line(at + Vector3.UP * 0.6, Vector3(piece.global_position.x, 0.6, piece.global_position.z), piece):
   # On a lap he comes in from the rim, so that way has to be open too.
   if from_rim and not clear_line(ring(bearing(at), 20.5, 0.6), at + Vector3.UP * 0.6, null):
    continue
   return at
 return Vector3.INF

func mount(piece: Node3D, how: String) -> bool: # From the floor, already standing at the run-up.
 var label := "%s, %s" % [piece.name, how]
 if is_high(piece):
  # The nearest point of its edge.
  var local: Vector3 = piece.to_local(mouth.global_position)
  var half: Vector3 = piece.Size * 0.5
  var spot: Vector3 = piece.to_global(Vector3(clampf(local.x, -half.x + 0.4, half.x - 0.4) if absf(local.x) < half.x else half.x * signf(local.x),
   half.y - 0.3, half.z * signf(local.z) if absf(local.z) > half.z else local.z))
  if absf(local.x) > half.x and absf(local.z) > half.z:
   spot = piece.to_global(Vector3(half.x * signf(local.x), half.y - 0.3, (half.z - 0.4) * signf(local.z)))
  if not await shoot(spot, label):
   return false
 else:
  for frame in 200:
   if side_gap(player.global_position, piece) < 1.7:
    break
   stick(way_to(piece.global_position))
   await frames()
  press("jump")
 return await land(func(): return crown(piece), NAN, label, reach_on(piece))

func hop_to(from: Node3D, to: Node3D) -> bool:
 for frame in 200:
  var ahead: Vector2 = way_to(to.global_position) * 0.45
  if side_gap(player.global_position + Vector3(ahead.x, 0, ahead.y), from) > 0.0:
   break
  stick(way_to(to.global_position))
  await frames()
 press("jump")
 return await land(func(): return crown(to), NAN, "%s to %s" % [from.name, to.name], reach_on(to))

func each_piece() -> void:
 for piece in up():
  var at := run_up(piece, 4.0 if is_high(piece) else 3.0)
  if not check(at.is_finite(), "%s has a clear run-up" % piece.name):
   continue
  await settle(at)
  await mount(piece, "tongue from the floor" if is_high(piece) else "jump from the floor")
 # The other way up: a neighbor, then a jump and a ledge grab.
 for piece in up().filter(is_high):
  var best: Node3D = null
  for other in up():
   if not is_high(other) and side_gap(other.global_position, piece) < 7.5 and (best == null or side_gap(other.global_position, piece) < side_gap(best.global_position, piece)):
    best = other
  if best:
   await settle(crown(best))
   await hop_to(best, piece)
  else:
   print("ARENA NOTE: ", layout, "  no step beside ", piece.name)

# On top of the pieces where the next is within a jump, over the floor where it is not. No resets on the way.
func lap() -> void:
 var stops := up()
 await settle(ring(0, 20))
 var began := Engine.get_physics_frames()
 var from: Node3D = null
 var hops := 0
 var fails := failures.size()
 for to in stops + [stops[0]]:
  if from and player.is_on_floor() and player.global_position.y > 1.0 and side_gap(crown(from), to) - from.Size.x * 0.5 < 5.9:
   await hop_to(from, to)
   hops += 1
  else:
   # Around outside the pieces, then in.
   var at := run_up(to, 4.0 if is_high(to) else 3.0, true)
   var goal := bearing(at)
   for frame in 900:
    var here := bearing(player.global_position)
    var left := wrapf(goal - here, -180.0, 180.0)
    if left < 1.5 and left > -20.0:
     break
    steer(ring(here + 12.0, 20.5))
    await frames()
   await walk_to(at)
   await mount(to, "on the lap")
  from = to
 check(failures.size() == fails, "a lap over %d pieces, %d of them hop to hop, in %.0f s" % [stops.size(), hops, (Engine.get_physics_frames() - began) / 60.0])
 if layout == "round3worst":
  check(hops >= 4, "most of the last round's lap is hop to hop")
 check(player.Health == player.MaxHealth, "without a fall")

func falls() -> void:
 for degrees in [0.0, 120.0, 200.0]:
  await open_level(false)
  await walk_to(ring(0, 20))
  await settle(ring(degrees + 4.0, 21))
  var out := ring(degrees + 4.0, 1.0)
  for frame in 90:
   stick(flat(out))
   await frames()
   if player.global_position.y < -0.7:
    break
  stick(Vector2.ZERO)
  await wait_until(func(): return player.Health < player.MaxHealth, "falls in", 200)
  await frames(60)
  check(player.Health == player.MaxHealth - 1 and player.visible and player.is_on_floor() and flat(player.global_position - node("Edge").global_position).length() < 0.5,
   "a fall at bearing %d costs a third and puts him back at the edge" % degrees)

func pier() -> void:
 await open_level(false)
 check(player.global_position.distance_to(Vector3(0, 0.06, 26)) < 0.2 and player.is_on_floor(), "starts standing on the pier")
 await walk_to(ring(0, 16))
 check(player.is_on_floor() and absf(player.global_position.y) < 0.1, "walks in from the pier")
 await walk_to(ring(0, 26))
 check(player.is_on_floor(), "and back out onto it")
 level.get_node("Pieces/Pier").Smash()
 await wait_until(func(): return player.Health < player.MaxHealth, "the pier breaks", 200)
 await frames(60)
 check(player.is_on_floor() and flat(player.global_position - node("Edge").global_position).length() < 0.5, "nobody can wait on a broken pier")

func buoys() -> void:
 for degrees in [60.0, 180.0, 300.0]:
  await open_level(false)
  var body: Node3D = node("Tongue/Buoy%03d" % degrees)
  await settle(ring(degrees, 20))
  if await shoot(body.to_global(Vector3(0, -0.3, -0.9)), body.name):
   var way := flat(ring(degrees, 1.0))
   if await to_wall(way, body.name):
    await frames(3)
    if await kick(body.name):
     stick(-way)
     for frame in 150:
      await frames()
      if player.is_on_floor() and frame > 5:
       break
     check(player.is_on_floor() and flat(player.global_position).length() < 22.0, "%s: a kick throws him back over the dock" % body.name)
  # Falling off beside it, he can still save himself.
  await settle(ring(degrees, 22.5))
  player.global_position = ring(degrees, 23.8, 0.2)
  await frames(4)
  if await shoot(body.to_global(Vector3(0, -1.3, 0)), "%s from a fall" % body.name):
   check(true, "%s catches a fall" % body.name)
  await settle(body.global_position + Vector3.UP * 3.2 - ring(degrees, 0.9))
  await frames(150)
  check(player.global_position.y < 2.0, "%s is too steep to wait on" % body.name)

func rising() -> void:
 for piece in pieces.filter(func(p): return p.FromRound > 0):
  for off in [Vector3.ZERO, Vector3(piece.Size.x * 0.5, 0, 0)]:
   for one in pieces:
    one.ShowRound(0, true)
   await frames(3)
   var at: Vector3 = piece.global_position + piece.global_basis * off
   await settle(Vector3(at.x, 0, at.z))
   piece.ShowRound(piece.FromRound, false)
   await frames(110)
   var y := player.global_position.y
   var inside: bool = side_gap(player.global_position, piece) < 0.05 and y < crown(piece).y - 0.1 and not is_high(piece)
   check(player.is_on_floor() and not inside and y > -0.1 and player.Health == player.MaxHealth, "%s rises under him%s" % [piece.name, "" if off == Vector3.ZERO else ", at its side"])

func answered() -> void:
 # With the boss awake and the frog standing still, nowhere in the arena may stay safe through round 1.
 layout = "with the boss"
 var places := {"on the pier": ring(0, 26, 0.06), "at the end of the pier": Vector3(2, 0.06, 27.7)}
 for degrees in [0.0, 45.0, 100.0, 180.0]:
  places["at the edge, %d" % degrees] = ring(degrees + 2.0, 22.4)
 for name in ["Low015", "High045", "Low075", "Low105", "High135"]:
  places["on " + name] = crown(level.get_node("Pieces/" + name))
 places["under High045"] = ring(45, 15.5) + Vector3(1.4, 0, 0)
 places["on a bollard"] = ring(90, 22.3, 0.9)
 for place in places:
  await open_level(true)
  await settle(ring(0, 17))
  await wait_until(func(): return level.get_node("Boss").MoodName != "Waiting", "he wakes", 60)
  await settle(places[place])
  var began := Engine.get_physics_frames()
  for frame in 1200:
   await frames()
   if player.Health < player.MaxHealth:
    break
  check(player.Health < player.MaxHealth, "standing still %s is answered (%.1f s)" % [place, (Engine.get_physics_frames() - began) / 60.0])

# Counts hits in the first second back from a fall, whatever he is in the middle of. A count, not a pass or fail:
# whether he should be safe then is for the developer to say.
func fall_returns() -> void:
 for round_now in 3:
  for degrees in [10.0, 90.0, 180.0]:
   await open_level(true)
   var boss := level.get_node("Boss")
   await settle(ring(0, 17))
   for hit in round_now:
    for frame in 1500:
     if boss.MoodName == "Stuck":
      break
     player.Revive()
     await frames()
    boss.call("BeHit")
    await frames(5)
   if not check(boss.Round == round_now, "round %d starts" % (round_now + 1)):
    continue
   var hits := {}
   var later := 0
   for trial in 24:
    # Healthy, and with the safe moment after any earlier hit or refill used up, or nothing could hit him.
    for attempt in 12:
     if player.Health < player.MaxHealth:
      player.Revive()
     await settle(ring(degrees, 21.5))
     await frames(int(player.HitSafeTime * 60.0) + 5 + (trial * 17) % 50)
     if player.Health == player.MaxHealth:
      break
    player.global_position = ring(degrees, 24.6, -2.3)
    await frames(3)
    for frame in 90:
     if player.visible:
      break
     await frames()
    var before: int = player.Health
    for frame in 300:
     await frames()
     if player.Health < before:
      if frame < 60:
       var what := "%s at %.1f s" % [boss.MoodName, frame / 60.0]
       hits[what] = hits.get(what, 0) + 1
      else:
       later += 1
      break
   var total := 0
   for mood in hits:
    total += hits[mood]
   print("ARENA NOTE: round %d, falls at bearing %d: hit within a second of returning %d of 24 times, one to five seconds after %d times %s" % [round_now + 1, degrees, total, later, hits])

# The part of him nearest each piece at rest, whichever way he faces: flat distance and height together.
func table_clearance() -> void:
 await open_level(true)
 var parts := []
 for part in level.get_node("Boss").find_children("*", "MeshInstance3D", true, false):
  if part.is_visible_in_tree() and part.mesh:
   var out := 0.0
   var low := INF
   for i in 8:
    var corner: Vector3 = part.global_transform * part.get_aabb().get_endpoint(i)
    out = maxf(out, flat(corner).length())
    low = minf(low, corner.y)
   parts.append([out, low, part.name])
 for piece in pieces:
  var closest := [INF, ""]
  for part in parts:
   var gap := Vector2(maxf(side_gap(Vector3.ZERO, piece) - part[0], 0.0), maxf(part[1] - crown(piece).y, 0.0)).length()
   if gap < closest[0]:
    closest = [gap, "%s (out %.1f, low %.1f)" % [part[2], part[0], part[1]]]
  check(closest[0] > 1.5, "%s clears him at rest by %.1f m, nearest %s" % [piece.name, closest[0], closest[1]])

func lost_fight() -> void:
 for how in ["to a hit", "in the water"]:
  await open_level(true)
  await walk_to(ring(0, 17))
  await wait_until(func(): return level.get_node("Boss").MoodName != "Waiting", "he wakes when the frog walks in", 60)
  level.get_node("Pieces/Low195").Smash()
  if how == "in the water":
   player.TakeFall()
   player.TakeFall()
   player.global_position = ring(100, 26, -1.0)
  else:
   while player.Health > 0:
    player.TakeFall()
  await frames(120)
  check(player.Health == player.MaxHealth and player.visible and player.is_on_floor() and player.global_position.distance_to(Vector3(0, 0.06, 26)) < 0.5, "losing %s starts again on the pier with full health" % how)
  check(level.get_node("Pieces/Low195").IsUp and level.get_node("Boss").MoodName == "Waiting", "losing %s puts the boss and the arena back" % how)

func run() -> void:
 routing = false
 var only := OS.get_cmdline_user_args()
 if only.is_empty():
  await pier()
  for piece in pieces:
   var nearest := INF
   for corner in [[-1, -1], [1, -1], [0, -1]]:
    nearest = minf(nearest, flat(piece.to_global(Vector3(corner[0] * piece.Size.x, 0, corner[1] * piece.Size.z) * 0.5)).length())
   if nearest < 10.8:
    check(false, "%s stands in the boss's middle (%.1f m)" % [piece.name, nearest])
 for name in LAYOUTS:
  if only.is_empty() or only.has(name):
   layout = name
   await open_level(false)
   await show_layout(LAYOUTS[name][0], LAYOUTS[name][1])
   print("ARENA NOTE: ", name, " has ", up().map(func(p): return p.name))
   await each_piece()
   await lap()
 if only.is_empty() or only.has("rest"):
  layout = "extras"
  await open_level(false)
  await rising()
  await buoys()
  await falls()
  await open_level(true)
  if level.has_node("Boss"):
   await table_clearance()
   await answered()
   await lost_fight()
  else:
   print("ARENA NOTE: the scene has no boss yet")
 if only.has("falls"): # Two minutes, so only when asked for.
  layout = "falls"
  await fall_returns()
 release_all()
 level.free()
 await process_frame
 print("BOSS ARENA VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
