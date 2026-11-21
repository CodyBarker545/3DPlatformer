extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var intended := {"crouch":false,"move_forward":false,"move_backward":false,"move_left":false,"move_right":false,"jump":false}

## Opt-in integration check using the real player, input map and physics engine.
var player: CharacterBody3D
var tick := 0
var pre_press_vertical := 0.0
var failures := 0
var running_hips_height := 0.0
var long_jump_origin := Vector3.ZERO
var measuring_crouch_jump := false
var crouch_jump_apex := 0.0
var crouch_jump_range := 0.0

func hips_height() -> float:
 var tree: AnimationTree = player.get_node("AnimationTree")
 var model: Node3D = tree.get_node(tree.root_node)
 var skeleton: Skeleton3D = model.get_node("SmartRigArmature/Skeleton3D")
 return skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_Hips")).origin.y

func _ready() -> void:
 process_physics_priority = 100
 if DisplayServer.get_name()!="headless":
  get_window().unfocusable=true
  get_window().mouse_passthrough=true
 var floor_body := StaticBody3D.new()
 var collision := CollisionShape3D.new()
 var shape := BoxShape3D.new()
 shape.size = Vector3(100, 1, 100)
 collision.shape = shape
 floor_body.position.y = -0.5
 floor_body.add_child(collision)
 add_child(floor_body)
 player = load("res://Scenes/Player/PlayerController.tscn").instantiate()
 player.position = Vector3(0, 0.1, 0)
 add_child(player)
 var driver=InputDriver.new()
 driver.harness=self
 driver.process_physics_priority=-100
 add_child(driver)
 check(InputMap.has_action("crouch"), "crouch action exists")
 var binding: InputEventKey = InputMap.action_get_events("crouch")[0]
 check(binding.physical_keycode == KEY_SHIFT and binding.location == KEY_LOCATION_LEFT,
  "crouch is bound to physical Left Shift")

func shift(pressed: bool) -> void:
 intended.crouch=pressed
 var event := InputEventKey.new()
 event.physical_keycode = KEY_SHIFT
 event.location = KEY_LOCATION_LEFT
 event.pressed = pressed
 Input.parse_input_event(event)
 Input.flush_buffered_events()

func speed() -> float:
 return Vector2(player.velocity.x, player.velocity.z).length()

func check(condition: bool, message: String) -> void:
 if not condition:
  failures += 1
  push_error("MOVEMENT CHECK FAILED: " + message)

