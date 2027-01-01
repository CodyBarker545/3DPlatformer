extends Node3D
## Village-wide planting. Map coordinates and heights follow VillageGrowth.
const COVE = preload("res://Assets/Props/OpenHall/CoveTerrain.res")
var banks: PackedFloat32Array = COVE.get_meta("banks")
const SALT = preload("res://Assets/Props/OpenHall/SaltSpruce.res")
const GLEN = preload("res://Assets/Props/OpenHall/GlenSpruce.res")
const BUSH = preload("res://Assets/Props/Outport/Bush_Common.res")
const FERN = preload("res://Assets/Props/Outport/Fern_1.res")
const RUNS = preload("res://Assets/Props/OpenHall/WallRuns.tres")
const CELL := 12.
const OVERLOOK := Rect2(62,-10,20,15)
var rng := RandomNumberGenerator.new()
var soil: Image
var corner: Vector2
var step: Vector2
var old_pines: Array[MeshInstance3D] = []
var trunks := PackedVector3Array()
var scrub := PackedVector3Array()
var beds := {}
var stands := 0

func build(growth: Node, shelf: Node, seed_value: int, looks: Array, blades: Mesh):
	name = "VillageLandscape"
	soil = growth.Grow
	corner = growth.MapCorner
	step = Vector2(growth.MapSize) / Vector2(soil.get_size())
	rng.seed = seed_value + 201
	_rock_faces(shelf.cliff_material)
	_west(shelf.cliff_material)
	_woods(growth.get_node("../Trees"), shelf.spruce_material)
	var wild: ShaderMaterial = looks[1].duplicate()
	wild.set_shader_parameter("painted_bloom",true)
	var models := []
	for packed in growth.Flowers:
		var plant: Node = packed.instantiate()
		models.append(plant.find_children("*","MeshInstance3D",true,false)[0].mesh)
		plant.free()
	_meadow(seed_value)
	_hayfield(seed_value)
	# Low, sheltered clumps away from the bridge and the broken stair.
	# Keep the random stream for the rest of the village unchanged.
	var saved := rng.state
	for p in [Vector2(-24,41),Vector2(-34,49),Vector2(-33,56),Vector2(-30,62),Vector2(-25,65)]:
		var base := _root(p)
		if base.is_finite(): _thicket(p,base.y)
	rng.state = saved
	var counts := [0,0,0,0,0,0]
	for key in beds:
		var kind: int = key.y
		var shape: Mesh = blades if kind >= 4 else models[maxi(kind-1,0)]
		var look: Material = looks[kind]
		if kind in [0,1,3]:
			var variant := 2 if kind==0 else (posmod(key.x+key.z,2) if kind==1 else 3)
			shape = COVE.get_meta("Wild"+str(variant))
			look = wild
			var height := .41 if kind==3 else .83
			for i in beds[key].size(): beds[key][i].w *= height
		_batch(beds[key], shape, look, growth.ThinFrom, growth.ThinTo)
		counts[kind] += beds[key].size()
	beds.clear()
	_bank_stones(growth,shelf,seed_value)
	print("Village landscape: ",stands," faces, ",trunks.size()," spruce, ",scrub.size()," shrub groups, planting ",counts)

func _exit_tree():
	for pine in old_pines:
		if is_instance_valid(pine): pine.show()

func _rock_faces(material: Material):
	var runs: PackedFloat32Array = RUNS.get_meta("runs")
	for i in range(0,runs.size(),7):
		var face := MeshInstance3D.new()
		face.mesh = COVE.get_meta("Bed"+str(stands%4))
		face.material_override = material
		face.position = Vector3(runs[i],runs[i+1],runs[i+2])
		face.basis = Basis(Vector3.UP,runs[i+3]).scaled_local(Vector3(runs[i+4],runs[i+5],runs[i+6]*1.65))
		face.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		face.lod_bias = .37
		add_child(face)
		stands += 1
	# The edge of ToWharf runs downhill for 8.8 metres. Its sloping top
	# needs a sheared section to meet the grass without crossing the path.
	var uphill := Vector3(3.7,0,-8.).normalized()
	var outward := Vector3(-uphill.z,0,uphill.x)
	var ramp := MeshInstance3D.new()
	ramp.mesh = COVE.get_meta("Bed2")
	ramp.material_override = material
	ramp.basis = Basis(uphill*.884 + Vector3.UP*.4, Vector3.UP, outward*.24)
	ramp.position = Vector3(-28.65,-2.04,7.) + outward*2.27
	ramp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ramp.lod_bias = .4
	add_child(ramp)

