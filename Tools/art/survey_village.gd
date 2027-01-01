extends SceneTree
# Run with --path Game --script ../Tools/art/survey_village.gd. No scene saves.
func _initialize():
	survey.call_deferred()

func xyz(p: Vector3):
	return [p.x,p.y,p.z]

func survey():
	var level := preload("res://Scenes/Levels/Village.tscn").instantiate()
	root.add_child(level)
	current_scene = level
	for i in 5: await physics_frame
	var shapes := {}
	var markers := {}
	for n in level.find_children("*","CSGShape3D",true,false):
		if not n.is_root_shape(): continue
		var key := str(level.get_path_to(n))
		if key.get_slice("/",0) in ["Trees","Beacons","Motes","Heals"]: continue
		var parts: Array = n.get_meshes()
		if parts.size() < 2: continue
		var verts := []
		for p in parts[1].get_faces():
			verts.append(xyz(n.global_transform * (parts[0]*p)))
		if verts.size(): shapes[key] = verts
	for n in level.find_children("*","Marker3D",true,false):
		markers[str(level.get_path_to(n))] = xyz(n.global_position)
	for n in level.find_children("*","AnimatableBody3D",true,false):
		var key := str(level.get_path_to(n))
		markers[key] = xyz(n.global_position)
		if "Travel" in n: markers[key+"/End"] = xyz(n.global_position+n.Travel)
	var terrain = level.get_node("Ground/OpenHall/Headlands")
	var heights := []
	for z in range(-72,73):
		var row := []
		for x in range(-124,-59):
			var h: float = terrain.data.get_height(Vector3(x,0,z))
			row.append(h if is_finite(h) else -9.)
		heights.append(row)
	var f := FileAccess.open("../Temp/village_survey.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"shapes":shapes,"markers":markers,"heights":heights,"source":FileAccess.get_sha256(level.scene_file_path)}))
	f.close()
	print("Shapes ",shapes.size()," markers ",markers.size()," wharf ",markers.get("Stations/Wharf"))
	level.free()
	quit()
