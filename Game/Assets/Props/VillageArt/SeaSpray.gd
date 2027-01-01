extends Node3D
## Now and then a wave strikes a rock that faces open water. Only a picture: nothing solid, no sound yet.

@export var Bursts: Array[PackedScene] = []
## Where waves may strike: x, the direction out to sea in radians, z.
@export var Places := PackedVector3Array()
@export var WaterHeight := -1.45
@export var ShortestWait := 1.2 ## Seconds.
@export var LongestWait := 3.2
@export var Nearest := 9.0 ## Metres from the camera, so spray never covers the frog.
@export var Farthest := 85.0
@export var Smallest := 0.8
@export var Largest := 1.5

const SLOTS := 3
var _slots: Array = []
var _next := 0
var _wait := 1.0
var _luck := RandomNumberGenerator.new() # Its own, so the game's random numbers stay the same.

func _ready() -> void:
	_luck.seed = 1949
	for i in SLOTS:
		var pair: Array = []
		for scene in Bursts:
			var burst := scene.instantiate()
			add_child(burst)
			pair.append(burst)
		_slots.append(pair)

func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0: return
	_wait = _luck.randf_range(ShortestWait, LongestWait)
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var seen: Array[Vector3] = []
	for p in Places:
		var at := Vector3(p.x, WaterHeight, p.z)
		var away := at.distance_to(cam.global_position)
		if away > Nearest and away < Farthest and cam.is_position_in_frustum(at): seen.append(p)
	if not seen.is_empty(): strike(seen[_luck.randi() % seen.size()])

func strike(p: Vector3) -> void:
	var size := _luck.randf_range(Smallest, Largest)
	var out := Vector3(sin(p.y), 0.0, cos(p.y))
	var at := Transform3D(Basis(Vector3.UP, p.y).scaled(Vector3.ONE * size), Vector3(p.x, WaterHeight, p.z) + out * 0.3)
	for i in _slots[_next].size():
		var part := at if i < 2 else at.scaled_local(Vector3.ONE * 0.55) # The third fills the middle.
		_slots[_next][i].Play(part, 1.0, _luck.randi() % 1000, null)
	_next = (_next + 1) % SLOTS