func _root(p: Vector2, min_cover := .01) -> Vector3:
	var pixel := Vector2i((p-corner)/step)
	if not Rect2i(Vector2i.ZERO,soil.get_size()).has_point(pixel): return Vector3.INF
	var c := soil.get_pixelv(pixel)
	if c.r < min_cover: return Vector3.INF
	var uv := (p-corner)/step-Vector2(.5,.5)
	var ix := clampi(floori(uv.x),0,soil.get_width()-2)
	var iz := clampi(floori(uv.y),0,soil.get_height()-2)
	var off := iz*soil.get_width()+ix
	var below := off+soil.get_width()
	var bank := lerpf(lerpf(banks[off],banks[off+1],uv.x-ix),lerpf(banks[below],banks[below+1],uv.x-ix),uv.y-iz)
	return Vector3(p.x,(c.b*65280.+c.a*255.)/65535.*40.-4.+bank,p.y)

func _woody_root(p: Vector2) -> Vector3:
	var foot := _root(p,.1)
	if not foot.is_finite(): return Vector3.INF
	# Keep the narrow western hayfield shoulder clear where the bank breaks away.
	if p.distance_squared_to(Vector2(-49.3,-45.5)) < 1.2: return Vector3.INF
	for axis in [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN]:
		var near := _root(p+axis*.43,.04)
		if not near.is_finite() or absf(near.y-foot.y)>.21: return Vector3.INF
	return foot

func _spaced(at: Vector3, sites: PackedVector3Array, radius: float) -> bool:
	for other in sites:
		if other.distance_squared_to(at) < radius*radius: return false
	return true

func _tree(at: Vector3, size: float, needles: Material):
	var tree := MeshInstance3D.new()
	tree.mesh = SALT if rng.randf() < .52 else GLEN
	tree.material_override = needles
	tree.position = at - Vector3.UP*.035
	tree.rotation.y = rng.randf_range(-.68,.68)
	tree.scale = Vector3.ONE*size
	tree.lod_bias = .3
	tree.set_instance_shader_parameter("freshness",rng.randf_range(-.53,.73))
	add_child(tree)
	trunks.append(at)

func _woods(nature: Node, needles: Material):
	# Retain the authored clearings, gate and broadleaf landmarks.
	for pine in nature.find_children("Pine_*","MeshInstance3D",false,false):
		if not pine.visible: continue
		old_pines.append(pine)
		pine.hide()
		var at: Vector3 = pine.position
		at.y = roundf(at.y)
		var size := clampf(pine.scale.y*1.13,.62,2.25)
		# Keep a window between the broadleaf at Red and the wharf approach.
		match String(pine.name):
			"Pine_5_36":
				at = Vector3(-25.15,4.,-7.6)
				size = .65
			"Pine_3_37":
				at = Vector3(-20.,4.,-7.95)
				size = .76
			"Pine_4_39":
				at = Vector3(-9.6,4.,-9.35)
				size = .63
		at.y += get_parent()._lift(at)
		_tree(at,size,needles)
	# Small stands are confined to broad, uninterrupted patches of turf.
	for i in 1100:
		var p := corner + Vector2(rng.randf(),rng.randf())*Vector2(soil.get_size())*step
		if OVERLOOK.has_point(p): continue
		var root := _woody_root(p)
		if not root.is_finite() or root.y < 3.8 or not _spaced(root,trunks,13.): continue
		var safe := true
		for j in 12:
			var edge := _root(p + Vector2.from_angle(j*TAU/12.)*2.45)
			if absf(edge.y-root.y) > .87:
				safe = false
				break
		if not safe: continue
		# Keep the sightline across the terrace behind the blue house.
		var growth := 1.0
		if p.distance_to(Vector2(-38.,-17.)) < 3.:
			var shift := Vector2(-41.,-18.35)
			var moved := _root(shift)
			if absf(moved.y-root.y) < .12:
				p = shift
				root = moved
				growth = .52
		_tree(root,rng.randf_range(.73,1.32)*growth,needles)
		var sapling := _woody_root(p+Vector2.from_angle(rng.randf()*TAU)*1.94)
		if absf(sapling.y-root.y) < .12: _tree(sapling,rng.randf_range(.39,.67)*growth,needles)
	for t in trunks:
		var p := Vector2(t.x,t.z)
		if not OVERLOOK.has_point(p):
			_thicket(p+Vector2.from_angle(rng.randf()*TAU)*1.24,t.y)

