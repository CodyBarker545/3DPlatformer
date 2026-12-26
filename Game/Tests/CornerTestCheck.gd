extends "res://Tests/TutorialLevelCheck.gd"

# Godot .NET --headless --path Game --script res://Tests/CornerTestCheck.gd
# The look test scene: he can stand, run, climb and grab on both sides, C swaps the colours, his outline changes with the side,
# and no material shared with the rest of the game is changed.
const CORNER = preload("res://Scenes/Levels/CornerTest.tscn")
const EXPECTED := 24 # A script error skips checks without failing them.
const SHARED := ["res://Assets/Characters/Frog/EdgeLight.tres", "res://Assets/Materials/Ink.tres", "res://Assets/Enemies/Clocker/ClockerPaint.tres",
	"res://Assets/Enemies/RobotEdge.tres", "res://Assets/Materials/RegularWater.tres", "res://Assets/Materials/FishBoxPainted.tres", "res://Assets/Materials/WharfBoards.tres"]

func look_of(path: String) -> String:
 var m: Material = load(path)
 var out := ""
 for p in m.get_property_list():
  if p.usage & PROPERTY_USAGE_STORAGE:
   out += "%s=%s;" % [p.name, m.get(p.name)]
 return out

func overlays() -> Array:
 var found := []
 for m in player.find_children("*", "MeshInstance3D", true, false):
  if m.material_overlay: found.append(m.material_overlay.resource_path.get_file())
 return found

func press_c() -> void:
 var event := InputEventKey.new()
 event.physical_keycode = KEY_C
 event.pressed = true
 Input.parse_input_event(event)
 Input.flush_buffered_events()
 await frames(2)

func run() -> void:
 var before := SHARED.map(look_of)
 level = CORNER.instantiate()
 root.add_child(level)
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 var looks: Node = level.get_node("Looks")
 await frames(20)
 check(player.is_on_floor(), "he stands where the scene starts")
 for one in [["Old", -11.1, "EdgeLight.tres"], ["New", 3.05, "CornerRim.tres"]]:
  var x: float = one[1]
  await settle(Vector3(x + 1.0, 0, 6.4))
  check(player.is_on_floor() and absf(player.global_position.y) < 0.06, one[0] + ": he stands on the boards")
  await walk_to(Vector3(x + 5.4, 0, 6.2))
  check(flat(player.global_position - Vector3(x + 5.4, 0, 6.2)).length() < 0.5 and absf(player.global_position.y) < 0.06, one[0] + ": he runs across them")
  var worn := overlays()
  check(worn.size() > 0 and worn.all(func(n): return n == one[2]), one[0] + ": his edge is " + one[2])
  await settle(Vector3(x + 6.0, 0, 5.9))
  await leap(Vector3(x + 6.0, 0, 5.4), Vector3(x + 6.1, 1.36, 3.4), one[0] + ": he jumps onto the fish box", 1.4)
  await settle(Vector3(x + 4.4, 0, 6.4))
  await shoot(Vector3(x + 5.0, 1.0, 4.42), one[0] + ": the fish box's side")
  await frames(90)
  player.ResetTongueGrapple()
 check(not looks.IsNatural, "the calmer colours come first")
 var deck: MeshInstance3D = level.get_node("New/Deck").find_children("*", "MeshInstance3D", true, false)[0]
 var calmer := deck.get_active_material(0)
 var robot: MeshInstance3D = level.get_node("Old/Clocker").find_children("*", "MeshInstance3D", true, false)[0]
 var old_robot := robot.get_active_material(0)
 await press_c()
 check(looks.IsNatural and deck.get_active_material(0) != calmer, "C puts on the natural colours")
 check(robot.get_active_material(0) == old_robot, "and leaves the old side alone")
 await press_c()
 check(not looks.IsNatural and deck.get_active_material(0) == calmer, "C puts the calmer ones back")
 for i in SHARED.size(): check(look_of(SHARED[i]) == before[i], "unchanged: " + SHARED[i].get_file())
 if checks != EXPECTED: failures.append("only %d of %d checks ran" % [checks, EXPECTED])
 level.free()
 print("CORNER RESULT: ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(1 if failures else 0)
