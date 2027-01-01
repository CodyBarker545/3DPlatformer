"""Build Game/Scenes/Levels/TutorialLevel.tscn: a playable greybox course of ten beats.

    python Tools/build_tutorial_level.py

This script owns the scene, so make layout changes here. It stops if Godot saved the scene since; --replace goes ahead. Design notes and the
reason behind each number are in Docs/TutorialLevel.md in Git history (deleted 31 December 2026); Game/Tests/TutorialLevel*Check.gd drives
the real frog along it. +x is east, +z is south, y is up. The course runs north up the west side,
east, south, west, then turns in to the goal tower.

Rules the layout follows:
  - Easy gaps stay under about 85% of a move's limit and work with the 7 m tongue.
  - From beat 6 on, one deck to the next is at least 22 m (or far enough up) so one leap plus one
    tongue pull can't skip a beat: a long jump is 10.4 m and the tongue adds 7 m from the mouth.
  - The tongue is for height: a jump plus a ledge grab reaches 3.7 m up, so shelves sit above that.
  - Decks over the void have no solid supports: a pull to one leads somewhere unplanned.
"""
from pathlib import Path
import math

from scene_guard import remember, stop_if_edited

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Game/Scenes/Levels/TutorialLevel.tscn"
nodes = []


def vec(v):
    return "Vector3(" + ", ".join(f"{round(c, 4):g}" for c in v) + ")"


