"""Build Game/Scenes/Levels/WharfLevel.tscn: the first real level, in greybox.

    python Tools/build_wharf_level.py

This script owns the scene and overwrites it, so make layout changes here. The route and the reason
behind each number are in Docs/WharfLevel.md; Game/Tests/WharfLevelCheck.gd drives the real frog
along it. +x is east, +z is south, y is up. Heights are above the wharf deck; the water is at -4.
Everything is about 10 times life size, because the frog is frog-sized.

Rules the layout follows:
  - A jump, the mouth and the tongue reach 10.4 m up, so layers that must stay apart are 12 m or more.
  - The tongue comes back after every wall kick, so any tall plain wall can be climbed. Walls that would
    skip the route are slick: the red shed, the tubs and the flume.
  - A miss lands on a lower layer with a way back in view, or in the water, which returns to a checkpoint.
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Game/Scenes/Levels/WharfLevel.tscn"
WATER = -4.0
nodes = []
resources = []


def vec(v):
    return "Vector3(" + ", ".join(f"{round(c, 4):g}" for c in v) + ")"


def node(name, kind, parent=".", props="", extra=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"{extra}]\n{props}\n')


def box(name, parent, x, y, z, material="Wood", collide=True, slick=False):
    """An axis-aligned block from three (low, high) ranges."""
    center = [(a + b) / 2 for a, b in (x, y, z)]
    size = [b - a for a, b in (x, y, z)]
    node(name, "CSGBox3D", parent, f"position = {vec(center)}\n"
         + ("use_collision = true\n" if collide else "")
         + f'size = {vec(size)}\nmaterial = SubResource("{material}")', ' groups=["tongue_slick"]' if slick else "")


def slab(name, parent, x, z, top, material="Wood", thick=0.6):
    box(name, parent, x, (top - thick, top), z, material)


def pad(name, parent, x, z, top, size, material="Wood"):
    slab(name, parent, (x - size / 2, x + size / 2), (z - size / 2, z + size / 2), top, material)


def stripe(name, parent, x, z, top):
    """Gold edge on a ledge. Visual only, so it never gets in the way of a grab."""
    box(name, parent, x, (top - 0.2, top + 0.01), z, "Gold", collide=False)


def lip(name, parent, x, z, top):
    """Pink strip along a ledge: one solid piece, thin so a pull always ends near enough the top to grab."""
    box(name, parent, x, (top - 0.7, top + 0.015), z, "Tongue")


def ride(name, parent, x, z, top, travel, seconds, pause, parts=None, thick=0.6):
    """A ShuttlePlatform. Ranges give its starting place; parts are extra solid blocks on it."""
    center = ((x[0] + x[1]) / 2, top - thick / 2, (z[0] + z[1]) / 2)
    node(name, "AnimatableBody3D", parent, f"position = {vec(center)}\nscript = ExtResource(\"shuttle\")\n"
         f"Travel = {vec(travel)}\nOneWaySeconds = {seconds}\nDockPauseSeconds = {pause}")
    blocks = [("Wood", x, (top - thick, top), z, "Moving")] + (parts or [])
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


def tilted(name, parent, start, end, width, thick=0.5, material="Wood", offset=(0, 0, 0), slick=False):
    """A walkable plank whose top runs from start to end along x or z. offset is along its own axes."""
    dx, dy, dz = (b - a for a, b in zip(start, end))
    along_x = abs(dx) > abs(dz)
    run = dx if along_x else dz
    angle = math.atan2(dy, run) if along_x else -math.atan2(dy, run)
    if run < 0:
        angle = angle - math.pi if angle > 0 else angle + math.pi
    length = math.hypot(run, dy)
    c, s = math.cos(angle), math.sin(angle)
    up = (-s, c, 0) if along_x else (0, c, s)
    middle = [(a + b) / 2 - n * thick / 2 for a, b, n in zip(start, end, up)]
    side = (0, 0, 1) if along_x else (1, 0, 0)
    middle = [m + side[i] * offset[0] + up[i] * offset[1] for i, m in enumerate(middle)]
    node(name, "CSGBox3D", parent, f"position = {vec(middle)}\n"
         f"rotation = {vec((0, 0, angle) if along_x else (angle, 0, 0))}\nuse_collision = true\n"
         f"size = {vec((length, thick, width) if along_x else (width, thick, length))}\n"
         f'material = SubResource("{material}")', ' groups=["tongue_slick"]' if slick else "")


def round_box(name, parent, center, radius, y, material, collide=True, slick=False):
    node(name, "CSGCylinder3D", parent, f"position = {vec((center[0], (y[0] + y[1]) / 2, center[1]))}\n"
         + ("use_collision = true\n" if collide else "")
         + f'radius = {radius}\nheight = {round(y[1] - y[0], 4)}\nsides = 24\nmaterial = SubResource("{material}")',
         ' groups=["tongue_slick"]' if slick else "")


def robot(name, kind, x, y, z, facing=0):
    nodes.append(f'[node name="{name}" parent="Robots" instance=ExtResource("{kind}")]\nposition = {vec((x, y + 0.05, z))}\n'
                 f"rotation = {vec((0, math.radians(facing), 0))}\n")


for g in ["Shore", "Wharf", "Climb", "Boat", "Tubs", "Buoys", "Shed", "Flume", "Shortcut", "Signs", "Robots", "Checkpoints", "Motes"]:
    node(g, "Node3D")
nodes.append(f'[node name="Water" type="MeshInstance3D" parent="."]\nposition = {vec((42, WATER, 40))}\n'
             'mesh = SubResource("WaterMesh")\n')

# ---------------------------------------------------------------- the far shore: bare rock hills and small sheds, to look at only
for i, (x, z, radius, height, squash) in enumerate([(-95, -40, 70, 52, 1.3), (-20, -120, 75, 62, 1.0), (75, -135, 60, 44, 1.4),
                                                    (165, -75, 70, 58, 1.0), (195, 20, 60, 38, 1.2), (-125, 60, 55, 34, 1.3)]):
    nodes.append(f'[node name="Hill{i + 1}" type="MeshInstance3D" parent="Shore"]\n'
                 f"transform = Transform3D({radius * squash}, 0, 0, 0, {height}, 0, 0, 0, {radius}, {x}, {WATER - 6}, {z})\n"
                 f'mesh = SubResource("HillMesh")\n')
for i, (x, z, w, h, color) in enumerate([(-34, -46, 15, 11, "Paint"), (-14, -52, 11, 15, "Shed"), (6, -55, 17, 10, "Hull"), (100, -58, 14, 14, "Shed"),
                                         (120, -46, 18, 10, "Paint"), (-52, -26, 12, 13, "Hull")]):
    box(f"FarShed{i + 1}", "Shore", (x - w / 2, x + w / 2), (WATER + 3, WATER + 3 + h), (z - 6, z + 6), color, collide=False)
    box(f"FarRoof{i + 1}", "Shore", (x - w / 2 - 1, x + w / 2 + 1), (WATER + 3 + h, WATER + 4.2 + h), (z - 7, z + 7), "Dark", collide=False)
    for k in range(4):
        box(f"FarStilt{i + 1}_{k + 1}", "Shore", (x - w / 2 + k * w / 3 - 0.4, x - w / 2 + k * w / 3 + 0.4), (WATER - 2, WATER + 3), (z + 4.6, z + 5.4), "Dark", collide=False)

# ---------------------------------------------------------------- the wharf itself: the ground
W = "Wharf"
box("SouthDeck", W, (0, 84), (-0.8, 0), (52, 80), "Planks")
box("NorthDeck", W, (0, 84), (-0.8, 0), (0, 14), "Planks")
box("WestDeck", W, (0, 25), (-0.8, 0), (14, 30), "Planks")
for i, (x, z) in enumerate([(x, z) for z in (53, 79) for x in (2, 22, 42, 62, 82)] + [(x, 13) for x in (32, 52, 72, 82)]
                           + [(x, 29) for x in (2, 13, 24)]):
    round_box(f"Piling{i + 1}", W, (x, z), 0.8, (-9, -0.8), "Dark", collide=False)

# ---------------------------------------------------------------- 1-4. boot, rope, boxes, pots
C = "Climb"
box("BootFoot", C, (14, 19), (0, 1.5), (66.6, 69.4), "Rubber")
box("BootLeg", C, (14, 16.8), (1.5, 3.6), (66.6, 69.4), "Rubber")
round_box("RopeCoil1", C, (18.4, 60), 2.6, (0, 1.0), "Rope")
round_box("RopeCoil2", C, (18.8, 59.8), 1.7, (1.0, 2.0), "Rope")
for i, (x, z) in enumerate([((22.5, 30), (56, 60.5)), ((33, 41), (55, 59.5)), ((45, 53), (57, 61.5))]):
    box(f"FishBox{i + 1}", C, x, (0, 3), z)
POTS = 8.0
box("LobsterPot1", C, (57.5, 61.5), (0, 4), (54, 59), "Pot")
box("LobsterPot2", C, (61.5, 69), (0, POTS), (53, 59), "Pot")
lip("PotTag", C, (61.46, 62.06), (55, 58), POTS)

# ---------------------------------------------------------------- 5-6. the plank and the boat
BOAT = 5.0
B = "Boat"
tilted("Plank", B, (65, POTS, 53.4), (65, BOAT + 0.02, 32.5), 2.2)
box("Hull", B, (28, 78), (-6, BOAT - 0.3), (20, 34), "Hull")
box("BoatDeck", B, (28, 78), (BOAT - 0.3, BOAT), (20, 34))
for name, x, z in [("RailNorth", (28, 78), (20, 20.6)), ("RailSouth1", (28, 62.5), (33.4, 34)),
                   ("RailSouth2", (67.5, 78), (33.4, 34)), ("RailEast", (77.4, 78), (20.6, 33.4))]:
    box(name, B, x, (BOAT, BOAT + 1.2), z, "Rail")
box("Wheelhouse", B, (70, 76), (BOAT, BOAT + 6), (23, 31), "Paint", slick=True)
box("Bench1", B, (52, 53.6), (BOAT, BOAT + 1.2), (20.6, 28))
box("Bench2", B, (42, 43.6), (BOAT, BOAT + 1.2), (26, 33.4))
round_box("Bucket1", B, (58, 23), 1.3, (BOAT, BOAT + 2.2), "Tin")
round_box("Bucket2", B, (47.5, 31), 1.3, (BOAT, BOAT + 2.2), "Tin")
box("Catch", B, (34, 38), (BOAT, BOAT + 1.6), (21.2, 24.5))
robot("BoatClocker1", "clocker", 56, BOAT, 29, 90)
robot("BoatClocker2", "clocker", 49, BOAT, 24, 90)
robot("BoatStamper", "stamper", 38, BOAT, 28.5, 90)
robot("WharfClocker", "clocker", 38, 0, 66, -90)

# ---------------------------------------------------------------- 7. between the wet tubs
T = "Tubs"
TUBS = 17.0
box("TubNorth", T, (18, 24), (0, TUBS), (18.8, 21), "Slick", slick=True)
box("TubSouth", T, (18, 24), (0, TUBS), (25, 27.2), "Slick", slick=True)
box("ShaftFloor", T, (17, 25), (0, BOAT), (21, 25))
box("Shelf", T, (18, 19.8), (10.5, 11), (21, 25))
stripe("ShelfEdge", T, (19.65, 19.82), (21, 25), 11)
box("BackStep2", T, (13.5, 17), (0, 3.3), (21, 25))
box("BackStep1", T, (10, 13.5), (0, 1.6), (21, 25))

# ---------------------------------------------------------------- 8. the hanging buoys
for i, (x, z, top) in enumerate([(28.4, 19, 17.0), (35, 14.4, 18.0), (42, 11.6, 19.0)]):
    round_box(f"Buoy{i + 1}", "Buoys", (x, z), 1.5, (top - 0.9, top), "Buoy")
    round_box(f"BuoyRope{i + 1}", "Buoys", (x, z), 0.12, (top, 40), "Rope", collide=False)

# ---------------------------------------------------------------- 9-10. the shed, its hoist and the loft
S = "Shed"
LOFT = 27.0
box("Walls", S, (50, 80), (0, LOFT), (0, 8), "Shed", slick=True)
box("LoftBack", S, (50, 80), (LOFT, LOFT + 8), (0, 0.6), "Shed", slick=True)
box("LoftEast", S, (62, 80), (LOFT, LOFT + 8), (0.6, 8), "Shed", slick=True)
box("LoftRoof", S, (49, 81), (LOFT + 8, LOFT + 9), (-0.6, 9), "Dark", slick=True)
box("Cod", S, (55, 76), (LOFT + 11, LOFT + 17), (3, 5), "Cod", collide=False)
box("CodTail", S, (50.5, 55), (LOFT + 10, LOFT + 18), (3.5, 4.5), "Cod", collide=False)
box("CodPosts", S, (60, 71), (LOFT + 9, LOFT + 11), (3.7, 4.3), "Dark", collide=False)
ride("Hoist", S, (46, 54), (9, 13.5), 19.0, (0, LOFT - 19.0, 0), 3.4, 2.0)
stripe("LoftEdge", S, (50, 62), (7.85, 8.02), LOFT)
nodes.append(f'[node name="LoftLamp" type="OmniLight3D" parent="Shed"]\nposition = {vec((57, LOFT + 5, 4))}\n'
             "light_color = Color(1, 0.72, 0.42, 1)\nlight_energy = 6.0\nomni_range = 16.0\n")
nodes.append(f'[node name="Star" parent="Motes" instance=ExtResource("mote")]\n'
             f"transform = Transform3D(2.4, 0, 0, 0, 2.4, 0, 0, 0, 2.4, {58}, {LOFT + 1.6}, 3.6)\n")

# ---------------------------------------------------------------- 11. the fish flume home, and the plank it shakes loose
F = "Flume"
TURN, END = 21.8, 15.0
for label, a, b in [("North", (50, LOFT, 5.5), (10, TURN, 5.5)), ("West", (6.5, TURN, 9), (6.5, END, 56))]:
    tilted(f"{label}Floor", F, a, b, 3.4, material="Slick", slick=True)
    for side in (-1, 1):
        tilted(f"{label}Side{'A' if side < 0 else 'B'}", F, a, b, 0.4, thick=1.3, material="Slick", offset=(side * 1.7, 0.9), slick=True)
box("TurnFloor", F, (4.4, 10), (TURN - 0.5, TURN), (3.6, 9), "Slick", slick=True)
box("TurnNorth", F, (4.4, 10), (TURN, TURN + 1.2), (3.4, 3.8), "Slick", slick=True)
box("TurnWest", F, (4.4, 4.8), (TURN, TURN + 1.2), (3.8, 9), "Slick", slick=True)
box("LoosePlank", "Shortcut", (13, 16), (-0.42, 0.02), (28.5, 53.5))
node("Shake", "Area3D", "Shortcut", f'position = {vec((6.5, END + 1.6, 52))}\ncollision_layer = 0\n'
     'script = ExtResource("loose")\nPiece = NodePath("../LoosePlank")', ' node_paths=PackedStringArray("Piece")')
node("Trigger", "CollisionShape3D", "Shortcut/Shake", 'shape = SubResource("ShakeTrigger")')

# ---------------------------------------------------------------- words, checkpoints, breadcrumbs
sign("StartSign", "Signs", (11.5, 3.4, 62), "Get to the loft under the big cod")
sign("PotSign", "Signs", (58.5, 6.6, 53.4), "Pink tag: shoot it", 48)
sign("TubSign", "Signs", (26.5, 8.2, 27.6), "Wet tubs: the tongue slips off.\\nKick between them", 48)
sign("HoistSign", "Signs", (45, 22.4, 14.2), "Ride it up", 48)
sign("FlumeSign", "Signs", (47.5, 29.6, 8), "Slide home", 48)
for name, at in [("Start", (7, 0, 70)), ("Pots", (66.5, POTS, 56)), ("Boat", (65, BOAT, 30)), ("Tubs", (24, BOAT, 23)), ("Loft", (54, LOFT, 4.5))]:
    checkpoint(name, at)
for i, at in enumerate([(26, 4, 58.2), (31.5, 5.3, 57.8), (37, 4, 57.2), (43, 5.5, 58.4), (49, 4, 59.2), (55.2, 5.8, 57.6),
                        (65, 7.6, 46), (65, 6.6, 39), (36, 7.8, 22.8), (21.5, 9, 23), (21.5, 13, 23), (28.4, 18, 19),
                        (35, 19, 14.4), (42, 20, 11.6), (30, 25.6, 5.5), (6.5, 19.4, 32), (15.4, 4.6, 68)]):
    mote(f"Mote{i + 1:02}", at)


def material(name, color, extra=""):
    return (f'[sub_resource type="StandardMaterial3D" id="{name}"]\n'
            f"albedo_color = Color({color}, 1)\nroughness = 0.85\n{extra}\n")


GLOW = "emission_enabled = true\nemission = Color({})\nemission_energy_multiplier = {}\n"
WET = "metallic_specular = 0.8\n"
HEADER = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/Playground.cs" id="level"]
[ext_resource type="Script" path="res://Scripts/Levels/ShuttlePlatform.cs" id="shuttle"]
[ext_resource type="Script" path="res://Scripts/Levels/ShakenLoose.cs" id="loose"]
[ext_resource type="Environment" path="res://Scenes/Levels/WharfStorm.tres" id="storm"]
[ext_resource type="Material" path="res://Assets/Materials/HarbourWater.tres" id="water"]
[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Clocker.tscn" id="clocker"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Stamper.tscn" id="stamper"]

{material("Planks", "0.36, 0.33, 0.32", "roughness = 0.45")}
{material("Wood", "0.52, 0.4, 0.29")}
{material("Pot", "0.32, 0.43, 0.37")}
{material("Rope", "0.62, 0.52, 0.37")}
{material("Rubber", "0.09, 0.11, 0.13", "roughness = 0.35")}
{material("Dark", "0.15, 0.15, 0.19")}
{material("Hull", "0.13, 0.4, 0.41")}
{material("Rail", "0.6, 0.47, 0.33")}
{material("Paint", "0.6, 0.57, 0.48")}
{material("Tin", "0.4, 0.46, 0.5", "roughness = 0.4")}
{material("Slick", "0.62, 0.74, 0.8", "roughness = 0.12")}
{material("Buoy", "0.62, 0.17, 0.13")}
{material("Shed", "0.44, 0.13, 0.12", "roughness = 0.5")}
{material("Cod", "0.24, 0.55, 0.55")}
{material("Moving", "0.5, 0.78, 0.2")}
{material("Tongue", "0.8, 0.25, 0.5", GLOW.format("0.45, 0.05, 0.19, 1", 0.35))}
{material("Gold", "0.74, 0.62, 0.29")}
[sub_resource type="PlaneMesh" id="WaterMesh"]
material = ExtResource("water")
size = Vector2(400, 400)
subdivide_width = 160
subdivide_depth = 160

{material("Rock", "0.3, 0.33, 0.33")}
[sub_resource type="SphereMesh" id="HillMesh"]
material = SubResource("Rock")
radius = 1.0
height = 2.0
radial_segments = 14
rings = 7

[sub_resource type="BoxShape3D" id="CheckpointTrigger"]
size = Vector3(2.6, 1.4, 2.6)

[sub_resource type="BoxShape3D" id="ShakeTrigger"]
size = Vector3(3, 3, 3)

'''.replac