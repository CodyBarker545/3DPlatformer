"""Extend the existing explorer layout into the active movement/combat test scene."""
from pathlib import Path
import math, json, re
BASE = Path(__file__).resolve().parents[1]
resources, nodes, solids = [], [], []
serial = 0

def vec(value): return "Vector3(" + ", ".join(f"{v:.6f}" for v in value) + ")"
def node(name, kind, parent=".", properties=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"]\n{properties}\n')
def group(name): node(name, "Node3D")
def box(name, position, size, material, parent, rotation=(0,0,0), moving=None):
    global serial
    serial += 1
    key = f"PG_{serial}"
    resources.append(f'[sub_resource type="BoxShape3D" id="{key}_shape"]\nsize={vec(size)}\n[sub_resource type="BoxMesh" id="{key}_mesh"]\nsize={vec(size)}\nmaterial=SubResource("{material}")\n')
    properties = f'position={vec(position)}\nrotation={vec(rotation)}'
    if moving:
        travel, seconds = moving
        properties += f'\nscript=ExtResource("shuttle")\nTravel={vec(travel)}\nOneWaySeconds={seconds}\nDockPauseSeconds=1.0'
    node(name, "AnimatableBody3D" if moving else "StaticBody3D", parent, properties)
    node("Collision", "CollisionShape3D", f"{parent}/{name}", f'shape=SubResource("{key}_shape")')
    node("Mesh", "MeshInstance3D", f"{parent}/{name}", f'mesh=SubResource("{key}_mesh")')
    solids.append(dict(name=name,parent=parent,position=position,size=size,rotation=rotation,moving=moving))
def deck(name,x,z,w,d,top,material,parent,thickness=.6):
    box(name,(x,top-thickness/2,z),(w,thickness,d),material,parent)
def ramp(name,x,z,axis,run,low,high,material,parent,positive=False,width=4):
    a=math.atan2(high-low,run);t=.5;mid=(low+high)/2
    if axis=="z":
        a=-a if positive else a
        box(name,(x,mid-t/2*math.cos(a),z-t/2*math.sin(a)),(width,t,math.hypot(run,high-low)),material,parent,(a,0,0))
    else:
        a=a if positive else -a
        box(name,(x+t/2*math.sin(a),mid-t/2*math.cos(a),z),(math.hypot(run,high-low),t,width),material,parent,(0,0,a))
def sign(name,text,position,parent):
    node(name,"Label3D",parent,f'position={vec(position)}\nbillboard=1\nfont_size=32\npixel_size=0.006\noutline_size=8\ntext="{text}"')
def reward(name,position):
    nodes.append(f'[node name="{name}" parent="ExplorationRewards" instance=ExtResource("mote")]\nposition={vec(position)}\n')
def enemy(name,label,position):
    nodes.append(f'[node name="{name}" parent="CombatBay" instance=ExtResource("enemy")]\nposition={vec(position)}\nDisplayName="{label}"\n')

group("MomentumLoop")
# Low branch: slide timing and forgiving six-metre long-jump gap above recovery grass.
ramp("HubDescent",4,14,"z",4,-.8,0,"Court","MomentumLoop",False,4)
deck("SlideRunup",4,18,4,8,-.8,"Court","MomentumLoop")
deck("RunupChoice",7,16,6,3,-.8,"Court","MomentumLoop")
deck("LongJumpLanding",4,30.5,6,5,-.8,"Court","MomentumLoop")
deck("SouthReturn",13,31,18,4,-.8,"Court","MomentumLoop")
deck("EastReturn",22,24,4,14,-.8,"Court","MomentumLoop")
deck("EastReturnBend",24,17.5,8,3,-.8,"Court","MomentumLoop")
ramp("ReturnToEast",26,15.5,"z",3,-.8,0,"Court","MomentumLoop",False,4)
ramp("RunupRecovery",0,18,"x",4,-2,-.8,"Court","MomentumLoop",True,4)
ramp("LandingRecovery",-1,30,"x",4,-2,-.8,"Court","MomentumLoop",True,4)
# Full-height arches: current crouch/slide collider remains 1.8m tall.
for x in (1.4,6.6): box("SlidePost"+str(x).replace(".","_"),(x,.45,19.8),(.5,2.5,.5),"Stone","MomentumLoop")
box("SlideArch",(4,1.7,19.8),(5.7,.5,.5),"White","MomentumLoop")
deck("LaunchStripe",4,21.5,4,.15,-.785,"Checkpoint","MomentumLoop",.03)
sign("SlideHint","LOW LOOP | run > Shift slide > Space long jump",(4,2.5,17.8),"MomentumLoop")
sign("GapHint","6 m GAP | grass below catches misses",(4,.7,24.7),"MomentumLoop")
# Advanced sibling lane reconnects on the same broad return.
deck("AdvancedRunup",10,18,3,8,-.8,"Jump","MomentumLoop")
deck("AdvancedLanding",10,30.4,3,3.2,-.5,"Jump","MomentumLoop")
deck("AdvancedStripe",10,21.5,3,.15,-.785,"Checkpoint","MomentumLoop",.03)
sign("AdvancedHint","ADVANCED | 6.8 m gap + 0.3 m rise",(10,1.4,24.8),"MomentumLoop")
sign("RecoveryHint","RECOVERY | ramps return to every loop",(-1,-.3,27),"MomentumLoop")

group("PrecisionSpur")
deck("PrecisionA",5,-30,2.4,2.4,4,"Upper","PrecisionSpur")
deck("PrecisionB",9,-30,2,2,4.7,"Upper","PrecisionSpur")
deck("DoubleJumpPlinth",12,-30,3,3,7.3,"White","PrecisionSpur")
deck("DescentA",16,-30,4,4,6,"Upper","PrecisionSpur")
deck("DescentB",20,-27,4,4,4.5,"Upper","PrecisionSpur")
deck("DescentC",24,-23,4,4,3,"North","PrecisionSpur")
deck("ReturnToMiddle",24,-18.5,4,5,3,"North","PrecisionSpur")
sign("PrecisionHint","UPPER SPUR | brake in air to land on small pads",(5,5.5,-29),"PrecisionSpur")
sign("DoubleJumpHint","DOUBLE JUMP | Space again near apex | +2.6 m",(12,9,-30),"PrecisionSpur")
sign("DescentHint","DROP ROUTE | land > rejoin middle loop",(20,6,-27),"PrecisionSpur")

group("MovingGates")
box("GateA",(18,4.1,-13.5),(1,2.2,1),"Ferry","MovingGates",moving=((0,0,2.5),2.8))
box("GateB",(23,4.1,-11),(1,2.2,1),"Ferry","MovingGates",moving=((0,0,-2.5),3.5))
sign("GateHint","MIDDLE LOOP | moving gates | wait or use outer edge",(20,5.7,-15),"MovingGates")

group("CombatBay")
node("Start","Marker3D","CombatBay",f'position={vec((23,.06,11))}')
deck("AimPad",23,11,2.3,1,.025,"White","CombatBay",.05)
enemy("TestEnemyFront","Front",(22.95,.02,9.7))
enemy("TestEnemyEdge","Cone edge",(22.1,.02,9.1))
enemy("TestEnemyOutside","Outside cone",(20.7,.02,9.3))
enemy("TestEnemyCovered","Behind cover",(24.15,.02,8.7))
box("EnemyTestCover",(23.7,1.05,9.2),(.35,2.1,.3),"Stone","CombatBay")
sign("CombatHint","BLAST BAY | stand on white pad | face north | tap LMB",(23,3.3,12.8),"CombatBay")

group("ExplorationRewards")
for name,pos in [("HubMote",(4,1.6,-.5)),("HiddenMote",(-25,-.4,8)),("LookoutMote",(-4,9.3,-9)),("PrecisionMote",(9,5.6,-30)),("DoubleJumpMote",(12,8.2,-30)),("LongJumpMote",(4,.1,30)),("AdvancedMote",(10,.4,30.4)),("FerryMote",(-20,4.5,-22)),("GardenMote",(5,4.6,-25))]: reward(name,pos)
node("Rewards","Label","HUD",'offset_left=18\noffset_top=118\ntheme_override_font_sizes/font_size=18\ntext="Dream motes: 0 / 9"\nmouse_filter=2')
node("Routes","Label3D","GroundAndHub",'position=Vector3(0,2,1)\nbillboard=1\nfont_size=36\npixel_size=0.006\ntext="NORTH: moving middle loop | EAST: sky climb | SOUTH: momentum loop"')

source=(BASE/"Game/Scenes/Levels/playground.tscn").read_text()
source=source.replace('[gd_scene format=3]','[gd_scene format=3 uid="uid://svqt8mbklnom"]',1)
source=source.replace('[node name="ExplorerPlayground"','[node name="MovementPlayground"',1)
source=source.replace('size = Vector3(64.000000, 2.000000, 60.000000)','size = Vector3(64.000000, 2.000000, 68.000000)')
source=source.replace('position = Vector3(0.000000, -3.000000, -5.000000)','position = Vector3(0.000000, -3.000000, -1.000000)')
source=source.replace('; Player v=9, g=24, speed=7: apex=1.6875, level range=5.25.','; Player v=10, g=24, speed=8.5: apex=2.0833, level range=7.0833. Long jump v=7, g=19.2, speed=11: range=8.0208.')
# The old east climbing blocks obstruct the new attack bay and return entrance.
# The precision spur now supplies the same climbing practice.
for old_name in ('ClimbBlock1','ClimbBlock2','ClimbBlock3','WallTop'):
    source=re.sub(r'\[node name="'+old_name+r'"[^\n]*\]\n.*?(?=\[node name="(?!Collision|Mesh))','',source,flags=re.S)
source=source.replace('pixel_size = 0.009','pixel_size = 0.006')
source=source.replace('EXPLORER PLAYGROUND\\nWASD move | Space jump | Mouse look | Esc release | R checkpoint\\nTeal hub / Green north / Orange climb / Violet sky / Rose ferry','MOVEMENT PLAYGROUND\\nWASD move / air steer | Space jump + double jump | Shift crouch / slide\\nSlide + Space: long jump | LMB antenna blast | R checkpoint | Esc mouse')
first=source.index('[sub_resource')
source=source[:first]+'[ext_resource type="PackedScene" path="res://Scenes/Enemies/TestEnemy.tscn" id="enemy"]\n[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]\n\n'+source[first:]
root=source.index('[node name="MovementPlayground"')
source=source[:root]+"\n".join(resources)+"\n"+source[root:]+"\n"+"\n".join(nodes)
source+='\n[node name="VisualRoot" parent="Player" index="3"]\nrotation=Vector3(0,3.1415927,0)\n[editable path="Player"]\n'
(BASE/"Game/Scenes/Levels/test_level.tscn").write_text(source)
(BASE/"Docs/MovementPlaygroundLayout.json").write_text(json.dumps({"footprint":[64,68],"added_solids":solids,"normal_jump":{"speed":8.5,"up":10,"gravity":24,"apex":100/48,"range":8.5*20/24},"long_jump":{"speed":11,"up":7,"gravity":19.2,"apex":49/38.4,"range":11*14/19.2},"double_jump_max_rise":100/48+49/48,"normal_gap":6,"advanced_gap":6.8,"advanced_rise":.3,"double_jump_rise":2.6},indent=2))
print("Built active movement playground from preserved explorer scene; added",len(solids),"solids and nine rewards.")
