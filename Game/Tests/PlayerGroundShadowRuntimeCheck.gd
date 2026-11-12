extends Node3D
class InputDriver extends Node:
 var harness: Node
 func _physics_process(_delta): harness.drive_input()
var player: CharacterBody3D
var shadow: Node3D
var projector: Decal
var moving: AnimatableBody3D
var camera: Camera3D
var tick := 0
var failures := 0
var rendered := false
var jump_held := false
var pixel_difference := 0.0
var compared := false
func check(ok: bool,message: String):
 print("SHADOW CHECK: ","PASS " if ok else "FAIL ",message)
 if not ok:
  failures+=1
  push_error(message)
func drive_input():
 for action in ["move_forward","move_backward","move_left","move_right","crouch","attack"]:
  if Input.is_action_pressed(action): Input.action_release(action)
 if jump_held and not Input.is_action_pressed("jump"): Input.action_press("jump")
 elif not jump_held and Input.is_action_pressed("jump"): Input.action_release("jump")
func platform(body: PhysicsBody3D,position_value: Vector3,size: Vector3):
 body.position=position_value
 var collision=CollisionShape3D.new()
 var box=BoxShape3D.new()
 box.size=size
 collision.shape=box
 body.add_child(collision)
 var mesh=MeshInstance3D.new()
 var box_mesh=BoxMesh.new()
 box_mesh.size=size
 mesh.mesh=box_mesh
 var material=StandardMaterial3D.new()
 material.albedo_color=Color(0.62,0.65,0.7)
 mesh.material_override=material
 body.add_child(mesh)
 add_child(body)
func _ready():
 process_physics_priority=100
 rendered=DisplayServer.get_name()!="headless"
 if rendered:
  get_window().unfocusable=true
  get_window().mouse_passthrough=true
 platform(StaticBody3D.new(),Vector3(0,-0.5,0),Vector3(8,1,8))
 moving=AnimatableBody3D.new()
 platform(moving,Vector3(10,1.5,0),Vector3(4,1,4))
 var ramp=StaticBody3D.new()
 platform(ramp,Vector3(20,1,0),Vector3(4,1,4))
 ramp.rotation_degrees.z=15
 var light=DirectionalLight3D.new()
 light.rotation_degrees=Vector3(-45,-30,0)
 light.shadow_enabled=false # Render comparison isolates the blob from light shadows.
 add_child(light)
 var world=WorldEnvironment.new()
 world.environment=Environment.new()
 world.environment.background_mode=Environment.BG_COLOR
 world.environment.background_color=Color(0.1,0.12,0.16)
 world.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
 world.environment.ambient_light_color=Color.WHITE
 world.environment.ambient_light_energy=0.6
 add_child(world)
 player=load("res://Scenes/Player/PlayerController.tscn").instantiate()
 player.position.y=0.1
 add_child(player)
 shadow=player.get_node("GroundShadow")
 projector=shadow.get_node("Projection")
 camera=player.get_node("CameraPivot/SpringArm3D/Camera3D")
 var driver=InputDriver.new()
 driver.harness=self
 driver.process_physics_priority=-100
 add_child(driver)
func teleport(position_value: Vector3):
 player.position=position_value
 player.velocity=Vector3.ZERO
