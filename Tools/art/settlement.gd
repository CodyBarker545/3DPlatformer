extends SceneTree
var records=[]
var meshes=[]
var ids={}
var f
var level
func _initialize(): go.call_deferred()

func append_mesh(mesh,mat,path,t):
	if not mesh: return
	var id=str(mesh.get_instance_id())+"-"+str(mat.get_instance_id() if mat else 0)
	if not ids.has(id):
		ids[id]=meshes.size()
		var parts=[]
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i)
			if not a[0] or (mesh is ArrayMesh and mesh.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES): continue
			var m=mat if mat else mesh.surface_get_material(i)
			var tint=Color.WHITE
			var tex=""
			var shader=""
			if m is BaseMaterial3D:
				tint=m.albedo_color.srgb_to_linear()
				if m.albedo_texture: tex=m.albedo_texture.resource_path
			elif m is ShaderMaterial and m.shader:
				shader=m.shader.resource_path
				for u in m.shader.get_shader_uniform_list():
					var val=m.get_shader_parameter(u.name)
					if val is Texture2D and tex=="" and not "normal" in u.name: tex=val.resource_path
			var item={"mat":m.resource_path if m else "","shader":shader,"tex":tex,"tint":[tint.r,tint.g,tint.b],"sizes":[]}
			for k in [0,3,4,Mesh.ARRAY_INDEX]:
				var data=a[k].to_byte_array() if a[k]!=null else PackedByteArray()
				item.sizes.append(data.size())
				if data.size(): f.store_buffer(data)
			parts.append(item)
		meshes.append([mesh.resource_path,parts])
	records.append([path,ids[id],[t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x,t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y,t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z]])

func go():
	level=load("res://Scenes/Levels/Village.tscn").instantiate()
	root.add_child(level)
	current_scene=level
	for i in 16: await physics_frame
	var hills=level.get_node("Ground/OpenHall/Headlands")
	var field=PackedFloat32Array()
	for z in range(-200,201):
		for x in range(-200,201):
			var h: float=hills.data.get_height(Vector3(x,0,z))
			field.append(h if is_finite(h) else -9.)
	var terrain=FileAccess.open("../Temp/settlement.height",FileAccess.WRITE)
	terrain.store_buffer(field.to_byte_array())
	terrain.close()
	var hall=level.get_node("Ground/OpenHall")
	f=FileAccess.open("../Temp/settlement.bin",FileAccess.WRITE)
	for n in level.find_children("*","MeshInstance3D",true,false):
		if n.is_visible_in_tree() and n.mesh:
			# Use the original ground as input even after a previous bake.
			var source=hall.old_ground[n][0] if hall.old_ground.has(n) else n.mesh
			append_mesh(source,n.material_override,str(level.get_path_to(n)),n.global_transform)
	for n in level.find_children("*","CSGShape3D",true,false):
		if not n.is_root_shape() or not n.is_visible_in_tree(): continue
		var a=n.get_meshes()
		if a.size()>1: append_mesh(a[1],n.material_override,str(level.get_path_to(n)),n.global_transform*a[0])
	for n in level.find_children("*","MultiMeshInstance3D",true,false):
		if not n.is_visible_in_tree() or not n.multimesh or not n.multimesh.mesh: continue
		var m=n.multimesh
		if m.transform_format!=MultiMesh.TRANSFORM_3D: continue
		for i in m.instance_count:
			append_mesh(m.mesh,n.material_override,str(level.get_path_to(n))+"@batch",n.global_transform*m.get_instance_transform(i))
	f.close()
	var out=FileAccess.open("../Temp/settlement.json",FileAccess.WRITE)
	out.store_string(JSON.stringify([meshes,records]))
	out.close()
	print("Village meshes ",meshes.size()," instances ",records.size())
	level.free()
	quit()


