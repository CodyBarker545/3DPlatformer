extends Node3D

const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const NORMAL = 0
const LONG_JUMP = 3
const SKID = 7
const SOMERSAULT = 8

signal stepped

var player: CharacterBody3D
var visual: Node3D
var camera: Camera3D
var arm: SpringArm3D
var capsule: CollisionShape3D
var skeleton: Skeleton3D
var playback: AnimationNodeStateMachinePlayback
var checks := 0
var failures := 0

func _ready() -> void:
 process_physics_priority = 100
 var floor_body := StaticBody3D.new()
 var collision := CollisionShape3D.new()
 var shape := BoxShape3D.new()
 shape.size = Vector3(100, 1, 100)
 collision.shape = shape
 floor_body.position.y = -0.5
 floor_body.add_child(collision)
 add_child(floor_body)
 run.call_deferred()

func _physics_process(_delta: float) -> void:
 stepped.emit()

func frames(count := 1) -> void:
 for frame in count:
  await stepped

func check(condition: bool, message: String) -> void:
 checks += 1
 if not condition:
  failures += 1
  push_error("TURNAROUND: %s (state=%s, velocity=%s, animation=%s)" % [
   message, state(), player.velocity, playback.get_current_node()])

func state() -> int:
 return player.get("GameplayState")

func horizontal() -> Vector3:
 return Vector3(player.velocity.x, 0, player.velocity.z)

func flat(direction: Vector3) -> Vector3:
 return Vector3(direction.x, 0, direction.z).normalized()

func clear_input() -> void:
 for action in ["move_forward", "move_backward", "move_left", "move_right", "jump", "crouch"]:
  Input.action_release(action)

func setup() -> void:
 clear_input()
 if is_instance_valid(player):
  player.free()
 player = PLAYER.instantiate()
 player.position.y = 0.1
 add_child(player)
 arm = player.get_node("CameraPivot/SpringArm3D")
 arm.rotation_degrees.y = 37
 camera = arm.get_node("Camera3D")
 capsule = player.get_node("CollisionShape3D")
 visual = player.get_node("VisualRoot")
 skeleton = visual.get_node("FrogHero/SmartRigArmature/Skeleton3D")
 playback = player.get_node("AnimationTree").get("parameters/Movement/playback")
 await frames(15)
 check(player.is_on_floor(), "the real controller settles onto the floor")

func reverse() -> void:
 Input.action_release("move_forward")
 Input.action_press("move_backward")

func run() -> void:
 await check_skid()
 var normal_apex := await check_normal_jump()
 await check_somersault(normal_apex)
 await check_somersault_arc()
 await check_jump_priority()
 await check_buffered_jump()
 await check_keyboard_reversal([KEY_W], [KEY_S], Vector2(0, 1), 37, "W to S")
 await check_keyboard_reversal([KEY_S], [KEY_W], Vector2(0, -1), -123, "S to W")
 await check_keyboard_reversal([KEY_A], [KEY_D], Vector2(1, 0), 37, "A to D")
 await check_keyboard_reversal([KEY_D], [KEY_A], Vector2(-1, 0), -123, "D to A")
 await check_keyboard_reversal([KEY_W, KEY_D], [KEY_S, KEY_A], Vector2(-1, 1), 71, "W+D to S+A")
 await check_keyboard_reversal([KEY_S, KEY_D], [KEY_W, KEY_A], Vector2(-1, -1), -48, "S+D to W+A")
 clear_input()
 if failures == 0:
  print("TURNAROUND RUNTIME CHECK PASSED (%d checks)" % checks)
 else:
  push_error("TURNAROUND RUNTIME CHECK: %d failures out of %d checks" % [failures, checks])
 get_tree().quit(int(failures > 0))

