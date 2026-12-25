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
# Every press is a full jump, so like a player he eases off the stick to come down on the target.
func aim_landing(target: Vector3):
 var away=Vector2(target.x-player.position.x,target.z-player.position.z)
 var fall: float=maxf(player.velocity.y*player.velocity.y+2.0*player.Gravity*(player.position.y-target.y),0.0)
 var time: float=maxf((player.velocity.y+sqrt(fall))/player.Gravity,1.0/60.0)
 movement=away.normalized()*clampf(away.length()/time/player.MoveSpeed,0.0,1.0)
func jump_to(start: Vector3,target: Vector3,label: String, hold_frames := 2):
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
  aim_landing(target)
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

func wait_for_wall(normal: Vector3, limit: int) -> bool:
 for frame in limit:
  if player.is_on_wall() and player.get_wall_normal().dot(normal) > 0.8 and player.IsWallSliding:
   return true
  await frames(1)
 return false

func press_wall_kick() -> void:
 var space := InputEventKey.new()
 space.physical_keycode = KEY_SPACE
 space.pressed = true
 held.jump = true
 Input.parse_input_event(space)
 Input.flush_buffered_events()
 await frames(2)
 held.jump = false
 space = InputEventKey.new()
 space.physical_keycode = KEY_SPACE
 Input.parse_input_event(space)
 Input.flush_buffered_events()

func fire_grapple(target: Vector3, label: String) -> void:
 var camera: Camera3D = player.get_node("CameraPivot/SpringArm3D/Camera3D")
 var reticle: Control = player.get_node("TongueAimHUD/Center/Reticle")
 var tongue := player.get_node("TongueGrapple")
 var rest := camera.transform
 var behind := player.global_position - target
 behind.y = 0.0
 camera.global_position = player.global_position + behind.normalized() * 4.0 + Vector3.UP * 2.1
 camera.look_at(target)
 var screen_point := reticle.get_global_transform_with_canvas() * (reticle.size * 0.5)
 var ray := camera.project_local_ray_normal(screen_point)
 camera.rotate_object_local(Vector3.RIGHT, -atan2(ray.y, -ray.z))
 var aim: Vector3 = tongue.GetAimPoint(camera)
 check(aim.distance_to(target) < 0.3, label + " has a clear shot through the reticle")
 tongue.FireAtReticle(aim, camera)
 camera.transform = rest

func climb_grapple_lip(target: Vector3, deck_height: float, label: String) -> bool:
 clear()
 fire_grapple(target, label)
 for frame in 85:
  if player.get("GameplayState") == 5:
   break
  await frames(1)
 var caught: bool = player.get("GameplayState") == 5
 check(caught, label + " pulls the frog into a ledge hang")
 if not caught:
  return false
 var climb := InputEventAction.new()
 climb.action = &"move_forward"
 climb.pressed = true
 Input.parse_input_event(climb)
 Input.flush_buffered_events()
 await frames(32)
 check(player.is_on_floor() and absf(player.position.y - deck_height) < 0.1,
  label + " climbs onto the next deck")
 return player.is_on_floor()

