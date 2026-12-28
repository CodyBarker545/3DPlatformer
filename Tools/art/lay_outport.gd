extends SceneTree
# Builds only the three presentation scenes. Coordinates here are Godot X,Y,Z.
# Run with --headless --path Game --script ../Tools/art/lay_outport.gd
const DIR = "res://Assets/Props/Outport/"
var rng := RandomNumberGenerator.new()
var scene: Node3D

func begin(label: String):
	scene = Node3D.new()
	scene.name = label

func finish():
	var packed := PackedScene.new()
	var path := DIR + scene.name + ".tscn"
	var err := packed.pack(scene)
	assert(err == OK)
	err = ResourceSaver.save(packed,path)
	assert(err == OK)
	print("Wrote ",path," with ",scene.get_child_count()," pieces")
	scene.free()

func add_piece(label: String, p: Vector3, size: Vector3, yaw: float) -> MeshInstance3D:
	var thing := MeshInstance3D.new()
	thing.name = label + "_" + str(scene.get_child_count())
	thing.mesh = load(DIR+label+".res")
	thing.transform = Transform3D(Basis(Vector3.UP,deg_to_rad(yaw)).scaled_local(size),p)
	scene.add_child(thing)
	thing.owner = scene
	return thing

func rock(index: int, p: Vector3, size: Vector3, angle: float, green: float) -> MeshInstance3D:
	var stone := add_piece("Rock_Medium_"+str(index),p,size,angle)
	stone.set_instance_shader_parameter("warmth",rng.randf_range(.08,.92))
	stone.set_instance_shader_parameter("cover",green)
	return stone

func pine(index: int, p: Vector3, h: float, turn: float):
	var tree := add_piece("Pine_"+str(index),p,Vector3(h*.92,h,h*.92),turn)
	tree.visibility_range_end = 160

func garden(at: Vector3, size: float):
	# Keep six rotations per group so changes to the beds leave the pines in place.
	var phase := sin(at.x*3.25 + at.z*1.64)
	var crown := "Bush_Common_Flowers" if phase > .32 else "Bush_Common"
	var shapes := [
		["Bush_Common",-.35,0,.79,.50+.12*phase,.64],
		[crown,.42,.10,.52,.36-.08*phase,.48],
		["Fern_1",-.95,.33,.34,.38,.34],
		["Bush_Common",.04,.46,.38,.24,.34],
		["Fern_1",-.32,.68,.23,.29,.23],
		["Flower_4_Group",-.61,.74,.18,.17,.18]]
	for part in shapes:
		var angle := rng.randf_range(-180,180)
		if part[0] == "Flower_4_Group" and phase > -.25: continue
		var plant := add_piece(part[0],at+Vector3(part[1],-.035,part[2])*size,
			Vector3(part[3],part[4],part[5])*size,angle)
		plant.set_instance_shader_parameter("understory",true)
		plant.visibility_range_end = 58
		if not part[0].begins_with("Bush"):
			plant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func arch():
	begin("NeedleGate")
	# Two tapering stacks supporting a weathered bridge, open to the sky below.
	for part in [
		[1,-10,-4,0, 4.8,8.3,4.0, 23,.55], [3,-13,3,-1, 3.7,8,3.1, 168,.55],
		[2,-9,8.5,0, 3.4,5.2,3.0, 7,.55], [1,-12,14,-1, 2.7,3.4,2.3, 83,1.0],
		[2,10,-4,0, 4.3,7,3.3, 165,.4], [1,11,4,1, 3.3,5.8,3, 196,.72],
		[3,13,9,0, 2.9,4.1,2.5, 5,1.0], [2,6,9,0, 2.6,3.2,2.1, -23,.85],
		[1,-.8,11,-.4, 5.2,2.7,2.25, 4,1.0], [2,-5.8,13,-1, 3.4,2.6,2.2, 185,1.0],
		[1,-17,-3,2, 2.5,4.1,3, 33,.38], [3,17,-3,0, 3,3.2,2.3, 110,.4],
		[2,22,-3,-1, 1.8,2.1,1.6, -15,.2], [3,-21,-2,-1, 2.0,2.1,1.5, 80,.2]]:
		rock(part[0], Vector3(part[1],part[2],part[3]), Vector3(part[4],part[5],part[6]),part[7],part[8])
	# Plant on the actual highest triangle under each trunk.
	for t in [[-12.,0.,1.12],[-10.,.25,.72],[-13.8,-.1,.53],[11.6,0.,.72],[13.,.1,.48]]:
		var top := -10.
		for item in scene.get_children():
			if not item.name.begins_with("Rock"): continue
			var f: PackedVector3Array = item.mesh.get_faces()
			for i in range(0,f.size(),3):
				var hit = Geometry3D.ray_intersects_triangle(Vector3(t[0],40,t[1]),Vector3.DOWN,
					item.transform*f[i],item.transform*f[i+1],item.transform*f[i+2])
				if hit != null: top = maxf(top,hit.y)
		if top > 10: pine(3,Vector3(t[0],top-.24,t[1]),t[2],-28)
	finish()

