"""Build Game/Scenes/Levels/WharfLevel.tscn: the first real level.

    python Tools/build_wharf_level.py

This script owns the scene and overwrites it, so make layout changes here. It stops if the scene was saved
by anything else since the last build. Compare first (Tools/compare_scenes.gd), carry real edits into this
file, then run it with --replace, which keeps a copy in Temp/. The route and the reason
behind each number are in Docs/WharfLevel.md in Git history (deleted 31 December 2026); Game/Tests/WharfLevelCheck.gd drives the real frog
along it. +x is east, +z is south, y is up. Heights are above the wharf deck; the water is at -4.
Everything is about 10 times life size, because the frog is frog-sized.

Rules the layout follows:
  - A jump, the mouth and the tongue reach 10.4 m up, so layers that must stay apart are 12 m or more.
  - The tongue comes back after every wall kick, so any tall plain wall can be climbed. Walls that would
    skip the route are slick: the red shed, the boat's wheelhouse, the tubs, the buoys and the flume.
  - Props are Meshy models from SourceAssets/Props/Wharf over plain solid shapes, so the look can change without
    changing a jump. The boat and the red shed are the exceptions: he walks on the models themselves.
  - A miss lands on a lower layer with a way back in view, or in the water, which returns to a checkpoint.
"""
from datetime import datetime
from pathlib import Path
import hashlib
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Game/Scenes/Levels/WharfLevel.tscn"
LAST = ROOT / "Tools/build_wharf_level.last"  # Fingerprint of the scene this script last wrote.


def fingerprint():
    return hashlib.sha256(OUT.read_text(encoding="utf-8").encode()).hexdigest()


if OUT.exists() and (not LAST.exists() or LAST.read_text().strip() != fingerprint()):
    if "--replace" not in sys.argv:
        sys.exit(f"STOPPED, nothing written: {OUT.name} was saved by something else since the last build, probably Godot.\n"
                 "Compare it first with Tools/compare_scenes.gd, carry real edits into this script, then add --replace.")
    copy = ROOT / f"Temp/WharfLevel-{datetime.now():%Y%m%d-%H%M%S}.tscn"
    copy.parent.mkdir(exist_ok=True)
    copy.write_bytes(OUT.read_bytes())
    print(f"kept the old scene as {copy.relative_to(ROOT)}")
WATER = -4.0
nodes = []
resources = []


def vec(v):
    return "Vector3(" + ", ".join(f"{round(c, 4):g}" for c in v) + ")"


