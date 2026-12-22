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
 return (horizontal.is_equal_approx(direction * float(player.get("WallJumpHorizontalVelocity")))
  and is_equal_approx(player.velocity.y, float(player.get("WallJumpVerticalVelocity"))))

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
 check(is_equal_approx(player.velocity.x, -float(player.get("WallJumpHorizontalVelocity"))),
  "opposing input cannot cancel launch during lock")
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

func wall_kick_arc() -> void:
 setup(Vector3(0, 7, 0))
 box(Vector3(1.5, 8, 0), Vector3(1, 22, 12))
 player.velocity = Vector3(8, 0, 0)
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "wall-kick range setup reaches the wall")
 var origin := player.position
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "tap launches the frog up and away")
 Input.action_release("jump")
 var apex := player.position.y - origin.y
 var separation := origin.x - player.position.x
 for frame in 45:
  await frames()
  apex = maxf(apex, player.position.y - origin.y)
  separation = maxf(separation, origin.x - player.position.x)
 print("WALL KICK (tap, holding into wall): rise=%.3f m separation=%.3f m" % [apex, separation])
 check(apex > 3.0, "a tapped wall kick rises over three meters")
 check(separation > 2.35, "a wall kick carries away even with opposing input")

func same_wall_recontact() -> void:
 setup(Vector3(0, 4, 0))
 box(Vector3(1.5, 8, 0), Vector3(1, 80, 12))
 player.set("WallJumpControlLock", 0.05)
 player.set("WallRecontactCooldown", 0.75)
 # This part covers the cooldown and the contact window, so let him steer straight back.
 player.set("WallReturnAcceleration", 55.0)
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
 check(player.velocity.y < float(player.get("WallJumpVerticalVelocity")), "recontact inside the cooldown cannot jump")
 await frames(46)
 check(player.velocity.y < 0, "holding jump even after cooldown cannot retrigger")
 check(player.is_on_wall(), "still in contact after cooldown")
 Input.action_release("jump")
 await frames()
 Input.action_press("jump")
 await frames()
 check(not launch_points_away(Vector3.LEFT), "cooldown expiry cannot open a window during continued contact")
 Input.action_release("jump")
 Input.action_release("move_right")
 Input.action_press("move_left")
 await frames(8)
 Input.action_release("move_left")
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "a new approach reaches the wall after cooldown")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.LEFT), "fresh contact opens a new jump window")

func brace(limit: int) -> bool:
 for frame in limit:
  if player.IsWallSliding:
   return true
  await frames()
 return false

# One flat wall, steering straight back into it every time. `dash_after` adds an air dash back.
func one_wall_cannot_be_climbed(dash_after: int, panels: bool) -> void:
 setup(Vector3(0, 5, 0))
 if panels: # The same flat wall made of two colliders.
  box(Vector3(1.5, -44.3, 0), Vector3(1, 100, 12))
  box(Vector3(1.5, 55.7, 0), Vector3(1, 100, 12))
 else:
  box(Vector3(1.5, 0, 0), Vector3(1, 200, 12))
 player.velocity = Vector3(8, 2, 0)
 Input.action_press("move_right")
 var heights: Array[float] = []
 for kick in 3:
  if not await brace(300): break
  heights.append(player.position.y)
  Input.action_press("jump")
  for frame in 3: await frames()
  Input.action_release("jump")
  if dash_after > 0 and kick == 0:
   await frames(dash_after)
   Input.action_press("air_dash")
   await frames()
   Input.action_release("air_dash")
 print("ONE WALL dash=%d panels=%s kick heights: %s" % [dash_after, panels, heights])
 check(heights.size() > 0, "single wall is reached")
 for index in range(1, heights.size()):
  check(heights[index] < heights[index - 1], "a kick from the same wall is never higher than the last (%s)" % [heights])

func facing_walls_still_climb() -> void:
 setup(Vector3(0, 5, 0))
 box(Vector3(1.5, 0, 0), Vector3(1, 200, 12))
 box(Vector3(-4, 0, 0), Vector3(1, 200, 12))
 player.velocity = Vector3(8, 2, 0)
 var toward := "move_right"
 Input.action_press(toward)
 var first := 0.0
 var last := 0.0
 for kick in 5:
  check(await brace(60), "facing walls: reaches wall %d" % (kick + 1))
  last = player.position.y
  if kick == 0: first = last
  Input.action_press("jump")
  await frames(3)
  Input.action_release("jump")
  Input.action_release(toward)
  toward = "move_left" if toward == "move_right" else "move_right"
  Input.action_press(toward)
 print("FACING WALLS: four crossings gained %.2f m" % (last - first))
 check(last - first > 8.0, "facing walls still climb")

func kick_steering() -> void:
 # Holding back stops him, then he only drifts home.
 setup(Vector3(0, 5, 0))
 box(Vector3(1.5, 0, 0), Vector3(1, 200, 60))
 player.velocity = Vector3(8, 2, 0)
 Input.action_press("move_right")
 check(await brace(30), "steering setup reaches the wall")
 Input.action_press("jump")
 await frames(2)
 Input.action_release("jump")
 await frames(40)
 check(player.velocity.x < 3.0, "holding back never rebuilds speed toward the wall quickly (%.1f)" % player.velocity.x)
 # Sideways is ordinary air steering.
 Input.action_release("move_right")
 Input.action_press("move_forward")
 await frames(12)
 check(player.velocity.z < -9.5, "steering along the wall is as strong as ever (%.1f)" % player.velocity.z)