def node(name, kind, parent=".", props="", extra=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"{extra}]\n{props}\n')


def box(name, parent, x, y, z, material="Deck", collide=True):
    """An axis-aligned block from three (low, high) ranges."""
    center = [(a + b) / 2 for a, b in (x, y, z)]
    size = [b - a for a, b in (x, y, z)]
    node(name, "CSGBox3D", parent, f"position = {vec(center)}\n"
         + ("use_collision = true\n" if collide else "")
         + f'size = {vec(size)}\nmaterial = SubResource("{material}")')


def slab(name, parent, x, z, top, material="Deck", thick=0.6):
    box(name, parent, x, (top - thick, top), z, material)


def pad(name, parent, x, z, top, size, material="Deck"):
    slab(name, parent, (x - size / 2, x + size / 2), (z - size / 2, z + size / 2), top, material)


def stripe(name, parent, x, z, top):
    """Gold edge on a ledge. Visual only, so it never gets in the way of a grab."""
    box(name, parent, x, (top - 0.2, top + 0.01), z, "Gold", collide=False)


def lip(name, parent, x, z, top):
    """Pink strip along a ledge. A pull that lands more than 0.5 m below a top does not grab it, so
    keep the pink thin. It is one solid piece 0.6 m deep, because a grab needs its face and top to match."""
    box(name, parent, x, (top - 0.7, top + 0.015), z, "Tongue")


def ramp(name, parent, x, z_low, z_high, y_low, y_high):
    """A walkable slope along z, from (z_low, y_low) up to (z_high, y_high)."""
    run, rise = z_high - z_low, y_high - y_low
    angle = math.atan2(-rise, run) if run > 0 else math.atan2(rise, -run)
    normal = (math.cos(angle), math.sin(angle))
    center = ((x[0] + x[1]) / 2, (y_low + y_high) / 2 - normal[0] * 0.3, (z_low + z_high) / 2 - normal[1] * 0.3)
    node(name, "CSGBox3D", parent, f"position = {vec(center)}\nrotation = {vec((angle, 0, 0))}\n"
         f"use_collision = true\nsize = {vec((x[1] - x[0], 0.6, math.hypot(run, rise)))}\n"
         'material = SubResource("Concrete")')


def ride(name, parent, x, z, top, travel, seconds, pause, parts=None, thick=0.6):
    """A ShuttlePlatform. Ranges give its starting place; parts are extra solid blocks on it."""
    center = ((x[0] + x[1]) / 2, top - thick / 2, (z[0] + z[1]) / 2)
    node(name, "AnimatableBody3D", parent, f"position = {vec(center)}\nscript = ExtResource(\"shuttle\")\n"
         f"Travel = {vec(travel)}\nOneWaySeconds = {seconds}\nDockPauseSeconds = {pause}")
    blocks = [("Deck", x, (top - thick, top), z, "Moving")] + (parts or [])
    for label, bx, by, bz, material in blocks:
        size = vec([b - a for a, b in (bx, by, bz)])
        at = vec([(a + b) / 2 - c for (a, b), c in zip((bx, by, bz), center)])
        shape, mesh = f"{name}{label}Shape", f"{name}{label}Mesh"
        resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {size}\n')
        resources.append(f'[sub_resource type="BoxMesh" id="{mesh}"]\nmaterial = SubResource("{material}")\nsize = {size}\n')
        node(f"{label}Collision", "CollisionShape3D", f"{parent}/{name}", f'position = {at}\nshape = SubResource("{shape}")')
        node(f"{label}Mesh", "MeshInstance3D", f"{parent}/{name}", f'position = {at}\nmesh = SubResource("{mesh}")')


def sign(name, parent, position, text, size=60):
    node(name, "Label3D", parent, f"position = {vec(position)}\nbillboard = 1\npixel_size = 0.0055\n"
         f'text = "{text}"\nfont_size = {size}\noutline_size = 14\nvisibility_range_end = 40.0')  # Far signs only add clutter.


def checkpoint(name, position):
    node(name, "Area3D", "Checkpoints", f"position = {vec(position)}\ncollision_layer = 0",
         ' groups=["playground_checkpoints"]')
    node("Trigger", "CollisionShape3D", f"Checkpoints/{name}",
         'position = Vector3(0, 0.45, 0)\nshape = SubResource("CheckpointTrigger")')
    node("Spawn", "Marker3D", f"Checkpoints/{name}", "position = Vector3(0, 0.08, 0)")
    # Visual only: a solid pad near a lip would sit on the ledge top and stop the grab.
    node("Pad", "CSGBox3D", f"Checkpoints/{name}", 'position = Vector3(0, 0.01, 0)\n'
         'size = Vector3(2.8, 0.03, 2.8)\nmaterial = SubResource("Gold")')


def mote(name, position):
    nodes.append(f'[node name="{name}" parent="Motes" instance=ExtResource("mote")]\nposition = {vec(position)}\n')


resources = []
for g in ["B1_Jump", "B2_TonguePull", "B3_Shaft", "B4_Ride", "B5_Lift", "B6_TinyPads", "B7_MovingTarget",
          "B8_KickToRide", "B9_WallGates", "B10_Finale", "Goal", "Checkpoints", "Motes"]:
    node(g, "Node3D")
box("Abyss", ".", (-75, 75), (-9, -8.9), (-55, 65), "Void", collide=False)

# ---------------------------------------------------------------- 1. JUMP
B = "B1_Jump"
box("Ground", B, (-60, -30), (-0.6, 0), (-13.3, 52), "Concrete")
for i, (z0, z1, top) in enumerate([(34, 38, 1.0), (30, 34, 2.5), (24, 30, 4.2)]):
    box(f"Step{i + 1}", B, (-43, -37), (0, top), (z0, z1))
    stripe(f"Step{i + 1}Edge", B, (-43, -37), (z1 - 0.15, z1 + 0.02), top)
LOW = 2.2  # The last deck is lower, so the cliff after it is too high to jump and grab.
for i, (z0, z1, top) in enumerate([(15, 21, 4.2), (5, 11, 4.2), (-9.5, 0, LOW)]):  # Gaps of 3, 4 and 5 m.
    box(f"Deck{i + 1}", B, (-43, -37), (0, top), (z0, z1))
ramp("RampToDeck1", B, (-37, -34.6), 28, 17, 0, 4.2)
ramp("RampToDeck3", B, (-37, -34.6), 10, -1, 0, LOW)
slab("LongJumpDeck", B, (-56.5, -51.5), (5.5, 10.5), 4.2)
sign("Sign", B, (-44.5, 3.2, 39), "1  JUMP\\nSpace. Hold it to go higher.\\nGold edge = grab it, then W to climb")
sign("HardSign", B, (-54, 7.2, 5.5), "LONG JUMP\\nrun, then Shift + Space", 48)
checkpoint("Start", (-40, 0, 45))
mote("LongJumpMote", (-54, 5.2, 8))

# ---------------------------------------------------------------- 2. TONGUE PULL
B = "B2_TonguePull"
CLIFF = 6.6
box("Cliff", B, (-60, -30), (-0.6, CLIFF), (-21, -13.3))
stripe("CliffEdge", B, (-60, -30), (-13.32, -13.15), CLIFF)
lip("Panel", B, (-41.5, -38.5), (-13.88, -13.28), CLIFF)  # 4.4 m above the deck.
# High side target: 9 m from the takeoff deck, but about 5 m from the top of a running jump.
slab("HighPerch", B, (-54.1, -52.1), (-3.5, -1), 9.4)
lip("HighPanel", B, (-52.1, -51.5), (-3.5, -1), 9.4)
sign("Sign", B, (-45, 7.4, -12.5), "2  TONGUE\\nPink = shoot it. Click or E", 80)
sign("HardSign", B, (-52.5, 12.2, -2.2), "Shoot at the top of a jump", 48)
checkpoint("TonguePull", (-40, LOW, -4))
mote("HighPerchMote", (-52.9, 10.4, -2.2))

# ---------------------------------------------------------------- 3. SHAFT
B = "B3_Shaft"
box("Courtyard", B, (-60, -30), (-0.6, 0), (-40, -21), "Concrete")
box("WestWall", B, (-43, -42), (0, 11), (-33.5, -28.5), "Concrete")
box("BackWall", B, (-43, -38), (0, 11), (-34.1, -33.5), "Concrete")
slab("RestLedge", B, (-42, -38), (-33.5, -31.9), 4.0, thick=0.4)
stripe("RestLedgeEdge", B, (-42, -38), (-31.92, -31.75), 4.0)
box("Plateau", B, (-38, -30), (0, 8), (-37, -27))
stripe("PlateauEdge", B, (-38.02, -37.85), (-33.5, -27), 8.0)
box("HardWall", B, (-36, -31), (0, 10.5), (-21, -19.8), "Concrete")
box("HardWallNorth", B, (-36, -31), (8, 13), (-27.6, -27), "Concrete")
stripe("HardWallEdge", B, (-36, -31), (-21.02, -20.85), 10.5)
sign("Sign", B, (-44.5, 3.4, -27), "3  SHAFT\\nJump at a wall, Space again to kick.\\nHold toward the other wall")
sign("HardSign", B, (-33.5, 12.4, -20.4), "Wide shaft, no rest", 48)
checkpoint("Shaft", (-40, 0, -25.5))
mote("WideShaftMote", (-33.5, 11.4, -20.4))

# ---------------------------------------------------------------- 4. RIDE AND LEAVE
B = "B4_Ride"
box("Mesa", B, (-30, -8), (-0.6, 3.8), (-37, -19), "Concrete")
ramp_props = math.atan2(4.2, 11)
node("RampToDock", "CSGBox3D", B, f"position = {vec((-24.5 - math.sin(ramp_props) * .3, 5.9 - math.cos(ramp_props) * .3, -35.6))}\n"
     f"rotation = {vec((0, 0, -ramp_props))}\nuse_collision = true\nsize = {vec((math.hypot(4.2, 11), 0.6, 2.4))}\n"
     'material = SubResource("Concrete")')
ride("Ferry", B, (-29.8, -25.8), (-32, -28), 8.0, (10, 0, 0), 5.0, 1.5)
box("FarDock", B, (-15.6, -8), (3.8, 8), (-35, -28))
slab("SideLedge", B, (-24.05, -21.55), (-22.5, -20), 9.0)
stripe("SideLedgeEdge", B, (-24.05, -21.55), (-22.52, -22.35), 9.0)
sign("Sign", B, (-31, 10.6, -35), "4  RIDE\\nGreen things move. Step on, step off")
sign("HardSign", B, (-22.8, 11.4, -21), "Jump off as you pass", 48)
checkpoint("Ride", (-33, 8, -30))
mote("SideLedgeMote", (-22.8, 10, -21.25))

# ---------------------------------------------------------------- 5. LIFT JUMP
# Peak 5.3 m/s. Standing jumps from the top put the feet at 16.2; jumping during the rise reaches 17.2.
B = "B5_Lift"
ride("Lift", B, (-7.8, -3.8), (-33, -29), 8.0, (0, 6, 0), 1.7, 1.5)
slab("TopDeck", B, (-3.6, 4), (-35, -27), 14.0)
stripe("TopDeckEdge", B, (-3.62, -3.45), (-35, -27), 14.0)
sign("Sign", B, (-9.2, 11.6, -34.5), "5  LIFT\\nIt throws you: jump WHILE it rises\\nto reach the fly")
checkpoint("Lift", (-11.5, 8, -31))
mote("LiftMote", (-5.8, 18.85, -31))
nodes[-1] += "TongueReach = 0.0\n"  # The jump is the lesson here, so the tongue may not skip it.

# ---------------------------------------------------------------- 6. TINY PADS, TONGUE SAVE
B = "B6_TinyPads"
for i, (x, z, top) in enumerate([(7.75, -31, 14.3), (12.75, -30, 14.9), (18, -31.5, 15.3),
                                 (23, -30.5, 15.9), (28, -31.5, 16.3)]):
    pad(f"Pad{i + 1}", B, x, z, top, 1.5)
for i, x in enumerate([13, 24]):
    box(f"SavePost{i + 1}", B, (x - 0.75, x + 0.75), (9, 23), (-34.9, -33.4), "Tongue")  # Near enough for a miss on the far side.
for i, (x, z, top) in enumerate([(9.5, -25, 14.3), (15.5, -24, 14.8), (21.5, -24, 15.4), (27.5, -25, 16.0)]):
    pad(f"HardPad{i + 1}", B, x, z, top, 1.0)
sign("Sign", B, (6, 17.4, -34.5), "6  TINY PADS\\nMissed? Shoot the pink post, then kick back")
sign("HardSign", B, (15.5, 17.6, -23.6), "Smaller, wider, no post", 48)
checkpoint("TinyPads", (1.6, 14, -31))
mote("HardPadsMote", (21.5, 16.4, -24))

# ---------------------------------------------------------------- 7. MOVING TARGET
B = "B7_MovingTarget"
TOP6 = 16.5
slab("Pier", B, (32, 37), (-36, -22.5), TOP6)  # Runs on under the sail, so a bad pull drops him somewhere safe.
# The shelf is too high to jump to, and only the pink sail on it is easy to hit.
SHELF = TOP6 + 3.9
ride("Sail", B, (33.25, 36.75), (-23.8, -22.6), SHELF, (9, 0, 12.1), 5.8, 1.5, thick=0.5, parts=[
    ("Panel", (33.25, 36.75), (SHELF, SHELF + 3), (-22.6, -22.3), "Tongue")])
box("KickWall", B, (32, 37), (TOP6, TOP6 + 12), (-36.6, -36), "Concrete")
# One kick puts the mouth about 6.4 m up. The lip's underside is out of reach of a jump below it.
HIGH7 = TOP6 + 13.1
slab("HighPerch", B, (33.75, 36.25), (-26.9, -24.5), HIGH7)
lip("HighLip", B, (33.75, 36.25), (-27.5, -26.9), HIGH7)
sign("Sign", B, (31.4, TOP6 + 3.4, -26.5), "7  MOVING TARGET\\nJump, then shoot the pink sail.\\nRide it, hop off")
sign("HardSign", B, (35, TOP6 + 4, -35.5), "Kick off the wall, then shoot the lip above", 48)
checkpoint("MovingTarget", (35, TOP6, -29))
mote("HighPerchMote7", (35, HIGH7 + 1, -25.4))

# ---------------------------------------------------------------- 8. KICK TO THE PASSING RIDE
B = "B8_KickToRide"
TOP7 = 17.5
slab("Deck", B, (49, 57), (-7, 0), TOP7)
slab("Walkway", B, (54.5, 57), (0, 8), TOP7)
box("SideWall", B, (57, 57.6), (TOP7 - 0.6, TOP7 + 11), (-7.8, 8), "Concrete")
slab("CatchTray", B, (46, 54.5), (0, 7), TOP7 - 1.5, "Concrete", thick=0.4)
# 3.9 m up: just over jump (2.1) plus ledge grab (1.6). A kick clears it by a metre.
ride("PassingRide", B, (48, 52), (2, 6), TOP7 + 3.9, (0, 6, 17), 6.5, 1.5)
# 6.5 m up: over a kick's best. The sail shows above the deck only once he has kicked.
ride("HighRide", B, (47.5, 50.5), (-7.5, -4.5), TOP7 + 6.5, (0, 0, 6), 3.0, 0.0, parts=[
    ("Panel", (48.8, 49.1), (TOP7 + 6.5, TOP7 + 9.5), (-7.5, -4.5), "Tongue")])
sign("Sign", B, (47.5, TOP7 + 1.6, 9), "8  KICK TO THE RIDE\\nJump at the wall.\\nRide beside you? Kick (Space)")
sign("HardSign", B, (56, TOP7 + 7.6, -7.4), "Kick, then shoot the small ride", 48)
checkpoint("KickToRide", (53, TOP7, -3.5))
mote("HighRideMote", (49.8, TOP7 + 7.7, -3))

# ---------------------------------------------------------------- 9. WALL GATES
B = "B9_WallGates"
TOP8 = TOP7 + 9.9
slab("StartDeck", B, (44, 54), (27, 37), TOP8)
ride("GateRide", B, (36.8, 43.8), (29.8, 34), TOP8, (-14.2, 0, 0), 7.1, 1.0)
box("LowGate", B, (35.4, 35.8), (TOP8 + 0.15, TOP8 + 1.5), (28.8, 34.3), "Concrete")
# 4 m: over a jump or somersault, and too thin to grab. It reaches 3 m past the deck.
box("HighGate", B, (30, 30.4), (TOP8 + 0.15, TOP8 + 4), (26.8, 34.3), "Concrete")
box("SideWall", B, (27.5, 36.5), (TOP8 - 0.6, TOP8 + 11), (34.3, 34.9), "Concrete")
slab("EndDeck", B, (11, 19), (28, 36), TOP8)
sign("Sign", B, (44.5, TOP8 + 3.2, 35.5), "9  WALL GATES\\nJump the low gate.\\nKick off the side wall over the high one")
# Out of a jump's tongue reach from the ride; easy from the top of a kick. The pull goes through the mote.
box("Hanger", B, (31.8, 34.8), (TOP8 + 12.3, TOP8 + 13.1), (29, 32.4), "Tongue")
sign("HardSign", B, (33.3, TOP8 + 14.1, 31), "Kick, then shoot up", 48)
checkpoint("WallGates", (48.5, TOP8, 32))
mote("GateMote", (33.3, TOP8 + 9, 30.8))

# ---------------------------------------------------------------- 10. FINALE
B = "B10_Finale"
REST = TOP8 + 7
FERRY = REST + 3.9
slab("ShaftFloor", B, (5.5, 11), (29.4, 34.6), TOP8)
box("ShaftNorth", B, (5.5, 11), (TOP8, TOP8 + 9.5), (29.4, 30), "Concrete")
box("ShaftSouth", B, (-0.5, 11), (TOP8, REST + 9), (34, 34.6), "Concrete")
box("RestDeck", B, (-0.5, 5.5), (TOP8 - 0.6, REST), (29.4, 34))
stripe("RestDeckEdge", B, (5.35, 5.52), (30, 34), REST)
slab("CatchTray", B, (-0.5, 5.5), (24, 29.4), REST - 1.5, "Concrete", thick=0.4)
# Both start at the end where they are far apart, so they always pause together at their closest.
ride("Ferry1", B, (0.5, 4.5), (25, 29), FERRY, (-10, 0, 0), 5.0, 1.5)
ride("Ferry2", B, (-9.5, -5.5), (6, 10), FERRY, (0, 0, 10), 5.0, 1.5, parts=[
    ("Panel", (-9.5, -9.2), (FERRY, FERRY + 2.2), (6.2, 9.8), "Tongue")])
slab("LastCheckpoint", B, (-10, -5), (0.7, 5.7), FERRY)
for i, (x, z, rise) in enumerate([(0.4, 3.2, 0.3), (6.5, 1.5, 0.8), (12.6, 0, 1.2)]):
    pad(f"Pad{i + 1}", B, x, z, FERRY + rise, 1.5)
box("SavePost", B, (5.75, 7.25), (FERRY - 5, FERRY + 8), (-4.7, -3.2), "Tongue")
# Each top is 4.2 m above the last, over a jump and grab, so only the tongue climbs them.
for i, (x, z, rise) in enumerate([(-0.5, 8, 4.2), (4.5, 9.5, 8.4)]):
    box(f"SmallTarget{i + 1}", B, (x - 0.7, x + 0.7), (FERRY + rise - 0.7, FERRY + rise), (z - 0.7, z + 0.7), "Tongue")
sign("Sign", B, (11.6, TOP8 + 2.6, 28.4), "10  FINALE\\nShaft, ride, ferry, pads")
sign("FerrySign", B, (-3, REST + 2.4, 27), "Kick north onto the ride", 48)
sign("PadsSign", B, (-3, FERRY + 2.6, -2.5), "Pads to the tower. Post saves you", 48)
sign("HardSign", B, (-0.5, FERRY + 6.3, 8), "Tongue ladder, then a long jump down", 48)
checkpoint("Finale", (14.5, TOP8, 32))
checkpoint("RestDeck", (3.4, REST, 31.6))
checkpoint("LastPads", (-7.5, FERRY, 3.0))
mote("SmallTargetMote", (4.5, FERRY + 9.4, 9.5))

# ---------------------------------------------------------------- GOAL
GOAL = FERRY + 1.6
slab("Deck", "Goal", (18, 28), (-6, 4), GOAL, "Goal", thick=1.2)
box("Column", "Goal", (21, 25), (-8.9, GOAL - 1.2), (-3, 1), "Concrete", collide=False)  # Looks only: solid, it could be climbed.
box("Beacon", "Goal", (25.9, 27.1), (GOAL, GOAL + 14), (-1.6, -0.4), "Beacon", collide=False)
sign("Sign", "Goal", (23, GOAL + 4, -1), "GOAL", 120)
sign("HomeSign", "Goal", (25.5, GOAL + 2, 2), "White pad: back to the start", 48)
checkpoint("Goal", (20.1, GOAL, -1))
node("ReturnPad", "Area3D", "Goal", f"position = {vec((25.5, GOAL, 2))}\ncollision_layer = 0\n"
     f'script = ExtResource("return")\nDestination = NodePath("../../Checkpoints/Start/Spawn")')
node("Trigger", "CollisionShape3D", "Goal/ReturnPad", 'position = Vector3(0, 0.5, 0)\nshape = SubResource("ReturnTrigger")')
node("Pad", "CSGBox3D", "Goal/ReturnPad", 'position = Vector3(0, 0.03, 0)\nsize = Vector3(2, 0.06, 2)\nmaterial = SubResource("Beacon")')

# ---------------------------------------------------------------- write


def material(name, color, extra=""):
    return (f'[sub_resource type="StandardMaterial3D" id="{name}"]\n'
            f"albedo_color = Color({color}, 1)\nroughness = 0.82\n{extra}\n")


GLOW = "emission_enabled = true\nemission = Color({})\nemission_energy_multiplier = {}\n"
HEADER = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/Playground.cs" id="level"]
[ext_resource type="Script" path="res://Scripts/Levels/ShuttlePlatform.cs" id="shuttle"]
[ext_resource type="Script" path="res://Scripts/Levels/ReturnPad.cs" id="return"]
[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]

[sub_resource type="Environment" id="Environment"]
background_mode = 1
background_color = Color(0.28, 0.43, 0.6, 1)
ambient_light_source = 2
ambient_light_color = Color(0.86, 0.91, 1, 1)
ambient_light_energy = 0.65
reflected_light_source = 1

{material("Concrete", "0.33, 0.37, 0.43")}
{material("Deck", "0.24, 0.42, 0.46")}
{material("Moving", "0.5, 0.78, 0.2")}
{material("Tongue", "0.8, 0.25, 0.5", GLOW.format("0.45, 0.05, 0.19, 1", 0.35))}
{material("Gold", "0.74, 0.62, 0.29")}
{material("Goal", "0.75, 0.78, 0.82")}
{material("Beacon", "1, 1, 1", GLOW.format("0.9, 0.95, 1, 1", 1.0))}
{material("Void", "0.07, 0.09, 0.16")}
[sub_resource type="BoxShape3D" id="CheckpointTrigger"]
size = Vector3(2.6, 1.4, 2.6)

[sub_resource type="BoxShape3D" id="ReturnTrigger"]
size = Vector3(1.6, 1, 1.6)

'''
# The body stays unrotated (the controller assumes that). The camera starts turned a little east
# and level, so both the first steps and the goal tower are in the first view.
YAW = math.radians(-24)
SCENE = f'''[node name="TutorialLevel" type="Node3D"]
script = ExtResource("level")

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Environment")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.8660254, 0.40957603, -0.28678823, 0, 0.57357645, 0.81915206, 0.5, -0.7094065, 0.49673176, 0, 0, 0)
light_energy = 1.1
shadow_enabled = true
directional_shadow_max_distance = 110.0

'''
PLAYER = f'''
[node name="Player" parent="." instance=ExtResource("player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -40, 0.04, 45)

[node name="CameraPivot" parent="Player"]
transform = Transform3D({math.cos(YAW):.6f}, 0, {math.sin(YAW):.6f}, 0, 1, 0, {-math.sin(YAW):.6f}, 0, {math.cos(YAW):.6f}, 0, 1.26, 0)

[node name="SpringArm3D" parent="Player/CameraPivot"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)

[node name="VisualRoot" parent="Player" index="3"]
rotation = Vector3(0, 3.141593, 0)

[node name="HUD" type="CanvasLayer" parent="."]

[node name="Help" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 14.0
theme_override_font_sizes/font_size = 18
text = "TUTORIAL  (pink = shoot, gold edge = grab, gold pad = checkpoint, green = moves)
WASD: run | Space: jump / wall kick | Click / E: tongue | Shift: crouch, slide | Tab: air dash | R: checkpoint | Esc: mouse"

[node name="Status" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 66.0
theme_override_font_sizes/font_size = 18
text = "Checkpoint: Start | R / falls return here"

[node name="Rewards" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 92.0
theme_override_font_sizes/font_size = 18
text = "Flies: 0"
'''
stop_if_edited(OUT)
OUT.write_text(HEADER + "\n".join(resources) + "\n" + SCENE + "\n".join(nodes) + PLAYER,
               encoding="utf-8", newline="\n")
remember(OUT)
print(f"wrote {OUT.relative_to(ROOT)} ({len(nodes)} nodes)")
