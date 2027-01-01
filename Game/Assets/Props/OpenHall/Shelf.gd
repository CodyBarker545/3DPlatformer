extends "res://Assets/Props/VillageArt/BankGrass.gd"
## Starting ridge and lower shelf. Reuse the shore's SimpleGrassTextured batches.
const KIT := "res://Assets/Props/Outport/"
const ORIGIN := Vector2(62,-10)
const SIZE := Vector2(20,15)
const START := Vector2(68.5,-.5)
# x, z, horizontal radii. All low crowns sit on level ground outside the route.
const BANKS := [Vector4(77.6,-4.45,2.5,1.08),Vector4(75.8,2.4,3.2,1.38),
	Vector4(79.8,.75,1.45,1.14),Vector4(73.8,-8.5,1.85,.88),Vector4(65.5,-3.7,.82,.68)]
var rng := RandomNumberGenerator.new()
var ground: Image
var corner: Vector2
var pixels: Vector2
var mineral: ShaderMaterial
var screened_trees: Array[MeshInstance3D] = []

func _ready():
	pass # Build after the parent supplies the Village growth map.

func _sample(p: Vector2) -> Color:
	return ground.get_pixelv(Vector2i((p-corner)*pixels))

func _height(p: Vector2) -> float:
	var soil := _sample(p)
	return (soil.b*65280. + soil.a*255.) / 65535. * 40. - 4.

func _rise(p: Vector2) -> float:
	var lift := 0.
	for b in BANKS:
		var d := (p-Vector2(b.x,b.y))/Vector2(b.z,b.w)
		lift = maxf(lift, .21 * pow(maxf(0.,1.-d.length_squared()),2.))
	return lift

func build(growth: Node, fixed_seed: int):
	rng.seed = fixed_seed + 478
	ground = growth.Grow
	corner = growth.MapCorner
	pixels = Vector2(ground.get_size()) / Vector2(growth.MapSize)
	mineral = ShaderMaterial.new()
	mineral.shader = preload("res://Assets/Props/OpenHall/Strata.gdshader")
	mineral.set_shader_parameter("mineral_map",load("res://Assets/Props/VillageArt/Minerals.png"))
	mineral.set_shader_parameter("near_rock",true)
	_banks()
	_scrub()
	# The new stand frames the view from the lower shelf. Restore the old tree on O.
	for id in ["Pine_3_50", "Pine_1_49"]:
		var tree := get_node_or_null("../../Land/Trees/" + id) as MeshInstance3D
		if tree and tree.visible:
			screened_trees.append(tree)
			tree.hide()
	var drifts := FastNoiseLite.new()
	drifts.seed = fixed_seed
	drifts.frequency = .41
	drifts.fractal_octaves = 2
	var rows := [[],[],[],[]]
	var trail := SurfaceTool.new()
	trail.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 5800:
		var p := ORIGIN + Vector2(rng.randf(),rng.randf())*SIZE
		var local := p - ORIGIN
		var edge := minf(minf(local.x,local.y),minf(SIZE.x-local.x,SIZE.y-local.y))
		if edge < rng.randf() or p.distance_to(START) < 1.58:
			continue
		var soil := _sample(p)
		var h := _height(p)
		if h < 8.9: continue
		var bank := _rise(p)
		var pos := Vector3(p.x,h+bank,p.y)
		var cover := drifts.get_noise_2d(p.x*.61,p.y*1.25)
		# Scattered stone chips follow the swept curve of the downhill track.
		if soil.r == 0. and h > 14.3 and p.x < 72.4 and p.y < -1.6:
			var east := Vector2(71.45,-4.3)
			var west := Vector2(62.,-10.)
			var bend := Geometry2D.get_closest_point_to_segment(p,east,west)
			var dist := minf(p.distance_to(bend),p.distance_to(Geometry2D.get_closest_point_to_segment(p,east,START)))
			if dist < 1.16 and rng.randf() < .045 + dist*.13:
				_chip(trail,pos,dist)
		if soil.r == 0.: continue
		# Preserve the existing lupin drift at the overlook.
		if h > 17.95 and p.x < 76. and p.y > -6. and p.y < .9: continue
		if rng.randf() > clampf(.41 + cover*.85 + bank*2.,.04,.93): continue
		var kind := 1 if cover > .16 and rng.randf() < .46 else 0
		if soil.g > .1 and cover > .23 and rng.randf() < .11: kind = 2
		if bank > .064 and rng.randf() < .08: kind = 3
		var size := rng.randf_range(.65,1.12)
		var turn := Basis(Vector3.UP,rng.randf_range(-.94,.94))
		rows[kind].append(Transform3D(turn.scaled(Vector3.ONE*size),pos))
	for kind in rows.size():
		if not rows[kind].is_empty(): _plant(kind,rows[kind],growth)
	var chips := StandardMaterial3D.new()
	chips.vertex_color_use_as_albedo = true
	chips.vertex_color_is_srgb = true
	chips.albedo_color = Color("aa8163")
	chips.metallic_specular = 0.
	chips.roughness = .97
	chips.cull_mode = BaseMaterial3D.CULL_DISABLED
	trail.set_material(chips)
	_display(trail.commit())
	_rim(growth)

