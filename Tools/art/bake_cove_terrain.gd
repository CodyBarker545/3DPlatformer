extends SceneTree
const DIR="../Temp/Outport/"
func _initialize():
	var data=JSON.parse_string(FileAccess.get_file_as_string(DIR+"files.json"))
	var kit=Resource.new()
	for key in data:
		var count=int(data[key][0])
		var f=FileAccess.open(DIR+key+".bin",FileAccess.READ)
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=f.get_buffer(count*12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=f.get_buffer(count*12).to_vector3_array()
		a[Mesh.ARRAY_COLOR]=f.get_buffer(count*16).to_color_array()
		a[Mesh.ARRAY_TEX_UV]=f.get_buffer(count*8).to_vector2_array()
		a[Mesh.ARRAY_INDEX]=f.get_buffer(int(data[key][1])*4).to_int32_array()
		var lods={}
		if key.begins_with("Bed") or key=="Headland" or key.begins_with("Wild"):
			var imp=ImporterMesh.new()
			imp.add_surface(Mesh.PRIMITIVE_TRIANGLES,a)
			imp.generate_lods(60,25,[])
			for i in imp.get_surface_lod_count(0):
				var indices=imp.get_surface_lod_indices(0,i)
				if indices.size()>(450 if key.begins_with("Wild") else 3000): lods[imp.get_surface_lod_size(0,i)]=indices
			print(key," lods ",lods.size())
		elif key.begins_with("Ground"):
			var points=FileAccess.get_file_as_bytes(DIR+key+".solid").to_vector3_array()
			if not points.is_empty():
				var shape=ConcavePolygonShape3D.new()
				shape.set_faces(points)
				kit.set_meta("Solid"+key,shape)
			var st=SurfaceTool.new()
			st.create_from_arrays(a)
			st.generate_tangents()
			a=st.commit_to_arrays()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],lods)
		kit.set_meta(key,mesh)
	kit.set_meta("banks",FileAccess.get_file_as_bytes(DIR+"banks.bin").to_float32_array())
	quit(ResourceSaver.save(kit,"res://Assets/Props/OpenHall/CoveTerrain.res",ResourceSaver.FLAG_COMPRESS))
