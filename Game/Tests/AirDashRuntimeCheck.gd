extends Node3D

const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const NORMAL = 0
const CROUCH = 1
const SLIDE = 2
const AIR_DASH = 9

signal stepped

var world: Node3D
var player: CharacterBody3D
var camera: Camera3D
var visual: Node3D
var playback: AnimationNodeStateMachinePlayback
var failures := 0
var checks := 0

func _ready() -> void:
 process_physics_priority = 100
 run.call_deferred()

func _physics_process(_delta: float) -> void:
 stepped.emit()

func frames(count := 1) -> void:
 for frame in count:
  await stepped

func key(code: Key, pressed: bool) -> void:
 var event := InputEventKey.new()
 event.physical_keycode = code
 event.pressed = pressed
 if code == KEY_SHIFT:
  event.location = KEY_LOCATION_LEFT
 Input.parse_input_event(event)
 Input.flush_buffered_events()

func box(at: Vector3, size: Vector3) -> void:
 var body := StaticBody3D.new()
 body.position = at
 var collision := CollisionShape3D.new()
 var shape := BoxShape3D.new()
 shape.size = size
 collision.shape = shape
 body.add_child(collision)
 world.add_child(body)

func setup(at: Vector3, yaw := 0.0) -> void:
 for code in [KEY_D, KEY_SHIFT, KEY_SPACE, KEY_TAB]:
  key(code, false)
 if is_instance_valid(world):
  world.free()
 world = Node3D.new()
 add_child(world)
 box(Vector3(0, -0.5, 0), Vector3(80, 1, 80))
 player = PLAYER.instantiate()
 player.position = at
 world.add_child(player)
 var arm: SpringArm3D = player.get_node("CameraPivot/SpringArm3D")
 arm.rotation_degrees.y = yaw
 camera = arm.get_node("Camera3D")
 visual = player.get_node("VisualRoot")
 playback = player.get_node("AnimationTree").get("parameters/Movement/playback")

func check(condition: bool, message: String) -> void:
 checks += 1
 if not condition:
  failures += 1
  push_error("AIR DASH: %s (state=%s, velocity=%s, animation=%s)" % [
   message, state(), player.velocity, playback.get_current_node()])

func state() -> int:
 return player.get("GameplayState")

func horizontal(v: Vector3) -> Vector3:
 return Vector3(v.x, 0, v.z)

func check_dive_and_recharge() -> void:
 setup(Vector3(0, 9, 0), 41.0)
 await frames(3)
 key(KEY_SHIFT, true)
 await frames()
 check(state() == NORMAL, "Left Shift alone does not dash in midair")
 key(KEY_SHIFT, false)
 var dash_start := player.position
 var direction := horizontal(camera.global_basis.x).normalized()
 var speed := float(player.get("AirDashSpeed"))
 key(KEY_D, true)
 key(KEY_TAB, true)
 await frames()
 check(state() == AIR_DASH and playback.get_current_node() == &"AirDash", "airborne Tab starts the dive")
 check(horizontal(player.velocity).is_equal_approx(direction * speed), "dash uses camera-relative direction and its configured speed")
 check(player.velocity.y < -2, "dive heads slightly down")
 key(KEY_D, false)
 key(KEY_TAB, false)
 await frames(6)
 var rig: Skeleton3D = visual.get_node("FrogHero/SmartRigArmature/Skeleton3D")
 var hips := rig.get_bone_global_pose(rig.find_bone("mixamorig_Hips")).origin
 var head := rig.get_bone_global_pose(rig.find_bone("mixamorig_Head")).origin
 var left_hand := rig.get_bone_global_pose(rig.find_bone("mixamorig_LeftHand")).origin
 var right_hand := rig.get_bone_global_pose(rig.find_bone("mixamorig_RightHand")).origin
 var left_foot := rig.get_bone_global_pose(rig.find_bone("mixamorig_LeftFoot")).origin
 var right_foot := rig.get_bone_global_pose(rig.find_bone("mixamorig_RightFoot")).origin
 check(head.z - hips.z > 0.22 and absf(head.y - hips.y) < 0.18, "the dive pitches the torso forward")
 check(minf(left_hand.z, right_hand.z) > head.z + 0.08, "both hands reach ahead of the head in the dive")
 check(maxf(left_foot.z, right_foot.z) < hips.z - 0.3, "both feet trail behind the dive")
 check(player.get_node("CollisionShape3D").global_basis.is_equal_approx(Basis.IDENTITY),
  "the capsule stays upright during the dive")
 var dash_ticks := 7
 while state() == AIR_DASH and dash_ticks < 60:
  await frames()
  dash_ticks += 1
 var dt := 1.0 / Engine.physics_ticks_per_second
 check(absf((dash_ticks - 1) * dt - float(player.get("AirDashDuration"))) <= dt,
  "the boost ends on the configured timer")
 check((player.position - dash_start).dot(direction) > 4.0 and playback.get_current_node() == &"Falling",
  "the dash covers ground before falling normally")
 key(KEY_TAB, true)
 await frames()
 check(state() == NORMAL and horizontal(player.velocity).length() < speed, "a second press in midair cannot restart the boost")
 key(KEY_TAB, false)
 key(KEY_SHIFT, true)
 for frame in 100:
  if player.is_on_floor():
   break
  await frames()
 check(player.is_on_floor(), "a dive lands normally")
 await frames()
 check(state() == SLIDE, "holding Shift on landing uses the existing crouch slide")
 for frame in 90:
  if state() == CROUCH:
   break
  await frames()
 check(state() == CROUCH, "grounded slide slows into crouch")
 key(KEY_SHIFT, false)
 await frames()
 key(KEY_TAB, true)
 await frames()
 check(state() == NORMAL and player.is_on_floor(), "grounded Tab does not dash or crouch")
 key(KEY_TAB, false)
 key(KEY_SPACE, true)
 await frames(12)
 check(state() == NORMAL and not player.is_on_floor(), "a regular jump still works after the dive")
 var facing := horizontal(visual.global_basis.z).normalized()
 key(KEY_TAB, true)
 await frames()
 check(state() == AIR_DASH and horizontal(player.velocity).is_equal_approx(facing * speed),
  "landing recharges the dash and neutral input uses the frog's heading")

func check_wall_interrupt() -> void:
 setup(Vector3(0, 7, 0))
 box(Vector3(2.5, 6, 0), Vector3(1, 12, 10))
 await frames(3)
 key(KEY_D, true)
 key(KEY_TAB, true)
 await frames()
 check(state() == AIR_DASH, "dash begins clear of the wall")
 key(KEY_TAB, false)
 for frame in 15:
  if player.is_on_wall():
   break
  await frames()
 check(player.is_on_wall() and state() == NORMAL and player.position.x < 1.61,
  "wall collision ends the dash without crossing the wall")
 key(KEY_SPACE, true)
 await frames()
 check(player.velocity.x < -8 and player.velocity.y > 12, "the wall reached by a dash can still be kicked from")
 key(KEY_TAB, true)
 await frames()
 check(state() == NORMAL, "wall kicking preserves the once-per-airtime dash limit")

func run() -> void:
 await check_dive_and_recharge()
 await check_wall_interrupt()
 for code in [KEY_D, KEY_SHIFT, KEY_SPACE, KEY_TAB]:
  key(code, false)
 if failures == 0:
  print("AIR DASH RUNTIME CHECK PASSED (%d checks)" % checks)
 else:
  push_error("AIR DASH RUNTIME CHECK: %d failures out of %d checks" % [failures, checks])
 get_tree().quit(int(failures > 0))