func kick_keeps_speed_along_wall() -> void:
 for speed in [5.0, 14.0]:
  setup(Vector3(0, 5, 0))
  box(Vector3(1.5, 0, 0), Vector3(1, 200, 60))
  player.velocity = Vector3(8, 2, -speed)
  Input.action_press("move_right")
  Input.action_press("move_forward")
  check(await brace(30), "angled approach reaches the wall")
  var along: float = player.velocity.z
  Input.action_press("jump")
  await frames()
  var limit: float = player.get("WallJumpKeptSpeed")
  check(is_equal_approx(player.velocity.z, clampf(along, -limit, limit)), "the kick keeps speed along the wall (%.1f of %.1f)" % [player.velocity.z, along])
  check(is_equal_approx(player.velocity.x, -9.0), "the kick outward is unchanged")

func timed_wall_slide() -> void:
 setup(Vector3(0, 13, 0))
 box(Vector3(1.5, 9, 0), Vector3(1, 40, 12))
 player.velocity = Vector3(7, -6, 0)
 Input.action_press("move_right")
 check(await wait_for_wall(Vector3.LEFT), "falling approach reaches the slide wall")
 check(player.IsWallSliding, "contact immediately opens the slide window")
 await frames(5)
 var tree: AnimationTree = player.get_node("AnimationTree")
 check(tree.get("parameters/WallSlidePose/blend_amount") > 0.9, "wall pose is visible during the window")
 check(player.velocity.y >= -3.6, "wall slide briefly brakes the fall")
 await frames(14)
 check(not player.IsWallSliding and player.is_on_wall(), "window expires during continued contact")
 check(tree.get("parameters/WallSlidePose/blend_amount") < 0.01, "frog releases the wall pose")
 Input.action_press("jump")
 await frames()
 check(player.velocity.y < -3.6, "a late jump press keeps falling")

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
 var kick_speed := float(player.get("WallJumpHorizontalVelocity"))
 check(is_equal_approx(horizontal.length(), kick_speed) and horizontal.dot(Vector3(-1, 0, 1)) >= kick_speed,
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
 var hud: CanvasLayer = player.get_node("TongueAimHUD")
 var reticle: Control = hud.get_node("Center/Reticle")
 var click := InputEventMouseButton.new()
 click.button_index = MOUSE_BUTTON_LEFT
 click.pressed = true
 check(click.is_action_pressed("tongue_grapple"), "left click maps to tongue grapple")
 var headless := DisplayServer.get_name() == "headless"
 if headless:
  # The dummy display cannot capture the mouse, so show the HUD directly.
  player.set_process(false)
  hud.show()
 else:
  var motion := InputEventMouseMotion.new()
  motion.relative = Vector2(160, -100)
  arm._UnhandledInput(motion)
  check(absf(arm.rotation_degrees.y) > 10 and absf(arm.rotation_degrees.x) < 1,
   "captured mouse motion still changes camera yaw and pitch")
 arm.rotation_degrees = Vector3.ZERO
 await frames(3)
 var viewport := camera.get_viewport().get_visible_rect()
 var reticle_center := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
 check(reticle_center.distance_to(viewport.position + viewport.size * Vector2(0.5, 0.4)) <= 1.0,
  "the reticle is horizontally centered and clear of the character")
 var aim: Vector3 = tongue.GetAimPoint(camera)
 check(camera.unproject_position(aim).distance_to(reticle_center) <= 1.0,
  "the camera aim ray passes through the displayed reticle")
 if headless:
  tongue.FireAtReticle(aim, camera)
 else:
  check(hud.visible, "captured camera displays aim reticle")
  Input.parse_input_event(click)
  Input.flush_buffered_events()
 check(await wait_for_wall(Vector3.BACK, 40), "left click aims, attaches, and pulls into wall contact")
 check(tongue.IsAttached and absf(tongue.Tip.z + 4.5) < 0.01, "tongue remains attached at surface when wall is reached")
 Input.action_press("jump")
 await frames()
 check(launch_points_away(Vector3.BACK), "Space launches away after tongue pull")
 check(not tongue.IsAttached, "wall jump releases active attachment")
 await frames(4)
 check(player.velocity.z > float(player.get("WallJumpHorizontalVelocity")) - 0.1,
  "released grapple does not pull back into wall")

func run() -> void:
 root.add_child(IgnorePhysicalMouseMotion.new())
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 await grounded_wall()
 await wall_chain()
 await buffered_wall()
 await wall_kick_arc()
 await timed_wall_slide()
 await same_wall_recontact()
 await one_wall_cannot_be_climbed(0, false)
 await one_wall_cannot_be_climbed(13, false)
 await one_wall_cannot_be_climbed(28, false)
 await one_wall_cannot_be_climbed(28, true)
 await facing_walls_still_climb()
 await kick_steering()
 await kick_keeps_speed_along_wall()
 await inside_corner()
 await rejected_surfaces()
 await grapple_wall()
 print("WALL JUMP RUNTIME CHECK: %d failure(s)" % failures)
 quit(0 if failures == 0 else 1)
