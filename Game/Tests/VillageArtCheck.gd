extends "res://Tests/VillageLevelCheck.gd"

# Godot .NET --headless --fixed-fps 60 --path Game --script res://Tests/VillageArtCheck.gd
# The finished look of the village: he runs over it, climbs its step from the slope and grabs it from the shore,
# the new ground lies on the greybox he really stands on and covers all of it, no plant hides an edge or stands in the lane, C swaps the colours,
# and nothing shared with other levels is changed.
const EXPECTED := 50 # A script error skips checks without failing them.
const SHARED := ["res://Assets/Characters/Frog/EdgeLight.tres", "res://Assets/Materials/Corner/CornerRim.tres", "res://Scenes/Levels/WharfClear.tres",
	"res://Assets/Materials/RegularWater.tres", "res://Assets/Materials/Ink.tres"]
var art: Node3D

func look_of(path: String) -> String:
 var m: Resource = load(path)
 var out := ""
 for p in m.get_property_list():
  if p.usage & PROPERTY_USAGE_STORAGE:
   out += "%s=%s;" % [p.name, m.get(p.name)]
 return out

func press_c() -> void:
 var event := InputEventKey.new()
 event.physical_keycode = KEY_C
 event.pressed = true
 Input.parse_input_event(event)
 Input.flush_buffered_events()
 await frames(2)

func floor_under(p: Vector3, up := 0.4, down := 0.6) -> Dictionary:
 return player.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p + Vector3.DOWN * down, 1, [player.get_rid()]))

# Is there solid ground at this height close by, on any side? The slopes fall 15 cm in 30.
func ground_beside(p: Vector3, far: float) -> bool:
 for turn in 8:
  var hit := floor_under(p + heading(turn * 45.0) * far)
  if not hit.is_empty() and absf(hit.position.y - p.y) < 0.16: return true
 return false

# Inside the solid greybox: a rock face rises here, or it is a strip hidden behind one.
func buried(p: Vector3) -> bool:
 var hit := floor_under(p, 12.0, 0.0)
 return not hit.is_empty()

# The new ground against the solid greybox under it, over the whole land.
func ground_checks(land: Node3D) -> void:
 var worst := 0.0
 var place := Vector3.ZERO
 var asked := {"Ground": 0, "Lips": 0}
 var open := {"Ground": 0, "Lips": 0}
 var adrift := 0
 var under := 0
 var high := 0
 for part in asked:
  for shape: MeshInstance3D in land.get_node(part).find_children("*", "MeshInstance3D", true, false):
   for s in shape.mesh.get_surface_count():
    var data := shape.mesh.surface_get_arrays(s)
    var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
    var ways: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
    for i in range(0, points.size(), 3 if part == "Ground" else 7):
     if (shape.global_basis * ways[i]).normalized().y < 0.88:
      continue
     var p := shape.global_transform * points[i]
     asked[part] += 1
     var hit := floor_under(p)
     if p.z < -67.0 or p.x > 93.0: # Behind the unseen walls at the level's end.
      continue
     if hit.is_empty() and buried(p):
      under += 1
      continue
     if hit.is_empty() or (p.y - hit.position.y > 0.03 and ground_beside(p, 0.3)): # Out over the air on a lip, or in a rounded corner.
      open[part] += 1
      if not ground_beside(p, 0.4):
       adrift += 1
       if adrift < 12: print("ADRIFT x %.2f y %.2f height %.2f %s" % [p.x, -p.z, p.y, part])
      if "list" in OS.get_cmdline_user_args() and part == "Ground": print("OPEN x %.2f y %.2f height %.2f" % [p.x, -p.z, p.y])
      continue
     if hit.position.y - p.y > 0.03: # Under the greybox, such as the wharf's boards or a strip below the rock: not what he sees.
      under += 1
      continue
     if "list" in OS.get_cmdline_user_args() and absf(p.y - hit.position.y) > 0.02: print("OFF by %.3f at x %.2f y %.2f height %.2f %s" % [p.y - hit.position.y, p.x, -p.z, p.y, part])
     if p.y - hit.position.y > 0.025:
      high += 1
     if absf(p.y - hit.position.y) > worst:
      worst = absf(p.y - hit.position.y)
      place = p
 print("GROUND asked %s, over air %s, away from any ground %d, hidden under it %d, too high %d, highest above it %.3f at %s" % [asked, open, adrift, under, high, worst, place])
 check(asked.Ground > 6000 and open.Ground < asked.Ground * 0.1, "the new ground has the greybox under it")
 check(asked.Lips > 4000 and adrift == 0, "no lip hangs away from the land")
 check(high <= 1 and worst < 0.04, "and what shows lies within 2.5 cm of it")

