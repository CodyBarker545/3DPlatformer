extends SceneTree
# Run after python Tools/art/open_hall.py. Bake real Terrain3D regions for the Village scene.
const COAST = "res://Assets/Props/OpenHall/"
func _initialize():
	call_deferred("bake")

func bake():
	if DisplayServer.get_name() == 'headless':
		push_error('Use a graphical renderer to save the spruce transforms.')
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(COAST+"Hills"))
	var land := Terrain3D.new()
	land.collision_mode = 0
	land.free_editor_textures = false
	land.vertex_spacing = 1.0
	land.material = Terrain3DMaterial.new()
	land.material.world_background = 0
	land.material.max_regions = 64
	land.assets = Terrain3DAssets.new()
	var asset := Terrain3DTextureAsset.new()
	asset.name = "Headland"
	var tex := Image.create(64,64,false,Image.FORMAT_RGBA8)
	tex.fill(Color(.96,.96,.96,.5))
	tex.generate_mipmaps()
	for kind in ["Heather","Normal"]:
		if kind == "Normal":
			tex.fill(Color(.5,.5,1.,.9))
			tex.generate_mipmaps()
		var texture := ImageTexture.create_from_image(tex)
		var path: String = COAST+kind+".res"
		ResourceSaver.save(texture,path,ResourceSaver.FLAG_COMPRESS)
		texture.take_over_path(path)
		if kind == "Normal": asset.normal_texture = texture
		else: asset.albedo_texture = texture
	land.assets.texture_list = [asset]
	root.add_child(land)
	land.show_checkered = false
	var maps: Array[Image] = []
	maps.resize(3)
	maps[0] = Image.create_from_data(512,512,false,Image.FORMAT_RF,FileAccess.get_file_as_bytes("../Temp/hall.height"))
	maps[2] = Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,FileAccess.get_file_as_bytes("../Temp/hall.color"))
	land.data.import_images(maps,Vector3(-256,0,-256),0.,1.)
	land.data.save_directory(COAST+"Hills")
	print("Headland height ",land.data.get_height(Vector3(-130,0,-10)))
	ResourceSaver.save(land.assets,COAST+"Headland.res",ResourceSaver.FLAG_COMPRESS)
	rng.seed = 1461
	var forest := MultiMesh.new()
	forest.transform_format = MultiMesh.TRANSFORM_3D
	forest.mesh = spruce()
	var stand: Array[Transform3D] = []
	var patch := FastNoiseLite.new()
	patch.frequency = .036
	for i in 33000:
		var p := Vector3(rng.randf_range(-185,183),0,rng.randf_range(-163,180))
		p.y = land.data.get_height(p)
		if p.y < 4 or p.y > 47 or land.data.get_normal(p).y < .72: continue
		var density := patch.get_noise_2d(p.x,p.z)
		if density < -.12 or rng.randf() > .48 + density: continue
		var size := rng.randf_range(.45,1.18) * smoothstep(1.,12.,p.y)
		stand.append(Transform3D(Basis(Vector3.UP,rng.randf_range(-.65,.65)).scaled(Vector3.ONE*size),p-Vector3.UP*.63))
	forest.instance_count = stand.size()
	for i in stand.size(): forest.set_instance_transform(i,stand[i])
	print(stand.size()," spruce")
	ResourceSaver.save(forest,COAST+"Spruce.res",ResourceSaver.FLAG_COMPRESS)
	quit()

var rng := RandomNumberGenerator.new()
func spruce() -> Mesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for tier in 4:
		var y := tier*1.36
		var r := 1.78-tier*.31
		var top := Vector3(.14*tier+.45,y+3.35,.1)
		for i in 8:
			var a := i*TAU/8 + tier*.5
			var base := Color("194740").lerp(Color("547839"),tier*.22)
			tool.set_color(base.darkened(.13))
			tool.add_vertex(Vector3(cos(a)*r+.14*tier,y+(.21 if i%2 else 0.),sin(a)*r))
			tool.set_color(base.lightened(.055))
			tool.add_vertex(top)
			a += TAU/8
			tool.set_color(base)
			tool.add_vertex(Vector3(cos(a)*r+.14*tier,y+(.21 if (i+1)%2 else 0.),sin(a)*r))
	tool.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = 1.
	tool.set_material(mat)
	return tool.commit()