func _physics_process(_delta: float) -> void:
 tick += 1
 if measuring_crouch_jump:
  var offset := player.position - long_jump_origin
  crouch_jump_apex = maxf(crouch_jump_apex, offset.y)
  if player.is_on_floor():
   crouch_jump_range = Vector2(offset.x, offset.z).length()
   measuring_crouch_jump = false
 match tick:
  20:
   check(player.is_on_floor(), "player settles onto floor")
   shift(true)
   press_action("move_forward")
  35:
   check(Input.is_action_pressed("crouch"), "physical Shift activates crouch")
   check(speed() < 0.01, "crouch blocks running")
   shift(false)
  60:
   check(absf(speed() - float(player.get("MoveSpeed"))) < 0.01, "normal run tuning preserved")
   running_hips_height = hips_height()
   shift(true)
  61:
   check(absf(speed() - float(player.get("MoveSpeed"))) < 0.01, "slide preserves entry momentum")
   var playback: AnimationNodeStateMachinePlayback = player.get_node("AnimationTree").get("parameters/Movement/playback")
   check(playback.get_current_node() == &"CrouchEnter", "running slide starts crouch animation immediately")
  69:
   var expected_speed := float(player.get("MoveSpeed")) - 8.0 * float(player.get("SlideFriction")) / Engine.physics_ticks_per_second
   check(absf(speed() - expected_speed) < 0.05, "slide brakes at the configured rate")
   check(hips_height() < running_hips_height - 0.08, "slide visibly crouches before stopping")
   press_action("jump")
  70:
   check(not player.is_on_floor(), "long jump leaves floor")
   check(absf(player.velocity.y - float(player.get("LongJumpVerticalVelocity"))) < 0.01, "long jump vertical launch")
   check(absf(speed() - float(player.get("LongJumpHorizontalSpeed"))) < 0.01, "long jump horizontal launch")
   release_action("jump")
   release_action("move_forward")
   press_action("move_backward")
  72:
   pre_press_vertical = player.velocity.y
   press_action("jump")
  73:
   check(player.velocity.y < pre_press_vertical and player.get("GameplayState") == 3,
    "second jump press preserves the long-jump arc")
   check(absf(speed() - float(player.get("LongJumpHorizontalSpeed"))) < 0.01,
    "second jump press preserves long-jump momentum")
   release_action("jump")
   release_action("move_backward")
   shift(false)
  125:
   check(player.is_on_floor(), "long jump lands")
   press_action("jump")
  126:
   check(absf(player.velocity.y - 10.0) < 0.01, "landing restores normal jump")
   release_action("jump")
   press_action("move_left")
  129:
   var left: Vector3 = -player.get_node("CameraPivot/SpringArm3D/Camera3D").global_basis.x
   left.y=0
   check(player.velocity.dot(left)>1.0,"left button steers the airborne jump")
   check(player.get_node("VisualRoot").global_basis.z.dot(left.normalized())>0.5,"airborne character turns toward left input")
   print("AIR CONTROL LEFT: velocity=",player.velocity," facing_dot=",player.get_node("VisualRoot").global_basis.z.dot(left.normalized()))
  130:
   pre_press_vertical = player.velocity.y
   press_action("jump")
  131:
   check(player.velocity.y < pre_press_vertical, "second jump without contact is rejected")
   release_action("jump")
   release_action("move_left")
   press_action("move_right")
  142:
   var right: Vector3 = player.get_node("CameraPivot/SpringArm3D/Camera3D").global_basis.x
   right.y=0
   check(not player.is_on_floor() and player.velocity.dot(right)>0,"opposite button reverses airborne travel")
   check(player.get_node("VisualRoot").global_basis.z.dot(right.normalized())>0.8,"facing follows new direction while airborne")
   print("AIR CONTROL RIGHT: velocity=",player.velocity," facing_dot=",player.get_node("VisualRoot").global_basis.z.dot(right.normalized()))
   release_action("move_right")
  200:
   check(player.is_on_floor(), "normal jump lands")
   press_action("move_forward")
  225:
   shift(true)
  227:
   # Move beyond the floor while sliding, then allow floor contact to clear.
   player.position.x = 60
  238:
   check(not player.is_on_floor(), "slide has left ledge")
   pre_press_vertical = player.velocity.y
   press_action("jump")
  239:
   check(player.velocity.y < pre_press_vertical, "ledge jump after coyote time is rejected")
   check(player.get("GameplayState") != 3, "ledge departure cannot launch long jump")
   release_action("jump")
   release_action("move_forward")
   shift(false)
   player.ResetTongueGrapple()
   player.position = Vector3(0, 0.1, 0)
   player.velocity = Vector3.ZERO
  260:
   shift(true)
  273:
   check(player.is_on_floor() and speed() < 0.01, "directional crouch jump starts from rest")
   long_jump_origin = player.position
   press_action("move_right")
   press_action("jump")
  274:
   check(player.get("GameplayState") == 3 and player.velocity.x > 16.0, "crouch jump launches toward the held direction")
   measuring_crouch_jump = true
   release_action("jump")
   release_action("move_right")
   shift(false)
  330:
   print("CROUCH JUMP: distance=", crouch_jump_range, " apex=", crouch_jump_apex)
   check(not measuring_crouch_jump and crouch_jump_range > 9.0, "tapped crouch jump clears more than nine metres")
   check(crouch_jump_apex > 0.75 and crouch_jump_apex < 1.1, "tapped crouch jump holds its low arc")
   if failures == 0:
    print("MOVEMENT RUNTIME CHECK PASSED")
   else:
    push_error("MOVEMENT RUNTIME CHECK: %d failure(s)" % failures)
   if DisplayServer.get_name()!="headless":
    await get_tree().create_timer(20).timeout
   get_tree().quit(0 if failures == 0 else 1)

func press_action(action: String):
 intended[action]=true
 Input.action_press(action)
func release_action(action: String):
 intended[action]=false
 Input.action_release(action)
func drive_input():
 for action in intended:
  if intended[action] and not Input.is_action_pressed(action): Input.action_press(action)
  elif not intended[action] and Input.is_action_pressed(action): Input.action_release(action)
