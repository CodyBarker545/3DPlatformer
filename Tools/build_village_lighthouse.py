"""Build the lighthouse climb: goal 1 of the outport village, "The Light's Gone Out".

    python Tools/build_village_lighthouse.py             build Game/Scenes/Levels/VillageLighthouse.tscn, to work on it alone
    python Tools/build_village_lighthouse.py --replace   also when Godot saved it since; keeps a copy in Temp/

tower() is the whole climb. This script puts it on its island with the wharf beside it; build_village.py puts the same
tower in the village, so run that too after a change here. Game/Tests/VillageLighthouseCheck.gd drives the real frog
up it and down again. What it is for is in Docs/VillageLevel.md in Git history (deleted 31 December 2026).

Places on the tower are (angle, distance from its middle, height over the grass). The angle is as on the map: 0 east,
90 north, growing to the left seen from above. The grass is 1 m over the shore.

Why he cannot go straight up: over its red foot the tower is clad in company metal, inside and out, and so is every edge and
moving part. Metal is pale and shiny and the tongue slips off it. A single flat wall cannot be climbed by kicks alone.
Highest without the tongue: ledge 3.7 m, side somersault and ledge 5.4 m, a jump, a kick and a ledge 6.8 m.
"""
import math

import build_big_playground as big
import build_village as village
from build_big_playground import beam, hook, leg
from build_challenges import ROOT, group, node, nodes, resources, vec
from build_retro_challenges import block, skin
from build_village import TOWER, at, deck, prism

SCENE = ROOT / "Game/Scenes/Levels/VillageLighthouse.tscn"
LAST = ROOT / "Tools/build_village_lighthouse.last"
T = "Lighthouse"
SCRIPT = '[ext_resource type="Script" path="res://Scripts/Levels/LampLight.cs" id="lamp"]'

GRASS = 1  # Height of the ground round it. build_bay.py changes this, TOWER, LINE, DOCK and RIDE to put the climb in the bay.
WALL = 0.9
FOOT = 3.0                                    # Red and dry up to here, metal above.
DOOR, WINDOW, GEARS, LAMP = 11.0, 20.0, 26.5, 34.8   # The floors: into the weights, out for the swings, in to the gears, the top.
TOP = 34.2                                    # Of the wall.
CAP = 41.0
RIM = 12.3                                    # How far the balconies stand out.


def outer(high):
    return 9.3 - 0.035 * high


def inner(high):
    return outer(high) - WALL


def place(angle, far, high):
    """On the tower, in the frame of the node Lighthouse."""
    t = math.radians(angle)
    return (math.cos(t) * far, high, -math.sin(t) * far)


def away(point, degrees, far):
    """A place that many metres along a direction from another, level with it."""
    t = math.radians(degrees)
    return (point[0] + math.cos(t) * far, point[1], point[2] - math.sin(t) * far)


def heading(a, b):
    return math.degrees(math.atan2(a[2] - b[2], b[0] - a[0]))


def on_map(point):
    """From the tower's frame to map x, y, height, for things that are not children of the tower."""
    return TOWER[0] + point[0], TOWER[1] - point[2], point[1] + GRASS


# ---------------------------------------------------------------- pieces


def slick():
    """The last node refuses the tongue."""
    nodes[-1] = nodes[-1].replace('"]\n', '" groups=["tongue_slick"]]\n', 1) if 'groups' not in nodes[-1] else nodes[-1]


def ring(name, outline, color, a=0, b=360, solid=True, smooth=False):
    """An outline of (distance, height) turned round the tower's middle, from angle a to b."""
    flat = ", ".join(f"{c:.4g}" for p in outline for c in p)
    node(name, "CSGPolygon3D", T, ("use_collision = true\n" if solid else "") + f"rotation = {vec((0, math.radians(a), 0))}\n"
         f"polygon = PackedVector2Array({flat})\nmode = 1\nspin_degrees = {b - a:g}\nspin_sides = {max(3, round((b - a) / 7.5))}\n"
         + ("smooth_faces = true\n" if smooth else "") + f'material = SubResource("{color}")')
    if color == "Slick" and solid:
        slick()


