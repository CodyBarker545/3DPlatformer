extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var level: Node3D
var player: CharacterBody3D
var failures: Array[String]=[]
var checks := 0
var movement := Vector2.ZERO
var held := {"jump":false,"crouch":false}
var rendered := false
func drive_input():
 for pair in [["move_right",maxf(movement.x,0)],["move_left",maxf(-movement.x,0)],["move_backward",maxf(movement.y,0)],["move_forward",maxf(-movement.y,0)]]:
  if pair[1]>0: Input.action_press(pair[0],pair[1])
  elif Input.is_action_pressed(pair[0]): Input.action_release(pair[0])
 for action in held:
  if held[action] and not Input.is_action_pressed(action): Input.action_press(action)
  elif not held[action] and Input.is_action_pressed(action): Input.action_release(action)
func frames(count: int):
 for i in count: await get_tree().physics_frame
func clear():
 movement=Vector2.ZERO
 for action in held: held[action]=false
 for action in ["move_right","move_left","move_forward","move_backward","jump","crouch"]: Input.action_release(action)
func check(ok: bool,label: String):
 checks+=1
 print("PLAYGROUND CHECK: ","PASS " if ok else "FAIL ",label," position=",player.position)
 if not ok:
  failures.append(label)
  push_error(label)
func settle(position_value: Vector3):
 clear()
 player.position=position_value
 player.velocity=Vector3.ZERO
 player.get_node("CameraPivot/SpringArm3D").rotation_degrees=Vector3(-15,0,0)
 await frames(20)
func steer(target: Vector3):
 var delta=Vector2(target.x-player.position.x,target.z-player.position.z)
 movement=delta.normalized() if delta.length()>0.15 else Vector2.ZERO
func walk_to(target: Vector3,label: String,limit := 650):
 clear()
 for i in limit:
  if Vector2(target.x-player.position.x,target.z-player.position.z).length()<0.3: break
  steer(target)
  await frames(1)
 clear()
 await frames(18)
 check(player.position.distance_to(target)<1.2,label)
func jump_to(start: Vector3,target: Vector3,label: String, hold_frames := 2, brake_distance := 0.7):
 await settle(start)
 var delta=Vector3(target.x-start.x,0,target.z-start.z).normalized()
 player.velocity=delta*8.5
 movement=Vector2(delta.x,delta.z)
 held.jump=true
 Input.action_press("jump")
 await frames(hold_frames)
 held.jump=false
 Input.action_release("jump")
 var left_ground := false
 var landed := false
 for i in 100:
  var distance=Vector2(target.x-player.position.x,target.z-player.position.z).length()
  if distance<brake_distance: movement=Vector2.ZERO
  elif movement!=Vector2.ZERO: steer(target)
  await frames(1)
  left_ground=left_ground or not player.is_on_floor()
  if left_ground and i>10 and player.is_on_floor():
   landed=absf(player.position.y-target.y)<0.16 and Vector2(target.x-player.position.x,target.z-player.position.z).length()<1.8
   break
 clear()
 check(landed,label)
func long_jump(x: float,top: float,label: String):
 await settle(Vector3(x,-0.75,16))
 movement=Vector2(0,1)
 for i in 150:
  if player.position.z>=21.6: break
  await frames(1)
 check(Vector2(player.velocity.x,player.velocity.z).length()>8.3,label+" run-up reaches speed")
 held.crouch=true
 held.jump=true
 Input.action_press("crouch")
 Input.action_press("jump")
 await frames(2)
 check(player.get("GameplayState")==3,label+" uses existing long-jump state")
 held.jump=false
 held.crouch=false
 Input.action_release("jump")
 Input.action_release("crouch")
 var landed := false
 for i in 100:
  await frames(1)
  if i>10 and player.is_on_floor():
   landed=absf(player.position.y-top)<0.15 and player.position.z>27.5
   break
 clear()
 check(landed,label+" reaches landing deck")
