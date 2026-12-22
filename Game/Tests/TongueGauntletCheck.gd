extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/TongueGauntletCheck.gd
# Drives the real player through the Tongue Gauntlet with tongue shots and wall kicks,
# and proves the intended shortcuts are blocked (out of range or no line of sight).
const LEVEL = preload("res://Scenes/Levels/test_level.tscn")
const HANG_STATES := [4, 5] # LedgeCatch, LedgeHang
const TONGUE_RANGE := 12.0

var observer: PhysicsObserver
var level: Node3D
var player: CharacterBody3D
var tongue: Node3D
var camera: Camera3D
var reticle: Control
var mouth: Node3D
var gauntlet: Node3D
var failures: Array[String] = []
var checks := 0

class PhysicsObserver extends Node:
 signal stepped
 func _physics_process(_delta: float) -> void:
  stepped.emit()

func _initialize() -> void:
 run.call_deferred()

func frames(count := 1) -> void:
 for frame in count:
  await observer.stepped

func check(condition: bool, message: String) -> void:
 checks += 1
 print("GAUNTLET CHECK: ", "PASS " if condition else "FAIL ", message, " position=", player.global_position)
 if not condition:
  failures.append(message)
  push_error("GAUNTLET: %s (state=%s velocity=%s)" % [message, player.get("GameplayState"), player.velocity])

func key(code: int, pressed: bool) -> void:
 var event := InputEventKey.new()
 event.physical_keycode = code
 event.pressed = pressed
 Input.parse_input_event(event)
 Input.flush_buffered_events()

func release_all() -> void:
 for code in [KEY_W, KEY_SPACE]:
  key(code, false)
 for action in ["jump", "move_forward"]:
  if Input.is_action_pressed(action):
   Input.action_release(action)

func settle(at: Vector3) -> void:
 release_all()
 player.ResetTongueGrapple()
 player.global_position = at + Vector3.UP * 0.04
 player.velocity = Vector3.ZERO
 await frames(20)

func node(path: String) -> Node3D:
 return gauntlet.get_node(path)

func is_holding() -> bool:
 return HANG_STATES.has(int(player.get("GameplayState")))

# Aim the real camera so the reticle sits on the target, then fire exactly as a click does.
func shoot(target: Vector3, label: String) -> void:
 var rest := camera.transform
 var behind := player.global_position - target
 behind.y = 0.0
 camera.global_position = player.global_position + behind.normalized() * 4.0 + Vector3.UP * 2.1
 camera.look_at(target)
 var screen_point := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
 var ray := camera.project_local_ray_normal(screen_point)
 camera.rotate_object_local(Vector3.RIGHT, -atan2(ray.y, -ray.z))
 var aim: Vector3 = tongue.GetAimPoint(camera)
 check(aim.distance_to(target) < 0.35, label + ": reticle has a clear view of the target")
 tongue.FireAtReticle(aim, camera)
 camera.transform = rest

func land_on(top: float, label: String, limit := 110) -> bool:
 var left := false
 for frame in limit:
  await frames()
  left = left or not player.is_on_floor()
  if left and player.is_on_floor() and not tongue.IsAttached:
   break
 var ok: bool = player.is_on_floor() and absf(player.global_position.y - top) < 0.15
 check(ok, label)
 return ok

func wait_for_wall(label: String, limit := 70) -> bool:
 for frame in limit:
  await frames()
  if player.IsWallSliding or is_holding():
   break
 var ok: bool = player.IsWallSliding or is_holding()
 check(ok, label + ": tongue pull ends on the wall, ready to kick")
 return ok

func kick() -> void:
 key(KEY_SPACE, true)
 await frames(2)
 key(KEY_SPACE, false)