def rail(name, a, b, high, far):
    """A red railing, two thin hoops. Only to look at: a solid one would stop a jump and a ledge grab."""
    for i, up in enumerate((0.55, 1.05)):
        ring(f"{name}Hoop{i + 1}", [(far - 0.05, high + up), (far + 0.05, high + up), (far + 0.05, high + up + 0.1), (far - 0.05, high + up + 0.1)], "Red", a, b, solid=False)
    count = max(2, round((b - a) / 14))
    for i in range(count + 1 - (b - a == 360)):
        x, y, z = place(a + (b - a) * i / count, far, high)
        beam(f"{T}/{name}Post{i + 1}", (x, y, z), (x, y + 1.1, z + 0.001), 0.1, "Red")


def balcony(name, a, b, high):
    """A metal ledge round part of the tower with a wooden floor and a red rail. The skirt under it is metal too: under a dry one
    he hangs beside the wall, kicks it, has his shot back and is over the edge."""
    near = outer(high) - 0.3
    ring(name, [(near, high - 0.5), (RIM, high - 0.5), (RIM, high), (near, high)], "Slick", a, b)
    ring(name + "Floor", [(near, high + 0.002), (RIM - 0.12, high + 0.002), (RIM - 0.12, high + 0.02), (near, high + 0.02)], "Wood", a + 0.5, b - 0.5, solid=False)
    ring(name + "Skirt", [(near, high - 1.9), (near + 0.6, high - 1.9), (RIM - 0.15, high - 0.5), (near, high - 0.5)], "Slick", a + 0.3, b - 0.3)
    rail(name + "Rail", a, b, high, RIM - 0.12)


def opening(name, angle, high, wide, tall):
    """A way through the wall, with a red frame outside."""
    x, y, z = place(angle, outer(high) - WALL / 2, high + tall / 2)
    turn = math.radians(angle)
    node(name, "CSGBox3D", f"{T}/Wall", f"position = {vec((x, y, z))}\nrotation = {vec((0, turn, 0))}\noperation = 2\nsize = {vec((WALL + 2, tall, wide))}\n"
         'material = SubResource("Slick")')
    out = outer(high) + 0.02
    for i, side in enumerate((-1, 1)):
        block(f"{T}/{name}Side{i + 1}", away(place(angle, out, high + tall / 2), angle + 90, side * (wide / 2 + 0.15)), (0.3, tall + 0.6, 0.3), turn, "Red", collide=False)
    block(f"{T}/{name}Lintel", place(angle, out, high + tall + 0.15), (0.3, 0.3, wide + 0.6), turn, "Red", collide=False)


def weight(name, spot, wide, thick, travel, seconds, pause):
    """A clock weight that goes up and down: a green top on polished iron, running on a rod."""
    x, high, z = spot
    shape = f"{name}Shape"
    resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {vec((wide, thick, wide))}\n')
    resources.append(f'[sub_resource type="BoxMesh" id="{name}Mesh"]\nmaterial = SubResource("Slick")\nsize = {vec((wide, thick, wide))}\n')
    node(name, "AnimatableBody3D", T, f'position = {vec((x, high - thick / 2, z))}\nscript = ExtResource("shuttle")\nTravel = {vec((0, travel, 0))}\n'
         f"OneWaySeconds = {seconds}\nDockPauseSeconds = {pause}", ' groups=["tongue_slick"]')
    node("DeckCollision", "CollisionShape3D", f"{T}/{name}", f'shape = SubResource("{shape}")')
    node("DeckMesh", "MeshInstance3D", f"{T}/{name}", f'mesh = SubResource("{name}Mesh")')
    skin(f"{T}/{name}", (0, thick / 2 - 0.1, 0), (wide + 0.03, 0.23, wide + 0.03), "Moving")


