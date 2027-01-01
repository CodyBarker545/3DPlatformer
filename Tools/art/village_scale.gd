extends SceneTree
var VIEWS = {
	"village":[Vector3(34,63,90),Vector3(-19,4,-9)],
	"harbour":[Vector3(27,18,24),Vector3(-23,8,-5)],
	"headland":[Vector3(-57,14,16),Vector3(-84,9,-9)],
	"beach":[Vector3(-66,1.05,2),Vector3(-78,2.5,12)],
	"lane":[Vector3(-9,10.65,-22),Vector3(-23,10,-28)],
	"coast":[Vector3(-33,36,-52),Vector3(-66,9,14)]
}
var cam := Camera3D.new()
var level
var bank

func _initialize():
	go.call_deferred()

func view(k):
	var v=VIEWS[k]
	cam.look_at_from_position(v[0],v[1])

func go():
	var args=OS.get_cmdline_user_args()
	level=load("res://Scenes/Levels/Village.tscn").instantiate()
	root.add_child(level)
	current_scene=level
	for i in 20: await physics_frame
	for layer in level.find_children("*","CanvasLayer",true,false): layer.visible=false
	level.process_mode=Node.PROCESS_MODE_DISABLED
	for control in level.find_children("RidgePreview","Node",true,false): control.process_mode=Node.PROCESS_MODE_ALWAYS
	root.add_child(cam)
	cam.fov=59
	cam.make_current()
	root.mesh_lod_threshold=1.5
	if args.has("study"):
		bank=load("../Tools/art/iron_bank.gd").new()
		level.add_child(bank)
		VIEWS=bank.VIEWS.duplicate()
		args.remove_at(args.find("study"))
	view(VIEWS.keys()[0])
	for i in 12: await process_frame
	if args.has("capture"):
		for k in VIEWS:
			view(k)
			for i in 10: await process_frame
			await RenderingServer.frame_post_draw
			var result=root.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../Docs/Images/scale-"+k+".png"))
			print("Capture ",k," ",result," primitives ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	if args.has("bench"): await bench()
	if args.is_empty(): await fly()
	level.free()
	quit()

func bench():
	for k in VIEWS:
		view(k)
		for i in 25: await process_frame
		var times=[]
		var start=Time.get_ticks_usec()
		for i in 90:
			cam.translate(Vector3(.024,0,-.012))
			await process_frame
			var now=Time.get_ticks_usec()
			times.append((now-start)/1000.)
			start=now
		times.sort()
		print("Timing ",k," median ",times[45]," p95 ",times[85]," triangles ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))

func fly():
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	while not Input.is_key_pressed(KEY_ESCAPE):
		await process_frame
		if bank: bank.visible=not Input.is_key_pressed(KEY_B)
		root.title="Village | 1-%d views, arrows look, WASD, Q/E, hold B for baseline, Esc close | %d fps" % [VIEWS.size(),Engine.get_frames_per_second()]
		for i in VIEWS.size():
			if Input.is_key_pressed(KEY_1+i): view(VIEWS.keys()[i])
		var dt=minf(cam.get_process_delta_time(),.06)
		cam.rotate_y(axis(KEY_LEFT,KEY_RIGHT)*dt)
		cam.rotate_object_local(Vector3.RIGHT,axis(KEY_UP,KEY_DOWN)*dt)
		var delta=cam.basis*Vector3(axis(KEY_D,KEY_A),0,axis(KEY_S,KEY_W))+Vector3.UP*axis(KEY_E,KEY_Q)
		cam.position+=delta.limit_length()*dt*(25 if Input.is_key_pressed(KEY_SHIFT) else 7)

func axis(a,b):
	return float(Input.is_key_pressed(a))-float(Input.is_key_pressed(b))

