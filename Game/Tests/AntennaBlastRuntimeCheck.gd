extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var player: CharacterBody3D
var attack: Node3D
var emitter: Marker3D
var skeleton: Skeleton3D
var tick := 0
var failures := 0
var rendered := false
var intended := {"attack":false,"move_forward":false,"move_right":false,"move_left":false,"move_backward":false,"jump":false,"crouch":false}
var shots_seen := 0
var hits := 0
var probe: Node3D
var probe_counted := false
var direction_checks := 0
var follow_error := 0.0
var direction_dot := 1.0
var samples := 0
var origin_error := 0.0
var far_probe: Node3D
var camera_original := Transform3D.IDENTITY
func check(ok: bool,message: String):
 print("ANTENNA CHECK: ","PASS " if ok else "FAIL ",message)
 if not ok:
  failures+=1
  push_error(message)
func drive_input():
 for action in intended:
  if intended[action] and not Input.is_action_pressed(action): Input.action_press(action)
  elif not intended[action] and Input.is_action_pressed(action): Input.action_release(action)
func press(held: bool):
 intended.attack=held
 var event=InputEventMouseButton.new()
 event.button_index=MOUSE_BUTTON_LEFT
 event.pressed=held
 Input.parse_input_event(event)
 Input.flush_buffered_events()
func tap():
 press(true)
 press(false)
func damage_probe(position_value: Vector3):
 var result=load("res://Scenes/Combat/DreamPulseTestTarget.tscn").instantiate()
 result.position=position_value
 add_child(result)
 return result
func _ready():
 process_physics_priority=100
 rendered=DisplayServer.get_name()!="headless"
 if rendered:
  get_window().unfocusable=true
  get_window().mouse_passthrough=true
 var floor_body=StaticBody3D.new()
 floor_body.position.y=-0.5
 var collision=CollisionShape3D.new()
 var box=BoxShape3D.new()
 box.size=Vector3(200,1,200)
 collision.shape=box
 floor_body.add_child(collision)
 var floor_mesh=MeshInstance3D.new()
 var ground=BoxMesh.new()
 ground.size=box.size
 floor_mesh.mesh=ground
 var mat=StandardMaterial3D.new()
 mat.albedo_color=Color(0.15,0.18,0.23)
 floor_mesh.material_override=mat
 floor_body.add_child(floor_mesh)
 add_child(floor_body)
 var sun=DirectionalLight3D.new()
 sun.rotation_degrees=Vector3(-45,-30,0)
 add_child(sun)
 var environment=WorldEnvironment.new()
 environment.environment=Environment.new()
 environment.environment.background_mode=Environment.BG_COLOR
 environment.environment.background_color=Color(0.1,0.12,0.16)
 environment.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 environment.environment.ambient_light_color=Color.WHITE
 environment.environment.ambient_light_energy=0.35
 add_child(environment)
 player=load("res://Scenes/Player/PlayerController.tscn").instantiate()
 player.position.y=0.01
 add_child(player)
 attack=player.get_node("AntennaAttack")
 emitter=attack.get_node("AntennaEmitter")
 skeleton=player.get_node("VisualRoot/DreamAnt/SmartRigArmature/Skeleton3D")
 skeleton.skeleton_updated.connect(sample_final_pose,CONNECT_DEFERRED)
 var driver=InputDriver.new()
 driver.harness=self
 driver.process_physics_priority=-100
 add_child(driver)
 check(player.find_child("WeaponRoot",true,false)==null,"gun model and muzzle attachment removed")
 var animations: AnimationPlayer=player.get_node("VisualRoot/DreamAnt/AnimationPlayer")
 check(not animations.has_animation("Weapon_Fire") and not animations.has_animation("Weapon_Hold_Pose"),"gun animation clips removed")
 for name_value in ["Idle","Running","Jump_Start","Jump_Rise","Falling","Landing","CrouchIdle","CrouchToStand"]:
  check(animations.has_animation(name_value),"preserved clip: "+name_value)
 var tree: AnimationTree=player.get_node("AnimationTree")
 check(tree.tree_root.has_node("Movement") and not tree.tree_root.has_node("Fire") and not tree.tree_root.has_node("Carry"),"original locomotion graph retained, gun layers removed")
 check(InputMap.has_action("attack") and not InputMap.has_action("fire_weapon"),"single attack input replaces weapon input")
func sample_final_pose():
 for pulse in get_tree().get_nodes_in_group("dream_pulse_blasts"):
  samples+=1
  follow_error=maxf(follow_error,pulse.global_position.distance_to(emitter.global_position))
  direction_dot=minf(direction_dot,(-pulse.global_basis.z).dot(player.get_node("VisualRoot").global_basis.z.normalized()))
 if attack.get("BlastCount")==shots_seen: return
 shots_seen=attack.get("BlastCount")
 var shot: Transform3D=attack.get("LastBlastTransform")
 origin_error=maxf(origin_error,shot.origin.distance_to(emitter.global_position))
 check((-shot.basis.z).dot(player.get_node("VisualRoot").global_basis.z.normalized())>0.999,"attack follows character facing rather than camera")
 var head=skeleton.global_transform*skeleton.get_bone_global_pose(skeleton.find_bone("mixamorig_HeadTop_End"))
 check(shot.origin.distance_to(head.origin)<0.2,"blast originates near antenna tips")
 if is_instance_valid(probe): probe.queue_free()
 probe=damage_probe(shot.origin-shot.basis.z*1.3)
 probe_counted=false
 if shots_seen==1: far_probe=damage_probe(shot.origin-shot.basis.z*3.5)