# Wherever he can stand on the greybox land, something finished is drawn there.
func cover_checks(land: Node3D) -> void:
 var body := StaticBody3D.new()
 body.collision_layer = 1 << 19
 body.collision_mask = 0
 for part in ["Ground", "Lips"]:
  for shape: MeshInstance3D in land.get_node(part).find_children("*", "MeshInstance3D", true, false):
   var solid := CollisionShape3D.new()
   var faces := ConcavePolygonShape3D.new()
   faces.backface_collision = true
   faces.set_faces(shape.global_transform * shape.mesh.get_faces())
   solid.shape = faces
   body.add_child(solid)
 level.add_child(body)
 await frames(2)
 var space := player.get_world_3d().direct_space_state
 var asked := 0
 var holes := 0
 var banks := 0
 var fitted := art.get_node("OpenHall/CoveBanks")
 for x in range(-71, 95):
  for y in range(-66, 69):
   var at := on(x + 0.37, y + 0.21, 60)
   var past: Array[RID] = [player.get_rid()]
   for tries in 8: # Down through roofs and props to the land itself.
    var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 62, 1, past))
    if hit.is_empty(): break
    var thing: Node = hit.collider
    if thing != fitted and not ["Land", "Lanes", "Rocks"].has(String(thing.get_parent().name)) and not ["Island/Shore", "Island/Top"].has(String(thing.get_parent().name) + "/" + String(thing.name)):
     past.append(hit.rid)
     continue
    # The fitted surface is the walkable land above the original terrace.
    # Test it at its physical height, including the shoulders and sloped edges.
    if thing == fitted or (thing is CSGShape3D and hit.normal.y > 0.8 and ground_all_round(hit.position)):
     if thing == fitted: banks += 1
     asked += 1
     if space.intersect_ray(PhysicsRayQueryParameters3D.create(hit.position + Vector3.UP * 0.1, hit.position + Vector3.DOWN * 0.1, 1 << 19)).is_empty():
      holes += 1
      if holes < 12: print("HOLE x %.1f y %.1f height %.1f" % [hit.position.x, -hit.position.z, hit.position.y])
    break
 body.free()
 print("COVER asked %d, holes %d, fitted banks %d" % [asked, holes, banks])
 check(asked > 8000 and banks > 1000 and holes == 0, "finished ground is drawn everywhere he can stand on the land")
 var left := []
 for path in art.Covered:
  var place := level.get_node(NodePath(path))
  for node in ([place] if place is CSGShape3D else place.get_children()):
   if (node is CSGPolygon3D or node is CSGCylinder3D) and node.visible: left.append(node.name)
 check(left.is_empty() and not level.get_node("Land/Sea").visible and level.get_node("Ground/Sea").is_visible_in_tree(), "no greybox land or sea shows, and the finished sea does")
 check(level.get_node("Land/Step4").use_collision and level.get_node("Rocks/Boulder1").use_collision, "and he still stands on it")

# Not within a hand of an edge: the finished corners are rounder than the greybox.
func ground_all_round(p: Vector3) -> bool:
 for turn in 8:
  if floor_under(p + heading(turn * 45.0) * 0.45).is_empty(): return false
 return true