func _thicket(p: Vector2, height: float):
	var at := _woody_root(p)
	if not at.is_finite() or absf(at.y-height) > .14 or not _spaced(at,scrub,5.): return
	if not _spaced(at,trunks,.61): return
	scrub.append(at)
	for i in 5:
		var q := p if i == 0 else p+Vector2.from_angle(i*2.4)*rng.randf_range(.4,.94)
		var foot := _root(q)
		if absf(foot.y-height) > .14 or OVERLOOK.has_point(q): continue
		var plant := MeshInstance3D.new()
		plant.mesh = BUSH if i < 2 else FERN
		plant.position = foot-Vector3.UP*.065
		plant.rotation.y = rng.randf()*TAU
		plant.scale = Vector3.ONE * (rng.randf_range(.34,.59) if i < 2 else rng.randf_range(.28,.5))
		plant.set_instance_shader_parameter("understory",true)
		plant.visibility_range_end = 48. if i < 2 else 26.
		plant.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(plant)

func _meadow(fixed_seed: int):
	var drift := FastNoiseLite.new()
	drift.seed = fixed_seed
	drift.frequency = .275
	drift.fractal_octaves = 2
	# One staggered sample per half metre square, then shorter blades on exposed turf.
	for x in range(0,soil.get_width()-2,3):
		for z in range(0,soil.get_height()-2,3):
			var pixel := Vector2i(x+rng.randi_range(0,2),z+rng.randi_range(0,2))
			var c := soil.get_pixelv(pixel)
			if c.r < .02: continue
			var p := corner + (Vector2(pixel)+Vector2(.27,.27))*step
			if OVERLOOK.has_point(p): continue
			var root := _root(p)
			var wave := drift.get_noise_2d(p.x*.72,p.y*1.15)
			var band := drift.get_noise_2d(p.x+39.,p.y*.67)
			var size := clampf(.87+.52*c.r+.49*wave,.57,1.31)
			if root.y < .25: size *= .72
			_add(root-Vector3.UP*.016,5 if wave > .16 else 4,size)
			# Extra low blades on the windward side of a patch. Keep the same soil checks.
			if wave > .04 and c.r < .32:
				var second := _root(p + Vector2(.21,.19))
				if absf(second.y-root.y) < .08: _add(second-Vector3.UP*.016,4,size*.84)
			if c.r > .34 and c.g > .16 and band < -.12 and rng.randf() < .07:
				_thicket(p,root.y)
			# Flowers follow the green channel (sheltered soil) and drift in single-species groups.
			if c.g < .09 or band < .115 or root.y < .15 or rng.randf() > c.g*.36: continue
			var kind := (0 if wave > .02 else 1) if band > .29 else (2 if wave < 0. else 3)
			for j in rng.randi_range(3,7):
				var q := p + Vector2.from_angle(j*2.4)*rng.randf_range(.09,.76)
				var at := _root(q)
				if absf(at.y-root.y) > .13 or OVERLOOK.has_point(q): continue
				if soil.get_pixelv(Vector2i((q-corner)/step)).g > .065: _add(at,kind,1.)

func _add(at: Vector3, kind: int, size: float):
	var cell := Vector3i(floori(at.x/CELL),kind,floori(at.z/CELL))
	if not beds.has(cell): beds[cell] = []
	beds[cell].append(Vector4(at.x,at.y,at.z,size))