func capture(label: String):
 if not rendered: return
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/AntennaBlast_"+label+".png")
func _physics_process(_delta):
 tick+=1
 if is_instance_valid(probe) and not probe_counted and probe.get("HitsReceived")>0:
  check(probe.get("Health")==75 and probe.get("HitsReceived")==1,"existing damage system delivers exactly one hit per antenna blast")
  hits+=1
  probe_counted=true
 var phase=tick%75
 var cycle=floori(tick/75.0)
 if cycle<4:
  if phase==1:
   player.get_node("VisualRoot").rotation.y=cycle*PI/2
  if phase==10:
   if cycle==3: press(true)
   else: tap()
  if phase==12:
   check(attack.get("LeanWeight")>0,"temporary lean charges without interrupting locomotion")
  if phase==15 and cycle==0: tap() # Busy press discarded.
  if phase==20:
   var active=get_tree().get_nodes_in_group("dream_pulse_blasts")
   check(active.size()==1,"one brief mesh blast in direction "+str(cycle*90))
   if active.size()==1:
    var pulse: Node3D=active[0]
    check(is_equal_approx(pulse.get("Range"),attack.get("Range")) and is_equal_approx(pulse.get("Range"),2.5),"short visual and hit range share attack configuration")
    check(not pulse.get_node("Sparks").emitting and not pulse.get_node("Wisps").emitting,"solid pulse has no loose particle spray")
   direction_checks+=1
   capture("Facing"+str(cycle*90))
  if phase==22:
   player.get_node("VisualRoot").rotation.y+=PI/2
   player.get_node("CameraPivot").rotation.y-=PI/2
  if phase==28 and cycle==0: tap() # Cooldown after recovery: discarded.
  if phase==42:
   check(not attack.get("IsAttacking") and attack.get("LeanWeight")==0,"pose returns to locomotion smoothly")
   check(get_tree().get_nodes_in_group("dream_pulse_blasts").is_empty(),"brief effect cleans up")
  if phase==60:
   check(attack.get("BlastCount")==cycle+1,"holding or busy clicks never repeat or queue attacks")
   press(false)
   if cycle==0:
    check(far_probe.get("HitsReceived")==0,"short-range antenna blast cannot hit distant target")
    far_probe.queue_free()
 elif tick==305:
  player.get_node("CameraPivot").rotation.y=0
 elif tick==310:
  intended.move_forward=true
 elif tick==335:
  tap()
 elif tick==350:
  check(Vector2(player.velocity.x,player.velocity.z).length()>8.4,"running speed preserved during attack")
  capture("Running")
 elif tick==380:
  intended.move_forward=false
 elif tick==400:
  intended.jump=true
  Input.action_press("jump")
  tap()
 elif tick==401:
  check(absf(player.velocity.y-10)<0.01,"jump launch is unaffected by attack")
  intended.jump=false
  Input.action_release("jump")
 elif tick==412:
  check(not player.is_on_floor(),"attack works while airborne")
  capture("Jumping")
 elif tick==435:
  var playback: AnimationNodeStateMachinePlayback=player.get_node("AnimationTree").get("parameters/Movement/playback")
  check(playback.get_current_node()==&"Falling","falling animation continues")
 elif tick==480:
  intended.crouch=true
 elif tick==500:
  tap()
 elif tick==512:
  check(player.get("GameplayState")==1,"crouch remains active during antenna attack")
  capture("Crouching")
 elif tick==530:
  intended.crouch=false
  intended.move_forward=true
 elif tick==560:
  intended.crouch=true
  tap()
 elif tick==561:
  check(player.get("GameplayState")==2,"slide entry preserved while attacking")
 elif tick==570:
  intended.jump=true
  Input.action_press("jump")
 elif tick==571:
  check(player.get("GameplayState")==3 and absf(player.velocity.y-7)<0.01,"long-jump physics preserved")
  intended.jump=false
  Input.action_release("jump")
 elif tick==575:
  capture("LongJump")
 elif tick==600:
  intended.move_forward=false
  intended.crouch=false
 elif tick==660:
  check(shots_seen==8 and hits==8,"eight accepted attacks produce eight blasts and damage events")
  check(direction_checks==4 and direction_dot>0.999,"all four facings and character turns keep blast forward")
  check(samples>100 and follow_error<0.0001 and origin_error<0.0001,"effect and hitbox stay attached to antenna emitter")
  check(player.is_on_floor(),"character lands normally")
  print("ANTENNA BLAST RUNTIME CHECK ","PASSED" if failures==0 else "FAILED (%d)"%failures)
  var report=FileAccess.open("D:/SoftwareEng/Platformer/Temp/antenna_"+("render" if rendered else "headless")+"_report.json",FileAccess.WRITE)
  report.store_string(JSON.stringify({"failures":failures,"blasts":shots_seen,"hits":hits,"facings":direction_checks,"direction_dot":direction_dot,"follow_error":follow_error,"origin_error":origin_error},"  "))
  report.close()
  if rendered: await get_tree().create_timer(45).timeout
  get_tree().quit(0 if failures==0 else 1)