func plant_checks(growth: Node) -> void:
 var places: PackedVector3Array = growth.Places
 check(places.size() > 5000 and places.size() == growth.Count, "plants stand all over the land")
 var floating := 0
 var at_edge := 0
 var in_lane := 0
 var worn: Image = load("res://Assets/Props/VillageArt/Village_Mask.png").get_image()
 if worn.is_compressed(): check(worn.decompress() == OK, "the lane map can be read")
 for at in places:
  var hit := floor_under(at)
  if hit.is_empty() or absf(hit.position.y - at.y) > 0.08:
   if hit.is_empty() or not String(hit.collider.get_path()).contains("Dressing"): # A crate may stand on a clump.
    floating += 1
    if floating < 12: print("FLOATING x %.2f y %.2f height %.2f over %s" % [at.x, -at.z, at.y, "nothing" if hit.is_empty() else "%s %.2f" % [hit.collider.get_path(), hit.position.y]])
  for turn in 8: # A drop close by, on any side.
   var beside := at + heading(turn * 45.0) * 0.22
   if at.y > 0.3 and floor_under(beside, 0.6, 0.9).is_empty() and not buried(beside):
    at_edge += 1
    if at_edge < 12: print("AT AN EDGE x %.2f y %.2f height %.2f" % [at.x, -at.z, at.y])
    break
  var spot: Vector2 = (Vector2(at.x, at.z) - growth.MapCorner) / growth.MapSize * Vector2(worn.get_size()) # Red is bare earth.
  if worn.get_pixelv(Vector2i(spot)).r > 0.6:
   in_lane += 1
   print("IN THE LANE x %.2f y %.2f height %.2f" % [at.x, -at.z, at.y])
 print("PLANTS %d, floating %d, at an edge %d, in the lane %d" % [places.size(), floating, at_edge, in_lane])
 check(floating == 0, "every plant stands on the ground")
 check(at_edge == 0, "none hides an edge")
 check(in_lane == 0, "none stands in the lane")

 # The new foreground trees and shrub groups use separate meshes from VillageGrowth.
 var landscape := art.get_node("OpenHall/VillageLandscape")
 # Headless MultiMesh readback loses transforms. Exercise a full terrace cell explicitly.
 var sample := MultiMeshInstance3D.new()
 var bounds := AABB(Vector3.ZERO, Vector3(12, 9, 12))
 preload("res://Assets/Props/VillageArt/BankGrass.gd").finish_bed(sample, bounds, growth.ThinTo)
 var meadow := landscape.find_children("*","MultiMeshInstance3D",true,false)
 var covered: bool = not meadow.is_empty() and sample.visibility_range_end >= growth.ThinTo + bounds.size.length() * .5
 for bed in meadow:
  if bed.visibility_range_end < growth.ThinTo: covered = false
 check(covered, "meadow patches remain visible until their nearest blades fade")
 sample.free()
 var anchors: PackedVector3Array = landscape.trunks + landscape.scrub
 check(landscape.stands > 0 and landscape.trunks.size() > 0 and landscape.scrub.size() > 0, "cliffs, spruce and scrub load by default")
 var problems := PackedVector3Array()
 for root_at in anchors:
  var hit := floor_under(root_at)
  var pixel := Vector2i((Vector2(root_at.x,root_at.z) - growth.MapCorner) / growth.MapSize * Vector2(worn.get_size()))
  if hit.is_empty() or absf(hit.position.y-root_at.y) > 0.08 or worn.get_pixelv(pixel).r > 0.6:
   problems.append(root_at)
 check(problems.is_empty(), "all %d spruce and shrub anchors stand on ground outside the lane, misplaced %s" % [anchors.size(), problems])

 # The coastal beds only reuse points inspected above, including their exact heights.
 var sites := {}
 for at in places: sites[at] = true
 var banks := growth.get_node("../BankGrass")
 var present := true
 var misplaced := 0
 var instances := 0
 for kind in ["BentGrass", "SeedHeads", "Lupins", "SeaDock"]:
  var bed := banks.get_node_or_null(kind) as MultiMeshInstance3D
  if not bed or not bed.multimesh or not bed.multimesh.mesh or bed.multimesh.instance_count == 0:
   present = false
   continue
  if kind != "Lupins" and (not bed.get_script() or bed.get_script().resource_path != "res://addons/simplegrasstextured/grass.gd"):
   present = false
  instances += bed.multimesh.instance_count
  if not bed.transform.is_equal_approx(Transform3D.IDENTITY): misplaced += 1
  if DisplayServer.get_name() != "headless":
   for i in bed.multimesh.instance_count:
    if not sites.has(bed.multimesh.get_instance_transform(i).origin): misplaced += 1
 for p in banks.roots:
  if not sites.has(banks.transform * p): misplaced += 1
 check(present, "the wharf banks have windblown grass, seed heads, lupins and dock leaves")
 check(growth.ThinFrom >= 30. and growth.ThinTo >= 50. and not banks.get_node("BentGrass").optimization_by_distance, "grass holds its size through the foreground and middle distance")
 check(instances == banks.roots.size() and misplaced == 0, "all %d extra bank plants use checked ground sites (%d misplaced)" % [instances, misplaced])

