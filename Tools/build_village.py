"""Build the outport village greybox, Game/Scenes/Levels/Village.tscn.

    python Tools/build_village.py             build it
    python Tools/build_village.py --replace   also when Godot saved it since; keeps a copy in Temp/

This script owns the scene and overwrites it, so make layout changes here. What it is for and what is built is in
Docs/VillageLevel.md in Git history (deleted 31 December 2026). Game/Tests/VillageLevelCheck.gd drives the real frog through it and reads places from the scene.
It uses the pieces of build_big_playground.py and build_challenges.py.

Places are written as on the map (Tools/draw_village_map.py): x east, y north, then the height. at() turns them into
Godot's x, y up, z south. Turns are degrees to the left, seen from above. The shore is height 0.

Reach (Docs/LevelCheatSheet.md): ledge 3.7 m, side somersault and ledge 5.4 m, a jump and a tongue shot 11.9 m straight
up. The rooftop chain hangs higher than that over everything he can stand on near its second half.
"""
from datetime import datetime
import json
import math
import random
import re
import sys

import build_big_playground as big
import build_challenges as basis
from build_big_playground import beam, crew, hook, leg, sign
from build_challenges import ROOT, group, material, node, nodes, resources, vec
from build_retro_challenges import block

SCENE = ROOT / "Game/Scenes/Levels/Village.tscn"
LAST = ROOT / "Tools/build_village.last"
SEA, FALL, BED = -1.5, -2, -6
COLOR = {
    "Rock": "0.69, 0.47, 0.42", "RedRock": "0.64, 0.36, 0.34", "Sand": "0.76, 0.68, 0.55", "Grass4": "0.67, 0.75, 0.47",
    "Grass9": "0.59, 0.71, 0.41", "Grass14": "0.5, 0.64, 0.36", "HillGreen": "0.27, 0.42, 0.24", "Spruce": "0.2, 0.38, 0.26",
    "Lane": "0.7, 0.58, 0.42", "Hay": "0.78, 0.66, 0.26", "Red": "0.78, 0.22, 0.2", "DarkRed": "0.62, 0.17, 0.14",
    "Yellow": "0.92, 0.72, 0.22", "Teal": "0.18, 0.56, 0.54", "Blue": "0.22, 0.43, 0.74", "Orange": "0.9, 0.48, 0.18",
    "Plum": "0.55, 0.33, 0.62", "White": "0.86, 0.87, 0.86", "Grey": "0.66, 0.65, 0.63", "Roof": "0.33, 0.34, 0.42",
    "Wood": "0.72, 0.56, 0.38", "Glass": "0.99, 0.93, 0.62", "Brick": "0.66, 0.32, 0.26",
    "Goal1": "0.77, 0.2, 0.18", "Goal2": "0.84, 0.16, 0.51", "Goal3": "0.15, 0.38, 0.75", "Goal4": "0.47, 0.27, 0.67", "Goal5": "0.89, 0.47, 0.09"}

# ---------------------------------------------------------------- the land, from the map, 14 m further east behind the start

SHORE = [(-72, 70), (-72, 10), (-62, -4), (-66, -16), (-57, -12), (-55, -27), (-48, -16), (-45, -32), (-41, -32), (-37, -19), (-30, -13), (-20, -9),
         (-8, -5), (6, -6), (20, -9), (33, -15), (44, -24), (51, -36), (55, -52), (96, -66), (96, 70)]
BEACH = [(-14, -6), (-8, -5), (6, -6), (20, -9), (33, -15), (44, -24), (51, -36), (55, -52), (62, -50), (58, -34), (51, -19), (39, -8), (24, -1), (6, 2), (-12, 1)]
STEP4 = [(-68, 70), (-66, 14), (-54, 2), (-46, -7), (-34, -7), (-16, 3), (8, 4), (26, 1), (41, -6), (54, -17), (61, -33), (82, -44), (96, -50), (96, 70)]
# The two upper steps are cut back below the start, so that he sees the beach.
STEP9 = [(-64, 70), (-58, 22), (-40, 13), (-14, 15), (14, 14), (36, 8), (55, 1), (69, -15), (84, -27), (96, -34), (96, 70)]
STEP14 = [(8, 70), (10, 36), (24, 24), (46, 20), (60, 10), (67.5, -3), (82, -12), (96, -20), (96, 70)]
CLIFF = [(60, -34), (82, -44), (96, -50), (96, -66), (55, -52)]
HILL = [(-66, 70), (-60, 58), (-38, 61), (-16, 57), (8, 53), (34, 52), (60, 44), (82, 30), (96, 22), (96, 70)]
# The lighthouse stands on the edge: the east side of the tower drops straight into the sea.
ISLE = [(-36, -50), (-30, -41), (-22, -38.5), (-20.5, -42), (-19, -49), (-17, -58), (-21, -64), (-25, -67), (-33, -63)]
TOWER = (-21, -53)
WIDE = 4.0  # Lanes.
START, VIEW = (68.5, 0.5), 200  # Where he starts and the way he looks, in degrees on the map.