func grapple_works() -> void:
 var works := level.get_node("GrappleWorks")
 player.set_process(false)
 player.get_node("TongueAimHUD").show()
 await settle(Vector3(26,3.05,-13))
 await walk_to(Vector3(36.4,3.025,-12),"Grapple Works connects to the existing middle terrace")
 check(level.get("ActiveCheckpoint") == "SluiceCrossing", "the Sluice checkpoint registers on approach")
 await walk_to(Vector3(38.2,3,-12),"the Sluice has room to aim at its lip")
 movement = Vector2.RIGHT
 for frame in 90:
  if player.position.x < 37:
   break
  await frames(1)
 clear()
 await frames(15)
 check(player.is_on_floor() and player.position.distance_to(Vector3(36.4,3.025,-12)) < 0.5,
  "missing the first gap resets at the Sluice checkpoint")
 await walk_to(Vector3(38.2,3,-12),"the gap is easy to retry from its checkpoint")
 if not await climb_grapple_lip(Vector3(48.03,4.24,-12),4.6,"Sluice Crossing"):
  return
 await walk_to(Vector3(52.7,4.625,-12),"the Sluice lands beside the next checkpoint")
 check(level.get("ActiveCheckpoint") == "KickChimney", "the chimney checkpoint registers")
 await walk_to(Vector3(52.65,4.6,-20.6),"the chimney floor is reachable from the Sluice")

 held.jump = true
 Input.action_press("jump")
 await frames(7)
 movement = Vector2.RIGHT
 await frames(10)
 held.jump = false
 Input.action_release("jump")
 var first_wall := await wait_for_wall(Vector3.LEFT, 24)
 check(first_wall, "the right chimney wall catches a running jump")
 if not first_wall:
  return
 await press_wall_kick()
 check(player.velocity.x < -8 and player.velocity.y > 11, "the first chimney kick starts up and across")
 movement = Vector2.LEFT
 var second_wall := await wait_for_wall(Vector3.RIGHT, 40)
 check(second_wall, "the first wall kick reaches the opposite wall while still high")
 if not second_wall:
  return
 await press_wall_kick()
 movement = Vector2.RIGHT
 for frame in 75:
  if player.position.x > 57.5:
   movement = Vector2.ZERO
  if player.is_on_floor():
   break
  await frames(1)
 check(player.is_on_floor() and absf(player.position.y - 11.05) < 0.06 and player.position.x > 55,
  "the second wall kick clears the top and lands on the upper deck")
 await walk_to(Vector3(57.5,11.05,-20.6),"the chimney reward is reachable from the landing")
 check(works.get_node("Rewards/ChimneyMote").IsCollected, "the chimney mote is collectible")
 await walk_to(Vector3(59.1,11.075,-20.6),"the upper deck connects to the shuttle checkpoint")
 check(level.get("ActiveCheckpoint") == "ShuttleRelay", "the shuttle checkpoint registers")

 await walk_to(Vector3(61,11.05,-21),"the shuttle has a clear aiming platform")
 var shuttle: AnimatableBody3D = works.get_node("MovingRelay/TongueShuttle")
 var tongue := player.get_node("TongueGrapple")
 var old_z := shuttle.global_position.z
 # The shuttle pauses at each end, so watch a whole cycle instead of sampling one moment.
 var cycle := int(ceil(2.0 * (shuttle.get("OneWaySeconds") + shuttle.get("DockPauseSeconds")) * 60.0))
 var moved := false
 for frame in cycle:
  if absf(old_z - shuttle.global_position.z) > 0.15:
   moved = true
   break
  await frames(1)
 check(moved, "the relay grapple target moves laterally")
 for frame in cycle:
  if shuttle.global_position.z < -20.9:
   break
  await frames(1)
 var target := shuttle.to_global(Vector3(-0.43,-0.87,-0.45))
 fire_grapple(target, "Shuttle Relay")
 var relay_wall := await wait_for_wall(Vector3.LEFT, 75)
 check(relay_wall and tongue.IsAttached, "the tongue pulls into kick contact on the shuttle")
 if not relay_wall:
  return
 movement = Vector2.UP
 await press_wall_kick()
 check(not tongue.IsAttached and player.velocity.y > 11, "the shuttle wall kick releases the tongue")
 for frame in 85:
  if player.position.z < -25.2:
   movement = Vector2.ZERO
  if player.is_on_floor():
   break
  await frames(1)
 check(player.is_on_floor() and absf(player.position.y - 13.85) < 0.07,
  "steering left from the shuttle kick lands on the relay perch")
 clear()
 await frames(12)
 await walk_to(Vector3(66.65,13.85,-25.9),"the relay reward is reachable on the perch")
 check(works.get_node("Rewards/RelayMote").IsCollected, "the relay mote is collectible")
 await walk_to(Vector3(66.5,13.85,-27.1),"the relay perch gives a stable aim at the Overlook")
 if not await climb_grapple_lip(Vector3(66.5,15.09,-36.47),15.45,"Overlook"):
  return
 await walk_to(Vector3(67.4,15.475,-39.2),"the last grapple reaches the Overlook checkpoint")
 check(level.get("ActiveCheckpoint") == "Overlook", "the Overlook checkpoint registers")
 var collected: int = level.get("CollectedMarkers")
 await walk_to(Vector3(65.2,15.45,-39.4),"the Overlook reward is reachable")
 check(level.get("CollectedMarkers") > collected, "the Overlook reward updates the shared counter")
 await walk_to(Vector3(61.7,15.45,-41),"the Overlook joins the downhill ramp")
 await walk_to(Vector3(27.5,6.1,-41),"the ramp descends to the return turn")
 await walk_to(Vector3(27.5,6.1,-16.9),"the return walkway reconnects above the middle terrace")
 movement = Vector2.DOWN
 await frames(18)
 clear()
 await frames(35)
 check(player.is_on_floor() and absf(player.position.y - 3) < 0.06,
  "dropping from the return walkway rejoins the original terrace")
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
 view.position=Vector3(88, 53, 5)
 view.look_at(Vector3(49, 5, -25), Vector3.UP)
 view.size=61
 level.get_node("HUD").hide()
 await RenderingServer.frame_post_draw
 get_viewport().get_texture().get_image().save_png("D:/SoftwareEng/Platformer/Temp/GrappleWorks_Overview.png")
 level.get_node("HUD").show()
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
 check(level.get("TotalMarkers")==15,"fifteen optional exploration markers registered (3 in the Tongue Gauntlet)")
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
 await jump_to(Vector3(-14.2,3.05,-22),Vector3(-20,3.6,-22),"ordinary jump: 3 m gap and +0.6 rise", 4)
 await jump_to(Vector3(-4,6.05,1.8),Vector3(-4,6.8,-.5),"precision lookout rise 1")
 await jump_to(Vector3(-4,6.85,-1.2),Vector3(-4,7.6,-3.5),"precision lookout rise 2")
 await jump_to(Vector3(-4,7.65,-4.2),Vector3(-4,8.4,-6.5),"precision lookout rise 3")
 await jump_to(Vector3(5,3.05,-26.7),Vector3(5,4,-30),"upper spur 1.8 m gap and +1 m rise", 8)
 await jump_to(Vector3(5.7,4.05,-30),Vector3(9,4.7,-30),"upper spur small offset landing")
 await wall_jump()
 await jump_to(Vector3(12.5,7.35,-30),Vector3(16,6,-30),"advanced drop to first safe pad", 2)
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
 await grapple_works()
 print("MOVEMENT PLAYGROUND VALIDATION ","PASSED" if failures.is_empty() else "FAILED", " checks=",checks)
 var file=FileAccess.open("D:/SoftwareEng/Platformer/Temp/playground_"+("render" if rendered else "headless")+"_report.json",FileAccess.WRITE)
 file.store_string(JSON.stringify({"checks":checks,"failures":failures,"markers":level.get("TotalMarkers"),"collected":level.get("CollectedMarkers")},"  "))
 file.close()
 if rendered: await get_tree().create_timer(40).timeout
 get_tree().quit(0 if failures.is_empty() else 1)
