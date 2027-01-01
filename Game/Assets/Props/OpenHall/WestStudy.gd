extends Node3D
## Only in VillageWestStudy. V cycles the views, B compares identical cameras.
const VIEWS = [
	[Vector3(-58,6,14),Vector3(-86,9,9)],
	[Vector3(-34,23,-7),Vector3(-86,9,9)],
	[Vector3(-19,8,26),Vector3(-86,8,9)],
	[Vector3(-67,6,11),Vector3(-82,8,8)]
]
var previous: Array[MeshInstance3D] = []
var index := 0
var player_camera: Camera3D

func _ready():
	var stone := ShaderMaterial.new()
	stone.shader = preload("res://Assets/Props/OpenHall/WestIron.gdshader")
	stone.set_shader_parameter("minerals",preload("res://Assets/Props/VillageArt/Minerals.png"))
	stone.set_shader_parameter("relief",preload("res://Assets/Props/OpenHall/WestMineral.png"))
	for face in $Ironstone.find_children("*","MeshInstance3D",true,false):
		face.material_override = stone
		face.lod_bias = .48
		print("Study ",face.global_transform*face.get_aabb())
	_begin.call_deferred()

func _begin():
	player_camera = get_viewport().get_camera_3d()
	_dress()
	show_view(0)

func show_view(i: int):
	index = i
	if index == VIEWS.size():
		player_camera.make_current()
	else:
		$Review.look_at_from_position(VIEWS[i][0],VIEWS[i][1])
		$Review.make_current()

func _input(event):
	if not event is InputEventKey: return
	if event.keycode == KEY_O:
		# Compare only the western face while this dedicated review scene is open.
		get_viewport().set_input_as_handled()
		if event.pressed and not event.echo: compare(not $Ironstone.visible)
		return
	if event.pressed and not event.echo:
		if event.keycode == KEY_V: show_view((index+1)%(VIEWS.size()+1))
		if event.keycode == KEY_B: compare(not $Ironstone.visible)

func compare(enabled: bool):
	$Ironstone.visible = enabled
	for rock in previous:
		if is_instance_valid(rock): rock.visible = not enabled

func _dress():
	var coast = get_node("../Ground/OpenHall")
	for rock in coast.find_children("*","MeshInstance3D",false,false):
		if rock.position.x < -70. and absf(rock.position.z-9.) < 13.8:
			previous.append(rock)
	compare(true)
	var roots = preload("res://Assets/Props/OpenHall/WestRoots.tres")
	var face = $Ironstone.find_children("*","MeshInstance3D",true,false)[0]
	var rng := RandomNumberGenerator.new()
	rng.seed = 76
	var needles := ShaderMaterial.new()
	needles.shader = preload("res://Assets/Props/OpenHall/Spruce.gdshader")
	for kind in ["spruce","scrub"]:
		for p in roots.get_meta(kind):
			var plant := MeshInstance3D.new()
			if kind == "spruce":
				plant.mesh = preload("res://Assets/Props/OpenHall/SaltSpruce.res")
				plant.material_override = needles
				plant.set_instance_shader_parameter("freshness",rng.randf_range(-.5,.7))
				plant.scale = Vector3.ONE*rng.randf_range(.67,1.05)
			else:
				plant.mesh = preload("res://Assets/Props/Outport/Bush_Common.res")
				plant.set_instance_shader_parameter("understory",true)
				plant.scale = Vector3.ONE*rng.randf_range(.29,.62)
				plant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			plant.position = face.transform*p - Vector3.UP*.075
			plant.rotate_y(rng.randf_range(-.7,.7))
			plant.lod_bias = .3
			$Ironstone.add_child(plant)
	var state = coast.rng.state
	var growth = get_node("../Ground/Land/Growth")
	var grass: Array = []
	for p in roots.get_meta("grass"):
		grass.append(face.transform*p - Vector3.UP*.025)
	var count = coast.get_child_count()
	coast._batch(grass,coast._tuft(11),growth.GrassLook,1.47)
	coast.rng.state = state
	coast.get_child(count).reparent($Ironstone)
	print("Replaced ",previous.size()," old crags")
