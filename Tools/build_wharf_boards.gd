extends SceneTree
# Lays the wharf's real boards and saves them, already in place, as Game/Assets/Props/Wharf/WharfBoards.scn.
#   Godot --headless --path Game --script ../Tools/build_wharf_boards.gd
# Looks only: the floor he runs on is the flat solid that Tools/build_wharf_level.py puts at height 0,
# so no board may stick up past 0 or reach out much beyond the deck.
# Boards run the way he runs, and stay close in brightness. Laid across his path in strong light and dark they swept
# past ten times a second, like a strobe, and hurt the developer's eyes. Tools/measure_flicker.gd checks this.
const OUT := "res://Assets/Props/Wharf/WharfBoards.scn"
const THICK := 0.24
const BEVEL := 0.02
const GAP := 0.035
const CHUNK := 14.0  # Metres of deck to a mesh, because a mesh takes 8 lamps at most.
const LONG := 21.0  # And cut this often along the boards.
const PAINT := 1360.0 / 112.0  # Length of a painted strip for each metre of board width.
# x range, z range, and whether the boards run along x.
const DECKS := {"South": [52.0, 80.0, 0.0, 84.0, true], "North": [-20.0, 14.0, 0.0, 84.0, true], "West": [14.0, 30.0, 0.0, 25.0, true]}
# Strip in the sheet, how common it is, brightness beside the others. Silver, warm, pale, tarred, knotted, teal flakes.
const STRIPS := [[0, 24, 1.05], [1, 40, 1.0], [2, 8, 1.1], [3, 12, 0.88], [4, 13, 1.03], [5, 3, 0.95]]
const BRIGHTNESS := 0.17  # Every strip is brought to this before its own share.
const INK := Color(0.42, 0.38, 0.46)

var random := RandomNumberGenerator.new()
var averages: Array[float] = []
var mesher: SurfaceTool
var pieces := {}
var count := 0

func _initialize() -> void:
	random.seed = 7
	var sheet := Image.load_from_file(ProjectSettings.globalize_path("res://Assets/Materials/WharfBoards.png"))
	for row in 6:
		var total := 0.0
		for x in range(0, 1360, 8):
			for y in range(24, 112, 8):
				total += sheet.get_pixel(x, row * 128 + y).srgb_to_linear().get_luminance()
		averages.append(total / (170 * 11))
	var top := Node3D.new()
	top.name = "WharfBoards"
	for deck in DECKS:
		var d: Array = DECKS[deck]
		var at: float = d[0]
		var part := 0
		while at < d[1] - 0.01:
			pieces.clear()
			var stop: float = minf(at + CHUNK, d[1])
			var cuts := ceili((d[3] - d[2]) / LONG)
			for i in cuts:
				var from: float = d[2] + (d[3] - d[2]) * i / cuts
				use(from + 0.1)
				under(at, stop, from, from + (d[3] - d[2]) / cuts, d[4])
			while at < stop - 0.01:
				var width := random.randf_range(0.8, 1.3)
				if stop - at - width < 0.8:
					width = stop - at if stop - at < 1.6 else (stop - at) * 0.5
				run_of_boards(at + width * 0.5, width - GAP, d[2] - random.randf_range(0.0, 0.15), d[3] + random.randf_range(0.0, 0.15), d[4])
				at += width
			for piece: SurfaceTool in pieces.values():
				piece.index()
				var view := MeshInstance3D.new()
				view.name = "%s%d" % [deck, part]
				view.mesh = piece.commit()
				view.material_override = load("res://Assets/Materials/WharfBoards.tres")
				top.add_child(view)
				view.owner = top
				part += 1
	var scene := PackedScene.new()
	scene.pack(top)
	print("saved ", ResourceSaver.save(scene, OUT) == OK, ", ", count, " boards in ", top.get_child_count(), " meshes")
	top.free()
	quit()

# Picks the mesh for this place along the boards.
func use(along: float) -> void:
	var key := floori(along / LONG)
	if not pieces.has(key):
		pieces[key] = SurfaceTool.new()
		pieces[key].begin(Mesh.PRIMITIVE_TRIANGLES)
	mesher = pieces[key]

func run_of_boards(across: float, width: float, start: float, stop: float, along_x: bool) -> void:
	while start < stop - 0.01:
		var length := random.randf_range(6.0, 11.0)
		if stop - start - length < 3.0:
			length = stop - start if stop - start < 12.0 else (stop - start) * 0.5
		use(start + length * 0.5)
		var strip: Array = pick()
		var shade: float = strip[2] * BRIGHTNESS / averages[strip[0]] * random.randf_range(0.94, 1.06)
		var tint := Color(shade * random.randf_range(0.97, 1.05), shade * 0.97, shade * random.randf_range(0.94, 1.05))
		var middle := Vector3(across, random.randf_range(-0.03, -0.012), start + length * 0.5)
		var turn := Basis(Vector3.UP, random.randf_range(-0.003, 0.003)) * Basis(Vector3.BACK, random.randf_range(-0.02, 0.02))
		var place := Transform3D(turn, middle)
		if along_x:
			place = Transform3D(Basis(Vector3.UP, PI / 2), Vector3.ZERO) * place
			place.origin = Vector3(middle.z, middle.y, middle.x)
		board(place, width, length - 0.05, THICK, strip[0], tint, true)
		start += length
		count += 1

