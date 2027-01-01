extends SceneTree

func _initialize():
	var data = JSON.parse_string(FileAccess.get_file_as_string("../Temp/rose_ledge.json"))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	for i in data.v.size():
		var p = data.v[i]
		var n = data.n[i]
		var c = data.c[i]
		vertices.append(Vector3(p[0],p[2],-p[1]))
		normals.append(Vector3(n[0],n[2],-n[1]))
		colors.append(Color(c[0],c[1],c[2],1.))
	var indices := PackedInt32Array(data.f)
	indices.reverse()
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	# Keep intermediate silhouettes, discard reductions that collapse the stone to a strip.
	var source := ImporterMesh.new()
	source.add_surface(Mesh.PRIMITIVE_TRIANGLES,arrays)
	source.generate_lods(60,25,[])
	var lods := {}
	for i in source.get_surface_lod_count(0):
		var reduced := source.get_surface_lod_indices(0,i)
		if reduced.size() >= 2400:
			lods[source.get_surface_lod_size(0,i)] = reduced
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],lods)
	var seams := PackedVector3Array()
	for p in data.sites:
		seams.append(Vector3(p[0],p[2],-p[1]))
	mesh.set_meta("seams",seams)
	print(mesh.get_aabb())
	quit(ResourceSaver.save(mesh,"res://Assets/Props/OpenHall/RoseLedge.res",ResourceSaver.FLAG_COMPRESS))
