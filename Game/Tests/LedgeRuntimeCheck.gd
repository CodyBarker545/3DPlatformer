extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/LedgeRuntimeCheck.gd
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const LEVEL = preload("res://Scenes/Levels/test_level.tscn")
const NORMAL = 0
const CATCH = 4
const HANG = 5
const CLIMB = 6

var observer: PhysicsObserver
var world: Node3D
var player: CharacterBody3D
var failures := 0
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
 if not condition:
  failures += 1
  push_error("LEDGE: %s (state=%s position=%s velocity=%s)" % [
   message, state(), player.position, player.velocity])

func state() -> int:
 return player.get("GameplayState")

func ledge_kick_velocity() -> Vector3:
 return Vector3(0, float(player.get("WallJumpVerticalVelocity")), float(player.get("WallJumpHorizontalVelocity")))

func key(code: int, pressed: bool, echo := false) -> void:
 var event := InputEventKey.new()
 event.physical_keycode = code
 event.pressed = pressed
 event.echo = echo
 Input.parse_input_event(event)
 Input.flush_buffered_events()

func box(center: Vector3, size: Vector3, rotation_z := 0.0) -> StaticBody3D:
 var body := StaticBody3D.new()
 body.position = center
 body.rotation.z = rotation_z
 var collision := CollisionShape3D.new()
 var shape := BoxShape3D.new()
 shape.size = size
 collision.shape = shape
 body.add_child(collision)
 world.add_child(body)
 return body

func setup(position: Vector3, use_prototype := false) -> void:
 for code in [KEY_W, KEY_S, KEY_UP, KEY_DOWN, KEY_SPACE, KEY_D]:
  key(code, false)
 if Input.is_action_pressed("jump"):
  Input.action_release("jump")
 if is_instance_valid(world):
  world.free()
 if use_prototype:
  world = LEVEL.instantiate()
  root.add_child(world)
  player = world.get_node("Player")
  player.position = position
 else:
  world = Node3D.new()
  root.add_child(world)
  player = PLAYER.instantiate()
  player.position = position
  world.add_child(player)
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees = Vector3(-15, 0, 0)

func setup_ledge() -> StaticBody3D:
 setup(Vector3(0, 3.56, 0))
 var platform := box(Vector3(0, 2.1, -3), Vector3(5, 4.2, 2))
 box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 return platform

func wait_for_state(expected: int, limit := 40) -> bool:
 for frame in limit:
  if state() == expected:
   return true
  await frames()
 return state() == expected

## The climb and two ticks for its landing.
func climb_ticks() -> int:
 return ceili(float(player.get("LedgeClimbDuration")) * 60.0) + 2

func climb_time() -> void:
 await frames(climb_ticks())

func palms_on_lip() -> bool:
 var skeleton: Skeleton3D = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
 for side in ["Left", "Right"]:
  var hand := skeleton.find_bone("mixamorig_%sHand" % side)
  if hand < 0:
   return false
  var pose := skeleton.get_bone_global_pose(hand)
  var palm := skeleton.to_global(pose.origin + pose.basis.y.normalized() * 0.075)
  if absf(palm.y - 4.2) >= 0.045 or absf(palm.z + 2.0) >= 0.045 or absf(palm.x) >= 2.5:
   return false
 return true

func held_and_fresh_press() -> void:
 setup_ledge()
 check(await wait_for_state(CATCH), "automatically catches a nearby walkable lip")
 check(await wait_for_state(HANG), "catch settles into hang")
 var hang_position := player.position
 key(KEY_W, true, true)
 await frames(30)
 check(state() == HANG and player.position.is_equal_approx(hang_position),
  "held W and key repeats keep the player hanging without drift")
 check(palms_on_lip(), "both palms rest on the lip")
 key(KEY_W, false)
 key(KEY_W, true)
 await frames()
 check(state() == CLIMB, "release and fresh W start climb from hang")
 key(KEY_W, false)
 var kicks: Array[Vector3] = []
 player.connect("LedgeKicked", func(at: Vector3, _outward: Vector3) -> void: kicks.append(at))
 var skeleton: Skeleton3D = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
 var head := skeleton.find_bone("mixamorig_Head")
 var hips := skeleton.find_bone("mixamorig_Hips")
 var upside_down := false
 var head_clear := true
 for tick in climb_ticks():
  await frames()
  var over := skeleton.to_global(skeleton.get_bone_global_pose(head).origin)
  if over.y < skeleton.to_global(skeleton.get_bone_global_pose(hips).origin).y:
   upside_down = true
   head_clear = head_clear and over.y > 4.2
 check(upside_down and head_clear, "he flips head over heels above the edge")
 check(kicks.size() == 1 and absf(kicks[0].z + 2.0) < 0.05 and kicks[0].y < 4.2,
  "one kick, off the wall below the edge")
 check(state() == NORMAL and player.is_on_floor() and absf(player.position.y - 4.2) < 0.04,
  "climb hands back to grounded movement on top")

