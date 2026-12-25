extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/MovementMenuRuntimeCheck.gd
# Opens the debug menu, changes real movement with it, and checks reset, save, load and level reloads.
const PLAYER = preload("res://Scenes/Player/PlayerController.tscn")
const SAVE := "user://movement_tuning_check.json" # Never the developer's own file.

class PhysicsObserver extends Node:
 signal stepped
 func _physics_process(_delta: float) -> void:
  stepped.emit()

var observer: PhysicsObserver
var player: CharacterBody3D
var menu: CanvasLayer
var failures := 0

func _initialize() -> void:
 run.call_deferred()

func frames(count := 1) -> void:
 for frame in count:
  await observer.stepped

func check(ok: bool, message: String) -> void:
 print("MENU CHECK: ", "PASS " if ok else "FAIL ", message)
 if not ok:
  failures += 1
  push_error(message)

func spawn() -> void:
 player = PLAYER.instantiate()
 player.position.y = 0.05
 root.add_child(player)
 menu = player.get_node("MovementTuningMenu")
 menu.SavePath = SAVE

func row(key: String) -> Node:
 return menu.find_child(key, true, false)

func slide(key: String, value: float) -> void:
 row(key).get_node("Slider").value = value

func press_f1() -> void:
 for pressed in [true, false]:
  var event := InputEventKey.new()
  event.physical_keycode = KEY_F1
  event.pressed = pressed
  Input.parse_input_event(event)
 Input.flush_buffered_events()

func jump_height() -> float:
 await frames(20)
 var start := player.global_position.y
 var peak := start
 Input.action_press("jump")
 for frame in 90:
  await frames()
  peak = maxf(peak, player.global_position.y)
 Input.action_release("jump")
 return peak - start

func run() -> void:
 observer = PhysicsObserver.new()
 observer.process_physics_priority = 100
 root.add_child(observer)
 var floor_body := StaticBody3D.new()
 var collision := CollisionShape3D.new()
 collision.shape = BoxShape3D.new()
 collision.shape.size = Vector3(400, 1, 400)
 floor_body.position.y = -0.5
 floor_body.add_child(collision)
 root.add_child(floor_body)
 spawn()
 await frames(5)

 check(not menu.visible, "the menu starts hidden")
 press_f1()
 check(menu.visible, "F1 opens the menu")
 var missing: Array[String] = []
 var untouched := {}
 for target in [[player, "Player"], [player.get_node("TongueGrapple"), "Tongue"]]:
  var group := ""
  for property in target[0].get_property_list():
   if property.usage & PROPERTY_USAGE_GROUP:
    group = property.name
   if property.type == TYPE_FLOAT and property.usage & PROPERTY_USAGE_SCRIPT_VARIABLE \
     and property.usage & PROPERTY_USAGE_EDITOR and group != "Idle":
    untouched[property.name] = [target[0], target[0].get(property.name)]
    if row("%s_%s" % [target[1], property.name]) == null:
     missing.append(property.name)
 check(untouched.size() > 45 and missing.is_empty(), "every movement value is listed (%d), missing %s" % [untouched.size(), missing])

 var normal := await jump_height()
 slide("Player_JumpVelocity", 15.0)
 var high := await jump_height()
 check(high > normal * 2.0, "a slider changes the real jump (%.2f m to %.2f m)" % [normal, high])
 slide("Player_FallGravityMultiplier", 2.0)
 check(is_equal_approx(player.get("FallGravityMultiplier"), 2.0), "values that used to be fixed can change")
 var typed: SpinBox = row("Tongue_Range").get_node("Number")
 typed.value = 8.0
 check(is_equal_approx(player.get_node("TongueGrapple").Range, 8.0), "a typed number changes the tongue")

 var lengths := {"0.5x": 0.75, "1x": 1.5, "2x": 3.0, "3x": 4.5, "5x": 7.5, "Now 8.5 m": 8.5}
 var pressed := 0
 for button in menu.find_child("TongueLengths", true, false).get_children():
  if lengths.has(button.text):
   button.pressed.emit()
   await process_frame
   await process_frame
   pressed += 1
   check(is_equal_approx(player.get_node("TongueGrapple").Range, lengths[button.text]), "the %s button sets the tongue" % button.text)
   print("TONGUE ", button.text, "\n", menu.find_child("Reach", true, false).text)
 check(pressed == lengths.size(), "every tongue length has a button")
 typed.value = 8.0

 var from := player.global_position
 Input.action_press("move_forward")
 await frames(30)
 Input.action_release("move_forward")
 check(from.distance_to(player.global_position) > 2.0, "the frog still moves while the menu is open")

 var box: LineEdit = typed.get_line_edit()
 box.grab_focus()
 await process_frame
 await process_frame
 var typing_height := await jump_height()
 check(typing_height < 0.1, "Space in a number box does not jump (%.2f m)" % typing_height)
 box.release_focus()
 await process_frame
 await process_frame
 slide("Tongue_PullSpeed", 5.0)
 await process_frame
 await process_frame
 check("gives out" in menu.find_child("Reach", true, false).text, "the readout warns when the pull stops short of the range")
 slide("Tongue_PullSpeed", 20.0)

 menu.Save()
 menu.ResetAll()
 var wrong: Array[String] = []
 for name in untouched:
  if untouched[name][0].get(name) != untouched[name][1]:
   wrong.append(name)
 check(wrong.is_empty(), "reset restores every value exactly, wrong %s" % [wrong])
 menu.Load()
 check(is_equal_approx(player.get("JumpVelocity"), 15.0) and is_equal_approx(player.get_node("TongueGrapple").Range, 8.0),
  "load brings saved values back")

 player.queue_free()
 await frames(2)
 spawn()
 await frames(5)
 check(is_equal_approx(player.get("JumpVelocity"), 15.0), "changes survive a level reload")
 menu.ResetAll()
 check(is_equal_approx(player.get("JumpVelocity"), 10.0), "reset after a reload returns to the scene's value")
 press_f1()
 press_f1()
 check(not menu.visible, "F1 closes the menu")
 DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
 print("MOVEMENT MENU CHECK ", "PASSED" if failures == 0 else "FAILED")
 quit(0 if failures == 0 else 1)