func climb_after_lip(top: float, label: String) -> bool:
 var held := false
 for frame in 90:
  await frames()
  if int(player.get("GameplayState")) == 5:
   held = true
   break
 check(held, label + ": tongue pull catches the lip")
 if not held:
  return false
 var climb := InputEventAction.new()
 climb.action = &"move_forward"
 climb.pressed = true
 Input.parse_input_event(climb)
 Input.flush_buffered_events()
 for frame in 4:
  await frames()
 # Let go before the climb ends: forward is camera-relative and would walk off the far side.
 climb.pressed = false
 Input.parse_input_event(climb)
 Input.flush_buffered_events()
 for frame in 40:
  await frames()
  if int(player.get("GameplayState")) == 0 and player.is_on_floor():
   break
 var ok: bool = player.is_on_floor() and absf(player.global_position.y - top) < 0.15
 check(ok, label + ": climbs onto the deck")
 return ok

func nearest_on_box(body: Node3D, size: Vector3, from: Vector3) -> Vector3:
 var local := body.to_local(from)
 var half := size * 0.5
 return body.to_global(Vector3(clampf(local.x, -half.x, half.x), clampf(local.y, -half.y, half.y), clampf(local.z, -half.z, half.z)))

func out_of_reach(body: Node3D, size: Vector3, label: String) -> void:
 var from := mouth.global_position
 var distance := from.distance_to(nearest_on_box(body, size, from))
 check(distance > TONGUE_RANGE, "%s (%.1f m > %.0f m)" % [label, distance, TONGUE_RANGE])

func blocked(target: Vector3, wanted: Node, label: String) -> void:
 var query := PhysicsRayQueryParameters3D.create(mouth.global_position, target)
 query.exclude = [player.get_rid()]
 var hit := player.get_world_3d().direct_space_state.intersect_ray(query)
 var ok: bool = hit.is_empty() or hit["collider"] != wanted or mouth.global_position.distance_to(target) > TONGUE_RANGE
 check(ok, label)

# Shoot near the top of the kick, where the next target is closest.
func kick_then_shoot(target: Vector3, label: String) -> void:
 await kick()
 check(player.velocity.y > 8.0, label + ": wall kick launches")
 for frame in 40:
  await frames()
  if player.velocity.y < 1.5:
   break
 shoot(target, label)

# Fire straight from the mouth (no camera) and report whether the tongue sticks to `wanted`.
func shot_lands_on(wanted: Node, target: Vector3) -> bool:
 tongue.Fire(target, (target - mouth.global_position).normalized())
 for frame in 6:
  await frames()
 var stuck: bool = tongue.IsAttached and tongue.Tip.distance_to(target) < 1.0
 player.ResetTongueGrapple()
 return stuck

func lily_hops() -> void:
 await settle(Vector3(-39, -2, 0))
 shoot(Vector3(-48.6, -1.0, 0), "pad 1")
 await land_on(-1.0, "pad 1 is reached by tongue")
 shoot(Vector3(-58.0, 0.0, 3.0), "pad 2")
 await land_on(0.0, "pad 2 is reached by tongue")
 var pad3 := node("LilyHops/Pad3")
 shoot(pad3.global_position + Vector3(-0.5, 0.3, 0), "moving pad 3")
 await land_on(1.0, "moving pad 3 is reached by tongue")
 shoot(Vector3(-77.0, 2.0, 0), "pad 4")
 await land_on(2.0, "pad 4 is reached by tongue")
 shoot(Vector3(-87.0, 2.6, 0), "lily landing")
 await land_on(2.6, "lily landing is reached by tongue")
 await frames(5)
 check(str(level.get("ActiveCheckpoint")) == "LilyHops", "lily landing checkpoint activates")

func slalom() -> void:
 await settle(Vector3(-92.5, 2.6, 0))
 shoot(Vector3(-98.5, 5.0, 6.0), "slalom wall 1")
 for i in range(1, 5):
  if not await wait_for_wall("slalom wall %d" % i):
   return
  out_of_reach(node("Slalom/Wall%d" % (i + 1)), Vector3(4, 7, 0.6), "slalom wall %d is out of range without a kick" % (i + 1))
  var z := -6.0 if i % 2 == 1 else 6.0
  await kick_then_shoot(Vector3(-99.8 - 7.0 * i, 5.5 + i, z), "slalom wall %d" % (i + 1))
 if not await wait_for_wall("slalom wall 5"):
  return
 await kick_then_shoot(Vector3(-135.0, 9.0, 0.0), "slalom landing")
 await land_on(9.0, "slalom landing is reached from the last kick")

