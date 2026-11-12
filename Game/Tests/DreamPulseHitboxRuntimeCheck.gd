extends Node3D
var failures := 0
var targets := {}
var blast: Node3D
var muzzle: Marker3D
var shooter: Node3D
var timer := 0
var first_hit_frame := -1
var samples := 0
var debug_checked := false
func check(ok: bool, text: String):
 print("HITBOX CHECK: ","PASS " if ok else "FAIL ",text)
 if not ok:
  failures+=1
  push_error(text)
func target(label: String, position_value: Vector3, shape_resource: Shape3D):
 var dummy=load("res://Scenes/Combat/DreamPulseTestTarget.tscn").instantiate()
 dummy.name=label
 dummy.position=position_value
 dummy.get_node("Shape").shape=shape_resource
 add_child(dummy)
 targets[label]=dummy
 return dummy
func sphere(radius: float):
 var resource=SphereShape3D.new()
 resource.radius=radius
 return resource
func _ready():
 process_physics_priority=100
 muzzle=Marker3D.new()
 muzzle.position=Vector3(0,1,0)
 add_child(muzzle)
 shooter=Node3D.new()
 add_child(shooter)
 target("front",Vector3(0,1,-2),sphere(0.2))
 target("second",Vector3(-0.5,1,-3),sphere(0.2))
 target("behind",Vector3(0,1,1),sphere(0.3))
 target("outside_angle",Vector3(2.5,1,-3),sphere(0.15))
 target("beyond_range",Vector3(0,1,-5.5),sphere(0.2))
 target("volume_edge",Vector3(1.6,1,-3),sphere(0.3)) # Centre outside 25-degree cone.
 var box=BoxShape3D.new()
 box.size=Vector3(0.8,0.8,0.8)
 var box_dummy=target("box",Vector3(-1.6,1,-3),box)
 box_dummy.rotation.y=0.4
 var capsule=CapsuleShape3D.new()
 capsule.radius=0.25
 capsule.height=1.5
 target("capsule",Vector3(-0.3,1,-4),capsule)
 target("occluded",Vector3(1,1,-4),sphere(0.2))
 var wall=StaticBody3D.new()
 wall.position=Vector3(0.5,1,-2)
 var wall_shape=CollisionShape3D.new()
 var wall_box=BoxShape3D.new()
 wall_box.size=Vector3(0.25,2,0.3)
 wall_shape.shape=wall_box
 wall.add_child(wall_shape)
 add_child(wall)
 var self_target=target("self",Vector3(0,1,-1),sphere(0.2))
 self_target.reparent(shooter,true)
 # Duplicate collider on one health owner must still count once.
 var extra=CollisionShape3D.new()
 extra.shape=sphere(0.25)
 targets.front.add_child(extra)
 var light=DirectionalLight3D.new()
 light.rotation_degrees=Vector3(-45,-30,0)
 add_child(light)
 var camera=Camera3D.new()
 camera.position=Vector3(7,5,6)
 add_child(camera)
 camera.look_at(Vector3(0,1,-2))
func launch():
 blast=load("res://Scenes/Effects/DreamPulseBlast.tscn").instantiate()
 blast.set("SparkCount",0)
 blast.get_node("Hitbox").set("DebugDraw",true)
 add_child(blast)
 blast.Launch(muzzle.global_transform,muzzle,null,null,shooter)
func _physics_process(_delta):
 timer+=1
 if timer==5: launch()
 if is_instance_valid(blast):
  if samples==0:
   check(absf(blast.get("CurrentReach")-5*maxf(0.015,1-pow(1-clampf(blast.get("Age")/0.25,0,1),2)))<0.0001,"damage range uses visual expansion clock")
  samples+=1
  if blast.get_node("Hitbox").get_child_count()>0: debug_checked=true
 if targets.front.get("HitsReceived")>0 and first_hit_frame<0: first_hit_frame=timer
 if timer==7:
  check(targets.front.get("HitsReceived")==0,"distant target is not damaged before expansion reaches its volume")
 if timer==35:
  for key in ["front","second","volume_edge","box","capsule"]:
   check(targets[key].get("HitsReceived")==1,"one hit on "+key+" including representative collision volume")
   check(targets[key].get("Health")==75,"configured damage applied to "+key)
  for key in ["behind","outside_angle","beyond_range","occluded","self"]:
   check(targets[key].get("HitsReceived")==0,"reject "+key)
  check(first_hit_frame>7 and first_hit_frame<25,"damage begins when expanding wave arrives")
  check(debug_checked,"optional debug cone renders actual query shape")
  # Enter during fade: visual remains, but damage expansion has ended.
  targets.beyond_range.position=Vector3(0,1,-2)
 if timer==42:
  check(targets.beyond_range.get("HitsReceived")==0,"fade-only tail does not damage a new entrant")
 if timer==55:
  check(not is_instance_valid(blast),"attack and query component clean up")
  targets.beyond_range.position=Vector3(0,1,-5.5)
  launch()
 if timer==67:
  capture_debug()
 if timer==85:
  for key in ["front","second","volume_edge","box","capsule"]:
   check(targets[key].get("HitsReceived")==2,"separate shot can damage "+key+" again")
  check(targets.occluded.get("HitsReceived")==0,"wall blocks both shots")
  print("DREAM PULSE HITBOX RUNTIME CHECK ","PASSED" if failures==0 else "FAILED (%d)"%failures)
  var file=FileAccess.open("D:/SoftwareEng/Platformer/Temp/hitbox_runtime_report.json",FileAccess.WRITE)
  file.store_string(JSON.stringify({"failures":failures,"first_hit_frame":first_hit_frame,"samples":samples,"debug_checked":debug_checked},"  "))
  file.close()
  if DisplayServer.get_name()!="headless":
   await get_tree().create_timer(45).timeout
  get_tree().quit(0 if failures==0 else 1)

func capture_debug():
 if DisplayServer.get_name()=="headless": return
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/DreamPulseHitbox_debug.png")
