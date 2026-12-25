extends SceneTree
## Renders every frog clip to image strips for Tools/build_animation_viewer.py. Needs a window.
const OUT := "../Temp/FrogAnimations"
const LIBRARIES := {"turnaround": "TurnaroundAnimations", "air_dash": "AirDashAnimations", "idle": "RunIdleAnimations",
	"action": "ActionAnimations", "ground": "GroundAnimations", "swing": "SwingAnimations"}
const CELL := Vector2i(220, 260)
const FPS := 15.0

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var folder := ProjectSettings.globalize_path("res://").path_join(OUT).simplify_path()
	DirAccess.make_dir_recursive_absolute(folder)
	var view := SubViewport.new()
	view.size = CELL
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color(0.2, 0.27, 0.33)
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color.WHITE
	world.environment.ambient_light_energy = 0.8
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 30, 0)
	view.add_child(sun)
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	ground.mesh.size = Vector2(1.6, 1.6)
	ground.material_override = StandardMaterial3D.new()
	ground.material_override.albedo_color = Color(0.32, 0.4, 0.46)
	view.add_child(ground)
	var frog: Node3D = load("res://Assets/Characters/Frog/FrogNewfie.glb").instantiate()
	view.add_child(frog)
	var camera := Camera3D.new()
	view.add_child(camera)
	camera.fov = 32
	camera.position = Vector3(1.9, 1.2, 2.9)
	camera.look_at(Vector3(0, 0.62, 0))
	camera.current = true
	var player: AnimationPlayer = frog.get_node("AnimationPlayer")
	for key in LIBRARIES:
		player.add_animation_library(key, load("res://Assets/Characters/Frog/%s.tres" % LIBRARIES[key]))
	var index := {}
	for clip in player.get_animation_list():
		var length := player.get_animation(clip).length
		var count := maxi(2, int(ceil(length * FPS)))
		var strip := Image.create(CELL.x * count, CELL.y, false, Image.FORMAT_RGB8)
		player.play(clip)
		for frame in count:
			player.seek(length * frame / count, true)
			await process_frame
			await process_frame
			var image := view.get_texture().get_image()
			image.convert(Image.FORMAT_RGB8)
			strip.blit_rect(image, Rect2i(Vector2i.ZERO, CELL), Vector2i(CELL.x * frame, 0))
		var file := clip.replace("/", "__") + ".png"
		strip.save_png(folder.path_join(file))
		index[clip] = {"file": file, "length": length, "frames": count}
	var output := FileAccess.open(folder.path_join("index.json"), FileAccess.WRITE)
	output.store_string(JSON.stringify(index, " "))
	quit()