func over_the_top() -> void:
 await settle(Vector3(-140.0, 9.0, 0))
 var lip := node("OverTheTop/HiddenLip")
 blocked(Vector3(-151.5, 20.2, 0), lip, "hidden lip can't be shot from the slalom landing")
 shoot(Vector3(-146.7, 13.5, 0), "blind wall")
 if await wait_for_wall("blind wall (probe)"):
  check(not await shot_lands_on(lip, Vector3(-151.5, 20.2, 0)), "tongue fired from the blind wall can't pass through it")
 await settle(Vector3(-140.0, 9.0, 0))
 shoot(Vector3(-146.7, 13.5, 0), "blind wall")
 if not await wait_for_wall("blind wall"):
  return
 await kick()
 for frame in 40:
  await frames()
  if player.velocity.y < 1.0:
   break
 shoot(Vector3(-151.5, 20.2, 0), "hidden lip from the kick apex")
 await climb_after_lip(20.5, "hidden lip")

func ricochet() -> void:
 await settle(Vector3(-159.5, 20.5, 0))
 out_of_reach(node("Ricochet/Panel2"), Vector3(4, 1.6, 0.6), "shaft panel 2 is out of range from the deck")
 shoot(Vector3(-169.0, 22.2, -6.0), "shaft panel 1")
 var panels := [["Ricochet/Panel2", Vector3(-169.5, 30.2, 6.0)], ["Ricochet/Panel3", Vector3(-169.5, 38.2, -6.0)]]
 for i in panels.size():
  if not await wait_for_wall("shaft panel %d" % (i + 1)):
   return
  out_of_reach(node(panels[i][0]), Vector3(4, 1.6, 0.6), "shaft panel %d is out of range without a kick" % (i + 2))
  await kick_then_shoot(panels[i][1], "shaft panel %d" % (i + 2))
 if not await wait_for_wall("shaft panel 3"):
  return
 out_of_reach(node("Ricochet/SummitLip"), Vector3(6, 2, 0.5), "summit lip is out of range without a kick")
 await kick_then_shoot(Vector3(-170.0, 44.7, 5.5), "summit lip")
 await climb_after_lip(45.0, "summit lip")
 await frames(5)
 check(str(level.get("ActiveCheckpoint")) == "Summit", "summit checkpoint activates")

func long_way_home() -> void:
 var gaps := 0
 var steepest := 0.0
 var middle := Vector3.ZERO
 for i in 41:
  var x := lerpf(-165.0, -33.0, i / 40.0)
  var query := PhysicsRayQueryParameters3D.create(Vector3(x, 60, 10), Vector3(x, -10, 10))
  var hit := player.get_world_3d().direct_space_state.intersect_ray(query)
  if hit.is_empty():
   gaps += 1
  else:
   steepest = maxf(steepest, rad_to_deg(hit["normal"].angle_to(Vector3.UP)))
   if i == 20:
    middle = hit["position"]
 check(gaps == 0, "return ramp is continuous from the summit to the meadow")
 check(steepest < rad_to_deg(player.floor_max_angle) - 5.0, "return ramp is walkable (%.1f deg)" % steepest)
 await settle(middle + Vector3.UP * 0.3)
 await frames(30)
 check(player.is_on_floor() and player.velocity.length() < 0.5, "frog can stand still on the return ramp")

func run() -> void:
 observer = PhysicsObserver.new()
 root.add_child(observer)
 level = LEVEL.instantiate()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 tongue.Range = TONGUE_RANGE # What the course was built for. The normal length is shorter.
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 gauntlet = level.get_node("TongueGauntlet")
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)
 await frames(10)
 await lily_hops()
 await slalom()
 await over_the_top()
 await ricochet()
 await long_way_home()
 print("TONGUE GAUNTLET VALIDATION ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(0 if failures.is_empty() else 1)