func check_skid() -> void:
 await setup()
 Input.action_press("move_forward")
 await frames()
 reverse()
 await frames()
 check(state() == NORMAL, "a low-speed reversal uses normal acceleration")
 Input.action_release("move_backward")
 Input.action_press("move_forward")
 await frames(24)
 var run_direction := flat(-camera.global_basis.z)
 var entry_speed := horizontal().length()
 var entry_facing := flat(visual.global_basis.z)
 reverse()
 await frames()
 check(state() == SKID and playback.get_current_node() == &"Turnaround_Skid",
  "running into a reversal activates the skid animation")
 check(horizontal().dot(run_direction) > 0 and horizontal().length() < entry_speed,
  "the first skid tick brakes and retains momentum")
 var facing := flat(visual.global_basis.z)
 check(facing.dot(entry_facing) < 0.99 and facing.dot(-run_direction) < 0.99,
  "visual heading starts turning without snapping")
 await frames(7)
 var left_hand := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_LeftHand")).origin
 var right_hand := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_RightHand")).origin
 check(left_hand.x - right_hand.x > 0.65, "skid pose spreads the arms for balance")
 for side in ["Left", "Right"]:
  var toe := skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + side + "ToeBase")).origin
  check(absf(skeleton.to_global(toe).y) < 0.16, "skid keeps the %s foot near the floor" % side.to_lower())
 var skid_ticks := 8
 while state() == SKID and skid_ticks < 60:
  skid_ticks += 1
  await frames()
 var hz := float(Engine.physics_ticks_per_second)
 check((skid_ticks - 1) / hz >= float(player.get("SkidMinimumDuration")) - 0.0001
  and (skid_ticks - 1) / hz <= float(player.get("SkidMaximumDuration")) + 1.0 / hz,
  "the skid respects its minimum and maximum time")
 await frames(24)
 check(state() == NORMAL and horizontal().dot(-run_direction) > entry_speed - 0.01,
  "holding the reversed input returns to running at the normal speed")
 Input.action_release("move_backward")
 Input.action_press("move_forward")
 await frames()
 check(state() == SKID, "a subsequent reversal can enter a fresh skid")
 Input.action_release("move_forward")
 await frames()
 check(state() == NORMAL, "releasing movement immediately cancels the skid")

func check_normal_jump() -> float:
 await setup()
 Input.action_press("move_forward")
 await frames(22)
 var origin := player.position.y
 Input.action_press("jump")
 await frames()
 check(absf(player.velocity.y - float(player.get("JumpVelocity"))) < 0.01
  and playback.get_current_node() == &"JumpStart", "ordinary Space still uses the regular jump")
 reverse()
 await frames()
 check(state() == NORMAL and not player.is_on_floor(),
  "a running-speed airborne reversal cannot start a grounded skid")
 var apex := player.position.y - origin
 for frame in 100:
  await frames()
  apex = maxf(apex, player.position.y - origin)
  if player.is_on_floor():
   break
 check(player.is_on_floor(), "the ordinary jump lands")
 return apex

func check_somersault(normal_apex: float) -> void:
 await setup()
 Input.action_press("move_forward")
 await frames(22)
 reverse()
 await frames(8)
 check(state() == SKID, "a running reversal remains eligible eight ticks later")
 Input.action_press("move_right", 0.45)
 var launch_direction := (flat(camera.global_basis.z) + flat(camera.global_basis.x) * 0.45).normalized()
 var camera_yaw := arm.rotation.y
 var origin := player.position.y
 Input.action_press("jump")
 await frames()
 check(state() == SOMERSAULT and playback.get_current_node() == &"Side_Somersault",
  "jump during the skid switches to the somersault state")
 check(absf(player.velocity.y - float(player.get("SomersaultVerticalVelocity"))) < 0.01,
  "somersault uses its own vertical launch")
 check(absf(horizontal().length() - float(player.get("SomersaultHorizontalSpeed"))) < 0.01
  and horizontal().normalized().dot(launch_direction) > 0.999,
  "launch captures the current diagonal camera-relative wish direction")
 var launch_velocity := horizontal()
 Input.action_release("move_backward")
 Input.action_release("jump")
 Input.action_press("move_right")
 var leg := skeleton.find_bone("mixamorig_LeftLeg")
 var hand := skeleton.find_bone("mixamorig_RightArm")
 var leg_start := skeleton.get_bone_pose_rotation(leg)
 var arm_start := skeleton.get_bone_pose_rotation(hand)
 await frames(3)
 var hz := float(Engine.physics_ticks_per_second)
 var steering_delta := (horizontal() - launch_velocity).length()
 check(steering_delta > 0.08 and steering_delta <= 3 * float(player.get("SomersaultAirAcceleration")) / hz + 0.01,
  "side somersault steers with its own acceleration")
 var previous_y := player.velocity.y
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < previous_y and state() == SOMERSAULT,
  "a second Space press in flight cannot relaunch the frog")
 Input.action_release("jump")
 var apex := player.position.y - origin
 var inverted_ticks := 0
 var inversion_passes := 0
 var was_inverted := false
 var takeoff_tilt := 0.0
 var capsule_upright := true
 var stayed_under_cap := true
 var speed_cap := minf(float(player.get("MoveSpeed")), float(player.get("SomersaultHorizontalSpeed")))
 var limbs_moved := false
 var saw_falling := false
 for frame in 100:
  await frames()
  apex = maxf(apex, player.position.y - origin)
  if frame == 2:
   takeoff_tilt = visual.global_basis.y.dot(launch_direction)
  var inverted := visual.global_basis.y.dot(Vector3.UP) < 0
  if inverted:
   inverted_ticks += 1
   inversion_passes += int(not was_inverted)
  was_inverted = inverted
  capsule_upright = (capsule_upright and capsule.global_basis.is_equal_approx(Basis.IDENTITY)
   and is_equal_approx(capsule.position.y, 0.9))
  stayed_under_cap = stayed_under_cap and horizontal().length() <= speed_cap + 0.005
  limbs_moved = limbs_moved or (leg_start.angle_to(skeleton.get_bone_pose_rotation(leg)) > 0.2
   and arm_start.angle_to(skeleton.get_bone_pose_rotation(hand)) > 0.2)
  saw_falling = saw_falling or playback.get_current_node() == &"Falling"
  if player.is_on_floor():
   break
 check(apex > normal_apex + 0.4, "a tapped somersault goes higher than a held ordinary jump")
 check(takeoff_tilt > 0.35, "the first quarter of the flip tips toward the launch direction")
 check(inverted_ticks > 2 and inversion_passes == 1 and visual.global_basis.y.dot(Vector3.UP) > 0.999,
  "the visual rolls through one complete inversion and recovers upright")
 check(limbs_moved and capsule_upright, "the skeletal limbs animate while the capsule stays upright")
 check(saw_falling and player.is_on_floor() and state() == NORMAL, "the flip transitions through falling into landing")
 check(stayed_under_cap and is_equal_approx(arm.rotation.y, camera_yaw), "flight respects the somersault speed cap and camera yaw")
 await frames(30)
 check(playback.get_current_node() == &"Locomotion", "landing restores locomotion")
 print("JUMP APEX: standard=%.3f m somersault=%.3f m" % [normal_apex, apex])

