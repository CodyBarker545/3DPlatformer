extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var level: Node3D
var player: CharacterBody3D
var front: CharacterBody3D
var edge: CharacterBody3D
var outside: CharacterBody3D
var covered: CharacterBody3D
var wall_enemy: CharacterBody3D
var front_start := Vector3.ZERO
var outside_start := Vector3.ZERO
var covered_start := Vector3.ZERO
var tick := 0
var failures := 0
var flash_seen := false
var death_seen := false
var death_shrink_seen := false
var front_hits := 0
var edge_hits := 0
var rendered := false
func check(ok: bool, message: String):
 print("ENEMY CHECK: ","PASS " if ok else "FAIL ",message)
 if not ok:
  failures+=1
  push_error(message)
func drive_input():
 for action in ["move_forward","move_backward","move_left","move_right","jump","crouch","attack"]:
  if Input.is_action_pressed(action): Input.action_release(action)
func click():
 for pressed in [true,false]:
  var event=InputEventMouseButton.new()
  event.button_index=MOUSE_BUTTON_LEFT
  event.pressed=pressed
  Input.parse_input_event(event)
 Input.flush_buffered_events()
func _ready():
 process_physics_priority=100
 rendered=DisplayServer.get_name()!="headless"
 if rendered:
  get_window().unfocusable=true
  get_window().mouse_passthrough=true
 level=load("res://Scenes/Levels/test_level.tscn").instantiate()
 add_child(level)
 player=level.get_node("Player")
 player.global_position=level.get_node("CombatBay/Start").global_position
 player.velocity=Vector3.ZERO
 player.get_node("VisualRoot").rotation.y=PI
 front=level.get_node("CombatBay/TestEnemyFront")
 edge=level.get_node("CombatBay/TestEnemyEdge")
 outside=level.get_node("CombatBay/TestEnemyOutside")
 covered=level.get_node("CombatBay/TestEnemyCovered")
 front_start=front.global_position
 outside_start=outside.global_position
 covered_start=covered.global_position
 var driver=InputDriver.new()
 driver.harness=self
 driver.process_physics_priority=-100
 add_child(driver)
func capture(label: String):
 if not rendered: return
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/TestEnemy_"+label+".png")
func _physics_process(_delta):
 tick+=1
 if is_instance_valid(front):
  front_hits=maxi(front_hits,front.get("HitsReceived"))
  flash_seen=flash_seen or front.get("IsFlashing")
  death_seen=death_seen or front.get("IsDying")
  death_shrink_seen=death_shrink_seen or (front.get("IsDying") and front.get_node("Mesh").scale.x<0.8)
 if is_instance_valid(edge): edge_hits=maxi(edge_hits,edge.get("HitsReceived"))
 match tick:
  20:
   for enemy in [front,edge,outside,covered]:
    check(enemy.is_on_floor() and enemy.global_position.y>-0.05,"enemy rests on valid ground: "+str(enemy.name))
    check(enemy.get("Health")==3,"initial 3 HP: "+str(enemy.name))
   check(is_equal_approx(front.get_node("Collision").shape.height,player.get_node("CollisionShape3D").shape.height),"capsule matches player collision height")
   check(outside.get_node("Mesh").material_override.albedo_color.r>0.9,"visible red material")
   print("ENEMY START GEOMETRY: player=",player.global_position," forward=",player.get_node("VisualRoot").global_basis.z)
   capture("Before")
  30,120,210:
   click()
  40:
   capture("Hit")
  90:
   print("ENEMY FIRST HIT: front=",front.get("Health")," edge=",edge.get("Health")," outside=",outside.get("Health")," covered=",covered.get("Health"))
   check(front.get("Health")==2 and front_hits==1,"one Antenna Blast removes one HP with exactly one damage event")
   check(edge.get("Health")==2 and edge_hits==1,"edge capsule volume receives one hit")
   check(flash_seen,"hit briefly flashes white")
   check(front.global_position.z<front_start.z-0.05 and front.global_position.distance_to(front_start)<0.5,"small knockback moves away from incoming pulse")
   check(Vector2(front.velocity.x,front.velocity.z).length()<0.01,"knockback settles without autonomous movement")
   check(front.is_on_floor() and front.global_position.y>-0.05,"knockback preserves ground collision")
   check(outside.get("Health")==3,"outside-cone enemy remains unharmed")
   check(covered.get("Health")==3,"cover wall blocks enemy damage")
  180:
   check(front.get("Health")==1 and front_hits==2,"second successful hit leaves one HP")
   check(edge.get("Health")==1 and edge_hits==2,"second edge hit is independent")
  280:
   check(front_hits==3 and edge_hits==3,"three shots deliver exactly three events per enemy")
   check(death_seen and death_shrink_seen,"zero HP plays temporary death reaction")
   check(not is_instance_valid(front) and not is_instance_valid(edge),"enemy removed after third successful hit")
   check(is_instance_valid(outside) and is_instance_valid(covered) and outside.get("Health")==3 and covered.get("Health")==3,"outside and wall-protected enemies survive all three shots")
   check(is_instance_valid(outside) and is_instance_valid(covered) and outside.global_position.distance_to(outside_start)<0.05 and covered.global_position.distance_to(covered_start)<0.05,"unhit enemies remain stationary")
   check(player.get_node("AntennaAttack").get("BlastCount")==3,"existing input creates one blast per click")
   capture("After")
   wall_enemy=load("res://Scenes/Enemies/TestEnemy.tscn").instantiate()
   wall_enemy.position=Vector3(6,0.02,2)
   add_child(wall_enemy)
   var wall=StaticBody3D.new()
   wall.position=Vector3(6,1,2.7)
   var collision=CollisionShape3D.new()
   var box=BoxShape3D.new()
   box.size=Vector3(2,2,0.2)
   collision.shape=box
   wall.add_child(collision)
   add_child(wall)
  285:
   level.get_node("CombatBay/EnemyTestCover").queue_free()
  290:
   click()
  335:
   check(is_instance_valid(covered) and covered.get("Health")==2 and covered.get("HitsReceived")==1,"covered target is hittable once solid cover is removed")
  305:
   var pulse=load("res://Scenes/Effects/DreamPulseBlast.tscn").instantiate()
   add_child(pulse)
   pulse.Launch(Transform3D(Basis(Vector3.UP,PI),Vector3(6,1,0)),null,null,null,player)
  355:
   check(wall_enemy.get("Health")==2 and wall_enemy.get("HitsReceived")==1,"wall collision test uses existing hitbox damage")
   check(wall_enemy.global_position.z>2.02 and wall_enemy.global_position.z<2.23,"knockback stops at solid wall")
   check(wall_enemy.is_on_floor() and wall_enemy.global_position.y>-0.05,"enemy cannot fall through ground during wall knockback")
   print("TEST ENEMY RUNTIME CHECK ","PASSED" if failures==0 else "FAILED (%d)"%failures)
   var report=FileAccess.open("D:/SoftwareEng/Platformer/Temp/test_enemy_"+("render" if rendered else "headless")+"_report.json",FileAccess.WRITE)
   report.store_string(JSON.stringify({"failures":failures,"front_hits":front_hits,"edge_hits":edge_hits,"flash_seen":flash_seen,"death_seen":death_seen,"death_shrink_seen":death_shrink_seen,"wall_enemy_position":str(wall_enemy.global_position)},"  "))
   report.close()
   if rendered: await get_tree().create_timer(45).timeout
   get_tree().quit(0 if failures==0 else 1)
