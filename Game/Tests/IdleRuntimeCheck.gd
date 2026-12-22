extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/IdleRuntimeCheck.gd
# The resting frog taps to a tune with his left foot, keeps the right one still, plays the ugly stick and step dances in turn, and drops either on any input.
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
 var toes := Vector2(INF, -INF)
 for frame in 144: # More than two swings at 60 steps a second.
  await frames()
  for side in hands:
   var forward := joint(side + "Hand").z
   hands[side] = Vector2(minf(hands[side].x, forward), maxf(hands[side].y, forward))
  slide = maxf(slide, feet.Right.distance_to(joint("RightFoot")))
  toes = Vector2(minf(toes.x, joint("LeftToeBase").y), maxf(toes.y, joint("LeftToeBase").y))
 for side in hands:
  check(hands[side].y - hands[side].x > 0.08, "%s arm swings back and forth (%.3f m)" % [side, hands[side].y - hands[side].x])
 check(slide < 0.01, "the right foot stays planted (%.4f m)" % slide)

 check(toes.y - toes.x > 0.04, "the left foot taps (%.3f m)" % (toes.y - toes.x))

 # The ugly stick comes first, then the Jig, in turn.
 var props: Node3D = tree.get_node(tree.root_node).get_node("IdleProps")
 var stick: Node3D = props.get_node("UglyStick")
 var beater: Node3D = props.get_node("Beater")
 check(not props.visible, "the ugly stick is out of sight while he idles")
 check(await wait_for(&"Flourish", 400) > 0, "the ugly stick comes out after standing still")
 await frames(130) # He is playing by now.
 check(props.visible and stick.scale.x > 0.99 and beater.scale.x > 0.99, "the stick and beater are out, full size")
 var foot := Vector2(INF, -INF)
 var hold := 0.0
 for frame in 240:
  await frames()
  foot = Vector2(minf(foot.x, stick.global_position.y), maxf(foot.y, stick.global_position.y))
  # From the middle joint of each long finger to the rod it is wrapped around.
  hold = maxf(hold, to_line(skeleton.to_global(joint("LeftHandIndex2")), stick.global_position, stick.global_basis.y))
  hold = maxf(hold, to_line(skeleton.to_global(joint("RightHandIndex2")), beater.global_position, beater.global_basis.x))
 check(absf(foot.x) < 0.02 and foot.y - foot.x > 0.05, "the boot thumps the floor (%.3f to %.3f m)" % [foot.x, foot.y])
 check(hold < 0.09, "both hands stay on what they hold (%.3f m)" % hold)
 var remaining := await wait_for(&"Locomotion", 200) # The tune lasts 8 s.
 check(remaining > 50, "the tune plays through and returns to the idle")
 check(not props.visible, "the ugly stick is put away afterward")

 check(await wait_for(&"Flourish", 400) > 0, "the Jig comes after another wait")
 await frames(40)
 check(not props.visible, "he dances without the stick")
 await frames(110)
 check(playback.get_current_node() == &"Flourish", "the Jig keeps playing")
 remaining = await wait_for(&"Locomotion", 260) # The dance lasts 6 s.
 check(remaining > 100, "the Jig plays through and returns to the idle")

 # A step first: he dozes off after two acts and stops until he is moved.
 Input.action_press("move_right")
 await frames(5)
 Input.action_release("move_right")
 check(await wait_for(&"Flourish", 500) > 0, "the ugly stick has its turn again")
 await frames(90)
 check(props.visible, "the stick is out before he moves")
 Input.action_press("move_right")
 await frames(3)
 check(playback.get_current_node() == &"Locomotion" and player.velocity.length() > 1.0, "moving drops the tune at once")
 check(not props.visible, "moving puts the stick away at once")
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

func to_line(point: Vector3, at: Vector3, along: Vector3) -> float:
 var dir := along.normalized()
 return (point - at - dir * (point - at).dot(dir)).length()
