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

func check_wrists() -> void:
 var skeleton: Skeleton3D = player.get_node("VisualRoot/FrogHero/SmartRigArmature/Skeleton3D")
 for side in ["Left", "Right"]:
  var hand := skeleton.find_bone("mixamorig_%sHand" % side)
  check(hand >= 0, "%s hand bone exists" % side)
  if hand < 0:
   continue
  var pose := skeleton.get_bone_global_pose(hand)
  var palm := skeleton.to_global(pose.origin + pose.basis.y.normalized() * 0.075)
  check(absf(palm.y - 4.2) < 0.10 and absf(palm.z + 2.0) < 0.085,
   "%s palm reaches the lip (palm=%s)" % [side, palm])

func held_and_fresh_press() -> void:
 setup_ledge()
 check(await wait_for_state(CATCH), "automatically catches a nearby walkable lip")
 check(await wait_for_state(HANG), "catch settles into hang")
 var hang_position := player.position
 key(KEY_W, true, true)
 await frames(30)
 check(state() == HANG and player.position.is_equal_approx(hang_position),
  "held W and key repeats keep the player hanging without drift")
 check_wrists()
 key(KEY_W, false)
 key(KEY_W, true)
 await frames()
 check(state() == CLIMB, "release and fresh W start climb from hang")
 key(KEY_W, false)
 await frames(26)
 check(state() == NORMAL and player.is_on_floor() and absf(player.position.y - 4.2) < 0.04,
  "climb hands back to grounded movement on top")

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
 await frames(26)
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
 check(state() == NORMAL and player.velocity.is_equal_approx(Vector3(0, 9, 6)),
  "Space beats drop during catch and uses the existing wall-jump impulse")
 Input.action_release("jump")
 await frames(10)
 check(state() == NORMAL, "wall jump separates without immediately catching")

 setup_ledge()
 if not await wait_for_state(HANG):
  check(false, "hanging wall jump setup catches")
  return
 Input.action_press("jump")
 await frames()
 check(player.velocity.is_equal_approx(Vector3(0, 9, 6)), "Space also wall jumps from a settled hang")
 Input.action_release("jump")
 await frames(5)
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < 9, "a second airborne press away from the wall cannot double jump")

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
  launched = launched or player.velocity.is_equal_approx(Vector3(0, 9, 6))
  await frames()
 check(launched, "Space buffered just before the lip launches on wall contact")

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
  await frames(27)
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

 setup(Vector3(0, 3.56, 0))
 var slope := deg_to_rad(48)
 box(Vector3(0, 4.2 - 2.1 / cos(slope), -3), Vector3(5, 4.2, 2), slope)
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 await frames(25)
 check(state() == NORMAL, "steep top is rejected")

func step_checks() -> void:
 for height in [0.14, 0.36]:
  setup(Vector3(0, 0.1, 0))
  box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
  box(Vector3(0, height * 0.5, -3), Vector3(5, height, 4))
  await frames(12)
  key(KEY_W, true)
  await frames(26)
  check(player.is_on_floor(), "step assist keeps a grounded player on a floor")
  if height < 0.2:
   check(absf(player.position.y - height) < 0.03 and player.position.z < -1.5,
    "walking motion steps over a 14 cm lip")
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

func prototype_ledge() -> void:
 setup(Vector3(4, 3.1, 2.3), true)
 key(KEY_W, true)
 player.velocity = Vector3(0, -0.05, -10)
 check(await wait_for_state(HANG), "the existing prototype hub pillar supports a catch")
 key(KEY_W, false)
 key(KEY_W, true)
 await frames(26)
 check(player.is_on_floor() and absf(player.position.y - 3.3) < 0.05,
  "the existing prototype hub pillar supports a climb")

func run() -> void:
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 await held_and_fresh_press()
 await catch_interrupts()
 await grapple_ledge()
 await rising_approach()
 await geometry_checks()
 await step_checks()
 await prototype_ledge()
 print("LEDGE RUNTIME CHECK: %d checks, %d failure(s)" % [checks, failures])
 quit(0 if failures == 0 else 1)