func run() -> void:
 var kept := SHARED.map(func(path): return load(path)) # Held, or Godot would load a new one to compare with.
 var before := SHARED.map(look_of)
 routing = false
 area = "Art"
 level = load(VILLAGE).instantiate()
 root.add_child(level)
 art = level.get_node("Ground")
 player = level.get_node("Player")
 tongue = player.get_node("TongueGrapple")
 camera = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 reticle = player.get_node("TongueAimHUD/Center/Reticle")
 mouth = player.get_node("VisualRoot/MouthAttachment/TongueOrigin")
 await settle(on(-22.6, 2.6, 4.04))
 var land: Node3D = art.get_node("Land")
 check(player.is_on_floor() and absf(player.global_position.y - 4.0) < 0.1, "he stands on the grass by the red house")
 player.get_node("CameraPivot").rotation = Vector3.ZERO # W runs north.
 await run_along([Vector3(-25.5, -0.4, 4), Vector3(-26.8, -3, 4), Vector3(-30.5, -11.6, 0.06)], "down the lane and the slope")
 await run_along([Vector3(-26.8, -3, 4), Vector3(-25.5, -0.4, 4), Vector3(-30, -0.9, 4)], "and back up, onto the branch")
 await ground_checks(land)
 await cover_checks(land)
 plant_checks(land.get_node("Growth"))
 var nature := land.get_node("Trees")
 check(nature.has_node("StageBank") and nature.has_node("NeedleGate"), "the wharf bank and sea arch are in the village")
 check(nature.find_children("*", "CollisionObject3D", true, false).is_empty(), "the scenery leaves the route collision alone")
 var pieces := nature.find_children("*", "MeshInstance3D", true, false)
 check(not pieces.is_empty() and pieces.all(func(piece): return piece.mesh != null and piece.get_active_material(0) is ShaderMaterial), "coastal meshes load with their materials")
 # The step from the slope beside it: a jump and a pull up over the lip.
 await settle(on(-28.9, -7.2, 1.95))
 await jump_to(on(-29.1, -6.9), on(-31.0, -4.6, 4), "from the slope he jumps up over the lip of the step", 2.5)
 # The whole four metres from the shore: a side somersault, and he catches the lip.
 await settle(on(-21.6, -2.0, 0))
 check(player.is_on_floor() and absf(player.global_position.y) < 0.1, "he stands on the shore under the step")
 for frame in 22:
  stick(Vector2(0.45, 0.89))
  await frames()
 for frame in 5:
  stick(Vector2(-0.45, -0.89))
  await frames()
 press("jump")
 var hung := false
 for frame in 120:
  stick(Vector2(-0.45, -0.89))
  await frames()
  if int(player.get("GameplayState")) == HANG:
   hung = true
   break
 check(hung, "a side somersault from the shore catches the lip")
 if hung:
  var hands := player.global_position
  print("HANGS at ", hands)
  tap_event("move_forward")
  await frames(60)
 release_all()
 check(player.is_on_floor() and absf(player.global_position.y - 4.0) < 0.1, "and he climbs up onto the grass")
 # The houses and props laid over the greybox.
 await settle(on(-28.6, -8.6, 0.06))
 await run_along([Vector3(-22, -11.5, 0.06), Vector3(-12, -19, 0.06), Vector3(-7, -23, 0.06)], "down the wharf between the gear")
 for spot in [["the red house", -29.5, 4.5, 12.5, 16.5], ["the blue house", -1.5, 12.6, 8.0, 12.5], ["the store", 21.0, -6.5, 5.0, 10.0]]:
  var roof := floor_under(on(spot[1], spot[2], 30), 0.0, 40.0)
  check(not roof.is_empty() and roof.position.y > spot[3] and roof.position.y < spot[4], "%s has a roof to stand on" % spot[0])
 var old: CSGShape3D = level.get_node("Houses/Red/Roof")
 check(not old.is_visible_in_tree() and not old.use_collision, "its grey block is gone")
 var pot := floor_under(level.get_node("Dressing/Pot1").global_position, 3.0, 4.0)
 check(not pot.is_empty() and pot.position.y > 0.8, "a lobster pot is solid")
 # The look.
 var worn := []
 for m in player.find_children("*", "MeshInstance3D", true, false):
  if m.material_overlay: worn.append(m.material_overlay.resource_path.get_file())
 check(worn.size() > 0 and worn.all(func(n): return n == "CornerRim.tres"), "he wears the rim light, not the ink edge")
 var ground: MeshInstance3D = land.get_node("Ground").find_children("*", "MeshInstance3D", true, false)[0]
 var grass: MultiMeshInstance3D = land.get_node("Growth").find_children("*", "MultiMeshInstance3D", true, false)[0]
 var calmer := [ground.get_active_material(0), grass.material_override]
 check(not art.IsNatural and calmer[0] != null and calmer[1] != null, "the calmer colours come first")
 await press_c()
 check(art.IsNatural and ground.get_active_material(0) != calmer[0] and grass.material_override != calmer[1], "C puts on the natural colours")
 await press_c()
 check(not art.IsNatural and [ground.get_active_material(0), grass.material_override] == calmer, "C puts the calmer ones back")
 var wall := level.get_node("Lighthouse/Wall") as CSGPolygon3D
 var bank := land.get_node("Trees/StageBank").find_children("Rock_*","MeshInstance3D",false,false)
 var paint := wall.material_override as ShaderMaterial
 check(paint and paint.shader.resource_path.ends_with("Lightstation.gdshader") and not bank.is_empty() and bank.all(func(rock): return not rock.visible), "the lighthouse is painted and the old wharf rocks stay behind the new wall")
 var preview := art.get_node("RidgePreview")
 preview._toggle()
 check(wall.material_override != paint and bank.all(func(rock): return rock.visible), "O restores the original tower and wharf bank")
 for i in SHARED.size(): check(look_of(SHARED[i]) == before[i] and kept[i], "unchanged: " + SHARED[i].get_file())
 release_all()
 if checks != EXPECTED: failures.append("%d checks ran, not %d" % [checks, EXPECTED])
 level.free()
 print("VILLAGE ART RESULT: ", "PASSED" if failures.is_empty() else "FAILED", " checks=", checks, " failures=", failures)
 quit(1 if failures else 0)