func _batch(sites: Array, mesh: Mesh, look: Material, fade_start: float, fade_end: float):
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = true
	batch.mesh = mesh
	batch.instance_count = sites.size()
	var first: Vector4 = sites[0]
	var bounds := AABB(Vector3(first.x,first.y,first.z), Vector3.ZERO)
	for i in sites.size():
		var p: Vector4 = sites[i]
		var size := p.w*rng.randf_range(.78,1.18)
		var basis := Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size)
		var at := Vector3(p.x,p.y,p.z)
		bounds = bounds.expand(at)
		batch.set_instance_transform(i,Transform3D(basis,at))
		batch.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),fade_start,fade_end))
	var bed := MultiMeshInstance3D.new()
	bed.multimesh = batch
	bed.material_override = look
	preload("res://Assets/Props/VillageArt/BankGrass.gd").finish_bed(bed, bounds, fade_end)
	bed.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bed)

# These are linked cuts from the full sculpture across the inlet. The playable
# banks use the much shallower windows above, fitted to each wall run.
func _west(surface: Material):
	for site in [[-84,9,1.,1.,1.,0.],[-83,-15,1.08,1.08,.87,-.10],[-85,-40,.92,.72,.71,.11],
			[-88,-57,.57,.38,.7,.17],[-84,33,.99,.83,.92,-.14],[-87,53,.66,.42,.72,-.25]]:
		var cliff := MeshInstance3D.new()
		cliff.mesh = COVE.get_meta("Headland")
		cliff.material_override = surface
		cliff.transform = Transform3D(Basis(Vector3.UP,PI/2+site[5]).scaled_local(Vector3(site[2],site[3],site[4])),Vector3(site[0],0,site[1]))
		cliff.lod_bias = .24
		cliff.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(cliff)

	# High land behind the fields. Stagger shoulders forward and back so
	# the valley has distinct summits, low saddles and sheltered gullies.
	for site in [[-53,-66,8,1.11,1.09,.79,.16],[-29,-68,7,1.23,1.42,.94,-.12],
			[-5,-64,9,.94,1.04,.88,-.19],[15,-63,12,.88,1.45,.91,-.14],
			[34,-59,11,1.04,1.12,.83,-.29],[55,-54,12,.96,1.31,.96,-.39],
			[75,-45,13,1.03,1.03,.84,-.53]]:
		var rock := MeshInstance3D.new()
		rock.mesh = COVE.get_meta("Headland")
		rock.material_override = surface
		rock.transform = Transform3D(Basis(Vector3.UP,site[6]).scaled_local(Vector3(site[3],site[4],site[5])),Vector3(site[0],site[2],site[1]))
		rock.lod_bias = .2
		rock.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(rock)

