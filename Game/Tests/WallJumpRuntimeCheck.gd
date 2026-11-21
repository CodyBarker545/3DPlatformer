extends SceneTree

# Run with Godot .NET --headless --path Game --script res://Tests/WallJumpRuntimeCheck.gd.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
var world: Node3D
var player: CharacterBody3D
var failures := 0
var observer: PhysicsObserver

class IgnorePhysicalMouseMotion extends Node:
 func _input(event: InputEvent) -> void:
  if event is InputEventMouseMotion:
   get_viewport().set_input_as_handled()

class PhysicsObserver extends Node:
 signal stepped
 func _physics_process(_delta: float) -> void:
  stepped.emit()

func _initialize() -> void:
 run.call_deferred()

func frames(count: int = 1) -> void:
 for frame in count:
  await observer.stepped

func check(condition: bool, message: String) -> void:
 if not condition:
  failures += 1
  push_error("WALL JUMP: " + message)

func box(center: Vector3, size: Vector3, angle: float = 0.0) -> void:
 var body := StaticBody3D.new()
 body.position = center
 body.rotation.z = angle
 var collision := CollisionShape3D.new()
 var shape := BoxShape3D.new()
 shape.size = size
 collision.shape = shape
 body.add_child(collision)
 world.add_child(body)

func setup(at: Vector3) -> void:
 for action in ["jump", "move_left", "move_right", "move_forward", "move_backward"]:
  Input.action_release(action)
 if is_instance_valid(world):
  world.free()
 world = Node3D.new()
 root.add_child(world)
 player = PLAYER.instantiate()
 player.position = at
 world.add_child(player)

func wait_for_wall(direction: Vector3, limit: int = 90) -> bool:
 for frame in limit:
  if player.is_on_wall() and player.get_wall_normal().dot(direction) > 0.9:
   return true
  await frames()
 return false

func launch_points_away(direction: Vector3) -> bool:
 var horizontal := Vector3(player.velocity.x, 0, player.velocity.z)
 return horizontal.is_equal_approx(direction * 6.0) and is_equal_approx(player.velocity.y, 9.0)

func grounded_wall() -> void:
 setup(Vector3(0, 0.1, 0))
 box(Vector3(0, -0.5, 0), Vector3(12, 1, 12))
 box(Vector3(1.5, 4, 0), Vector3(1, 10, 12))
 Input.action_press("move_right")
 await frames(25)
 check(player.is_on_floor() and player.is_on_wall(), "grounded setup contacts wall and floor")
 Input.action_press("jump")
 await frames()
 check(is_equal_approx(player.velocity.y, 10.0), "Space uses ground jump beside wall")
 check(player.velocity.x > -1.0, "ground jump does not kick horizontally")
 await frames(3)
 check(player.velocity.y < 10.0 and player.velocity.y > 0.0, "holding Space does not automatically wall jump")

func wall_chain() -> void:
 setup(Vector3(0, 3, 0))
 box(Vector3(2.3, 10, 0), Vector3(1, 28, 12))
 box(Vector3(-2.3, 10, 0), Vector3(1, 28, 12))
 player.velocity = Vector3(8, 7, 0)
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "right wall contact")
 check(player.velocity.y > 0.0, "right wall reached while rising")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "launch left away from right wall")
 var playback: AnimationNodeStateMachinePlayback = player.get_node("AnimationTree").get("parameters/Movement/playback")
 check(playback.get_current_node() == &"JumpStart", "wall jump plays existing JumpStart")
 await frames(6)
 check(is_equal_approx(player.velocity.x, -6.0), "opposing input cannot cancel launch during lock")
 Input.action_release("move_right")
 Input.action_press("move_left")
 Input.action_release("jump")
 check(await wait_for_wall(Vector3.RIGHT), "left wall reached after separation")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.RIGHT), "launch right away from left wall")
 Input.action_release("jump")
 Input.action_release("move_left")
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "returned to first wall after separation")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "can jump again from first wall after recontact")
 await frames(22)
 check(playback.get_current_node() == &"JumpRise", "wall jump transitions to rising animation")
 await frames(28)
 check(playback.get_current_node() == &"Falling", "wall jump transitions to falling animation")

func buffered_wall() -> void:
 setup(Vector3(0, 5, 0))
 box(Vector3(0, 4, -2), Vector3(12, 18, 1))
 player.velocity = Vector3(0, -3, -8)
 Input.action_press("move_forward")
 await frames(4)
 check(not player.is_on_wall(), "early jump press starts before wall contact")
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < 0, "early press gives no launch before contact")
 for frame in 8:
  if player.velocity.y > 0: break
  await frames()
 check(launch_points_away(Vector3.BACK), "buffered Space launches from forward wall while falling")

