extends SceneTree
func _initialize():
	var gltf := GLTFDocument.new()
	var state := GLTFState.new()

	if gltf.append_from_file("../Temp/ScaleWitness.glb",state) != OK: quit(1); return
	if state.get_meshes().size() != 1: quit(1); return
	var points: PackedVector3Array = state.get_meshes()[0].mesh.get_surface_arrays(0)[Mesh.ARRAY_VERTEX]
	var scene := gltf.generate_scene(state)
	root.add_child(scene)
	var items := scene.find_children("*","MeshInstance3D",true,false)
	if items.size() != 1: quit(1); return

	for p in [Vector3.ZERO,Vector3(10,0,0),Vector3(68.5,18,-.5),Vector3(-25,.06,12.5)]:
		var nearest := INF
		for q in points: nearest = minf(nearest,p.distance_to(items[0].transform*q))
		print(p," error metres ",nearest)
		if nearest > .001: quit(1); return
	scene.free()
	quit()
