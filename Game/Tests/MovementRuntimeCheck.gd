extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var intended := {"crouch":false,"move_forward":false,"move_backward":false,"move_left":false,"move_right":false,"jump":false,"attack":false}

## Opt-in integration check using the real player, input map and physics engine.
var player: CharacterBody3D
var tick := 0
var launch_facing := 0.0
var failures := 0
var running_hips_height := 0.0

func hips_height() -> float:
 var skeleton: Skeleton3D = player.get_node("VisualRoot/DreamAnt/SmartRigArmature/Skeleton3D")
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
   check(absf(speed() - 8.5) < 0.01, "normal run tuning preserved")
   running_hips_height = hips_height()
   shift(true)
  61:
   check(absf(speed() - 8.5) < 0.01, "slide preserves entry momentum")
   var playback: AnimationNodeStateMachinePlayback = player.get_node("AnimationTree").get("parameters/Movement/playback")
   check(playback.get_current_node() == &"CrouchEnter", "running slide starts crouch animation immediately")
  69:
   check(speed() < 7.1 and speed() > 6.7, "slide brakes at the faster configured rate")
   check(hips_height() < running_hips_height - 0.08, "slide visibly crouches before stopping")
   launch_facing = player.get_node("VisualRoot").rotation.y
   press_action("jump")
  70:
   check(not player.is_on_floor(), "long jump leaves floor")
   check(absf(player.velocity.y - 7.0) < 0.01, "long jump vertical launch")
   check(absf(speed() - 11.0) < 0.01, "long jump horizontal launch")
   release_action("jump")
   release_action("move_forward")
   press_action("move_backward")
  72:
   press_action("jump")
  73:
   check(absf(player.velocity.y - 7.0) < 0.01, "long jump allows double jump")
   check(speed() <= 1.1, "double jump brakes long-jump momentum")
   check(absf(angle_difference(launch_facing,player.get_node("VisualRoot").rotation.y))>0.1,
    "air jump turns toward the newly pressed direction")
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
   press_action("jump")
  131:
   check(absf(player.velocity.y - 7.0) < 0.01, "ordinary double jump preserved")
   check(speed() <= 0.86, "double jump brakes horizontal motion")
   release_action("jump")
  132:
   release_action("move_left")
   press_action("move_right")
  133:
   press_action("jump")
  134:
   check(player.velocity.y < 7.0, "third jump rejected")
   release_action("jump")
  142:
   var right: Vector3 = player.get_node("CameraPivot/SpringArm3D/Camera3D").global_basis.x
   right.y=0
   check(not player.is_on_floor() and player.velocity.dot(right)>0,"opposite button reverses airborne travel")
   check(player.get_node("VisualRoot").global_basis.z.dot(right.normalized())>0.8,"facing follows new direction after air jump")
   print("AIR CONTROL RIGHT: velocity=",player.velocity," facing_dot=",player.get_node("VisualRoot").global_basis.z.dot(right.normalized()))
   release_action("move_right")
  200:
   check(player.is_on_floor(), "double jump lands")
   press_action("move_forward")
  225:
   shift(true)
  227:
   # Move beyond the floor while sliding, then allow floor contact to clear.
   player.position.x = 60
  230:
   check(not player.is_on_floor(), "slide has left ledge")
   press_action("jump")
  231:
   check(absf(player.velocity.y - 7.0) < 0.01, "ledge jump uses ordinary air jump")
   check(speed() < 1.0, "ledge departure cannot launch long jump")
   release_action("jump")
   release_action("move_forward")
   shift(false)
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