func same_wall_recontact() -> void:
 setup(Vector3(0, 4, 0))
 box(Vector3(1.5, 8, 0), Vector3(1, 80, 12))
 player.set("WallJumpControlLock", 0.05)
 player.set("WallRecontactCooldown", 0.75)
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "single wall contact")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "single wall kicks away")
 Input.action_release("jump")
 await frames(2)
 check(not player.is_on_wall(), "launch clears the wall")
 check(await wait_for_wall(Vector3.LEFT, 30), "steering regains control and reaches the same wall")
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < 8, "recontact inside the cooldown cannot jump")
 await frames(46)
 check(player.velocity.y < 0, "holding jump even after cooldown cannot retrigger")
 check(player.is_on_wall(), "still in contact after cooldown")
 Input.action_release("jump")
 await frames()
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "fresh press can launch after separation and cooldown")

func inside_corner() -> void:
 setup(Vector3.ZERO)
 box(Vector3(1.5, 8, 0), Vector3(1, 24, 12))
 box(Vector3(0, 8, -1.5), Vector3(12, 24, 1))
 Input.action_press("move_right")
 Input.action_press("move_forward")
 check(await wait_for_wall(Vector3.LEFT, 25) or player.is_on_wall(), "inside corner contact")
 Input.action_press("jump")
 await frames()
 var horizontal := Vector3(player.velocity.x, 0, player.velocity.z)
 check(is_equal_approx(horizontal.length(), 6.0) and horizontal.dot(Vector3(-1, 0, 1)) >= 6.0,
  "corner chooses an outward direction at the configured speed")

func rejected_surfaces() -> void:
 setup(Vector3(0, 2.0, 0))
 box(Vector3(0, 4.0, 0), Vector3(12, 1, 12))
 player.velocity = Vector3.UP * 7
 for frame in 8:
  if player.is_on_ceiling(): break
  await frames()
 check(player.is_on_ceiling(), "ceiling contact setup")
 Input.action_press("jump")
 await frames()
 check(player.velocity.y <= 0.0, "ceiling cannot launch a wall jump")

 setup(Vector3(0.5, 5, 0))
 box(Vector3(1.8, 5, 0), Vector3(1, 8, 12), deg_to_rad(35))
 player.velocity = Vector3(8, 0, 0)
 Input.action_press("move_right")
 for frame in 20:
  if player.is_on_wall(): break
  await frames()
 check(player.is_on_wall(), "steep slope is classified as a wall by Godot")
 check(absf(player.get_wall_normal().y) > 0.3, "slope exceeds wall jump threshold")
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < 8.0, "steep slope cannot launch a wall jump")

func grapple_wall() -> void:
 setup(Vector3(0, 5, 0))
 box(Vector3(0, 4, -5), Vector3(20, 20, 1))
 await frames(3)
 var arm: SpringArm3D = player.get_node("CameraPivot/SpringArm3D")
 var camera: Camera3D = arm.get_node("Camera3D")
 var tongue := player.get_node("TongueGrapple")
 var click := InputEventMouseButton.new()
 click.button_index = MOUSE_BUTTON_LEFT
 click.pressed = true
 check(click.is_action_pressed("tongue_grapple"), "left click maps to tongue grapple")
 if DisplayServer.get_name() == "headless":
  # The dummy display cannot capture a mouse. Exercise the same camera aim and fire calls.
  arm.rotation_degrees = Vector3.ZERO
  await frames(3)
  tongue.Fire(tongue.GetAimPoint(camera), -camera.global_basis.z)
 else:
  var motion := InputEventMouseMotion.new()
  motion.relative = Vector2(160, -100)
  arm._UnhandledInput(motion)
  check(absf(arm.rotation_degrees.y) > 10 and absf(arm.rotation_degrees.x) < 1,
   "captured mouse motion still changes camera yaw and pitch")
  arm.rotation_degrees = Vector3.ZERO
  await frames(3)
  check(player.get_node("TongueAimHUD").visible, "captured camera displays aim reticle")
  Input.parse_input_event(click)
  Input.flush_buffered_events()
 check(await wait_for_wall(Vector3.BACK, 40), "left click aims, attaches, and pulls into wall contact")
 check(tongue.IsAttached and absf(tongue.Tip.z + 4.5) < 0.01, "tongue remains attached at surface when wall is reached")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.BACK), "Space launches away after tongue pull")
 check(not tongue.IsAttached, "wall jump releases active attachment")
 await frames(4)
 check(player.velocity.z > 5.9, "released grapple does not pull back into wall")

func run() -> void:
 root.add_child(IgnorePhysicalMouseMotion.new())
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 await grounded_wall()
 await wall_chain()
 await buffered_wall()
 await same_wall_recontact()
 await inside_corner()
 await rejected_surfaces()
 await grapple_wall()
 print("WALL JUMP RUNTIME CHECK: %d failure(s)" % failures)
 quit(0 if failures == 0 else 1)