def gear(name, spot, sizes, seconds, phase=0.0, thick=0.7):
    """A gear lying flat: bars across one another, (length, width, turned by). Straight sides, so an edge can be grabbed."""
    x, high, z = spot
    node(name, "AnimatableBody3D", T, f'position = {vec((x, high - thick / 2, z))}\nscript = ExtResource("turning")\nSecondsPerTurn = {seconds}\n'
         f"Phase = {phase}\nStaysUpright = false", ' groups=["tongue_slick"]')
    for i, (long, wide, turn) in enumerate(sizes):
        spin = f"rotation = {vec((0, math.radians(turn), 0))}\n"
        for kind, res, size, color in (("Shape", "BoxShape3D", (long, thick, wide), None), ("Mesh", "BoxMesh", (long, thick, wide), "Slick"),
                                       ("Top", "BoxMesh", (long + 0.03, 0.25, wide + 0.03), "Moving")):
            paint = f'material = SubResource("{color}")\n' if color else ""
            resources.append(f'[sub_resource type="{res}" id="{name}{kind}{i}"]\n{paint}size = {vec(size)}\n')
        node(f"DeckCollision{i or ''}", "CollisionShape3D", f"{T}/{name}", f'{spin}shape = SubResource("{name}Shape{i}")')
        node(f"DeckMesh{i or ''}", "MeshInstance3D", f"{T}/{name}", f'{spin}mesh = SubResource("{name}Mesh{i}")')
        node(f"DeckTop{i or ''}", "MeshInstance3D", f"{T}/{name}", f'position = {vec((0, thick / 2 - 0.11 + i * 0.004, 0))}\n{spin}mesh = SubResource("{name}Top{i}")')
    leg(f"{T}/{name}Shaft", x, z, high - thick, GEARS)


def rest(name, angle, far, high, way):
    """A checkpoint on the tower. way = the direction he looks after a fall, in degrees."""
    x, y, h = on_map(place(angle, far, high))
    village.rest(name, x, y, village.toward(0, 0, way, 1), h)


def flies(*spots):
    village.flies(*[on_map(p) for p in spots])


# ---------------------------------------------------------------- the tower


def tower():
    node(T, "Node3D", ".", f"position = {vec(at(*TOWER, GRASS))}")
    # A rock foot that is too steep to stand on where the sea comes up to it.
    ring("Rock", [(0.01, -7.5), (12.2, -7.5), (9.25, -0.05), (0.01, -0.05)], "RedRock")
    ring("Base", [(inner(0), -0.5), (outer(0) + 0.05, -0.5), (outer(FOOT) + 0.05, FOOT), (inner(FOOT), FOOT)], "Red", smooth=True)
    ring("Wall", [(inner(FOOT), FOOT), (outer(FOOT), FOOT), (outer(TOP), TOP), (inner(TOP), TOP)], "Slick", smooth=True)
    for i, high in enumerate((8.2, 14.6, 17.6, 23.4, 30.5)):  # Seams between the plates, for its size.
        ring(f"Seam{i + 1}", [(outer(high) - 0.1, high), (outer(high) + 0.03, high), (outer(high) + 0.03, high + 0.1), (outer(high) - 0.1, high + 0.1)], "Grey", solid=False)
    stairs()
    weights()
    swings()
    gears()
    lamp()


# A. The smashed stairs, outside, 0 to 11 m.
STUB, HOLD, SHELF = 186, 214, (241, 252)
FIRST = (262, 300)
DOORWAY = 285


def stairs():
    far = 10.7
    for i in range(4):
        block(f"{T}/Step{i + 1}", place(156 + i * 8, far, 0.3 * (i + 1) - 0.25), (2.8, 0.6 * (i + 1) + 0.5, 1.7), math.radians(156 + i * 8), "Wood")
    # The next piece still hangs on the wall. Its broken end faces him.
    a, b = HOLD, HOLD + 14
    mid = place((a + b) / 2, far, 6.05)
    long = 2 * far * math.sin(math.radians((b - a) / 2))
    turn = (a + b) / 2
    block(f"{T}/Hold", mid, (2.8, 0.7, long), math.radians(turn), "Wood")
    block(f"{T}/HoldPink", away((mid[0], mid[1] + 0.003, mid[2]), turn - 90, long / 2 - 0.27), (2.84, 0.72, 0.6), math.radians(turn), "Tongue")
    a, b = SHELF
    block(f"{T}/Shelf", place((a + b) / 2, far, 8.2), (2.8, 0.6, 2.1), math.radians((a + b) / 2), "Slick")
    block(f"{T}/ShelfFloor", place((a + b) / 2, far, 8.511), (2.6, 0.02, 1.9), math.radians((a + b) / 2), "Wood", collide=False)
    for name, angle, high in (("Hold", turn, 5.7), ("Shelf", (a + b) / 2, 7.9)):
        beam(f"{T}/{name}Brace", place(angle, outer(high) - 0.2, high - 2.2), place(angle, far + 1.0, high), 0.25, "Red")
    balcony("First", *FIRST, DOOR)
    opening("Door", DOORWAY, DOOR, 4.4, 5)
    rest("Door", DOORWAY, 10.7, DOOR, DOORWAY + 180)


