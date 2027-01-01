extends SceneTree
func _initialize(): go.call_deferred()
func go():
	root.size = Vector2i(1280,720)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var level = load("res://Scenes/Levels/VillageWestStudy.tscn").instantiate()
	root.add_child(level)
	current_scene = level
	for i in 20: await physics_frame
	var study = level.get_node("WestStudy")
	for layer in level.find_children("*","CanvasLayer",true,false): layer.visible = false
	for i in 4:
		study.show_view(i)
		for on in [false,true]:
			study.compare(on)
			for j in 5: await process_frame
			await RenderingServer.frame_post_draw
			var img = root.get_texture().get_image()
			var dst = "../Temp/west"+str(i)+str(int(on))
			img.save_jpg(dst+".jpg",.95)
	var view := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view,true)
	for on in [false,true]:
		study.compare(on)
		var times := []
		var cam = study.get_node("Review")
		for k in 180:
			cam.look_at_from_position(Vector3(-57.,6.,-5.+k*.15),Vector3(-86,9,9))
			await process_frame
			if k > 18: times.append(RenderingServer.viewport_get_measured_render_time_gpu(view))
		times.sort()
		print("West study ",on," 720p GPU median ",times[80]," p98 ",times[157])
	study.show_view(4)
	print("Player camera ",root.get_camera_3d().name)
	level.free()
	quit()