## Holding on through the climb runs straight out of the flip. A jump pressed on the way up is kept.
func climb_into_run() -> void:
 for jumping in [false, true]:
  setup(Vector3(0, 3.56, 0))
  box(Vector3(0, 2.1, -12), Vector3(5, 4.2, 20))
  key(KEY_W, true)
  player.velocity = Vector3(0, -0.05, -10)
  if not await wait_for_state(HANG):
   check(false, "run-out setup hangs")
   return
  key(KEY_W, false)
  key(KEY_W, true)
  var ran := -1
  var highest := 0.0
  for tick in 70:
   await frames()
   if jumping and tick == 15:
    Input.action_press("jump")
   if ran < 0 and Vector2(player.velocity.x, player.velocity.z).length() > 9.5:
    ran = tick
   highest = maxf(highest, player.position.y)
  Input.action_release("jump")
  key(KEY_W, false)
  if jumping:
   check(highest > 5.8, "a jump pressed during the climb goes off at the top (%.2f)" % highest)
  else:
   check(ran > 0 and ran <= 34 and player.is_on_floor(), "he is at full run within 34 ticks of climbing (%d)" % ran)

func thin_ledge_long_hold() -> void:
 setup(Vector3(0, 2.8, -1.15))
 box(Vector3(0, 4.08, -3), Vector3(5, 0.24, 2))
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -3)
 if not await wait_for_state(CATCH):
  check(false, "catches a thin deck at hand height")
  return
 check(4.2 - player.position.y > 1.25, "catches while the body is still below the deck")
 if not await wait_for_state(HANG):
  check(false, "settles into a hang from a thin deck")
  return
 var skeleton: Skeleton3D = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
 var foot := skeleton.find_bone("mixamorig_LeftFoot")
 var start_foot := skeleton.get_bone_global_pose(foot).origin
 var hanging_position := player.position
 var foot_motion := 0.0
 var stable := true
 for frame in 480:
  await frames()
  stable = stable and state() == HANG and player.position.is_equal_approx(hanging_position)
  foot_motion = maxf(foot_motion, skeleton.get_bone_global_pose(foot).origin.distance_to(start_foot))
  for bone in skeleton.get_bone_count():
   var pose := skeleton.get_bone_global_pose(bone)
   stable = stable and pose.is_finite() and pose.origin.length() < 2.0
   stable = stable and pose.basis.get_scale().is_equal_approx(Vector3.ONE)
  stable = stable and palms_on_lip()
 check(stable, "holds the deck for eight seconds without drifting or stretching the rig")
 check(foot_motion > 0.02, "the feet dangle while both hands stay planted")
 Input.action_press("jump")
 await frames()
 check(state() == NORMAL and player.velocity.is_equal_approx(ledge_kick_velocity()),
  "jump still pushes off after the eight-second ledge hang")
 Input.action_release("jump")

func catch_interrupts() -> void:
 setup_ledge()
 if not await wait_for_state(CATCH):
  check(false, "early W setup catches")
  return
 key(KEY_W, false)
 key(KEY_UP, true)
 await frames()
 check(state() == CLIMB, "fresh Up starts climbing before catch finishes")
 key(KEY_UP, false)
 await climb_time()
 check(player.is_on_floor(), "early climb still reaches a floor")

 setup_ledge()
 if not await wait_for_state(CATCH):
  check(false, "drop setup catches")
  return
 key(KEY_DOWN, true)
 key(KEY_UP, true)
 await frames()
 check(state() == NORMAL and player.velocity.y < 0, "fresh Down wins over Up and drops during catch")
 await frames(15)
 check(state() == NORMAL and player.velocity.y < 0, "drop cooldown prevents a grab/drop loop")

 setup_ledge()
 if not await wait_for_state(CATCH):
  check(false, "wall jump setup catches")
  return
 key(KEY_S, true)
 Input.action_press("jump")
 await frames()
 check(state() == NORMAL and player.velocity.is_equal_approx(ledge_kick_velocity()),
  "Space beats drop during catch and uses the configured wall-jump impulse")
 Input.action_release("jump")
 await frames(10)
 check(state() == NORMAL, "wall jump separates without immediately catching")

 setup_ledge()
 if not await wait_for_state(HANG):
  check(false, "hanging wall jump setup catches")
  return
 Input.action_press("jump")
 await frames()
 check(player.velocity.is_equal_approx(ledge_kick_velocity()), "Space also wall jumps from a settled hang")
 Input.action_release("jump")
 await frames(5)
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < ledge_kick_velocity().y, "a second airborne press away from the wall cannot double jump")

 setup_ledge()
 for frame in 12:
  if player.position.z <= -0.95:
   break
  await frames()
 Input.action_press("jump")
 await frames()
 check(state() == NORMAL, "a buffered Space press takes priority over the automatic catch")
 var launched := false
 for frame in 7:
  launched = launched or player.velocity.is_equal_approx(ledge_kick_velocity())
  await frames()
 check(launched, "Space buffered just before the lip launches on wall contact")