func wall_jump():
 await settle(Vector3(9,4.75,-30))
 held.jump=true
 Input.action_press("jump")
 await frames(16)
 movement=Vector2.RIGHT
 held.jump=false
 Input.action_release("jump")
 for i in 20:
  await frames(1)
  if player.is_on_wall(): break
 check(player.is_on_wall(),"upper spur plinth has a wall-jump contact")
 held.jump=true
 Input.action_press("jump")
 await frames(2)
 check(player.velocity.x < -5.5 and player.velocity.y > 8.0,"upper spur wall jump kicks away from the plinth")
 var landed := false
 for i in 100:
  await frames(1)
  if player.position.x>11.3: movement=Vector2.ZERO
  if player.is_on_floor():
   landed=player.position.y>7.1 and player.position.x>10.1
   break
 clear()
 check(landed,"optional wall-jump plinth is physically reachable")
 if landed: await walk_to(Vector3(12,7.3,-30),"wall-jump reward platform has standing room")
func overview():
 if not rendered: return
 var view=Camera3D.new()
 view.projection=Camera3D.PROJECTION_ORTHOGONAL
 view.size=80
 add_child(view)
 view.position=Vector3(65,64,66)
 view.look_at(Vector3(0,1,-2))
 view.current=true
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/MovementPlayground_Overview.png")
 view.position=Vector3(0,80,-1)
 view.look_at(Vector3(0,0,-1),Vector3.FORWARD)
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/MovementPlayground_Map.png")
 player.get_node("CameraPivot/SpringArm3D/Camera3D").current=true
 view.queue_free()
func _ready():
 rendered=DisplayServer.get_name()!="headless"
 if rendered:
  get_window().unfocusable=true
  get_window().mouse_passthrough=true
 level=load("res://Scenes/Levels/test_level.tscn").instantiate()
 add_child(level)
 player=level.get_node("Player")
 player.get_node("CameraPivot/SpringArm3D").set_process_unhandled_input(false)
 Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
 var driver=InputDriver.new()
 driver.harness=self
 driver.process_physics_priority=-100
 add_child(driver)
 await frames(5)
 await overview()
 await run_checks()
