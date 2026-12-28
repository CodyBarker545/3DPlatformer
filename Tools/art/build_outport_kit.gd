extends SceneTree
# Godot --headless --path Game --script ../Tools/art/build_outport_kit.gd -- <Standard zip>
# Only selected resources are baked. No third-party scripts or project settings.
const OUT = "res://Assets/Props/Outport/"
const PLANTS = {
	"Bark_NormalTree": ["Bark_NormalTree","422634","996042",.025],
	"Leaves_Pine": ["Leaf_Pine_C","123c40","568543",.16],
	"Leaves_NormalTree": ["Leaves_NormalTree_C","204d36","92b345",.12],
	"Leaves_TwistedTree": ["Leaves_TwistedTree_C","234438","729539",.055],
	"Leaves": ["Leaves","1e503c","a5bc4e",.15],
	"Flowers": ["Flowers","78469a","fff1c5",.055],
}
var zip := ZIPReader.new()
var materials := {}

func material(label: String) -> ShaderMaterial:
	if materials.has(label): return materials[label]
	var mat := ShaderMaterial.new()
	var rock := label == "Rocks"
	var source: String = "Rocks_Diffuse" if rock else PLANTS[label][0]
	var img := Image.new()
	var result := img.load_png_from_buffer(zip.read_file("glTF/"+source+".png"))
	assert(result == OK)
	img.resize(1024 if rock else 512,1024 if rock else 512,Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps()
	mat.shader = load(OUT + ("Sandstone.gdshader" if rock else "CoastalPlant.gdshader"))
	mat.set_shader_parameter("stone" if rock else "leaf", ImageTexture.create_from_image(img))
	if not rock:
		mat.set_shader_parameter("low",Color(PLANTS[label][1]))
		mat.set_shader_parameter("high",Color(PLANTS[label][2]))
		mat.set_shader_parameter("breeze",PLANTS[label][3])
		mat.set_shader_parameter("bark",label.begins_with("Bark"))
		mat.set_shader_parameter("bloom",label == "Flowers")
	save_resource(mat, label + "Look")
	mat.take_over_path(OUT + label + "Look.res")
	materials[label] = mat
	return mat

func save_resource(res: Resource, label: String):
	var err := ResourceSaver.save(res,OUT + label + ".res",ResourceSaver.FLAG_COMPRESS | ResourceSaver.FLAG_CHANGE_PATH)
	assert(err == OK)

func convert_piece(label: String):
	var raw: Dictionary = JSON.parse_string(zip.read_file("glTF/"+label+".gltf").get_string_from_utf8())
	var names := []
	for mat in raw.materials:
		names.append(mat.name)
		mat.erase("pbrMetallicRoughness")
		mat.erase("normalTexture")
	raw.erase("textures")
	raw.erase("images")
	for buf in raw.buffers:
		buf.uri = "data:application/octet-stream;base64," + Marshalls.raw_to_base64(zip.read_file("glTF/"+buf.uri))
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_buffer(JSON.stringify(raw).to_utf8_buffer(),"",state)
	assert(err == OK)
	var root_model := doc.generate_scene(state)
	var shape: Mesh = root_model.find_children("*","MeshInstance3D",true,false)[0].mesh
	var final := ArrayMesh.new()
	var bounds := shape.get_aabb()
	for surface in shape.get_surface_count():
		var a := shape.surface_get_arrays(surface)
		var verts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var colors := PackedColorArray()
		for i in verts.size():
			var v := verts[i]
			var t := (v.y - bounds.position.y) / bounds.size.y
			if label.begins_with("Pine"):
				v.x += (.66 + .12*int(label[-1]))*t*t
				v.z += .28*sin(t*4.1)
				v.y *= .89
			verts[i] = v
			colors.append(Color(t, .5 + .5*sin(v.x*2.4+v.z*1.9+v.y),0.0))
		a[Mesh.ARRAY_VERTEX] = verts
		a[Mesh.ARRAY_COLOR] = colors
		final.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		final.surface_set_material(surface, material(names[raw.meshes[0].primitives[surface].material]))
	save_resource(final,label)
	print(label," ",final.get_aabb())
	root_model.free()

func _initialize():
	var err := zip.open(OS.get_cmdline_user_args()[0])
	if err != OK: quit(err); return
	for label in ["Rock_Medium_1","Rock_Medium_2","Rock_Medium_3","Pine_1","Pine_2","Pine_3","Pine_4","Pine_5","Fern_1","Bush_Common","Bush_Common_Flowers","CommonTree_2","Flower_4_Group"]:
		convert_piece(label)
	zip.close()
	quit()
