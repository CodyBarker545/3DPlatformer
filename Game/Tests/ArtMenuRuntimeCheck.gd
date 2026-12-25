extends SceneTree

# Godot .NET --headless --path Game --script res://Tests/ArtMenuRuntimeCheck.gd
# Presses every choice in the F2 art menu, moves every slider, then checks that reset puts the game back.
var failed := 0

func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	failed += 0 if ok else 1

func state() -> Array:
	var skin := load("res://Assets/Characters/Frog/FrogSkinMaterial.tres")
	var ink := load("res://Assets/Materials/Ink.tres")
	return [load("res://Assets/Characters/Frog/EdgeLight.tres").next_pass, ink.get_shader_parameter("pixels"), ink.get_shader_parameter("thinnest"),
		skin.get_shader_parameter("color_strength"), skin.get_shader_parameter("feet_shade"),
		load("res://Assets/Characters/Frog/FrogSweaterMaterial.tres").albedo_texture, load("res://Assets/Characters/Frog/FrogHatMaterial.tres").albedo_texture]

func _initialize() -> void: go.call_deferred()
func go() -> void:
	var level = load("res://Scenes/Levels/StyleTest.tscn").instantiate()
	root.add_child(level)
	await process_frame
	var menu = level.get_node("ArtMenu")
	var style = level.get_node("StyleSwitcher")
	var bent = level.get_node("CrookedShapes")
	var before := state()
	check(not menu.visible, "the menu starts closed")
	var key := InputEventKey.new()
	key.physical_keycode = KEY_F2
	key.pressed = true
	Input.parse_input_event(key)
	Input.flush_buffered_events()
	await process_frame
	check(menu.visible, "F2 opens it")
	for i in style.Styles.size() + 1:
		menu.find_child("Look%d" % i, true, false).pressed.emit()
		check(style.Current == i, "look %d is picked directly" % i)
	for i in style.Skies.size() + 1:
		menu.find_child("Sky%d" % i, true, false).pressed.emit()
		check(style.CurrentSky == i, "sky %d is picked directly" % i)
	var sea: MeshInstance3D = level.get_node("Water")
	menu.find_child("Look0", true, false).pressed.emit() # Some looks bring their own painted sea.
	menu.find_child("Sky0", true, false).pressed.emit()
	var seas := ["Regular", "Harbour", "Regular", "Regular", "Sunny"]
	for i in 5:
		menu.find_child("Water%d" % i, true, false).pressed.emit()
		var right: bool = sea.get_active_material(0).shader.resource_path.ends_with(seas[i] + "Water.gdshader") and level.has_node("Seabed") == (i == 4)
		check(style.Water == i and right, "water %d is picked directly" % i)
	menu.find_child("Water3", true, false).pressed.emit()
	for i in bent.Amounts.size() + 1:
		menu.find_child("Shape%d" % i, true, false).pressed.emit()
		check(is_equal_approx(bent.Amount, 0.0 if i == 0 else bent.Amounts[i - 1]), "shape %d is picked directly" % i)
	menu.find_child("CrookedAmount", true, false).value = 0.75
	check(is_equal_approx(bent.Amount, 0.75), "the crooked slider bends to any amount")
	var effects = level.get_node("FrogEffects")
	var switch: CheckButton = menu.find_child("Effects", true, false)
	check(effects.Enabled and switch.button_pressed, "effects start on in the style test")
	switch.button_pressed = false
	check(not effects.Enabled, "the effects switch turns them off")
	check(menu.Describe().ends_with("Effects: off"), "copied settings say so")
	menu.find_child("Look1", true, false).pressed.emit()
	var edge := load("res://Assets/Characters/Frog/EdgeLight.tres")
	for wide in [5.0, 0.0, 2.5]:
		menu.find_child("FrogOutline", true, false).value = wide
		await process_frame
		await process_frame
		check(edge.next_pass == null if wide == 0.0 else is_equal_approx(edge.next_pass.get_shader_parameter("pixels"), wide), "his outline goes to %.1f" % wide)
	menu.find_child("RobotOutline", true, false).value = 4.0
	menu.find_child("FrogSkinColor", true, false).value = 0.4
	menu.find_child("OldColors", true, false).button_pressed = true
	await process_frame
	await process_frame
	var now := state()
	check(is_equal_approx(now[1], 4.0) and is_equal_approx(now[3], 0.4) and now[5] != before[5] and now[6] != before[6], "robot outline, skin color and old colors all take effect together")
	menu.ResetAll()
	await process_frame
	check(state() == before and style.Current == 0 and is_equal_approx(bent.Amount, bent.StartAmount) and style.Water == 0 and sea.get_active_material(0).shader.resource_path.ends_with("RegularWater.gdshader"), "reset puts everything back")
	check(effects.Enabled and switch.button_pressed, "reset turns effects back on")
	level.free()
	print("ART_MENU ", "PASS" if failed == 0 else "FAIL")
	quit(1 if failed else 0)
