extends Node
## Village starts dressed. O compares it with the old terrain.
const SAMPLE = "res://Scenes/Levels/OpenHall.tscn"
var preview: Node3D

func _ready():
	if "--old-village" not in OS.get_cmdline_user_args():
		_toggle.call_deferred()

func _unhandled_key_input(event: InputEvent):
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_O:
		_toggle()

func _toggle():
	if is_instance_valid(preview):
		preview.get_parent().remove_child(preview)
		preview.queue_free()
		preview = null
	else:
		preview = load(SAMPLE).instantiate()
		get_parent().add_child(preview)
