extends SceneTree
const VIEWS={
	"upper":[Vector3(-8,11.1,-22),Vector3(-23,10,-28)],
	"house":[Vector3(-23,5.6,.4),Vector3(-32,5.45,-7)],
	"cottages":[Vector3(2,6.25,-6),Vector3(-15,5,-9)],
	"wharf":[Vector3(-19,2,10),Vector3(-29,3,2)],
	"meadow":[Vector3(-21,14,-39),Vector3(-5,11,-46)],
	"fields":[Vector3(-37,13,-34),Vector3(-18,11,-49)],
	"ridge":[Vector3(22,21,-21),Vector3(-9,16,-48)],
	"village":[Vector3(14,26,29),Vector3(-21,7,-8)],
}
func _initialize(): run.call_deferred()
func run():
	var level=load("res://Scenes/Levels/Village.tscn").instantiate()
	root.add_child(level)
	current_scene=level
	for i in 24: await physics_frame
	var hall=level.get_node_or_null("Ground/OpenHall")
	if not hall or hall.get("old_ground")==null:
		quit(1)
		return
	print("Ground meshes ",hall.old_ground.size())
	for layer in level.find_children("*","CanvasLayer",true,false): layer.visible=false
	var cam=Camera3D.new()
	root.add_child(cam)
	cam.fov=60
	cam.make_current()
	for k in VIEWS:
		cam.look_at_from_position(VIEWS[k][0],VIEWS[k][1])
		for i in 24: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../Docs/Images/ground-"+k+".png"))
		var times=[]
		var now=Time.get_ticks_usec()
		for i in 100:
			cam.translate(Vector3(.018,0,-.013))
			await process_frame
			var next=Time.get_ticks_usec()
			times.append((next-now)*.001)
			now=next
		times.sort()
		print(k," median ",times[50]," p95 ",times[94]," cam ",root.get_camera_3d()==cam)
	level.free()
	quit()