# B. The clock weights, inside, 11 to 20 m. u runs to the right of the way he comes in, v the way he comes in.
def room(turn, u, v, high):
    s, c = math.sin(math.radians(turn)), math.cos(math.radians(turn))
    x, y = u * s + v * c, -u * c + v * s
    return (x, high, -y)


INTO = DOORWAY - 180  # He walks in this way.
LOW = (room(INTO, -4.0, 2.7, 11.5), room(INTO, 1.2, 0.3, 18.6))
WINDOWWAY = 303
SECOND = (292, 325)


def weights():
    ring("RoomFloor", [(0.01, DOOR - 0.5), (inner(DOOR) + 0.2, DOOR - 0.5), (inner(DOOR) + 0.2, DOOR), (0.01, DOOR)], "Wood")
    weight("Weight1", LOW[0], 3.2, 1.4, 2.7, 2.0, 0.9)
    weight("Weight2", LOW[1], 3.4, 2.0, 2.0, 1.8, 1.0)
    for i, (u, v) in enumerate(((-5.9, 2.9), (3.2, 0.9))):  # The rods they run on, on the side he does not use, so that they do not cover him.
        x, _, z = room(INTO, u, v, 0)
        beam(f"{T}/Rod{i + 1}", (x, DOOR, z), (x, GEARS - 0.4, z + 0.001), 0.18)
    ring("Sill", [(5.2, WINDOW - 0.6), (inner(WINDOW) + 0.2, WINDOW - 0.6), (inner(WINDOW) + 0.2, WINDOW), (5.2, WINDOW)], "Slick", 286, 322)
    ring("SillFloor", [(5.32, WINDOW + 0.002), (outer(WINDOW), WINDOW + 0.002), (outer(WINDOW), WINDOW + 0.02), (5.32, WINDOW + 0.02)], "Wood", 287, 321, solid=False)
    opening("Window", WINDOWWAY, WINDOW, 4.4, 4.8)
    for i, spot in enumerate((room(INTO, 0, 3.5, 17.5), room(INTO, 0, 0, 15.5))):
        light(f"RoomLight{i + 1}", spot)
    flies(room(INTO, -4.0, 2.7, 15.6), room(INTO, -0.9, inner(17) - 0.7, 17.2), room(INTO, 1.2, 0.3, 21.9))


def light(name, spot):
    node(name, "OmniLight3D", T, f"position = {vec(spot)}\nlight_color = Color(1, 0.86, 0.62, 1)\nlight_energy = 1.6\nlight_specular = 0.0\nomni_range = 13.0")


# C. Round the tower over the sea, outside, 20 to 26.5 m.
LEAVE = place(SECOND[1], 11.9, WINDOW)
CRADLE = place(30, 13.6, 22.8)
THIRD = (95, 138)
GEARWAY = 116


def swings():
    balcony("Second", *SECOND, WINDOW)
    rest("Window", 311, 10.6, WINDOW, heading(LEAVE, CRADLE))
    go = heading(LEAVE, CRADLE)
    block(f"{T}/Cradle", (CRADLE[0], CRADLE[1] - 0.25, CRADLE[2]), (3.6, 0.5, 3.6), math.radians(go), "Slick")
    block(f"{T}/CradleFloor", (CRADLE[0], CRADLE[1] + 0.011, CRADLE[2]), (3.4, 0.02, 3.4), math.radians(go), "Wood", collide=False)
    for i, (u, v) in enumerate(((1.7, 1.7), (1.7, -1.7), (-1.7, 1.7), (-1.7, -1.7))):  # The painter's cradle hangs from the lamp's balcony.
        corner = away(away(CRADLE, go, u), go + 90, v)
        beam(f"{T}/CradleRope{i + 1}", corner, place(30, 10.6, LAMP - 0.6), 0.07, "Wood")
    land = place(THIRD[0], 11.6, GEARS)
    turn = heading(CRADLE, land)
    ring1 = away(LEAVE, go, 5)
    ring2 = away(CRADLE, turn, 1.8 + 4.5)
    for i, (spot, high) in enumerate(((ring1, WINDOW + 7), (ring2, CRADLE[1] + 8))):
        spot = (spot[0], high, spot[2])
        hook(T, f"Hook{i + 1}", spot)
        angle = math.degrees(math.atan2(-spot[2], spot[0]))
        beam(f"{T}/HookArm{i + 1}", place(angle, outer(high) - 0.2, high + 1.4), (spot[0], high + 1.4, spot[2]), 0.3, "Red")
    balcony("Third", *THIRD, GEARS)
    opening("Gate", GEARWAY, GEARS, 4.4, 5)
    rest("Gears", GEARWAY, 10.5, GEARS, GEARWAY + 180)
    flies((ring1[0], WINDOW + 1.6, ring1[2]), (ring2[0], CRADLE[1] + 2.2, ring2[2]))