def node(name, kind, parent=".", props="", extra=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"{extra}]\n{props}\n')


PAINTED = {"Planks", "WarmPlanks", "Moving", "Piling", "Slick"}  # Materials made by Tools/paint_wharf_props.py.


def mat(name):
    return f'ExtResource("Painted{name}")' if name in PAINTED else f'SubResource("{name}")'


def box(name, parent, x, y, z, material="WarmPlanks", collide=True, slick=False, ink=False):
    """An axis-aligned block from three (low, high) ranges. ink paints a dark line round its top that resizes with it."""
    center = [(a + b) / 2 for a, b in (x, y, z)]
    size = [b - a for a, b in (x, y, z)]
    node(name, "CSGBox3D", parent, f"position = {vec(center)}\n"
         + ("use_collision = true\n" if collide else "")
         + f'size = {vec(size)}\nmaterial = {mat(material)}' + ('\nmaterial_overlay = ExtResource("InkLid")' if ink else ''), ' groups=["tongue_slick"]' if slick else "")


MODELS = ["Boat", "RedShed", "Cod", "Boot", "FishBox", "LobsterPot", "Buoy", "RopeCoil", "Barrel", "MooringPost", "LongShed",
          "TealShed", "Lantern", "Anchor", "Pulley", "RedShedPanes", "TealShedPanes", "LongShedPanes", "BoatPanes",
          "RedShedSkin", "BigShed", "BigShedPanes", "BigShedSkin", "DressingRopes", "DressingNets", "DressingFlags"]
MADE = ("Boat",)  # Rebuilt up to the frog. The old model stays in Wharf/: make_boat.py reads its solid shape.
WOOD_SHARE = {"FishBox": 0.788}  # How much of a model's width is wood, not rope handles.
SHORE = ["CliffA", "CliffB", "CliffC", "SeaRock"]


def prop(name, parent, model, at, size=(1, 1, 1), turn=0):
    """A model standing on a point. All but the boat and the red shed are 1 x 1 x 1, so size is in metres."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rows = (c * size[0], 0, s * size[2], at[0], 0, size[1], 0, at[1], -s * size[0], 0, c * size[2], at[2])
    basis = [rows[i] for i in (0, 1, 2, 4, 5, 6, 8, 9, 10)] + [rows[i] for i in (3, 7, 11)]
    nodes.append(f'[node name="{name}" parent="{parent}" instance=ExtResource("m_{model}")]\n'
                 f'transform = Transform3D({", ".join(f"{round(v, 4):g}" for v in basis)})\n')


def solid(name, parent, x, y, z, slick=False, radius=None):
    """An unseen solid block, or a drum when given a radius, for a model to dress."""
    size = [b - a for a, b in (x, y, z)]
    shape = f"{name}Solid"
    resources.append(f'[sub_resource type="CylinderShape3D" id="{shape}"]\nheight = {round(size[1], 4)}\nradius = {radius}\n' if radius else
                     f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {vec(size)}\n')
    node(name, "StaticBody3D", parent, f"position = {vec([(a + b) / 2 for a, b in (x, y, z)])}", ' groups=["tongue_slick"]' if slick else "")
    node("Shape", "CollisionShape3D", f"{parent}/{name}", f'shape = SubResource("{shape}")')


def dressed(name, parent, model, x, y, z, slick=False, turn=0, lid=None, layers=1):
    """A solid block that looks like a model, or a stack of them, with an optional flat plank lid."""
    solid(name, parent, x, y, z, slick)
    top = y[1] - (0.16 if lid else 0)
    each = (top - y[0]) / layers
    wide = (x[1] - x[0], z[1] - z[0])
    wood = WOOD_SHARE.get(model, 1)  # The wood fills the block and the rope handles stick out past it.
    for i in range(layers):
        size = (wide[1] / wood, each, wide[0]) if turn % 180 else (wide[0] / wood, each, wide[1])
        prop(f"{name}Model{i + 1}", parent, model, ((x[0] + x[1]) / 2, y[0] + i * each, (z[0] + z[1]) / 2), size, turn + 180 * (i % 2))
        if lid:  # A flat pallet on every layer, because the pots are domed.
            box(f"{name}Lid{i + 1}", parent, x, (y[0] + (i + 1) * each - 0.12, y[0] + (i + 1) * each + 0.16), z, lid, collide=False, ink=True)


def lantern(name, at, tall=1.7):
    prop(name, "Lights", "Lantern", at, (tall * 0.59, tall, tall * 0.54))
    node(f"{name}Light", "OmniLight3D", "Lights", f"position = {vec((at[0], at[1] + tall * 0.6, at[2]))}\n"
         "light_color = Color(1, 0.62, 0.3, 1)\nlight_energy = 3.0\nomni_range = 11.0")


def lamp(name, parent, at, energy, reach):
    """Warm light with no lantern to show for it. A big mesh takes 8 lamps at most, so keep the reach short."""
    node(name, "OmniLight3D", parent, f"position = {vec(at)}\nlight_color = Color(1, 0.7, 0.36, 1)\nlight_energy = {energy}\nomni_range = {reach}")


def slab(name, parent, x, z, top, material="WarmPlanks", thick=0.6):
    box(name, parent, x, (top - thick, top), z, material)


def pad(name, parent, x, z, top, size, material="WarmPlanks"):
    slab(name, parent, (x - size / 2, x + size / 2), (z - size / 2, z + size / 2), top, material)


def edged(name, parent, x, z, top, paint="InkEdge", tall=0.5, rotation=None, local=None):
    """Paint around the rim of a flat top. Visual only, so it never gets in the way of a grab.
    The same thin dark line as box(ink=True). Pale straw edges were tried here and dropped: the developer could not tell what they were."""
    grow = 0.03
    size = (x[1] - x[0] + grow, tall, z[1] - z[0] + grow)
    at = local or ((x[0] + x[1]) / 2, top - tall / 2 + grow / 2, (z[0] + z[1]) / 2)
    node(name, "MeshInstance3D", parent, f"position = {vec(at)}\n" + (f"rotation = {vec(rotation)}\n" if rotation else "")
         + f'scale = {vec(size)}\ncast_shadow = 0\nmesh = SubResource("UnitBox")\nmaterial_override = ExtResource("{paint}")')


def lip(name, parent, x, z, top):
    """Pink strip along a ledge: one solid piece, thin so a pull always ends near enough the top to grab."""
    box(name, parent, x, (top - 0.7, top + 0.015), z, "Tongue")


def ride(name, parent, x, z, top, travel, seconds, pause, parts=None, thick=0.6, model=None, waits=False, slick=False):
    """A ShuttlePlatform. Ranges give its starting place; parts are extra solid blocks on it."""
    center = ((x[0] + x[1]) / 2, top - thick / 2, (z[0] + z[1]) / 2)
    node(name, "AnimatableBody3D", parent, f"position = {vec(center)}\nscript = ExtResource(\"shuttle\")\n"
         f"Travel = {vec(travel)}\nOneWaySeconds = {seconds}\nDockPauseSeconds = {pause}" + ("\nWaitsForRider = true" if waits else ""), ' groups=["tongue_slick"]' if slick else "")
    blocks = [("Wood", x, (top - thick, top), z, "Moving")] + (parts or [])
    for label, bx, by, bz, material in blocks:
        size = vec([b - a for a, b in (bx, by, bz)])
        at = vec([(a + b) / 2 - c for (a, b), c in zip((bx, by, bz), center)])
        shape, mesh = f"{name}{label}Shape", f"{name}{label}Mesh"
        resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {size}\n')
        resources.append(f'[sub_resource type="BoxMesh" id="{mesh}"]\nmaterial = {mat(material)}\nsize = {size}\n')
        node(f"{label}Collision", "CollisionShape3D", f"{parent}/{name}", f'position = {at}\nshape = SubResource("{shape}")')
        if model:
            prop("Model", f"{parent}/{name}", model[0], (0, thick / 2 - model[1][1], 0), model[1])
            continue
        node(f"{label}Mesh", "MeshInstance3D", f"{parent}/{name}", f'position = {at}\nmesh = SubResource("{mesh}")')


def sign(name, parent, position, text, size=60):
    node(name, "Label3D", parent, f"position = {vec(position)}\nbillboard = 1\npixel_size = 0.0055\n"
         f'text = "{text}"\nfont_size = {size}\noutline_size = 14\nvisibility_range_end = 40.0')  # Far signs only add clutter.


def checkpoint(name, position, way_on=None):
    """way_on is a place, from the pad, that the camera faces after a fall. Without one it faces the next checkpoint."""
    node(name, "Area3D", "Checkpoints", f"position = {vec(position)}\ncollision_layer = 0",
         ' groups=["playground_checkpoints"]')
    node("Trigger", "CollisionShape3D", f"Checkpoints/{name}",
         'position = Vector3(0, 0.45, 0)\nshape = SubResource("CheckpointTrigger")')
    node("Spawn", "Marker3D", f"Checkpoints/{name}", "position = Vector3(0, 0.08, 0)")
    if way_on:
        node("WayOn", "Marker3D", f"Checkpoints/{name}", f"position = {vec(way_on)}")
    # Visual only: a solid pad near a lip would sit on the ledge top and stop the grab.
    node("Pad", "CSGBox3D", f"Checkpoints/{name}", 'position = Vector3(0, 0.01, 0)\n'
         'size = Vector3(2.8, 0.03, 2.8)\nmaterial = SubResource("Gold")')


def mote(name, position):
    nodes.append(f'[node name="{name}" parent="Motes" instance=ExtResource("mote")]\nposition = {vec(position)}\n')


def tilted(name, parent, start, end, width, thick=0.5, material="WarmPlanks", offset=(0, 0, 0), slick=False, ink=False):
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
         f'material = {mat(material)}' + ('\nmaterial_overlay = ExtResource("InkLid")' if ink else ''), ' groups=["tongue_slick"]' if slick else "")


def round_box(name, parent, center, radius, y, material, collide=True, slick=False):
    node(name, "CSGCylinder3D", parent, f"position = {vec((center[0], (y[0] + y[1]) / 2, center[1]))}\n"
         + ("use_collision = true\n" if collide else "")
         + f'radius = {radius}\nheight = {round(y[1] - y[0], 4)}\nsides = 24\nmaterial = {mat(material)}',
         ' groups=["tongue_slick"]' if slick else "")


def robot(name, kind, x, y, z, facing=0):
    nodes.append(f'[node name="{name}" parent="Robots" instance=ExtResource("{kind}")]\nposition = {vec((x, y + 0.05, z))}\n'
                 f"rotation = {vec((0, math.radians(facing), 0))}\n")


for g in ["Shore", "Wharf", "Climb", "Boat", "Tubs", "Buoys", "Shed", "Flume", "Shortcut", "Lights", "Signs", "Robots", "Checkpoints", "Motes"]:
    node(g, "Node3D")
nodes.append(f'[node name="Water" type="MeshInstance3D" parent="."]\nposition = {vec((42, WATER, 40))}\n'
             'mesh = SubResource("WaterMesh")\n')

# ---------------------------------------------------------------- the far shore: cliffs, sea rocks and small sheds, to look at only
# Stepped cliffs in two layers, so the far ones fade behind the near ones.
for i, (x, z, model, size, turn) in enumerate([(-108, -52, "CliffA", (50, 50, 48), 20), (-22, -132, "CliffB", (62, 56, 58), 200), (86, -150, "CliffC", (56, 40, 54), 0),
                                               (180, -84, "CliffA", (50, 54, 50), 130), (214, 26, "CliffC", (40, 30, 42), 80), (-138, 66, "CliffB", (46, 40, 46), 60),
                                               (-170, -190, "CliffB", (80, 78, 70), 0), (40, -240, "CliffA", (84, 84, 60), 240), (190, -210, "CliffB", (80, 70, 70), 90)]):
    prop(f"Cliff{i + 1}", "Shore", model, (x, WATER, z), size, turn)
SPRAY = []
for i, (x, z, w, h, turn) in enumerate([(31, -26, 11, 7, 0), (62, -27, 14, 9, 70), (80, -25, 8, 5, 30), (-6, 9, 9, 6, 110), (-7, 24, 12, 8, 10), (92, 22, 12, 7, 200),
                                        (97, 33, 8, 5, 40), (-44, -40, 16, 8, 0), (-22, -62, 15, 9, 90), (112, -66, 18, 9, 20)]):
    prop(f"SeaRock{i + 1}", "Shore", "SeaRock", (x, WATER, z), (w, h, w * 0.85), turn)
    if i < 7:
        SPRAY.append((x + w * 0.1, z + w * 0.42))
for i, (x, z) in enumerate(SPRAY + [(27, 31)]):  # Waves breaking on the rocks and the boat's stern.
    node(f"Spray{i + 1}", "CPUParticles3D", "Shore", f"position = {vec((x, WATER, z))}\namount = 60\nlifetime = {1.5 + i % 3 * 0.25}\nexplosiveness = 0.82\n"
         f"speed_scale = {0.62 + i % 4 * 0.07:.2f}\nrandomness = 0.4\nmesh = SubResource(\"SprayMesh\")\nemission_shape = 3\nemission_box_extents = Vector3(2.6, 0.2, 0.8)\n"
         "direction = Vector3(0.1, 1, 0.25)\nspread = 24.0\ngravity = Vector3(0, -9, 0)\ninitial_velocity_min = 3.5\ninitial_velocity_max = 8.5\n"
         "scale_amount_min = 0.6\nscale_amount_max = 2.4\nscale_amount_curve = SubResource(\"SprayShrink\")\ncast_shadow = 0")
for i, (x, z, model, size, turn) in enumerate([(-34, -46, "LongShed", (24, 18.3, 18.9), 0), (-10, -54, "RedShed", (0.5, 0.5, 0.5), 0), (13, -57, "TealShed", (12, 19.5, 12.5), 0),
                                               (100, -58, "RedShed", (0.55, 0.55, 0.55), -20), (124, -44, "LongShed", (26, 19.8, 20.5), -35), (-55, -26, "TealShed", (13, 21, 13.5), 40)]):
    prop(f"FarShed{i + 1}", "Shore", model, (x, WATER - 1, z), size, turn)
    if model == "RedShed":
        prop(f"FarShed{i + 1}Skin", "Shore", "RedShedSkin", (x, WATER - 1, z), size, turn)
    prop(f"FarShed{i + 1}Panes", "Shore", model + "Panes", (x, WATER - 1, z), size, turn)

node("Gulls", "Node3D", "Shore", 'position = Vector3(44, 48, 22)\nscript = ExtResource("gulls")')
# Slow banks of mist on the water, well outside the route so they never hide a jump.
node("Mist", "CPUParticles3D", "Shore", f"position = {vec((42, WATER + 3, 20))}\namount = 26\nlifetime = 26.0\npreprocess = 26.0\n"
     'mesh = SubResource("MistMesh")\nemission_shape = 6\nemission_ring_axis = Vector3(0, 1, 0)\nemission_ring_height = 2.0\nemission_ring_radius = 130.0\n'
     "emission_ring_inner_radius = 75.0\ndirection = Vector3(1, 0, 0.3)\nspread = 10.0\ngravity = Vector3(0, 0, 0)\ninitial_velocity_min = 0.6\n"
     'initial_velocity_max = 1.6\nscale_amount_min = 0.7\nscale_amount_max = 1.5\ncolor_ramp = SubResource("MistFade")\ncast_shadow = 0')

# ---------------------------------------------------------------- the wharf itself: the ground
W = "Wharf"
# Flat unseen floors. The boards on top are one model, already in place: Tools/build_wharf_boards.gd, which has the same sizes.
solid("SouthDeck", W, (0, 84), (-0.8, 0), (52, 80))
solid("NorthDeck", W, (0, 84), (-0.8, 0), (-20, 14))
solid("WestDeck", W, (0, 25), (-0.8, 0), (14, 30))
nodes.append(f'[node name="Boards" parent="{W}" instance=ExtResource("boards")]\n')
for i, (x, z) in enumerate([(x, z) for z in (53, 79) for x in (2, 22, 42, 62, 82)] + [(x, 13) for x in (32, 52, 72, 82)]
                           + [(x, 29) for x in (2, 13, 24)]):
    round_box(f"Piling{i + 1}", W, (x, z), 0.8, (-9, -0.8), "Piling", collide=False)
for i, (x, z, turn) in enumerate([(21, 78.6, 0), (46, 78.6, 40), (72, 78.6, 0), (3, 53.4, 180), (81, 11.5, 90)]):
    solid(f"Mooring{i + 1}", W, (x - 1, x + 1), (0, 1.9), (z - 1, z + 1), radius=1.05)
    prop(f"Mooring{i + 1}Model", W, "MooringPost", (x, 0, z), (2.2, 2, 2.8), turn)
# Ropes, nets and flags are in one model each, already in place. Build them with Tools/build_wharf_dressing.py.
POSTS = [(1, 56), (1, 63.5), (1, 71.5), (1, 78.6), (83, 56), (83, 67), (83, 78.6)]
for i, (x, z) in enumerate(POSTS):
    round_box(f"RopePost{i + 1}", W, (x, z), 0.45, (-0.8, 3.5 + 0.3 * (i % 3)), "Piling")
for part in ("Ropes", "Nets", "Flags"):
    prop(part, W, f"Dressing{part}", (0, 0, 0))
# Look only, and off the exact landing spots so a jump is still judged against dry boards.
for i, (x, z, wide, deep, turn) in enumerate([(11.5, 74.5, 5, 3.4, 20), (26, 71, 7, 4.2, -15), (36, 65.5, 4.5, 3, 40), (47, 73, 8, 4.6, 10), (58, 66, 5, 3.6, -30), (69, 72.5, 7, 4, 25),
                                              (10, 57.5, 4.4, 3, 0), (76, 58, 5.5, 3.6, 60), (5.5, 20, 4.4, 6, 10), (21, 10, 6, 3.6, -10), (33, 3, 5.5, 4, 30), (65, 6, 8, 4.6, 0), (74, -8, 6, 4.4, 45)]):
    node(f"Puddle{i + 1}", "MeshInstance3D", W, f"position = {vec((x, 0.02, z))}\nrotation = {vec((0, math.radians(turn), 0))}\nscale = {vec((wide, 1, deep))}\n"
         'cast_shadow = 0\nmesh = SubResource("UnitPlane")\nmaterial_override = ExtResource("Puddle")')
solid("Anchor", W, (73, 77), (0, 7), (65.6, 66.4))
prop("AnchorModel", W, "Anchor", (75, -0.2, 66), (5.8, 7.4, 2), 0)

# ---------------------------------------------------------------- 1-4. boot, rope, boxes, pots
C = "Climb"
solid("BootFoot", C, (14, 19), (0, 1.5), (66.6, 69.4))
solid("BootLeg", C, (14, 16.8), (1.5, 3.3), (66.6, 69.4))
prop("BootModel", C, "Boot", (16.5, 0, 68), (5, 3.65, 2.8))
round_box("BootLid", C, (15.5, 68.12), 1.05, (3.04, 3.28), "WarmPlanks", collide=False)  # Added by the developer.
solid("RopeCoil", C, (15.8, 21), (0, 1.8), (57.4, 62.6), radius=2.5)
prop("RopeCoilModel", C, "RopeCoil", (18.4, 0, 59.1), (5.3, 1.8, 6.6))
round_box("RopeCoilLid", C, (18.4, 60), 1.9, (1.4, 1.72), "WarmPlanks", collide=False)  # Something flat to stand on across the hole.
for i, (x, z) in enumerate([((22.5, 30), (56, 60.5)), ((33, 41), (55, 59.5)), ((45, 53), (57, 61.5))]):
    dressed(f"FishBox{i + 1}", C, "FishBox", x, (0, 3), z, lid="WarmPlanks")
POTS = 8.0
dressed("LobsterPot1", C, "LobsterPot", (57.5, 61.5), (0, 4), (54, 59), turn=90, lid="WarmPlanks")
dressed("LobsterPot2", C, "LobsterPot", (61.5, 69), (0, POTS), (53, 59), lid="WarmPlanks", layers=2)
lip("PotTag", C, (61.46, 62.06), (55, 58), POTS)

# ---------------------------------------------------------------- 5-6. the plank and the boat
# He walks on the boat model itself. Its deck is 5 at the lowest and rises to both ends; the rails are 7.3 to 8.8.
BOAT = 5.0
B = "Boat"
prop("Model", B, "Boat", (53, BOAT - 10.35, 27))
prop("Panes", B, "BoatPanes", (53, BOAT - 10.35, 27))
lamp("WheelhouseGlow", B, (47.6, BOAT + 7, 27), 2.5, 9)
tilted("Plank", B, (65, POTS, 53.4), (65, 7.66, 33.4), 2.2, material="WarmPlanks", ink=True)
for i, (x, y, z) in enumerate([(63.6, 5.3, 21.6), (49.5, 5, 21.6)]):
    solid(f"Barrel{i + 1}", B, (x - 1.2, x + 1.2), (y - 0.3, y + 2.2), (z - 1.2, z + 1.2), radius=1.25)
    prop(f"Barrel{i + 1}Model", B, "Barrel", (x, y - 0.3, z), (2.6, 2.5, 2.6), 40 * i)
dressed("SternBox", B, "FishBox", (30.1, 31.6), (6.2, 7.6), (25.3, 28.7), turn=90, lid="WarmPlanks")
robot("BoatClocker1", "clocker", 59, 5.3, 21.5, 90)
robot("BoatClocker2", "clocker", 40, 5.6, 22.4, 90)
robot("BoatStamper", "stamper", 56.5, 5.9, 27, 90)
robot("WharfClocker", "clocker", 38, 0, 66, -90)
robot("WharfClocker2", "clocker", 33.95, 0, 71.71, -90)
robot("WharfClocker3", "clocker", 56.45, 0, 71.71, -90)

# Hard way over the water: zip, bounce, zip, up two hanging robots (the developer took the middle one out). They come back after a few seconds.
node("Chain", "Node3D", ".", 'script = ExtResource("respawn")\nRobot = ExtResource("lookout")')
for i, y, z in [(1, 1.6, 47), (3, 6.2, 37.6)]:
    nodes.append(f'[node name="Lookout{i}" parent="Chain" instance=ExtResource("lookout")]\nposition = {vec((55, y, z))}\n')
# ---------------------------------------------------------------- 7. between the wet tubs
T = "Tubs"
TUBS = 17.0
for side, z in (("North", (17, 21)), ("South", (25, 29))):  # True size, 8.5 m tall, so never scaled.
    solid(f"Tub{side}", T, (18, 24), (0, TUBS), z, slick=True)
    for i in range(2):
        prop(f"Tub{side}Model{i + 1}", T, "CarvedTub", (21, i * TUBS / 2, sum(z) / 2), turn=180 * i)
dressed("ShaftFloor", T, "FishBox", (17, 25), (0, BOAT), (21, 25), lid="WarmPlanks", layers=2)
box("Shelf", T, (18, 19.8), (10.5, 11), (21, 25), "WarmPlanks")
edged("ShelfEdge", T, (19.1, 19.8), (21, 25), 11)
dressed("BackStep2", T, "FishBox", (13.5, 17), (0, 3.3), (21, 25), turn=90, lid="WarmPlanks")
dressed("BackStep1", T, "FishBox", (10, 13.5), (0, 1.6), (21, 25), turn=90, lid="WarmPlanks")

# ---------------------------------------------------------------- 8. the hanging buoys
# The last one swings from side to side, so the jump has to be timed.
ride("SwingBuoy", "Buoys", (40.5, 43.5), (9.6, 12.6), 19.0, (0, 0, 5), 2.2, 0.5, thick=0.9, model=("Buoy", (3.5, 3.3, 3.5)), slick=True)
round_box("SwingRope", "Buoys/SwingBuoy", (0, 0), 0.12, (0.4, 24), "Rope", collide=False)
for i, (x, z, top) in enumerate([(28.4, 19, 17.0), (35, 14.4, 18.0)]):
    solid(f"Buoy{i + 1}", "Buoys", (x - 1.5, x + 1.5), (top - 0.9, top), (z - 1.5, z + 1.5), slick=True, radius=1.6)
    prop(f"Buoy{i + 1}Model", "Buoys", "Buoy", (x, top - 3.2, z), (3.4, 3.2, 3.4))
    round_box(f"BuoyRope{i + 1}", "Buoys", (x, z), 0.12, (top, 40), "Rope", collide=False)

# ---------------------------------------------------------------- 9-10. the shed, its hoist and the loft
S = "Shed"
LOFT = 27.0
# The stepped shed has real rooms. Its loft floor is at 27, the front wall at z 3.0, and the loft doorway runs from x 45 to 49.7,
# so it opens onto both the porch and the hoist.
SHED = (40.4, -3.07)
RIDGE = 47.4  # The top roof's ridge and the crane beam are above this x.
prop("Model", S, "BigShed", (SHED[0], -0.05, SHED[1]))  # A hair low, so the loft floor below hides the model's own.
prop("Panes", S, "BigShedPanes", (SHED[0], -0.05, SHED[1]))
prop("Skin", S, "BigShedSkin", (SHED[0], -0.05, SHED[1]))  # Lapped boards over the model. Look only.
for label, at in [("A", (30, 17, -3)), ("B", (39, 17, 4.6)), ("C", (38, 30.5, -2))]:  # Lamplight falling out of the windows onto the walls.
    lamp(f"WindowSpill{label}", S, at, 2.2, 7)
nodes.append('[node name="StaticBody3D" parent="Shed/Model/Legs" index="0" groups=["tongue_slick"]]\n')
box("LoftFloor", S, (40.7, 54), (LOFT - 0.9, LOFT), (-10.1, 2.9), "WarmPlanks")
box("DoorSill", S, (45.1, 49.7), (LOFT - 0.6, LOFT), (2.9, 3.7), "WarmPlanks")
box("Porch", S, (39, 46.2), (LOFT - 0.6, LOFT), (3.7, 8.6), "WarmPlanks")
edged("PorchEdge", S, (39, 46.2), (3.7, 8.6), LOFT, tall=0.6)
edged("DoorEdge", S, (46.2, 49.7), (2.9, 3.7), LOFT)  # Step off the hoist here.
prop("CodModel", S, "Cod", (RIDGE, 38.1, -2), (24, 16.2, 7.5))
prop("PulleyModel", S, "Pulley", (RIDGE, 30.4, 8.9), (2.2, 9, 1.9))
# It waits below for him, and at the top until he steps off, so a slow player never misses it.
ride("Hoist", S, (46.4, 52.4), (3.9, 8.6), 19.0, (0, LOFT - 19.0, 0), 3.0, 0.8, waits=True)
edged("Edge", "Shed/Hoist", (46.4, 52.4), (3.9, 8.6), 0, tall=0.6, local=(0, 0.015, 0))
nodes.append(f'[node name="LoftLamp" type="OmniLight3D" parent="Shed"]\nposition = {vec((48, LOFT + 6, -3))}\n'
             "light_color = Color(1, 0.84, 0.68, 1)\nlight_energy = 6.0\nomni_range = 20.0\n")
nodes.append(f'[node name="Star" parent="Motes" instance=ExtResource("lantern")]\n'
             f"position = {vec((48, LOFT + 1.5, -8.6))}\n")
# She points to her right, so the squeezebox must be on that side of her.
nodes.append('[node name="OrcaGirl" parent="." node_paths=PackedStringArray("Gift") instance=ExtResource("orca")]\n'
             f"transform = Transform3D(-0.76604, 0, 0.64279, 0, 1, 0, -0.64279, 0, -0.76604, 50.7, {LOFT}, -5.4)\n"
             'Gift = NodePath("../Motes/Star")\n')

# ---------------------------------------------------------------- 11. the fish flume home, and the plank it shakes loose
F = "Flume"
TURN, END = 21.8, 15.0
def west(z):
    """A point on the west flume's floor."""
    return (6.5, round(TURN + (END - TURN) * (z - 9) / 47, 4), z)


# Two sections have dropped out over the water. A fall there goes back to the loft.
for label, a, b in [("North", (39.2, LOFT, 5.5), (10, TURN, 5.5)), ("West1", west(9), west(24)), ("West2", west(29), west(38)), ("West3", west(44), west(56))]:
    tilted(f"{label}Floor", F, a, b, 3.4, material="Slick", slick=True)
    for side in (-1, 1):
        tilted(f"{label}Side{'A' if side < 0 else 'B'}", F, a, b, 0.4, thick=1.3, material="Slick", offset=(side * 1.7, 0.9), slick=True)
box("TurnFloor", F, (4.4, 10), (TURN - 0.5, TURN), (3.6, 9), "Slick", slick=True)
box("TurnNorth", F, (4.4, 10), (TURN, TURN + 1.2), (3.4, 3.8), "Slick", slick=True)
box("TurnWest", F, (4.4, 4.8), (TURN, TURN + 1.2), (3.8, 9), "Slick", slick=True)
box("LoosePlank", "Shortcut", (13, 16), (-0.42, 0.02), (28.5, 53.5), "WarmPlanks")
node("Shake", "Area3D", "Shortcut", f'position = {vec((6.5, END + 1.6, 52))}\ncollision_layer = 0\n'
     'script = ExtResource("loose")\nPiece = NodePath("../LoosePlank")', ' node_paths=PackedStringArray("Piece")')
node("Trigger", "CollisionShape3D", "Shortcut/Shake", 'shape = SubResource("ShakeTrigger")')

# ---------------------------------------------------------------- words, checkpoints, breadcrumbs
sign("StartSign", "Signs", (11.5, 3.4, 62), "Get to the loft under the big cod")
sign("PotSign", "Signs", (58.5, 6.6, 53.4), "Pink tag: shoot it", 48)
sign("TubSign", "Signs", (26.5, 8.2, 27.6), "Wet tubs: the tongue slips off.\\nKick between them", 48)
sign("HoistSign", "Signs", (49.4, 21.6, 9.4), "Ride it up", 48)
sign("FlumeSign", "Signs", (42.5, 29.6, 6.5), "Way home. Mind the gaps!", 48)
sign("ChainSign", "Signs", (52.5, 5.4, 51.5), "Hard: shoot, bounce, shoot", 48)
for name, at, way_on in [("Start", (7, 0, 70), (11.4, 0, -10)), ("Pots", (66.5, POTS, 56), None), ("Boat", (65, 5.62, 30), None),
                         ("Tubs", (24, BOAT, 23), (-3, 0, 0)), ("Loft", (48, LOFT, -1), (0, 0, -7.6))]:
    checkpoint(name, at, way_on)
for i, at in enumerate([(20.6, 0, 65), (68.2, POTS, 58.2), (28.4, 7.4, 24.4), (24.2, 0, 32.5), (52.6, LOFT, -5)]):
    lantern(f"Lantern{i + 1}", at)
# Flies are hints, not a line: three point at the next thing, one marks a turn or a look up, none where the way is plain.
for i, at in enumerate([(15.9, 1.9, 62.2), (16.8, 2.7, 61.5), (17.7, 3.1, 60.8),  # Onto the rope coil.
                        (60.6, 7.2, 56.5),  # Look up: the pink tag.
                        (65, 9, 49),  # Turn: along the plank.
                        (58, 6.2, 31.7),  # Turn: down the boat.
                        (28, 9.2, 24.9),  # Over the stern.
                        (22.4, 8.5, 23), (22.4, 11, 23), (22.4, 13.5, 23),  # Up between the tubs.
                        (25, 19, 19.5), (26.3, 19.6, 19.3), (27.6, 19.2, 19.1),  # Out to the first buoy.
                        (42, 20.2, 13.6),  # From the swinging buoy to the hoist.
                        (28, 26.2, 5.5), (6.5, 21.6, 26.5),  # Down the flume, and its first gap.
                        (55, 6, 44.6), (55, 8.3, 39.9),  # The harder way, by the Lookouts.
                        (15.4, 4.6, 68)]):  # On top of the boot, for the curious.
    mote(f"Mote{i + 1:02}", at)


def material(name, color, extra=""):
    return (f'[sub_resource type="StandardMaterial3D" id="{name}"]\n'
            f"albedo_color = Color({color}, 1)\nroughness = 0.85\n{extra}\n")


GLOW = "emission_enabled = true\nemission = Color({})\nemission_energy_multiplier = {}\n"
EXTERNAL = "\n".join([f'[ext_resource type="PackedScene" path="res://Assets/Props/{"Made" if m in MADE else "Wharf"}/{m}.glb" id="m_{m}"]' for m in MODELS]
                     + ['[ext_resource type="PackedScene" path="res://Assets/Props/Carved/CarvedTub.glb" id="m_CarvedTub"]']
                     + [f'[ext_resource type="PackedScene" path="res://Assets/Props/Shore/{m}.glb" id="m_{m}"]' for m in SHORE]
                     + [f'[ext_resource type="Material" path="res://Assets/Materials/{p}.tres" id="{p}"]' for p in ["InkLid", "InkEdge", "Puddle"] + [f"Painted{m}" for m in sorted(PAINTED)]])
HEADER = f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/Playground.cs" id="level"]
[ext_resource type="Script" path="res://Scripts/Levels/ShuttlePlatform.cs" id="shuttle"]
[ext_resource type="Script" path="res://Scripts/Levels/ShakenLoose.cs" id="loose"]
[ext_resource type="Script" path="res://Scripts/Levels/RobotRespawner.cs" id="respawn"]
[ext_resource type="Script" path="res://Scripts/Levels/Gulls.cs" id="gulls"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Lookout.tscn" id="lookout"]
[ext_resource type="Environment" path="res://Scenes/Levels/WharfClear.tres" id="clear"]
[ext_resource type="Script" path="res://Scripts/Styles/CrookedShapes.cs" id="crooked"]
[ext_resource type="Material" path="res://Assets/Materials/RegularWater.tres" id="water"]
[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
[ext_resource type="PackedScene" path="res://Scenes/Effects/FrogEffects.tscn" id="frog_effects"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/LanternReward.tscn" id="lantern"]
[ext_resource type="PackedScene" path="res://Scenes/Characters/OrcaGirl.tscn" id="orca"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Clocker.tscn" id="clocker"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Stamper.tscn" id="stamper"]
[ext_resource type="PackedScene" path="res://Assets/Props/Wharf/WharfBoards.scn" id="boards"]

{EXTERNAL}

{material("Rope", "0.62, 0.52, 0.37")}
{material("Tongue", "0.8, 0.25, 0.5", GLOW.format("0.45, 0.05, 0.19, 1", 0.35))}
{material("Gold", "0.74, 0.62, 0.29")}
[sub_resource type="PlaneMesh" id="WaterMesh"]
material = ExtResource("water")
size = Vector2(760, 760)
subdivide_width = 250
subdivide_depth = 250

[sub_resource type="Gradient" id="MistDisc"]
offsets = PackedFloat32Array(0, 0.45, 1)
colors = PackedColorArray(1, 1, 1, 1, 1, 1, 1, 0.42, 1, 1, 1, 0)

[sub_resource type="GradientTexture2D" id="MistPicture"]
gradient = SubResource("MistDisc")
width = 128
height = 128
fill = 1
fill_from = Vector2(0.5, 0.5)
fill_to = Vector2(1, 0.5)

[sub_resource type="StandardMaterial3D" id="SprayMaterial"]
transparency = 1
shading_mode = 0
albedo_color = Color(0.88, 0.92, 0.88, 0.8)
albedo_texture = SubResource("MistPicture")
billboard_mode = 3
billboard_keep_scale = true

[sub_resource type="PlaneMesh" id="UnitPlane"]
size = Vector2(1, 1)

[sub_resource type="BoxMesh" id="UnitBox"]
size = Vector3(1, 1, 1)

[sub_resource type="QuadMesh" id="SprayMesh"]
material = SubResource("SprayMaterial")
size = Vector2(1, 1)

[sub_resource type="Curve" id="SprayShrink"]
_data = [Vector2(0, 0.6), 0.0, 0.0, 0, 0, Vector2(0.3, 1), 0.0, 0.0, 0, 0, Vector2(1, 0), 0.0, 0.0, 0, 0]
point_count = 3

[sub_resource type="Gradient" id="MistFade"]
offsets = PackedFloat32Array(0, 0.3, 0.7, 1)
colors = PackedColorArray(1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0)

[sub_resource type="StandardMaterial3D" id="MistMaterial"]
transparency = 1
shading_mode = 0
vertex_color_use_as_albedo = true
albedo_color = Color(0.58, 0.56, 0.7, 0.22)
albedo_texture = SubResource("MistPicture")
billboard_mode = 3
billboard_keep_scale = true

[sub_resource type="QuadMesh" id="MistMesh"]
material = SubResource("MistMaterial")
size = Vector2(70, 15)

[sub_resource type="BoxShape3D" id="CheckpointTrigger"]
size = Vector3(2.6, 1.4, 2.6)

[sub_resource type="BoxShape3D" id="ShakeTrigger"]
size = Vector3(3, 3, 3)

'''.replace("roughness = 0.85\nroughness", "roughness")
YAW = math.radians(-40)
# Bends the buildings and props as the level loads; the editor shows them straight.
CROOKED = '[node name="CrookedShapes" type="Node" parent="."]\nscript = ExtResource("crooked")\nStartAmount = 1.0\n\n'
SCENE = f'''[node name="WharfLevel" type="Node3D"]
script = ExtResource("level")
FallHeight = {WATER - 0.4}
SplashTime = 0.7

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = ExtResource("clear")

[node name="Sun" type="DirectionalLight3D" parent="."]
rotation = {vec((math.radians(-27), math.radians(-62), 0))}
light_color = Color(1, 0.95, 0.86, 1)
light_energy = 1.7
shadow_enabled = true
directional_shadow_max_distance = 120.0

'''
PLAYER = f'''
[node name="Player" parent="." instance=ExtResource("player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 7, 0.04, 70)

[node name="CameraPivot" parent="Player"]
transform = Transform3D({math.cos(YAW):.6f}, 0, {math.sin(YAW):.6f}, 0, 1, 0, {-math.sin(YAW):.6f}, 0, {math.cos(YAW):.6f}, 0, 1.26, 0)

[node name="SpringArm3D" parent="Player/CameraPivot"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)

[node name="VisualRoot" parent="Player" index="3"]
rotation = Vector3(0, 3.141593, 0)

[node name="FrogEffects" parent="." instance=ExtResource("frog_effects")]

[node name="HUD" type="CanvasLayer" parent="."]

[node name="Status" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 14.0
theme_override_font_sizes/font_size = 18
text = "Checkpoint: Start | R / falls return here"

[node name="Rewards" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 40.0
theme_override_font_sizes/font_size = 18
text = "Flies: 0"

{CROOKED}[editable path="Boat/Model"]
[editable path="Shed/Model"]
[editable path="Player"]
'''
OUT.write_text(HEADER + "\n".join(resources) + "\n" + SCENE + "\n".join(nodes) + PLAYER,
               encoding="utf-8", newline="\n")
LAST.write_text(fingerprint() + "\n", newline="\n")
print(f"wrote {OUT.relative_to(ROOT)} ({len(nodes)} nodes)")