def toward(x, y, degrees, far, side=0.0):
    """A place that many metres along a direction, and that many to its left."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return x + c * far - s * side, y + s * far + c * side


# A narrow ridge, 4 m over the road, so that the camera 10 m behind him looks down past its sides to the beach.
LOOKOUT = [toward(*START, VIEW, *p) for p in ((1.8, -1.6), (-3, -2.6), (-16, -3.5), (-18, 3), (-4, 2.4), (1.8, 1.6))]


def inside(p, shape):
    hit = False
    for (ax, ay), (bx, by) in zip(shape, shape[1:] + shape[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def ground(x, y):
    for shape, high in ((LOOKOUT, 18), (STEP14, 14), (STEP9, 9), (STEP4, 4)):
        if inside((x, y), shape):
            return high
    return 0


def at(x, y, high=None):
    return (x, ground(x, y) if high is None else high, -y)


# ---------------------------------------------------------------- pieces


def prism(path, points, low, high, color, cuts=(), collide=True):
    """Level ground or a rock: an outline on the map between two heights. cuts = outlines to leave open, down to a height."""
    parent, name = path.split("/")
    flat = ", ".join(f"{c:.4g}" for p in points for c in p)
    node(name, "CSGPolygon3D", parent, f"position = {vec((0, high, 0))}\nrotation = {vec((-math.pi / 2, 0, 0))}\n" + ("use_collision = true\n" if collide else "")
         + f'polygon = PackedVector2Array({flat})\ndepth = {high - low:g}\nmaterial = SubResource("{color}")')
    for i, (outline, floor) in enumerate(cuts):
        flat = ", ".join(f"{c:.4g}" for p in outline for c in p)
        node(f"Cut{i + 1}", "CSGPolygon3D", path, f"position = {vec((0, 0, 1))}\noperation = 2\npolygon = PackedVector2Array({flat})\n"
             f'depth = {high - floor + 1:g}\nmaterial = SubResource("{color}")')


def strip(a, b, wide):
    """The outline of a straight piece of lane."""
    turn = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return [toward(*a, turn, 0, -wide / 2), toward(*b, turn, 0, -wide / 2), toward(*b, turn, 0, wide / 2), toward(*a, turn, 0, wide / 2)]


def wedge(path, a, b, wide, base, color="Lane"):
    """A solid slope from a to b = (x, y, height)."""
    parent, name = path.split("/")
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    turn = math.atan2(b[1] - a[1], b[0] - a[0])
    x, y = toward(a[0], a[1], math.degrees(turn), 0, -wide / 2)  # The outline runs along local x and is pulled out to local -z, his left.
    node(name, "CSGPolygon3D", parent, f"position = {vec((x, 0, -y))}\nrotation = {vec((0, turn, 0))}\nuse_collision = true\n"
         f"polygon = PackedVector2Array(0, {base:g}, {length:.4g}, {base:g}, {length:.4g}, {b[2]:g}, 0, {a[2]:g})\ndepth = {wide:g}\n"
         f'material = SubResource("{color}")')


def lane(name, *points):
    """A painted strip on level ground. Only to look at."""
    for i, (a, b) in enumerate(zip(points, points[1:])):
        high = ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        prism(f"Lanes/{name}{i + 1}", strip(a, b, WIDE), high - 0.1, high + 0.03 + 0.004 * i, "Lane", collide=False)


def house(name, x, y, size, turn, color, eave, rise=0.8, base=None, wet=False, roof="Roof", windows=True):
    """A plain house with a low roof he can run over, level along all four edges. size = (along local x, along local y); the ridge follows the longer one.
    eave = height of the roof's edge. The top 0.7 m is one solid piece with the roof, so a pull ends in a ledge grab.
    wet = the height from which its paint is shiny and the tongue slips. Marker Top is the middle of the ridge."""
    base = min(ground(*toward(x, y, turn, u * size[0] / 2, v * size[1] / 2)) for u in (-1, 1) for v in (-1, 1)) if base is None else base
    path = f"Houses/{name}"
    node(name, "Node3D", "Houses", f"position = {vec((x, 0, -y))}\nrotation = {vec((0, math.radians(turn), 0))}")
    along_x = size[0] >= size[1]
    half, long = (size[1] / 2, size[0]) if along_x else (size[0] / 2, size[1])
    lie = f"position = {vec((long / 2, 0, 0) if along_x else (0, 0, long / 2))}\n" + (f"rotation = {vec((0, math.pi / 2, 0))}\n" if along_x else "")

    def part(label, points, paint, slick=False):
        flat = ", ".join(f"{c:.4g}" for p in points for c in p)
        node(label, "CSGPolygon3D", path, f'{lie}use_collision = true\npolygon = PackedVector2Array({flat})\ndepth = {long:g}\nmaterial = SubResource("{paint}")',
             ' groups=["tongue_slick"]' if slick else "")

    square = lambda low, high: [(-half, low), (half, low), (half, high), (-half, high)]
    gable = [(-half, eave - 0.7), (half, eave - 0.7), (half, eave), (0, eave + rise), (-half, eave)]
    part("Walls", square(base - 1, eave - 0.7 if wet is False else wet), color)
    if wet is not False:
        part("Wet", square(wet, eave - 0.7), "Wet" + color, True)
    part("Roof", gable, roof, wet is not False)
    if rise:  # Slope the ends too: he cannot grab an edge that slants along his hands.
        end, ridge = long / 2, max(0.01, long / 2 - half)
        flat = ", ".join(f"{c:.4g}" for p in [(-end, eave - 1), (end, eave - 1), (end, eave), (ridge, eave + rise), (-ridge, eave + rise), (-end, eave)] for c in p)
        node("Ends", "CSGPolygon3D", f"{path}/Roof", f"position = {vec((half + 0.1, 0, -long / 2))}\nrotation = {vec((0, math.pi / 2, 0))}\noperation = 1\n"
             f'polygon = PackedVector2Array({flat})\ndepth = {2 * half + 0.2:g}\nmaterial = SubResource("{roof}")')
    node("Top", "Marker3D", path, f"position = {vec((0, eave + rise, 0))}")
    if not windows:
        return
    # Doors and windows, for the size of things. Only to look at.
    for side in (-1, 1):
        for i in range(max(1, int((eave - base - 1) // 3.6))):
            for j in (-1, 0, 1):
                door = i == 0 and j == 0
                wide, high, low = (1.7, 2.8, base) if door else (1.3, 1.5, base + 1.4 + 3.6 * i)
                spot, thick = j * long * 0.3, 0.06
                place = (spot, low + high / 2, side * half) if along_x else (side * half, low + high / 2, spot)
                node(f"Pane{'A' if side < 0 else 'B'}{i}{j + 1}", "CSGBox3D", path, f"position = {vec(place)}\n"
                     f'size = {vec((wide, high, thick) if along_x else (thick, high, wide))}\nmaterial = SubResource("{"Wood" if door else "White"}")')


def deck(path, x, y, size, top, turn=0.0, color="Wood", thick=0.7):
    block(path, (x, top - thick / 2, -y), (size[0], thick, size[1]), math.radians(turn), color)


def rock(name, x, y, high, rng, wide=1.0, base=None):
    base = ground(x, y) if base is None else base
    prism(f"Rocks/{name}", [(x + rng.uniform(2.2, 3.6) * wide * math.cos(k * 1.05), y + rng.uniform(1.6, 2.8) * wide * math.sin(k * 1.05)) for k in range(6)],
          base - 1, base + high, "RedRock")


def model(name, scene, x, y, turn, high=None):
    nodes.append(f'[node name="{name}" parent="Props" instance=ExtResource("{scene}")]\nposition = {vec(at(x, y, high))}\nrotation = {vec((0, math.radians(turn), 0))}\n')


def rest(name, x, y, way, high=None):
    """A checkpoint. After a fall he looks along way = (east, north)."""
    big.TURN[name] = 0
    big.rest(name, name, at(x, y, high), (way[0], -way[1]))


def station(name, x, y, way, high=None):
    big.TURN[name] = 0
    big.station(name, at(x, y, high), (way[0], -way[1]))


def mark(number, name, x, y, text, high=None):
    """An empty, marked place where a goal will be built."""
    place = at(x, y, high)
    node(f"Goal{number}", "Marker3D", "Goals", f"position = {vec(place)}", ' groups=["village_goal"]')
    node("Disc", "CSGCylinder3D", f"Goals/Goal{number}", f'position = Vector3(0, 0.03, 0)\nradius = 1.8\nheight = 0.06\nsides = 28\nmaterial = SubResource("Goal{number}")')
    sign(f"Goals/{name}", (place[0], place[1] + 4.2, place[2]), text, 60)


def flies(*places):
    big.TURN["Level"] = 0
    big.flies("Level", *[at(*p) for p in places])


# ---------------------------------------------------------------- LAND


def land():
    group("Land", "Lanes", "Rocks", "Trees")
    cut = WIDE + 0.6
    prism("Land/Shore", SHORE, BED, 0, "Rock")
    prism("Land/Beach", BEACH, -0.1, 0.03, "Sand", collide=False)
    prism("Land/Step4", STEP4, -0.5, 4, "Grass4", [(strip((-26.8, -3), (-30.5, -11), cut), 0), (strip((-42, -4), (-53, -6), cut), 0), (strip((10, 6), (9, -3), cut), 0)])
    prism("Land/Step9", STEP9, 3.5, 9, "Grass9", [(strip((33, 13.4), (19, 9), cut), 4), (strip((-16, 24), (-14, 7), cut), 4)])
    prism("Land/Step14", STEP14, 8.5, 14, "Grass14", [(strip((50, 19), (36, 16), cut), 9)])
    prism("Land/Lookout", LOOKOUT, 13.5, 18, "RedRock")
    prism("Land/Cliff", CLIFF, -1, 12, "HillGreen")
    prism("Land/Hill1", HILL, 8, 24, "HillGreen")
    prism("Land/Hill2", [(x, min(y + 7, 70)) if y < 70 else (x, y) for x, y in HILL], 23, 33, "RedRock")
    # Slopes that carry the lanes from step to step.
    wedge("Lanes/FromLookout", (72.4, 4.2, 18), (60, 12, 14), WIDE + 0.6, 13.5)
    wedge("Lanes/FromStart", (50, 19, 14), (36, 16, 9), WIDE + 0.6, 8.5)
    wedge("Lanes/ToVillage", (33, 13.4, 9), (19, 9, 4), WIDE + 0.6, 3.5)
    wedge("Lanes/ToFields", (-16, 24, 9), (-14, 7, 4), WIDE + 0.6, 3.5)
    wedge("Lanes/ToWharf", (-26.8, -3, 4), (-30.5, -11, 0), WIDE + 0.6, -0.5)
    wedge("Lanes/ToPoint", (-42, -4, 4), (-53, -6, 0), WIDE + 0.6, -0.5)
    wedge("Lanes/ToBeach", (10, 6, 4), (9, -3, 0), WIDE + 0.6, -0.5)
    lane("Start", (60, 12), (50, 19))
    lane("Fork", (36, 16), (33, 13.4))
    lane("Upper", (36, 16), (28, 18.4), (4, 20), (-16, 24), (-34, 36), (-44, 50))
    lane("Lower", (19, 9), (14, 6), (4, 6), (-14, 7), (-25.5, -0.4), (-30, -0.9), (-42, -4))
    lane("Fork2", (-25.5, -0.4), (-26.8, -3))
    # Boulders, as on the map. All but the tallest are a jump high.
    rng = random.Random(4)
    for i, (x, y, high) in enumerate([(-60, 30, 2), (-36, 30, 3.2), (-40, 23, 1.8), (6, 29, 3), (30, 42, 3.4), (-48, 3, 1.8), (-60, 12, 1.8), (58, 5, 1.6)]):
        rock(f"Boulder{i + 1}", x, y, high, rng)
    for i, (x, y) in enumerate([(-50, 63.5), (-28, 64), (-6, 60), (14, 58), (28, 57), (44, 55), (58, 50), (72, 43), (84, 35), (66, 54), (36, 62), (4, 64), (-40, 66), (82, 50),
                                (-47, 65.5), (-44.5, 63.5), (-31, 62.6), (-25.5, 66), (-9.5, 61.5), (-7.5, 63.5), (11, 60.5), (17, 60), (30.5, 59.5), (47.5, 54), (45.5, 58), (61, 52.5), (75, 44), (73.5, 40.5)]):
        tree(100 + i if i > 13 else i, x, y, 24, rng if i < 14 else random.Random(70 + i))  # In clumps, not a row.
    for i, (x, y) in enumerate([(64, -40), (72, -46), (66, -50), (80, -52), (88, -56)]):
        tree(20 + i, x, y, 12, rng)
    # The edge of the level, in the air and unseen. Behind it is nothing.
    for name, middle, size in [("North", (10, 20, -69), (190, 70, 2)), ("East", (95, 20, 0), (2, 70, 150))]:
        shape = f"Edge{name}"
        resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {vec(size)}\n')
        node(f"Edge{name}", "StaticBody3D", "Land", f"position = {vec(middle)}", ' groups=["tongue_slick"]')
        node("Shape", "CollisionShape3D", f"Land/Edge{name}", f'shape = SubResource("{shape}")')
    basis.box("Land/Sea", (-500, 500), (SEA - 0.1, SEA), (-500, 500), "Sea", collide=False)


def tree(i, x, y, base, rng):
    high = rng.uniform(6, 10)
    node(f"Tree{i + 1}", "CSGCylinder3D", "Trees", f"position = {vec((x, base + high / 2, -y))}\nradius = {high * 0.27:.3g}\nheight = {high:.3g}\nsides = 8\ncone = true\n"
         'material = SubResource("Spruce")')


# ---------------------------------------------------------------- VILLAGE


def village():
    group("Houses", "Props", "Steps", "Poles")
    # The rooftop road, from the big red store on the beach to the red house where the chain begins.
    house("Store", 21, -6.5, (14, 7.5), -10, "DarkRed", 9.4, base=0)
    deck("Steps/Store1", *toward(21, -6.5, -10, -8.6, -1.95), (3.2, 3.4), 3.2, -10)
    deck("Steps/Store2", *toward(21, -6.5, -10, -8.6, 1.95), (3.2, 3.4), 6.4, -10)
    leg("Steps/StoreLeg1", *flip(*toward(21, -6.5, -10, -9.9, -1.95)), 2.5)
    leg("Steps/StoreLeg2", *flip(*toward(21, -6.5, -10, -9.9, 1.95)), 5.7)
    sign("Steps/StoreSign", (11.5, 3.6, 9.5), "Up to the roofs", 48)
    house("Shed1", 13.5, 2.2, (3.5, 3.5), 0, "Teal", 9.6, 0.3, base=0, windows=False)
    house("Orange", 9.5, 13.6, (11, 7.6), 6, "Orange", 9.6)
    house("Blue", -2.5, 12.6, (7.7, 7.6), -12, "Blue", 7.6, 0.6)
    house("Shed2", -10.5, 13, (3.2, 3.2), 0, "Plum", 10.1, 0.3, windows=False)
    house("TealLong", -25, 18, (8.8, 12), -62, "Teal", 13)
    foot = toward(-25, 18, -62, -12.4)
    wedge("Steps/TealRamp", (*foot, 9), (*toward(-25, 18, -62, -4.35), 13), 5, 8.5, "Roof")
    house("Red", -31, 4.5, (7.7, 7.6), 12, "Red", 16.3, 0)
    house("Yellow", *YELLOW, (11.5, 8.2), -16, "Yellow", 18, 0.6, wet=9.4)
    # The rest of the village.
    house("YellowSmall", -46, 14, (7.7, 7.6), 20, "Yellow", 13.6, base=4)
    house("RedLong", -52, 40, (8.8, 13), 30, "Red", 17)
    house("Plum", -8, 34, (11, 8), -12, "Plum", 17)
    house("TealHigh", 66, 22, (7.7, 7.6), 8, "Teal", 21.5)
    house("Church", 43, 31, (17, 10), 20, "White", 21, 3.4, base=14)
    x, y = toward(43, 31, 20, -10.6)
    house("Tower", x, y, (4.4, 4.4), 20, "White", 29.5, 0, base=14, windows=False)
    # Too steep to stand on: from a flat top he could long jump all the way to the yellow roof.
    node("Spire", "CSGCylinder3D", "Houses/Tower", f"position = {vec((0, 33, 0))}\nrotation = {vec((0, math.pi / 4, 0))}\nuse_collision = true\nradius = 3.2\nheight = 7\n"
         'sides = 4\ncone = true\nsmooth_faces = false\nmaterial = SubResource("Roof")')
    ruin()
    model("Cellar1", "cellar", 20, 40, 0)
    model("Cellar2", "cellar", -45.22, 56.17, 30, 8.96)  # Moved here by the developer, 26 December 2026.
    prism("Lanes/Hayfield", [(-26 + 14 * math.cos(k * math.pi / 16), 47 + 8.6 * math.sin(k * math.pi / 16)) for k in range(32)], 8.9, 9.05, "Hay", collide=False)
    poles()
    # Fish flakes on the shore, low tables of sticks.
    for i in range(3):
        x = -9.5 + i * 6.4
        deck(f"Steps/Flake{i + 1}", x, -3, (5.2, 4.6), 1.6, thick=0.3)
        for j, (u, v) in enumerate([(-2.3, -2), (2.3, -2), (-2.3, 2), (2.3, 2)]):
            leg(f"Steps/FlakeLeg{i + 1}{j + 1}", x + u, 3 - v, 1.3)


def flip(x, y):
    return x, -y


def ruin():
    """A grey shed with no roof left. In at one end, up on the loft, out over the rafters."""
    group("Ruin")
    x, y, turn = -58, 0, 14
    yaw = math.radians(turn)
    for name, u, v, size, middle in [("Back", 0, 3.5, (8, 0.4), 2.4), ("FrontA", -2.75, -3.5, (2.5, 0.4), 2.4), ("FrontB", 2.75, -3.5, (2.5, 0.4), 2.4),
                                     ("West", -3.8, 0, (0.4, 6.6), 2.4)]:
        px, py = toward(x, y, turn, u, v)
        block(f"Ruin/{name}", (px, middle, -py), (size[0], 4.8, size[1]), yaw, "Grey")
    deck("Ruin/Loft", *toward(x, y, turn, -2, 1.4), (3.2, 3.8), 2.8, turn, "Wood", 0.4)
    for i in range(4):
        px, py = toward(x, y, turn, -2.9 + i * 2.1, 0)
        block(f"Ruin/Rafter{i + 1}", (px, 5.0, -py), (0.5, 0.5, 7.4), yaw, "Wood")


def poles():
    """Poles and wires along the road. The first ones carry hooks, from the start down to the village."""
    spots = [(80, 11), (54, 23), (38, 20), (20, 21), (2, 24), (-20, 31)]
    tops = [ground(*p) + 11 for p in spots]
    for i, ((x, y), top) in enumerate(zip(spots, tops)):
        leg(f"Poles/Pole{i + 1}", x, -y, top, ground(x, y))
        if i:
            beam(f"Poles/Wire{i}", at(*spots[i - 1], tops[i - 1] - 0.4), at(x, y, top - 0.4), 0.07)
    # Over the lane, about 10 m apart. The one between two poles hangs from its own thin line.
    for i, (x, y, high, px, py) in enumerate([(64.2, 6.8, 25, 66.6, 12), (56.3, 13, 23.6, 58.6, 17.6), (48, 17.6, 21.4, 48.5, 22.6), (38.8, 18.8, 19, 35, 22), (27, 17.4, 17, 26, 22.4)]):
        hook("Poles", f"Hook{i + 1}", at(x, y, high), (px - x, y - py), ground(px, py))


# ---------------------------------------------------------------- 2. MIND THE WASHING

YELLOW = (25, 1.6)
RED_EDGE = toward(-31, 4.5, 12, 3.85)
HOOK1 = (*toward(*RED_EDGE, 10, 5), 23.3)
ROBOT1 = (*toward(*RED_EDGE, 10, 18), 19.3)
ROBOT2 = (*toward(*ROBOT1[:2], 20, 7), 20.8)
HOOK2 = (*toward(*ROBOT2[:2], 0, 7.2), 27.8)   # Straight on from the second robot, in reach from his bounce.
STACK = (*toward(*ROBOT2[:2], 42, 7), 25)  # The chimney, left of that line and turned to him: the other way to the hook.
FACING = 42 + 180


def chain():
    """Red house, hook, two lost robots, hook, far yellow roof. A chimney by the second robot catches a late shot."""
    group("Chain")
    hook("Chain", "Hook1", at(*HOOK1), (1.0, 5.5), ground(HOOK1[0] + 1, HOOK1[1] - 5.5))
    crew("Chain", "Robots", "lookout", [at(*ROBOT1), at(*ROBOT2)], facing=math.radians(-90))
    x, y, high = STACK
    yaw = math.radians(FACING)
    block("Chain/Stack", (x, (3 + high - 2) / 2, -y), (2.8, high - 2 - 3, 2.8), yaw, "Slick")
    block("Chain/StackTop", (x, high - 1, -y), (2.8, 2, 2.8), yaw, "Brick")
    px, py = toward(x, y, FACING, 1.7)
    # Not lower: from the orange roof a jump and a shot go up to 22.3 m, and he would start here.
    block("Chain/Pink", (px, high - 0.995, -py), (0.6, 2.0, 2.8), yaw, "Tongue")
    hook("Chain", "Hook2", at(*HOOK2), (3.2, -5), 9)
    # A porch roof toward the hook, so that a plain swing is long enough. Metal below: nobody gets up here from the lane.
    x, y = toward(*YELLOW, -16, -7.9)
    block("Chain/Porch", (x, 17.65, -y), (4.6, 0.6, 7.0), math.radians(-16), "Slick")
    block("Chain/PorchTop", (x, 17.96, -y), (4.5, 0.03, 6.9), math.radians(-16), "Roof", collide=False)
    for i, side in enumerate((-3.1, 3.1)):
        beam(f"Chain/PorchBrace{i + 1}", at(*toward(*YELLOW, -16, -9.6, side), 17.4), at(*toward(*YELLOW, -16, -5.8, side), 14.4), 0.25, "Yellow")
    big.TURN["Washing"] = 0
    big.prize("Washing", at(*toward(*YELLOW, -16, 2.5), 18.6))
    # The washing itself, on lines under the chain. Only to look at.
    for i, (a, b) in enumerate([((-26.5, 9.5, 14.6), (-12, 14, 11.8)), ((15, 12.5, 11.6), (21.6, 5, 14.6))]):
        beam(f"Chain/Line{i + 1}", at(*a), at(*b), 0.06)
        for j, color in enumerate(["White", "Orange", "Blue", "White", "Plum"]):
            t = 0.17 * (j + 1)
            p = [q + (r - q) * t for q, r in zip(a, b)]
            block(f"Chain/Wash{i + 1}{j + 1}", (p[0], p[2] - 0.8, -p[1]), (1.1, 1.5, 0.05), math.atan2(b[1] - a[1], b[0] - a[0]), color, collide=False)
    sign("Chain/Sign", at(-29, 9.4, 19.6), "MIND THE WASHING\nYellow roof, no feet on the ground", 54)


# ---------------------------------------------------------------- WHARF


def wharf():
    group("Wharf")
    prism("Wharf/Deck", [(-32, -10), (-26, -6), (-2, -24), (-7, -30)], -0.7, 0.06, "Wood")
    for i, (x, y) in enumerate([(-22, -18.6), (-16, -23), (-11, -27), (-7.4, -29.2), (-2.6, -24.2), (-9, -18.4), (-15, -13.9)]):
        leg(f"Wharf/Leg{i + 1}", x, -y, 0.9, BED)
    house("Stage", -4.5, -18.5, (8, 5.5), -37, "Red", 5.4, 0.8, base=0)
    for i, (u, v) in enumerate([(-3.6, 2.4), (3.6, 2.4), (3.6, -2.4)]):
        leg(f"Wharf/StageLeg{i + 1}", *flip(*toward(-4.5, -18.5, -37, u, v)), 0, BED)
    # Two dories, plain for now.
    for i, (x, y, turn) in enumerate([(-24, -22.5, -37), (12, -13, 10)]):
        yaw = math.radians(turn)
        block(f"Wharf/Boat{i + 1}", (x, -1.1, -y), (6, 1.4, 2.4), yaw, ("Yellow", "Teal")[i])
        block(f"Wharf/Seat{i + 1}", (x, -0.36, -y), (5.4, 0.1, 1.8), yaw, "Wood", collide=False)


# ---------------------------------------------------------------- 1. THE ISLAND

BRIDGE = ((-43, -31.4), (-31.6, -43.4))
HOLE = (7, 8, 9, 10)  # Planks that are gone, of 18.


def island():
    group("Island", "Bridge")
    prism("Island/Shore", ISLE, BED, 0, "RedRock")
    prism("Island/Top", [(TOWER[0] + (x - TOWER[0]) * 0.8, TOWER[1] + (y - TOWER[1]) * 0.8) for x, y in ISLE], -0.5, 1, "Grass9")
    rng = random.Random(9)
    # Sunkers. Two stand clear of the water: the hard way over, from the end of the wharf.
    for i, (x, y, top) in enumerate([(-46, -58, -1.2), (-42, -68, -1.0), (2, -62, -1.2), (6, -50, -1.0), (-17, -36.6, 0.1), (-12.5, -32.6, 0.1)]):
        prism(f"Rocks/Sunker{i + 1}", [(x + rng.uniform(1.6, 2.2) * math.cos(k * 1.05), y + rng.uniform(1.4, 1.9) * math.sin(k * 1.05)) for k in range(6)], BED, top, "RedRock")
    # The bridge: 18 planks from the point to the island, hanging in a curve. Four are missing.
    (ax, ay), (bx, by) = BRIDGE
    count, sag = 18, 0.8
    long = math.hypot(bx - ax, by - ay)
    turn = math.atan2(by - ay, bx - ax)
    low = lambda t: 0.05 - sag * 4 * t * (1 - t)
    for i in range(count):
        if i in HOLE:
            continue
        a, b = i / count, (i + 1) / count
        t = (a + b) / 2
        rise = math.atan2(low(b) - low(a), long / count)
        node(f"Plank{i + 1}", "CSGBox3D", "Bridge", f"position = {vec((ax + (bx - ax) * t, low(t) - 0.12, -(ay + (by - ay) * t)))}\nrotation = {vec((0, turn, rise))}\n"
             f'use_collision = true\nsize = {vec((long / count - 0.06, 0.24, 2.6))}\nmaterial = SubResource("Wood")')
    for side in (-1, 1):
        name = "L" if side < 0 else "R"
        spot = lambda t, up: at(*toward(ax + (bx - ax) * t, ay + (by - ay) * t, math.degrees(turn), 0, side * 1.35), low(t) + up)
        for i in range(6):
            beam(f"Bridge/Rope{name}{i + 1}", spot(i / 6, 1.2), spot((i + 1) / 6, 1.2), 0.09, "Wood")
        for t in (0, 1):
            x, h, z = spot(t, 0)
            leg(f"Bridge/Post{name}{t}", x, z, 1.7, -1)
    lighthouse()


def lighthouse():
    """The climb, goal 1, has its own script and its own scene to work on it: build_village_lighthouse.py."""
    import build_village_lighthouse
    build_village_lighthouse.tower()


# ---------------------------------------------------------------- where things are


def places():
    group("Goals")
    rest("Start", *START, toward(0, 0, VIEW, 1))
    rest("Roofs", -32, 5.6, (1, 0.12), 16.3)
    rest("Beach", 9.4, -4.6, (0.6, -0.2))
    rest("Wharf", -26.5, -11.4, (0.8, -0.6), 0.06)
    rest("Point", -43, -26, (0.5, -1))
    rest("Island", -28.5, -45.4, (-0.1, -1), 1)  # Toward the smashed stairs.
    for name, x, y, way, high in [("Start", *START, toward(0, 0, VIEW, 1), None), ("Roofs", -32, 5.6, (1, 0.12), 16.3), ("Beach", 12, -5, (0.5, 0.2), None),
                                  ("Wharf", -25, -12.5, (0.8, -0.6), 0.06), ("Island", -28.5, -45.4, (-0.1, -1), 1), ("Church", 47, 23, (0.6, 0.8), None),
                                  ("Hayfield", -26, 38, (0, 1), None)]:
        station(name, x, y, way, high)
    node("Arena", "Marker3D", ".", f"position = {vec(at(-26, 47, 9))}", ' groups=["enemy_arena"]')
    mark(3, "Caplin", 50.5, 25, "SLIPPERY AS A CAPLIN\nto come")
    mark(4, "Sender", -26, 47, "RETURN TO SENDER\nto come")
    mark(5, "Floaters", -3.1, -3, "FLOATERS\nto come", 1.6)
    # Each points at the next thing, along a way he runs anyway.
    flies((64.2, 6.8, 21.6),                                 # Up at the first hook.
          (49, 22, 15.4),                              # Off the road to the church.
          (toward(21, -6.5, -10, -8.6, -1.95) + (4.6,)), (toward(21, -6.5, -10, -8.6, 1.95) + (7.8,)),  # Up the store.
          (12.2, 7, 11.6),                                 # Across the lane to the orange roof.
          (*toward(*RED_EDGE, 10, 11.5), 20.4),            # Out of the first swing.
          (*toward(*HOOK2[:2], -25, 9), 25),             # Out of the last one.
          (-27.5, -4.4, 3.9),                              # Down to the wharf.
          (-50, -9, 1.4),                                  # From the ruin to the bridge.
          (-37.3, -37.4, 1.6),                             # Over the hole in the bridge.
          (-12.5, -32.6, 1.5),                                  # The hard way over.
          (-29, 33, 10.4))                                 # To the hayfield.


# ---------------------------------------------------------------- write


def refuse(scene, last, name):
    """Stops when Godot saved the scene since the last build, unless told --replace."""
    known = json.loads(last.read_text()) if last.exists() else ""
    if scene.exists() and known != basis.fingerprint(scene):
        if "--replace" not in sys.argv:
            sys.exit(f"STOPPED, nothing written. {name}.tscn was saved by something else since the last build. "
                     "Carry real edits into this script, then add --replace.")
        copy = ROOT / f"Temp/{name}-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(scene.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")


def save(scene, last, name, title, view, first, extra=(), jars=None):
    """Writes the scene. first = the checkpoint he starts on, view = the way he looks, in degrees on the map.
    jars = how far under a robot its healing jar looks for floor. Farther than that it lies where he took off, in the way of the camera."""
    nodes.append('[node name="PlaygroundMenu" parent="." instance=ExtResource("menu")]\n')
    if jars:
        nodes.append(f'[node name="HealDrops" parent="PlaygroundMenu"]\nDeepestFloor = {jars:.1f}\n')
    look = view - 90
    text = basis.scene(name, title, look, FALL, "0.72, 0.56, 0.38")
    # The basis builder puts him in front of the node called Start. Here he can begin at any checkpoint.
    spot = next(n for n in nodes if n.startswith(f'[node name="{first}"') and "Checkpoints" in n).split("position = Vector3(")[1].split(")")[0].split(", ")
    lead = next(n for n in nodes if n.startswith('[node name="Start"')).split("position = Vector3(")[1].split(")")[0].split(", ")
    old = f"position = Vector3(0, 0.04, {lead[2]})"
    assert text.count(old) == 1
    text = text.replace(old, f"position = Vector3({spot[0]}, {float(spot[1]) + 0.04:g}, {spot[2]})")
    text = text.replace('rotation = Vector3(0, 3.141593, 0)', f"rotation = Vector3(0, {math.radians(look + 180):.6f}, 0)")
    more = "".join(f'[ext_resource type="PackedScene" path="res://{path}" id="{key}"]\n' for key, path in [
        ("hook", "Scenes/Interactables/SwingHook.tscn"), ("menu", "Scenes/Debug/PlaygroundMenu.tscn"), ("cellar", "Assets/Props/Made/CellarRound.glb")])
    more += "".join(line + "\n" for line in extra)
    anchor = '[sub_resource type="Environment"'
    text = text.replace(anchor, more + "\n" + anchor, 1)
    colors = "".join(material(key, color) + "\n" for key, color in COLOR.items())
    colors += material("Sea", "0.2, 0.6, 0.75", "roughness = 0.3\n") + "\n"
    colors += material("WetYellow", "1, 0.85, 0.36", "roughness = 0.08\nmetallic_specular = 0.9\n") + "\n"
    anchor = '[sub_resource type="BoxShape3D" id="CheckpointTrigger"]'
    text = text.replace(anchor, colors + anchor, 1)
    text = text.replace("background_color = Color(0.28, 0.43, 0.6, 1)", "background_color = Color(0.56, 0.78, 0.93, 1)")
    text = text.replace(f"FallHeight = {FALL}.0", f"FallHeight = {FALL}.0\nSplashTime = 0.45")
    text = text.replace("directional_shadow_max_distance = 110.0", "directional_shadow_max_distance = 90.0")
    # As in the big playground: no list of keys, only where he is and what he has found.
    start, end = text.index('[node name="Help"'), text.index('[node name="Status"')
    text = text[:start] + text[end:]
    edge = "\ntheme_override_colors/font_outline_color = Color(0.09, 0.07, 0.12, 1)\ntheme_override_constants/outline_size = 7"
    for old, new in (("offset_top = 95.0", "offset_top = 14.0" + edge), ("offset_top = 121.0", "offset_top = 44.0" + edge)):
        assert text.count(old) == 1
        text = text.replace(old, new)
    if title == "THE VILLAGE":
        text = dress(text)
    if jars:
        text += '[editable path="PlaygroundMenu"]\n'
    scene.write_text(text, encoding="utf-8", newline="\n")
    last.write_text(json.dumps(basis.fingerprint(scene)) + "\n", newline="\n")
    print(f"wrote {scene.relative_to(ROOT)} ({len(nodes)} nodes)")


def dress(text):
    """The finished look: soft light and sky, and the three scenes laid over the greybox: the land, the houses and props, and what moves. Their own scripts make them."""
    # The colours keep their names, so that VillageArt.cs can lay finished wood and metal over the plain ones.
    text = re.sub(r'(\[sub_resource type="StandardMaterial3D" id="(\w+)"\]\n)', r'\1resource_name = "\2"\n', text)
    more = ('[ext_resource type="Environment" path="res://Scenes/Levels/VillageAir.tres" id="sky"]\n'
            '[ext_resource type="PackedScene" path="res://Scenes/Levels/VillageGround.tscn" id="ground"]\n'
            '[ext_resource type="PackedScene" path="res://Scenes/Levels/VillageDressing.tscn" id="dressing"]\n'
            '[ext_resource type="PackedScene" path="res://Scenes/Levels/VillageLife.tscn" id="life"]\n'
            '[ext_resource type="PackedScene" path="res://Scenes/Effects/FrogEffects.tscn" id="frog_effects"]\n')
    start = text.index('[node name="Sun"')
    end = text.index("\n\n", start)
    text = text[:start] + ('[node name="Sun" type="DirectionalLight3D" parent="."]\nrotation_degrees = Vector3(-27, 62, 0)\nlight_color = Color(1, 0.87, 0.68, 1)\n'
                           "light_energy = 1.95\nlight_angular_distance = 0.6\nshadow_enabled = true\ndirectional_shadow_max_distance = 120.0") + text[end:]
    for old, new in (('\n[sub_resource type="Environment"', more + '\n[sub_resource type="Environment"'), ('environment = SubResource("Environment")', 'environment = ExtResource("sky")'),
                     ('[node name="HUD" type', '[node name="Ground" parent="." instance=ExtResource("ground")]\n\n[node name="Dressing" parent="." instance=ExtResource("dressing")]\n\n[node name="Life" parent="." instance=ExtResource("life")]\n\n[node name="FrogEffects" parent="." instance=ExtResource("frog_effects")]\n\n[node name="HUD" type')):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def main():
    import build_village_lighthouse  # Here, because it uses this script's pieces.
    refuse(SCENE, LAST, "Village")
    group("Checkpoints", "Stations", "Motes", "Beacons", "Heals")
    land()
    village()
    chain()
    wharf()
    island()
    places()
    build_village_lighthouse.stations()
    save(SCENE, LAST, "Village", "THE VILLAGE", VIEW, "Start", [build_village_lighthouse.SCRIPT], jars=17)


if __name__ == "__main__":
    main()