# D. The gears that turn the lamp, inside, 26.5 to 34.8 m.
IN = GEARWAY - 180


def gears():
    ring("GearFloor", [(0.01, GEARS - 0.4), (inner(GEARS) + 0.2, GEARS - 0.4), (inner(GEARS) + 0.2, GEARS), (0.01, GEARS)], "Wood")
    star = lambda s: [(s, s, 0), (s, s, 45)]
    gear("Gear1", room(IN, -2.9, -2.0, 28.3), star(4.2), 9.0)
    gear("Gear2", room(IN, 3.5, 0.6, 30.2), [(7.0, 1.8, 0), (7.0, 1.8, 90)], -9.0)
    gear("Gear3", room(IN, -1.4, 3.8, 32.2), star(2.6), 5.0)
    light("GearLight", room(IN, 0, 0, 31))
    flies(room(IN, 3.5, 0.6, 31.6), room(IN, -1.4, 3.8, 33.7))


# E. The lamp, the squeezebox and the line down.
HOLE = 6.3
PRIZE = 200
LINE = 80
DOCK = (-22.4, -14.2, 0.36)  # On the wharf.
RIDE = 8.0  # Seconds.


def lamp():
    rim = 11.0
    ring("LampFloor", [(HOLE, LAMP - 0.5), (rim, LAMP - 0.5), (rim, LAMP), (HOLE, LAMP)], "Slick")
    ring("LampBoards", [(HOLE + 0.12, LAMP + 0.002), (rim - 0.12, LAMP + 0.002), (rim - 0.12, LAMP + 0.02), (HOLE + 0.12, LAMP + 0.02)], "Wood", solid=False)
    ring("LampSkirt", [(outer(TOP) - 0.1, LAMP - 2.1), (outer(TOP) + 0.5, LAMP - 2.1), (rim - 0.15, LAMP - 0.5), (outer(TOP) - 0.1, LAMP - 0.5)], "Slick")
    rail("LampRail", LINE + 12, LINE + 348, LAMP, rim - 0.15)
    for i in range(8):
        x, _, z = place(LINE + 22.5 + 45 * i, 7.0, 0)
        beam(f"{T}/LampPost{i + 1}", (x, LAMP, z), (x, CAP, z + 0.001), 0.22, "Red")
    ring("CapLining", [(0.01, CAP), (9.0, CAP), (9.0, CAP + 0.2), (0.01, CAP + 0.2)], "Slick")
    ring("Cap", [(0.01, CAP + 0.2), (8.4, CAP + 0.2), (0.01, CAP + 4)], "Red")
    # The lamp itself hangs over the gears.
    leg(f"{T}/LampShaft", 0, 0, CAP, LAMP + 5.8)
    resources.append('[sub_resource type="SphereMesh" id="LampGlass"]\nmaterial = SubResource("Glass")\nradius = 1.0\nheight = 2.0\n')
    resources.append('[sub_resource type="StandardMaterial3D" id="BeamLight"]\ntransparency = 1\nblend_mode = 1\nshading_mode = 0\ncull_mode = 2\nalbedo_color = Color(1, 0.9, 0.55, 0.16)\n')
    resources.append('[sub_resource type="CylinderMesh" id="BeamCone"]\nmaterial = SubResource("BeamLight")\ntop_radius = 0.7\nbottom_radius = 5.0\nheight = 70.0\nradial_segments = 20\ncap_top = false\ncap_bottom = false\n')
    node("Lamp", "Node3D", T, f'position = {vec((0, LAMP + 5.0, 0))}\nscript = ExtResource("lamp")\nTrigger = NodePath("../../Motes/Light")', ' node_paths=PackedStringArray("Trigger")')
    node("Glass", "MeshInstance3D", f"{T}/Lamp", 'mesh = SubResource("LampGlass")')
    node("Light", "OmniLight3D", f"{T}/Lamp", "light_color = Color(1, 0.85, 0.5, 1)\nlight_energy = 0.0\nomni_range = 16.0")
    node("Beam", "Node3D", f"{T}/Lamp", "visible = false")
    for i, side in enumerate((1, -1)):
        node(f"Cone{i + 1}", "MeshInstance3D", f"{T}/Lamp/Beam", f'position = {vec((side * 36.5, 0, 0))}\nrotation = {vec((0, 0, side * math.pi / 2))}\ncast_shadow = 0\nmesh = SubResource("BeamCone")')
    x, y, h = on_map(place(PRIZE, 8.7, LAMP))
    big.TURN["Light"] = 0
    big.prize("Light", at(x, y, h))
    rest("Lamp", 248, 8.7, LAMP, 150)
    # The rescue line: a green raft with a metal belly he rides down to the wharf. It waits for him.
    start = place(LINE, rim + 1.6, LAMP)
    x, y, h = DOCK
    end = (x - TOWER[0], h - GRASS, TOWER[1] - y)
    resources.append('[sub_resource type="BoxShape3D" id="RaftShape"]\nsize = Vector3(3, 0.3, 3)\n')
    resources.append('[sub_resource type="BoxMesh" id="RaftMesh"]\nmaterial = SubResource("Slick")\nsize = Vector3(3, 0.3, 3)\n')
    node("Raft", "AnimatableBody3D", T, f'position = {vec((start[0], start[1] - 0.15, start[2]))}\nscript = ExtResource("shuttle")\n'
         f"Travel = {vec([q - p for p, q in zip(start, end)])}\nOneWaySeconds = {RIDE}\nDockPauseSeconds = 0.8\nWaitsForRider = true", ' groups=["tongue_slick"]')
    node("DeckCollision", "CollisionShape3D", f"{T}/Raft", 'shape = SubResource("RaftShape")')
    node("DeckMesh", "MeshInstance3D", f"{T}/Raft", 'mesh = SubResource("RaftMesh")')
    skin(f"{T}/Raft", (0, 0.05, 0), (3.03, 0.23, 3.03), "Moving")
    up = 5.0
    for i, (u, v) in enumerate(((1.4, 1.4), (1.4, -1.4), (-1.4, 1.4), (-1.4, -1.4))):
        beam(f"Raft/Rope{i + 1}", (u, 0, v), (0, up, 0.001), 0.07, "Wood")
        nodes[-1] = nodes[-1].replace('parent="Raft"', f'parent="{T}/Raft"')  # So that they go with it.
    lift = lambda p: (p[0], p[1] + up, p[2])
    beam(f"{T}/Line", lift(place(LINE, 7.0, LAMP)), lift(end), 0.1, "Wood")
    leg(f"{T}/LinePost", end[0], end[2] - 2.2, end[1] + up + 0.1, end[1])
    flies(place(LINE, 9.4, LAMP + 1.5))