func _chip(st: SurfaceTool, p: Vector3, d: float):
	var radius := rng.randf_range(.025,.104)*(.62+d*.64)
	var shade := Color("633e33").lerp(Color("b87f56"),rng.randf())
	# Fit the chip to the slope, including the downhill side of the bend.
	var xz := Vector2(p.x,p.z)
	var e := Vector2(1./pixels.x,0.)
	var n := Vector2(0.,1./pixels.y)
	var grad := Vector2(_height(xz+e)-_height(xz-e),_height(xz+n)-_height(xz-n))*pixels*.5
	if grad.length() > .6: return
	var centre := corner + (((xz-corner)*pixels).floor()+Vector2(.5,.5))/pixels
	p.y += grad.dot(xz-centre)
	var phase := rng.randf()*TAU
	for i in 6:
		for k in [i,i+1,-1]:
			var a: float = phase + k*TAU/6.
			var v := Vector3(cos(a),0.,sin(a)*.72)*radius if k >= 0 else Vector3.UP*radius*.32
			st.set_normal((Vector3.UP + v*3.).normalized())
			st.set_color(shade if k == -1 else shade.darkened(.37))
			st.add_vertex(p + v + Vector3.UP*(.006 + grad.dot(Vector2(v.x,v.z))))

func _display(shape: Mesh) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	item.mesh = shape
	add_child(item)
	return item

func _banks():
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for b in BANKS:
		var centre := Vector2(b.x,b.y)
		var h := _height(centre)
		for ring in 6:
			for wedge in 24:
				for offset in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
					var radial: Vector2 = Vector2.from_angle((wedge+offset.y)*TAU/24.)*(ring+offset.x)/6.
					var p := centre + radial*Vector2(b.z,b.w)
					var rise := _rise(p)
					st.set_normal(Vector3(radial.x*.23,1.,radial.y*.36).normalized())
					st.set_uv(p*.5)
					st.set_color(Color(.92,0.,0.))
					st.add_vertex(Vector3(p.x,h+rise-.014,p.y))
	st.set_material(load("res://Assets/Materials/VillageArt/VillageLand.tres"))
	_display(st.commit()).set_instance_shader_parameter("ridge_study",true)

var spruce_material: ShaderMaterial
var cliff_material: ShaderMaterial