func compare_render():
 if not rendered: return
 player.set_physics_process(false)
 shadow.set_physics_process(false)
 var sample: Vector3=shadow.get("GroundPoint")
 var screen=camera.unproject_position(sample)
 projector.visible=false
 await RenderingServer.frame_post_draw
 var off_image=get_viewport().get_texture().get_image()
 projector.visible=true
 await RenderingServer.frame_post_draw
 var on_image=get_viewport().get_texture().get_image()
 on_image.save_png("D:/SoftwareEng/Platformer/Temp/PlayerGroundShadow_Jump.png")
 off_image.save_png("D:/SoftwareEng/Platformer/Temp/PlayerGroundShadow_ComparisonOff.png")
 var brightness_off := 0.0
 var brightness_on := 0.0
 var count := 0
 for y in range(int(screen.y)-2,int(screen.y)+3):
  for x in range(int(screen.x)-2,int(screen.x)+3):
   if x>=0 and y>=0 and x<on_image.get_width() and y<on_image.get_height():
    var a=off_image.get_pixel(x,y)
    var b=on_image.get_pixel(x,y)
    brightness_off+=(a.r+a.g+a.b)/3
    brightness_on+=(b.r+b.g+b.b)/3
    count+=1
 pixel_difference=(brightness_off-brightness_on)/maxi(1,count)
 compared=true
 check(count==25 and pixel_difference>0.025,"rendered ground is visibly darker with marker enabled")
 print("SHADOW PIXEL DIFFERENCE: ",pixel_difference," screen=",screen)
 player.set_physics_process(true)
 shadow.set_physics_process(true)
func _physics_process(_delta):
 tick+=1
 match tick:
  20:
   check(shadow.get("HasGround") and projector.visible,"standing marker projects onto ground")
   check(absf(shadow.get("GroundPoint").y)<0.001 and shadow.get("HeightAboveGround")<0.05,"projection finds ground without hitting the player")
   check(projector.top_level,"marker does not inherit player jump height")
  30:
   jump_held=true
   Input.action_press("jump")
  31:
   check(absf(player.velocity.y-10)<0.01,"normal jump velocity unchanged")
   jump_held=false
   Input.action_release("jump")
  44:
   player.get_node("CameraPivot/SpringArm3D").rotation_degrees.x=-35 # Fixture-only view for ground inspection.
  48:
   check(not player.is_on_floor() and shadow.get("HeightAboveGround")>1,"marker remains available while airborne")
   check(absf(projector.global_position.y-0.005)<0.001,"jumping marker stays on floor rather than following character upward")
   check(projector.modulate.a>0.3,"airborne marker stays readable")
   compare_render()
  80:
   teleport(Vector3(2,3,0))
  83:
   check(absf(projector.global_position.x-player.global_position.x)<0.001,"marker tracks horizontal movement")
  90:
   teleport(Vector3(10,4,0))
  94:
   check(shadow.get("HasGround") and absf(shadow.get("GroundPoint").y-2)<0.001,"raised platform is the landing surface")
  95:
   moving.position.y+=0.5
  100:
   check(absf(shadow.get("GroundPoint").y-2.5)<0.001,"marker follows moving platform height")
  110:
   teleport(Vector3(20,4,0))
  114:
   check(shadow.get("HasGround") and shadow.get("GroundNormal").y>0.9,"sloped landing surface is detected")
   check(projector.global_basis.y.dot(shadow.get("GroundNormal"))>0.999,"projection aligns to slope normal")
  125:
   teleport(Vector3(40,4,0))
  130:
   check(not shadow.get("HasGround") and not projector.visible,"marker disappears over empty gaps")
  140:
   teleport(Vector3(0,3,0))
   shadow.set("Enabled",false)
  145:
   check(not projector.visible,"marker can be disabled")
   shadow.set("Enabled",true)
  150:
   check(shadow.get("HasGround") and projector.visible,"marker resumes when enabled")
  160:
   if rendered: check(compared,"mobile renderer comparison completed")
   print("PLAYER GROUND SHADOW RUNTIME CHECK ","PASSED" if failures==0 else "FAILED (%d)"%failures)
   var file=FileAccess.open("D:/SoftwareEng/Platformer/Temp/ground_shadow_"+("render" if rendered else "headless")+"_report.json",FileAccess.WRITE)
   file.store_string(JSON.stringify({"failures":failures,"rendered":rendered,"pixel_difference":pixel_difference,"compared":compared},"  "))
   file.close()
   if rendered: await get_tree().create_timer(30).timeout
   get_tree().quit(0 if failures==0 else 1)