def main():
    village.refuse(SCENE, LAST, "VillageLighthouse")
    group("Checkpoints", "Stations", "Motes", "Beacons", "Heals", "Rocks", "Houses", "Props")
    node("Sea", "CSGBox3D", ".", f'position = Vector3(-10, {village.SEA - 0.25}, 45)\nsize = Vector3(240, 0.5, 220)\nmaterial = SubResource("Sea")')
    village.wharf()
    village.island()
    big.TURN["Start"] = 0
    for name, x, y, way, high in (("Start", -28.5, -45.4, (-0.1, -1), 1), ("Wharf", -26.5, -11.4, (0.8, -0.6), 0.06)):
        village.rest(name, x, y, way, high)
        village.station(name, x, y, way, high)
    stations()
    village.save(SCENE, LAST, "VillageLighthouse", "THE LIGHT'S GONE OUT", 264, "Start", [SCRIPT])


def stations():
    """Where the menu can put him on the tower."""
    for name, angle, far, high, way in (("LightDoor", DOORWAY, 10.7, DOOR, DOORWAY + 180), ("LightWindow", 311, 10.6, WINDOW, heading(LEAVE, CRADLE)),
                                        ("LightGears", GEARWAY, 10.5, GEARS, GEARWAY + 180), ("LightLamp", 248, 8.7, LAMP, 150)):
        x, y, h = on_map(place(angle, far, high))
        village.station(name, x, y, village.toward(0, 0, way, 1), h)


if __name__ == "__main__":
    main()