func bank():
	begin("StageBank")
	# A fifteen metre face. Keep the outermost point of each slab within
	# the spring arm clearance along the straight section of the bank.
	for a in [[1,-6.3,-.38,1.25,1.87,9],[2,-3.9,-.38,1.05,1.05,166],
		[3,-3.4,1.1,1.25,1.24,6],[2,-.6,-.32,1.44,1.70,174],
		[1,1.3,-.15,1.12,1.33,-16],[3,3.0,1.42,1.42,1.12,177],
		[2,4.2,-.38,1.52,1.08,3],[1,6.3,-.25,1.07,1.88,12]]:
		var piece := rock(a[0],Vector3(a[1],a[2],0),Vector3(a[3],a[4],.29),a[5],.86)
		var front := -100.0
		for v in piece.mesh.get_faces(): front = maxf(front,(piece.transform*v).z)
		piece.position.z += .205-front
	for x in [-5.5,-2.5,2.4,4.45]:
		garden(Vector3(x,0,.42),rng.randf_range(.84,1.19))
	for x in [-6.0,-1.1,2.2,5.7]:
		garden(Vector3(x,4,-1.1),rng.randf_range(.65,1.05))
	finish()

func landscape():
	begin("OutportNature")
	# Five different profiles, in groups with open sky between them.
	for t in [[-50,63.5],[-28,64],[-6,60],[14,58],[28,57],[44,55],[58,50],[72,43],[84,35],
		[66,54,33],[36,62,33],[4,64,33],[-40,66],[82,50,33],[-47,65.5],[-44.5,63.5],[-31,62.6],[-25.5,66,33],
		[-9.5,61.5],[-7.5,63.5,33],[11,60.5,33],[17,60,33],[30.5,59.5,33],[47.5,54],[45.5,58,33],[61,52.5,33],[75,44,33],[73.5,40.5]]:
		pine(rng.randi_range(1,5),Vector3(t[0],32.8 if t.size()==3 else 23.8,-t[1]),rng.randf_range(1.05,2.12),rng.randf_range(-38,44))
	for t in [[64,40],[72,46],[66,50],[80,52],[88,56]]:
		pine(4,Vector3(t[0],11.8,t[1]),rng.randf_range(1.1,1.65),15)
	for t in [[-37,4,-4,4,1.35],[-39,4,-2,2,.88],[-35.9,4,-2.5,3,.69],
		[-23.3,4,-4.8,5,1.08],[-21.2,4,-5.2,3,.82],[-18,4,-6.2,1,.68],
		[-8,4,-6.4,4,.81],[5,4,-8.2,3,.75],[28,4,-4,5,1.05],[30,4,-4,3,.7],
		[49,4,8,2,1.15],[51,4,10,4,1.42],[56,4,12,3,.80],[58,9,0,3,1.13],
		[63,14,-5,2,.85],[65,14,-6,4,1.12],[73,14,6,1,.94],[75,14,5,3,.74],
		[-55,9,-27,4,1.38],[-53,9,-26,3,1.13],[-49,9,-29,1,.81],[7,12,-30,2,1.08]]:
		pine(t[3], Vector3(t[0],t[1]-.12,t[2]), t[4], rng.randf_range(-36,36))
	for t in [[-39,4,-5],[-24,4,-5.8],[24,4,-4.8],[54,4,12],[-53,9,-31]]:
		add_piece("CommonTree_2",Vector3(t[0],t[1]-.13,t[2]),Vector3.ONE*.91,42)
	for g in [[-35,4,-1.18],[-37,4,-1.6],[-31,4,-1.84],[-26,4,-5.8],[-23,4,-4.6],
		[-21,4,-5.2],[-41,4,-.35],[-8,4,-9.7],[27,4,-3.5],[50,4,8.3],[56,4,11],
		[65,14,-5.1]]:
		garden(Vector3(g[0],g[1],g[2]),rng.randf_range(.82,1.34))
	for a in [["StageBank",-19.5,0,-1.0556,29.0546],["NeedleGate",14,0,68,-53]]:
		var group := (load(DIR+a[0]+".tscn") as PackedScene).instantiate() as Node3D
		group.position = Vector3(a[1],a[2],a[3])
		group.rotation_degrees.y = a[4]
		scene.add_child(group)
		group.owner = scene
	finish()

func _initialize():
	rng.seed = 20261227
	arch()
	bank()
	landscape()
	quit()