func camera_under_platform() -> void:
 setup_ledge()
 if not await wait_for_state(HANG):
  check(false, "camera test reaches ledge hang")
  return
 var arm: SpringArm3D = player.get_node("CameraPivot/SpringArm3D")
 var camera: Camera3D = arm.get_node("Camera3D")
 arm.rotation_degrees = Vector3(-32, 0, 0)
 var roof := box(Vector3(0, 4.43, 0.64), Vector3(5, 0.24, 2.4))
 await frames(12)
 check(state() == HANG and arm.global_position.y < 4.05,
  "camera focuses on the hanging frog from below the lip")
 check(arm.get_hit_length() < arm.spring_length - 0.5 and camera.global_position.y < 4.31,
  "camera retracts below an overhang before it can pass through")
 roof.queue_free()
 await frames(12)
 check(is_equal_approx(arm.get_hit_length(), arm.spring_length),
  "camera recovers its normal distance when the view clears")
 check(is_equal_approx(arm.rotation_degrees.x, -32.0),
  "ledge focus preserves the player's orbit angle")

func grapple_ledge() -> void:
 setup(Vector3(0, 3.1, 0))
 box(Vector3(0, 2.1, -5), Vector3(5, 4.2, 2))
 var tongue := player.get_node("TongueGrapple")
 tongue.Fire(Vector3(0, 4.1, -4), Vector3.FORWARD)
 check(await wait_for_state(CATCH), "tongue pull can enter a catch from below the lip")
 check(not tongue.IsAttached, "catch releases the pulling attachment")
 check(await wait_for_state(HANG), "retracting tongue does not drive the hang")
 # Headless has no captured mouse, so drive the same Fire method the mouse invokes.
 if not tongue.CanFire:
  await frames(8)
 box(Vector3(0, 5, 3), Vector3(5, 8, 1))
 tongue.Fire(Vector3(0, 4.7, 2.5), Vector3.BACK)
 check(await wait_for_state(NORMAL) and tongue.IsAttached,
  "a new tongue attachment takes over from hanging")

func rising_approach() -> void:
 setup(Vector3(0, 3.4, -1.35))
 box(Vector3(0, 2.1, -3), Vector3(5, 4.2, 2))
 await frames(2)
 player.velocity = Vector3(0, 2.5, -1.5)
 await frames()
 check(state() == CATCH, "a rising jump that cannot clear the lip can still catch")

 setup(Vector3(0, 3.4, 0))
 box(Vector3(0, 2.1, -8), Vector3(5, 4.2, 12))
 await frames(2)
 player.velocity = Vector3(0, 9, -5)
 key(KEY_W, true)
 var caught := false
 for frame in 47:
  await frames()
  caught = caught or state() == CATCH
  if player.is_on_floor():
   break
 check(not caught and player.is_on_floor() and absf(player.position.y - 4.2) < 0.04,
  "a rising jump that can clear the lip lands normally")

func geometry_checks() -> void:
 var platform := setup_ledge()
 if await wait_for_state(HANG):
  platform.queue_free()
  await frames(3)
  check(state() == NORMAL and player.velocity.y < 0, "removing the ledge releases the frog")
 else:
  check(false, "geometry removal setup catches")

 setup_ledge()
 if await wait_for_state(HANG):
  key(KEY_W, false)
  key(KEY_W, true)
  await frames(3)
  box(Vector3(0, 5.25, -3), Vector3(5, 0.4, 2))
  await climb_time()
  check(state() == NORMAL and player.position.z >= -2.0,
   "an obstruction introduced during a climb stops the capsule outside the platform")
 else:
  check(false, "climb obstruction setup catches")

 setup_ledge()
 box(Vector3(0, 5.25, -3), Vector3(5, 0.4, 2))
 await frames(27)
 check(state() == NORMAL, "low ceiling blocks catch when the capsule cannot climb")

 setup(Vector3(0, 3.56, 0))
 box(Vector3(0, 4, -2.05), Vector3(5, 5, 0.1))
 box(Vector3(0, 4.8, -3), Vector3(5, 0.4, 2))
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 await frames(24)
 check(state() == NORMAL, "wall with no reachable top and an unrelated overhang does not catch")

 setup(Vector3(2.42, 3.56, 0))
 box(Vector3(0, 2.1, -3), Vector3(5, 4.2, 2))
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 check(await wait_for_state(HANG), "approach near a platform corner can catch")
 check(palms_on_lip(), "the grip shifts inward so both palms have support near the corner")

 setup(Vector3(0, 3.56, 0))
 var slope := deg_to_rad(48)
 box(Vector3(0, 4.2 - 2.1 / cos(slope), -3), Vector3(5, 4.2, 2), slope)
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 await frames(25)
 check(state() == NORMAL, "steep top is rejected")