func _bank_stones(growth: Node, grass: Node, seed_value: int):
	# Narrow scree fans follow the actual house edges and drifts of high grass.
	var roll := RandomNumberGenerator.new()
	roll.seed = seed_value + 584
	var clusters := {}
	var clumps := [[],[]]
	var surface: Material = grass.cliff_material
	# Supply explicit anchors instead of the fishing-stage scatter.
	var paths: Image = preload("res://Assets/Props/VillageArt/Village_Mask.png").get_image().duplicate()
	if paths.is_compressed(): paths.decompress()
	var sites: PackedVector3Array = growth.Places
	for foot in sites:
		var p := Vector2(foot.x,foot.z)
		if OVERLOOK.has_point(p): continue
		var yard := 0.
		for house in [Vector2(-31,-4.5),Vector2(-25,-18),Vector2(-2.5,-12.6),Vector2(9.5,-13.6),
				Vector2(25,-1.6),Vector2(-52,-40),Vector2(-44,-13),Vector2(-8,-34),Vector2(-1,-46),
				Vector2(41,-30),Vector2(66,-22),Vector2(81,-22),Vector2(21,6.5),Vector2(-41,12.6)]:
			yard = maxf(yard,1.-smoothstep(5.,10.,p.distance_to(house)))
		var pixel := Vector2i((p-corner)/step)
		var cover := soil.get_pixelv(pixel)
		var trail := paths.get_pixelv(pixel*2).r
		var drift := .5+.27*sin(p.x*.91+p.y*.82)+.23*cos(p.y*1.78-p.x*.42)
		if cover.r > .13 and trail < .26 and roll.randf() < drift*(.18+.6*yard):
			var scale_factor := roll.randf_range(.6,1.04)*(.75+.48*drift)
			var turn := Basis(Vector3.UP,roll.randf_range(-1.,1.))
			clumps[int(drift>.72)].append(Transform3D(turn.scaled_local(Vector3(1.,.8,1.)*scale_factor),foot))
		if roll.randf() > .017+.165*yard or trail>.41: continue
		var angle := roll.randf_range(0.,TAU)
		var radius := roll.randf_range(.48,1.23)*(.74+.45*yard)
		for j in roll.randi_range(5,12):
			var offset := Vector2.from_angle(angle)*roll.randf_range(-1.3,1.3)*radius
			var q := p if j==0 else p+offset+Vector2.from_angle(j*2.4)*radius*.47
			var at := _root(q,.035)
			if not at.is_finite() or absf(at.y-foot.y)>.08: continue
			if paths.get_pixelv(Vector2i((q-corner)/step)*2).r>.44: continue
			var large := j<3
			var size := radius*(1. if j==0 else roll.randf_range(.39,.75) if large else roll.randf_range(.08,.26))
			var key := ("Flake" if large else "Gravel")+str(roll.randi_range(0,5))
			if not clusters.has(key): clusters[key]=[]
			var basis := Basis(Vector3.UP,angle+roll.randf_range(-.38,.38)).scaled_local(Vector3(size,size*.7,size*.88))
			clusters[key].append(Transform3D(basis,at-Vector3.UP*(.042*size)))
	print("Verge grass ",clumps[0].size()+clumps[1].size()," at ",sites.size()," sites, stone groups ",clusters.size())
	for i in 2:
		if clumps[i].size(): grass._plant(i,clumps[i],growth)
	for key in clusters:
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = COVE.get_meta(key)
		batch.instance_count = clusters[key].size()
		for i in batch.instance_count: batch.set_instance_transform(i,clusters[key][i])
		var stones := MultiMeshInstance3D.new()
		stones.multimesh = batch
		stones.material_override = surface
		stones.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(stones)
	for collection in [self,grass]:
		for item in collection.get_children():
			if item is MultiMeshInstance3D and item.visibility_range_end==0:
				preload("res://Assets/Props/VillageArt/BankGrass.gd").finish_bed(item,item.get_aabb(),growth.ThinTo)



func _hayfield(fixed_seed: int):
	# The painted hay mask allowed almost no grass on this rolling field.
	# Preserve a mown centre at the station and a long curved run-in.
	var hay := RandomNumberGenerator.new()
	hay.seed = fixed_seed+1706
	var wind := FastNoiseLite.new()
	wind.seed = fixed_seed+58
	wind.frequency = .39
	for i in 6400:
		var p := Vector2(hay.randf_range(-40.,-12.),hay.randf_range(-55.,-39.))
		var offset := p-Vector2(-26.,-47.)
		if (offset/Vector2(13.8,8.)).length_squared()>1. or offset.length()<2.45: continue
		var cut := absf(offset.x+offset.y*.72+sin(offset.y*.44))
		if offset.y>0. and cut<1.8: continue
		var foot := _root(p,0.)
		if foot.y<8.95 or foot.y>12.5: continue
		var strand := wind.get_noise_2d(p.x*.62,p.y*1.28)
		var patch := smoothstep(-.38,.31,strand)
		var size := (.39+patch*.82)*smoothstep(1.8,4.,offset.length())
		if hay.randf()<.29+.63*patch: _add(foot-Vector3.UP*.026,5 if strand<.12 else 4,size)
		if strand>.22 and hay.randf()<.045 and offset.length()>4.:
			var kind := 1 if strand>.34 else 3
			for j in 5:
				var flower := _root(p+Vector2.from_angle(j*2.4)*hay.randf_range(.06,.47),0.)
				if absf(flower.y-foot.y)<.22: _add(flower-Vector3.UP*.025,kind,hay.randf_range(.75,1.1))