func run_checks():
 check(level.get("TotalMarkers")==9,"nine optional exploration markers registered")
 await settle(Vector3(0,.05,7))
 if rendered:
  await RenderingServer.frame_post_draw
  get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/MovementPlayground_Player.png")
 await walk_to(Vector3(0,3,-21),"hub to north via accessible ramp")
 await walk_to(Vector3(6,3,-21),"north garden traversal")
 await walk_to(Vector3(6,3,-14),"garden dogleg")
 await walk_to(Vector3(26,3,-15.2),"middle route has safe bypass around moving gates")
 await walk_to(Vector3(26,0,8),"outer switchback reconnects to ground route")
 await walk_to(Vector3(8,0,8),"east route returns to hub")
 await settle(Vector3(14,3.05,-13))
 await walk_to(Vector3(14,6,5),"inner switchback climbs to upper route")
 await walk_to(Vector3(18,6,5),"upper tower checkpoint")
 check(level.get("ActiveCheckpoint")=="EastTower","existing checkpoint activation reused")
 await walk_to(Vector3(-4,6,5),"narrow sky bridge reconnects across hub")
 await walk_to(Vector3(-21.5,3.6,5),"upper route west descent")
 await walk_to(Vector3(-22,3.6,-9),"upper route to ferry dock")
 await walk_to(Vector3(-17,3.6,-9),"dock to recovery ramp")
 await walk_to(Vector3(-17,-1.98,12),"courtyard recovery descent")
 await walk_to(Vector3(-14.5,-1.98,8),"courtyard ramp foot")
 await walk_to(Vector3(0,0,8),"recovery route reconnects with hub")
 await jump_to(Vector3(-7.2,3.05,-22),Vector3(-13,3,-22),"ordinary jump: first island")
 await jump_to(Vector3(-14.2,3.05,-22),Vector3(-20,3.6,-22),"ordinary jump: 3 m gap and +0.6 rise", 4, 1.2)
 await jump_to(Vector3(-4,6.05,1.8),Vector3(-4,6.8,-.5),"precision lookout rise 1")
 await jump_to(Vector3(-4,6.85,-1.2),Vector3(-4,7.6,-3.5),"precision lookout rise 2")
 await jump_to(Vector3(-4,7.65,-4.2),Vector3(-4,8.4,-6.5),"precision lookout rise 3")
 await jump_to(Vector3(5,3.05,-26.7),Vector3(5,4,-30),"upper spur 1.8 m gap and +1 m rise", 8)
 await jump_to(Vector3(5.7,4.05,-30),Vector3(9,4.7,-30),"upper spur small offset landing")
 await wall_jump()
 await jump_to(Vector3(12.5,7.35,-30),Vector3(16,6,-30),"advanced drop to first safe pad", 2, 1.6)
 await jump_to(Vector3(16.5,6.05,-30),Vector3(20,4.5,-27),"advanced diagonal air-control descent")
 await jump_to(Vector3(20.5,4.55,-27),Vector3(24,3,-23),"drop route rejoins middle height")
 await walk_to(Vector3(24,3,-14),"precision spur reconnects to middle terrace")
 await long_jump(4,-.8,"lower 6 m momentum gap")
 await long_jump(10,-.5,"advanced 6.8 m gap +0.3 rise")
 await settle(Vector3(4,-.75,30.5))
 await walk_to(Vector3(20,-.8,32.5),"south return passes advanced landing")
 await walk_to(Vector3(22,-.8,19),"lower loop return corridor")
 await walk_to(Vector3(26,-.8,18),"lower return bypasses optional climbing blocks")
 await walk_to(Vector3(26,0,12),"lower loop reconnects to east terrace")
 await settle(Vector3(-3,-1.95,30))
 await walk_to(Vector3(4,-.8,30),"missed jumps have walkable landing recovery ramp")
 var ferry: Node3D=level.get_node("WesternIslands/Shuttle")
 await settle(ferry.global_position+Vector3(0,.35,0))
 var first=ferry.global_position
 await frames(150)
 check(player.is_on_floor() and absf(player.position.y-3.6)<.15 and ferry.global_position.distance_to(first)>.2,"existing ferry carries player between docks")
 var gate=level.get_node("MovingGates/GateA")
 var gate_start=gate.position
 var gate_excursion := 0.0
 for i in 180:
  await frames(1)
  gate_excursion=maxf(gate_excursion,gate.position.distance_to(gate_start))
 check(gate_excursion>.2,"middle obstacles reuse moving-platform motion")
 var before=level.get("CollectedMarkers")
 var marker: Node3D=level.get_node("ExplorationRewards/HiddenMote")
 await settle(Vector3(-25,-1.25,8))
 await frames(4)
 check(marker.get("IsCollected") and level.get("CollectedMarkers")>before,"exploration reward collects through existing player collision")
 var count=level.get("CollectedMarkers")
 await settle(Vector3(-24,-1.85,8))
 await settle(Vector3(-25,-1.25,8))
 check(level.get("CollectedMarkers")==count,"reward does not collect twice")
 await settle(Vector3(3,3.05,-20))
 player.position.y=-7
 await frames(5)
 check(player.position.distance_to(Vector3(3,3,-20))<.25,"fall below safety floor returns to latest checkpoint")
 var reset=InputEventKey.new()
 reset.physical_keycode=KEY_R
 reset.pressed=true
 player.position=Vector3(5,3,-20)
 level._unhandled_input(reset)
 await frames(4)
 check(player.position.distance_to(Vector3(3,3,-20))<.25,"R checkpoint reset preserved")
 print("MOVEMENT PLAYGROUND VALIDATION ","PASSED" if failures.is_empty() else "FAILED", " checks=",checks)
 var file=FileAccess.open("D:/SoftwareEng/Platformer/Temp/playground_"+("render" if rendered else "headless")+"_report.json",FileAccess.WRITE)
 file.store_string(JSON.stringify({"checks":checks,"failures":failures,"markers":level.get("TotalMarkers"),"collected":level.get("CollectedMarkers")},"  "))
 file.close()
 if rendered: await get_tree().create_timer(40).timeout
 get_tree().quit(0 if failures.is_empty() else 1)