func step_checks() -> void:
 for height in [0.14, 0.25, 0.36]:
  setup(Vector3(0, 0.1, 0))
  box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
  box(Vector3(0, height * 0.5, -3), Vector3(5, height, 4))
  await frames(12)
  key(KEY_W, true)
  await frames(26)
  check(player.is_on_floor(), "step assist keeps a grounded player on a floor")
  if height <= 0.25:
   check(absf(player.position.y - height) < 0.03 and player.position.z < -1.5,
    "walking motion steps over a %d cm riser" % roundi(height * 100))
  else:
   check(player.position.y < 0.03 and player.position.z > -1,
    "a 36 cm lip exceeds the step threshold")

 setup(Vector3(0, 0.1, 0))
 box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
 box(Vector3(0, 0.07, -3), Vector3(5, 0.14, 4))
 box(Vector3(0, 2.02, -3), Vector3(5, 0.3, 4))
 await frames(12)
 key(KEY_W, true)
 await frames(26)
 check(player.position.y < 0.03 and player.position.z > -1, "step assist respects a low ceiling")

func courtyard_stairs() -> void:
 setup(Vector3(-6, -1.95, 16.7), true)
 await frames(12)
 check(player.is_on_floor() and absf(player.position.y + 2.0) < 0.04, "frog starts on the bottom courtyard tread")
 key(KEY_W, true)
 var stayed_grounded := true
 for tick in 46:
  await frames()
  stayed_grounded = stayed_grounded and player.is_on_floor()
 check(player.is_on_floor() and absf(player.position.y) < 0.04 and player.position.z < 11.8,
  "holding forward walks up the courtyard stairs onto the hub plaza")
 check(stayed_grounded, "ascending the courtyard stairs stays grounded")

func blockout_stairs() -> void:
 setup(Vector3(-1, 0.1, -1))
 box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
 var stairs := CSGPolygon3D.new()
 stairs.polygon = PackedVector2Array([
  Vector2(0, 0), Vector2(0, 0.25), Vector2(0.3, 0.25), Vector2(0.3, 0.5),
  Vector2(0.6, 0.5), Vector2(0.6, 0.75), Vector2(2.2, 0.75), Vector2(2.2, 0)
 ])
 stairs.depth = 2
 stairs.use_collision = true
 world.add_child(stairs)
 player.set("MoveSpeed", 3.0)
 await frames(12)
 key(KEY_D, true)
 await frames(51)
 check(player.is_on_floor() and absf(player.position.y - 0.75) < 0.04 and player.position.x > 1.1,
  "the frog walks up narrow blockout stairs at low speed")

func prototype_ledge() -> void:
 setup(Vector3(4, 3.1, 2.3), true)
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 check(await wait_for_state(HANG), "the existing prototype hub pillar supports a catch")
 key(KEY_W, false)
 key(KEY_W, true)
 await frames(4)
 key(KEY_W, false) # Held, he would run on across the pillar.
 await climb_time()
 check(player.is_on_floor() and absf(player.position.y - 3.3) < 0.05,
  "the existing prototype hub pillar supports a climb")

 setup(Vector3(6, 4.58, 7.02), true)
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -3)
 check(await wait_for_state(HANG), "the playground sky bridge catches from below its deck")
 check(absf(player.position.z - 6.625) < 0.04, "the frog settles outside the sky bridge face")

func run() -> void:
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 await held_and_fresh_press()
 await climb_into_run()
 await thin_ledge_long_hold()
 await catch_interrupts()
 await camera_under_platform()
 await grapple_ledge()
 await rising_approach()
 await geometry_checks()
 await step_checks()
 await courtyard_stairs()
 await blockout_stairs()
 await prototype_ledge()
 print("LEDGE RUNTIME CHECK: %d checks, %d failure(s)" % [checks, failures])
 quit(0 if failures == 0 else 1)