func check_somersault_arc() -> void:
 await setup()
 Input.action_press("move_forward")
 await frames(22)
 reverse()
 await frames(3)
 var origin := player.position
 Input.action_press("jump")
 await frames()
 check(state() == SOMERSAULT and not player.is_on_floor(), "straight-line arc starts in a somersault")
 var apex := player.position.y - origin.y
 for frame in 100:
  await frames()
  apex = maxf(apex, player.position.y - origin.y)
  if player.is_on_floor():
   break
 var offset := player.position - origin
 var travel := Vector2(offset.x, offset.z).length()
 print("STRAIGHT SOMERSAULT: apex=%.3f m horizontal travel=%.3f m" % [apex, travel])
 check(apex > 3.5, "the higher somersault rises more than 3.5 m")
 check(player.is_on_floor() and travel < 6.1, "holding the launch direction still covers less than 6.1 m")

func check_jump_priority() -> void:
 await setup()
 Input.action_press("move_forward")
 await frames(22)
 reverse()
 Input.action_press("jump")
 await frames()
 check(state() == SOMERSAULT, "simultaneous reverse and Space resolves to somersault")
 await setup()
 Input.action_press("move_forward")
 await frames(22)
 reverse()
 Input.action_press("crouch")
 Input.action_press("jump")
 await frames()
 check(state() == LONG_JUMP, "crouch plus Space still resolves to the established long jump")

func check_buffered_jump() -> void:
 await setup()
 player.position.y = 2.0
 player.velocity = Vector3.ZERO
 Input.action_press("move_forward")
 await frames(12)
 check(not player.is_on_floor(), "buffer setup stays airborne beyond coyote time")
 player.position.y = 0.14
 player.velocity = flat(-camera.global_basis.z) * float(player.get("MoveSpeed")) + Vector3.DOWN * 12
 Input.action_press("jump")
 await frames()
 check(player.is_on_floor(), "pressing Space before landing buffers the jump")
 Input.action_release("jump")
 reverse()
 await frames()
 check(state() == SOMERSAULT, "the existing jump buffer can launch a skid on the first grounded tick")

func send_keys(keys: Array, pressed: bool) -> void:
 for code in keys:
  var event := InputEventKey.new()
  event.physical_keycode = code
  event.pressed = pressed
  Input.parse_input_event(event)
 Input.flush_buffered_events()

func check_keyboard_reversal(original: Array, opposite: Array, direction: Vector2,
 camera_yaw: float, label: String) -> void:
 await setup()
 arm.rotation_degrees.y = camera_yaw
 var launch := (flat(camera.global_basis.x) * direction.x + flat(camera.global_basis.z) * direction.y).normalized()
 send_keys(original, true)
 await frames(22)
 check(horizontal().dot(-launch) > 9, label + " builds speed through the physical key bindings")
 send_keys(opposite, true)
 await frames()
 check(state() == SKID and horizontal().dot(-launch) > 0, label + " skids while both directions are held")
 send_keys([KEY_SPACE], true)
 await frames()
 check(state() == SOMERSAULT and horizontal().normalized().dot(launch) > 0.999,
  label + " launches the somersault in the reversed camera-relative direction")
 send_keys(original + opposite + [KEY_SPACE], false)
