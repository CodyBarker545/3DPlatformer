extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/IdleRuntimeCheck.gd
# The resting frog sways, keeps his feet still, plays the Jig after a wait and drops it on any input.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")

class PhysicsObserver extends Node:
 signal stepped
 func _physics_process(_delta: float) -> void:
  stepped.emit()

var observer: PhysicsObserver
var player: CharacterBody3D
var skeleton: Skeleton3D
var playback: AnimationNodeStateMachinePlayback
var failures := 0

func _initialize() -> void:
 run.call_deferred()

func frames(count := 1) -> void:
 for frame in count:
  await observer.stepped

func check(ok: bool, message: String) -> void:
 print("IDLE CHECK: ", "PASS " if ok else "FAIL ", message)
 if not ok:
  failures += 1
  push_error("%s (animation=%s)" % [message, playback.get_current_node()])

func joint(label: String) -> Vector3:
 return skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_" + label)).origin

func wait_for(node: StringName, limit: int) -> int:
 for frame in limit:
  if playback.get_current_node() == node:
   return frame
  await frames()
 return -1

func run() -> void:
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 var floor_body := StaticBody3D.new()
 var collision := CollisionShape3D.new()
 collision.shape = BoxShape3D.new()
 collision.shape.size = Vector3(100, 1, 100)
 floor_body.position.y = -0.5
 floor_body.add_child(collision)
 root.add_child(floor_body)
 player = PLAYER.instantiate()
 player.set("FlourishDelay", 6.0)
 root.add_child(player)
 var tree: AnimationTree = player.get_node("AnimationTree")
 playback = tree.get("parameters/Movement/playback")
 skeleton = tree.get_node(tree.root_node).get_node("SmartRigArmature/Skeleton3D")
 await frames(60)

 check(playback.get_current_node() == &"Locomotion", "a resting frog uses the idle")
 var hands := {"Left": Vector2(INF, -INF), "Right": Vector2(INF, -INF)}
 var feet := {"Left": joint("LeftFoot"), "Right": joint("RightFoot")}
 var opposite := 0
 var slide := 0.0
 for frame in 144: # One full swing at 60 steps a second.
  await frames()
  for side in hands:
   var forward := joint(side + "Hand").z
   hands[side] = Vector2(minf(hands[side].x, forward), maxf(hands[side].y, forward))
   slide = maxf(slide, feet[side].distance_to(joint(side + "Foot")))
 for side in hands:
  check(hands[side].y - hands[side].x > 0.08, "%s arm swings back and forth (%.3f m)" % [side, hands[side].y - hands[side].x])
 check(slide < 0.01, "feet stay planted (%.4f m)" % slide)

 check(await wait_for(&"Flourish", 400) > 0, "the Jig starts after standing still")
 await frames(150)
 check(playback.get_current_node() == &"Flourish", "the Jig keeps playing")
 var remaining := await wait_for(&"Locomotion", 200)
 check(remaining > 100, "the Jig plays through and returns to the idle")

 check(await wait_for(&"Flourish", 400) > 0, "the Jig returns after another wait")
 await frames(40)
 Input.action_press("move_right")
 await frames(3)
 check(playback.get_current_node() == &"Locomotion" and player.velocity.length() > 1.0, "moving drops the Jig at once")
 Input.action_release("move_right")

 check(await wait_for(&"Flourish", 500) > 0, "the Jig returns after moving")
 await frames(40)
 Input.action_press("jump")
 await frames(3)
 check(playback.get_current_node() == &"JumpStart" and player.velocity.y > 5.0, "jumping drops the Jig at once")
 Input.action_release("jump")

 check(await wait_for(&"Flourish", 600) > 0, "the Jig returns after jumping")
 await frames(40)
 Input.action_press("crouch")
 await frames(4)
 check(playback.get_current_node() in [&"CrouchEnter", &"CrouchIdle"], "crouching drops the Jig at once")
 Input.action_release("crouch")
 print("IDLE RUNTIME CHECK ", "PASSED" if failures == 0 else "FAILED")
 quit(0 if failures == 0 else 1)