func _scrub():
	var salt := preload("res://Assets/Props/OpenHall/SaltSpruce.res")
	var glen := preload("res://Assets/Props/OpenHall/GlenSpruce.res")
	var needles := ShaderMaterial.new()
	spruce_material = needles
	needles.shader = preload("res://Assets/Props/OpenHall/Spruce.gdshader")
	# Positive X is downwind. Keep the gap above the lower path.
	for site in [[71.,4.,1.03,salt,.08,.12],[70.55,3.12,.42,glen,-.29,.6],
			[79.75,2.45,.89,glen,.18,-.46],[80.85,.2,.66,salt,-.32,.35],
			[79.05,3.78,.39,salt,.45,.82]]:
		var spruce := _display(site[3])
		spruce.material_override = needles
		spruce.position = Vector3(site[0],13.97,site[1])
		spruce.rotate_y(site[4])
		spruce.scale = Vector3.ONE * site[2]
		spruce.set_instance_shader_parameter("freshness",site[5])
	# Keep the seeded scrub and rock placements from the previous study.
	for i in 3: rng.randf()
	for site in [
			[74.6,-8.65,.62,"Pine_1"],[73.3,-8.8,.39,"Pine_4"]]:
		var item := _display(load(KIT + site[3] + ".res"))
		item.position = Vector3(site[0],13.91,site[1])
		item.rotate_y(rng.randf_range(-.6,.6))
		item.scale = Vector3.ONE*site[2]
	for site in [[76.6,-4.25,.54],[79.4,-5.2,.86],[72.45,1.8,.62],[76.7,2.95,.84],
			[77.25,.68,.51],[74.8,-8.95,.74],[66.2,-3.45,.46],[69.85,2.25,.54]]:
		var p := Vector2(site[0],site[1])
		var h := _height(p)
		for i in 3:
			var item := _display(load(KIT+"Rock_Medium_"+str(i+1)+".res"))
			var size: float = site[2]*(1.-.26*i)
			item.material_override = mineral
			item.position = Vector3(p.x+i*.39,h-.13,p.y+i*.17)
			item.basis = Basis(Vector3.UP,-.47+i*.16)*Basis(Vector3.FORWARD,.22).scaled_local(Vector3(.61,.46,.89)*size)
		for i in 6:
			var q := p + Vector2.from_angle(i*2.4)*rng.randf_range(.53,1.23)
			if absf(h-_height(q)) > .17 or _sample(q).r <= 0.: continue
			var item := _display(load(KIT+("Bush_Common" if i < 2 else "Fern_1")+".res"))
			item.position = Vector3(q.x,h+_rise(q)-.06,q.y)
			item.set_instance_shader_parameter("understory",true)
			item.rotate_y(i*2.4)
			item.scale = Vector3.ONE*rng.randf_range(.31,.62)

# Follow the actual step from the 18 m ridge down to the 14 m shelf.
func _rim(growth: Node):
	var grass := []
	for column in 75:
		var x := 69. + column/6.
		var z := 2.
		while z > -3. and _height(Vector2(x,z)) < 17.95:
			z -= 1./6.
		if z <= -3.: continue
		var depth := .38 + .22*sin(x*1.72) + .17*cos(x*3.1)
		for i in 9:
			var p := Vector2(x+rng.randf_range(-.08,.08),z-rng.randf_range(.08,.08+depth))
			if _height(p) < 17.95 or p.distance_to(START) < 1.65: continue
			var size := rng.randf_range(.39,.86) * (.84 + depth*.38)
			var turn := Basis(Vector3.UP,rng.randf_range(-.67,.67))
			grass.append(Transform3D(turn.scaled(Vector3.ONE*size),Vector3(p.x,17.99,p.y)))
	var cliff := _display(preload("res://Assets/Props/OpenHall/CoveTerrain.res").get_meta("Bed1"))
	cliff.name = "RoseLedge"
	cliff.position = Vector3(74.9,14.,-.23)
	cliff.rotation.y = .283
	var rock := ShaderMaterial.new()
	rock.shader = preload("res://Assets/Props/OpenHall/RoseLedge.gdshader")
	rock.set_shader_parameter("minerals",load("res://Assets/Props/VillageArt/Minerals.png"))
	rock.set_shader_parameter("bedding",load("res://Assets/Props/VillageArt/Bedding_Normal.png"))
	cliff_material = rock
	cliff.material_override = rock
	if not grass.is_empty(): _plant(0,grass,growth)


func _exit_tree():
	for tree in screened_trees:
		if is_instance_valid(tree): tree.show()