func pick() -> Array:
	var roll := random.randi_range(0, 99)
	for strip in STRIPS:
		roll -= strip[1]
		if roll < 0:
			return strip
	return STRIPS[1]

# Dark timbers below, seen through the gaps and along the rim.
func under(from: float, to: float, start: float, stop: float, along_x: bool) -> void:
	var tint := Color(0.55, 0.5, 0.55)
	var size := Vector3(to - from, 0.5, stop - start)
	var middle := Vector3((from + to) * 0.5, -0.29, (start + stop) * 0.5)
	if along_x:
		size = Vector3(size.z, size.y, size.x)
		middle = Vector3(middle.z, middle.y, middle.x)
	for side: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
		var wide := size.z if side.x != 0.0 else size.x
		var out := absf(side.x) * size.x * 0.5 + absf(side.z) * size.z * 0.5
		var right := Vector3.UP.cross(side)
		var pieces := ceili(wide / 6.0)
		for i: int in pieces:
			var a := -wide * 0.5 + wide * i / pieces
			var b := a + wide / pieces
			var face := middle + side * out
			quad([face + right * a, face + right * b, face + right * b + Vector3.DOWN * 0.5, face + right * a + Vector3.DOWN * 0.5], side, 3, 0.05, 0.6, tint)
	var half := size * 0.5
	for y: float in [0.0, -0.5]:
		var at := middle + Vector3.UP * y
		var way := Vector3.UP if y == 0.0 else Vector3.DOWN
		quad([at + Vector3(-half.x, 0, -half.z), at + Vector3(half.x, 0, -half.z), at + Vector3(half.x, 0, half.z), at + Vector3(-half.x, 0, half.z)], way, 3, 0.05, 0.6, INK)

func board(place: Transform3D, width: float, length: float, thick: float, row: int, tint: Color, nails: bool) -> void:
	var span := minf(1.0, length / (width * PAINT))
	var u0 := 0.0 if random.randf() < 0.5 else 1.0 - span
	var u1 := u0 + span
	if random.randf() < 0.5:
		var keep := u0
		u0 = u1
		u1 = keep
	var w := width * 0.5
	var l := length * 0.5
	var b := BEVEL
	var inner := [Vector3(-w + b, 0, -l + b), Vector3(w - b, 0, -l + b), Vector3(w - b, 0, l - b), Vector3(-w + b, 0, l - b)]
	var outer := [Vector3(-w, -b, -l), Vector3(w, -b, -l), Vector3(w, -b, l), Vector3(-w, -b, l)]
	quad([place * inner[0], place * inner[3], place * inner[2], place * inner[1]], place.basis.y, row, u0, u1, tint)
	for i in 4:
		var n: int = (i + 1) % 4
		var way: Vector3 = place.basis * [Vector3.FORWARD, Vector3.RIGHT, Vector3.BACK, Vector3.LEFT][i]
		quad([place * inner[i], place * inner[n], place * outer[n], place * outer[i]], (way + place.basis.y).normalized(), row, u0, u1, tint * INK)
		var down := Vector3.DOWN * (thick - b)
		quad([place * outer[i], place * outer[n], place * (outer[n] + down), place * (outer[i] + down)], way, row, u0, u0 + (u1 - u0) * (0.12 if i % 2 == 0 else 1.0), tint * 0.6)
	if not nails:
		return
	for z: float in [-l + 0.28, l - 0.28]:
		for x: float in [-w * 0.55, w * 0.55]:
			var at := Vector3(x, 0.004, z + random.randf_range(-0.05, 0.05))
			var ring: Array[Vector3] = []
			for i in 6:
				ring.append(place * (at + Vector3(cos(i * TAU / 6), 0, sin(i * TAU / 6)) * 0.045))
			quad([ring[0], ring[1], ring[2], ring[3]], place.basis.y, row, 0.3, 0.31, INK)
			quad([ring[0], ring[3], ring[4], ring[5]], place.basis.y, row, 0.3, 0.31, INK)

# Four corners in any order round the edge; the winding is fixed to face the normal. u runs from corner 0 to corner 1.
func quad(c: Array, normal: Vector3, row: int, u0: float, u1: float, tint: Color) -> void:
	var v0 := (row * 128.0 + 24.0) / 768.0
	var v1 := (row * 128.0 + 112.0) / 768.0
	var uv := [Vector2(u0, v0), Vector2(u1, v0), Vector2(u1, v1), Vector2(u0, v1)]
	var order := [0, 1, 2, 0, 2, 3]
	if (c[1] - c[0]).cross(c[2] - c[0]).dot(normal) > 0.0:
		order = [0, 2, 1, 0, 3, 2]
	for i: int in order:
		mesher.set_color(Color(sqrt(tint.r / 8.0), sqrt(tint.g / 8.0), sqrt(tint.b / 8.0), averages[row]))  # A vertex colour stops at 1.
		mesher.set_uv(uv[i])
		mesher.set_normal(normal)
		mesher.add_vertex(c[i])
