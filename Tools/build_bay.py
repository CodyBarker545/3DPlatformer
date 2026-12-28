"""Build the bay greybox, Game/Scenes/Levels/Bay.tscn: the village's new layout, to run around in and judge its size.

    python Tools/build_bay.py             build it
    python Tools/build_bay.py --replace   also when Godot saved it since; keeps a copy in Temp/

This script owns the scene. Places come from bay_layout.py, which also draws the map. It uses the pieces of build_village.py
and the lighthouse climb of build_village_lighthouse.py. Game/Tests/BayLevelCheck.gd drives the real frog through it.
What it is for: Docs/VillageLevel.md.

The map counts y down from out at sea. place() turns that into build_village's x east, y north, with the middle at 0.
"""
import math
import random

import bay_layout as bay
import build_big_playground as big
import build_challenges as basis
import build_village as village
import build_village_lighthouse as light
from bay_layout import BACK_HIGH, HILL_HIGH, HOUSES_HIGH, UPPER_HIGH
from build_big_playground import beam, crew, hook, leg, sign
from build_challenges import ROOT, group, node, nodes, resources, vec
from build_retro_challenges import block
from build_village import BED, SEA, at, deck, house, inside, prism, rest, station, strip, wedge

SCENE = ROOT / "Game/Scenes/Levels/Bay.tscn"
LAST = ROOT / "Tools/build_bay.last"
ARCH_HIGH, ARCH_WIDE = 10.5, 11
BERG_TOP = 0.8
village.COLOR.update({"Ice": "0.74, 0.88, 0.95", "LampOff": "0.45, 0.47, 0.5", "Coal": "0.1, 0.1, 0.13", "Chute": "0.55, 0.8, 0.88", "Pad": "0.95, 0.75, 0.35", "PadTop": "0.55, 0.85, 0.7", "IceStep": "0.9, 0.96, 0.99", "Goal6": "0.2, 0.55, 0.5", "Goal7": "0.3, 0.25, 0.6", "Goal8": "0.25, 0.6, 0.8"})


def place(x, y):
    return x - 100, 100 - y


def shape(points):
    return [place(*p) for p in points]


def land_below(line):
    """All the land under a line on the map."""
    line = bay.curve(line)
    return shape(line + [(line[-1][0], bay.SOUTH + 20), (line[0][0], bay.SOUTH + 20)])


COAST, CLIFF, UPPER, HILL, BACK = (land_below(line) for line in (bay.COAST, bay.CLIFF, bay.UPPER, bay.HILL, bay.BACK))


def round_shape(x, y, wide, deep=None, sides=20, rng=None):
    return shape([(x + math.cos(k * math.tau / sides) * wide * (rng.uniform(0.94, 1.04) if rng else 1),
                   y + math.sin(k * math.tau / sides) * (deep or wide) * (rng.uniform(0.94, 1.04) if rng else 1)) for k in range(sides)])


def ground(x, y):
    """Height of the ground at a place in build_village's x and y."""
    px, py = x + 100, 100 - y
    if inside((x, y), HILL):
        return HILL_HIGH
    if inside((x, y), UPPER):
        return UPPER_HIGH
    for kx, ky, wide, deep, high in bay.KNOLLS:
        if math.hypot((px - kx) / wide, (py - ky) / deep) < 1:
            return high
    if inside((x, y), CLIFF) or math.dist((px, py), bay.ISLAND) < bay.ISLAND_TOP:
        return HOUSES_HIGH
    return 0


village.ground = ground  # Houses, checkpoints and flies ask it how high the land is.


def flies(*places):
    """Each is x, y on the map and a height over the ground, or over the shore when it hangs over water."""
    village.flies(*[(*place(x, y), ground(*place(x, y)) + up) for x, y, up in places])


# ---------------------------------------------------------------- land


def land():
    group("Land", "Lanes", "Trees")
    slopes = [(name, place(*a), low, place(*b), high) for name, a, low, b, high in bay.RAMPS]
    cuts = lambda level: [(strip(a, b, 4.6), low) for _, a, low, b, high in slopes if high == level]
    prism("Land/Shore", COAST, BED, 0, "Sand")
    prism("Land/Houses", CLIFF, -0.5, HOUSES_HIGH, "Grass4", cuts(HOUSES_HIGH))
    prism("Land/Upper", UPPER, HOUSES_HIGH - 0.5, UPPER_HIGH, "Grass9", cuts(UPPER_HIGH))
    prism("Land/Hill", HILL, UPPER_HIGH - 0.5, HILL_HIGH, "Grass14", cuts(HILL_HIGH))
    prism("Land/Back", BACK, HILL_HIGH - 0.5, BACK_HIGH, "HillGreen")
    for i, (x, y, wide, deep, high) in enumerate(bay.KNOLLS):
        prism(f"Land/Knoll{i + 1}", round_shape(x, y, wide, deep), HOUSES_HIGH - 0.5, high, "Grass9")
    for name, a, low, b, high in slopes:
        wedge(f"Lanes/{name}", (*a, low), (*b, high), 4.6, low - 0.5)
    for name, points in bay.LANES.items():
        village.lane(f"Lane{name}", *shape(points))
    x, y, r = bay.SQUARE
    prism("Lanes/Square", round_shape(x, y, r), HOUSES_HIGH - 0.1, HOUSES_HIGH + 0.05, "Rock", collide=False)
    x, y, wide, deep = bay.FIELD
    prism("Lanes/Hayfield", round_shape(x, y, wide, deep), HOUSES_HIGH - 0.1, HOUSES_HIGH + 0.05, "Hay", collide=False)
    rng = random.Random(4)
    for i in range(70):
        x = rng.uniform(-38, 238)
        line = min(bay.curve(bay.BACK), key=lambda p: abs(p[0] - x))[1]
        village.tree(i, *place(x, line + rng.uniform(2, 11)), BACK_HIGH, rng)
    # The edge of the level, in the air and unseen.
    west, north = place(bay.WEST, 0)
    east, south = place(bay.EAST, bay.SOUTH)
    deep, across = north - south, east - west
    for name, middle, size in [("West", (west, 30, -(north + south) / 2), (2, 100, deep)), ("East", (east, 30, -(north + south) / 2), (2, 100, deep)), ("South", (0, 30, -south), (across, 100, 2))]:
        resources.append(f'[sub_resource type="BoxShape3D" id="Edge{name}"]\nsize = {vec(size)}\n')
        node(f"Edge{name}", "StaticBody3D", "Land", f"position = {vec(middle)}", ' groups=["tongue_slick"]')
        node("Shape", "CollisionShape3D", f"Land/Edge{name}", f'shape = SubResource("Edge{name}")')
    basis.box("Land/Sea", (-500, 500), (SEA - 0.1, SEA), (-500, 500), "Sea", collide=False)


def houses():
    group("Houses", "Steps", "Props")
    challenge("Poles", "street", (103, 186))
    for name, (x, y, along, deep, turn, color, eave) in bay.HOUSES.items():
        house(name, *place(x, y), (along, deep), -turn, color, eave, 2.6 if name == "Church" else 0.7, base=0 if name in bay.STILTS else None)
    x, y = village.toward(*place(8, 206), -15, 0, 8.6)
    house("Tower", x, y, (4.4, 4.4), -15, "White", 28, 0, base=UPPER_HIGH, windows=False)
    node("Spire", "CSGCylinder3D", "Houses/Tower", f"position = {vec((0, 31.5, 0))}\nrotation = {vec((0, math.pi / 4, 0))}\nuse_collision = true\nradius = 3.2\nheight = 7\n"
         'sides = 4\ncone = true\nsmooth_faces = false\nmaterial = SubResource("Roof")')
    # A step up to the roofs beside each end of the row.
    for name, x, y, turn, high in (("Perch", 55.3, 165.7, 30, 10), ("Orange", 139.3, 174.9, -25, 10), ("Store", 43.4, 133.6, 62, 3), ("Store2", 40.4, 139.6, 62, 6)):
        deck(f"Steps/{name}", *place(x, y), (3.4, 3.4), high, -turn, thick=high - ground(*place(x, y)))
    # From the house on stilts the next roof is too far to jump: swing.
    px, py = place(69.5, 166.5)
    hook("Steps", "RoofHook", (px, 20, -py), (0.6, 5.5), HOUSES_HIGH)
    x, y, long, wide, turn = bay.FLAKE
    deck("Steps/Flake", *place(x, y), (long, wide), 1.6, -turn, thick=0.3)
    for i, (u, v) in enumerate([(-5, -2.6), (5, -2.6), (-5, 2.6), (5, 2.6)]):
        leg(f"Steps/FlakeLeg{i + 1}", *village.flip(*village.toward(*place(x, y), -turn, u, v)), 1.3)
    for i, (x, y, turn) in enumerate(bay.CELLARS):
        village.model(f"Cellar{i + 1}", "cellar", *place(x, y), turn)
    poles()


def poles():
    """Light poles to swing along. The hook hangs under the lamp; the post stands on the hill side, out of his way.
    StreetLights.cs lights them one by one and puts them all out when he touches the ground."""
    tops = []
    for i, (x, y, high) in enumerate(bay.LIGHTS):
        a, b = bay.LIGHTS[max(i - 1, 0)], bay.LIGHTS[min(i + 1, len(bay.LIGHTS) - 1)]
        along = math.atan2(b[1] - a[1], b[0] - a[0])
        px, py = place(x, y)
        side = (-3 * math.sin(along), 3 * math.cos(along))
        hook("Poles", f"Light{i + 1}", (px, high, -py), side, ground(px + side[0], py - side[1]))
        node(f"Lamp{i + 1}", "CSGCylinder3D", "Poles", f'position = {vec((px, high + 1.0, -py))}\nradius = 0.75\nheight = 0.7\nsides = 12\ncone = true\nmaterial = SubResource("Roof")')
        node(f"Bulb{i + 1}", "CSGSphere3D", "Poles", f'position = {vec((px, high + 0.72, -py))}\nradius = 0.34\nmaterial = SubResource("LampOff")')
        tops.append((px + side[0], high + 1.5, -py + side[1]))
    for i, (a, b) in enumerate(zip(tops, tops[1:])):
        beam(f"Poles/Wire{i + 1}", a, b, 0.08)


# ---------------------------------------------------------------- challenges


def challenge(name, script, prize=None, props="", at=(0, 0, 0)):
    """A node with one of the challenge scripts. prize = where its squeezebox turns up, x, y on the map and a height over the ground."""
    link = f'\nPrize = NodePath("../Motes/{name}")' if prize else ""
    node(name, "Node3D", ".", f'position = {vec(at)}\nscript = ExtResource("{script}"){link}\n{props}', ' node_paths=PackedStringArray("Prize")' if prize else "")
    if prize:
        x, y = place(*prize[:2])
        high = prize[2] if len(prize) > 2 else ground(x, y)
        PRIZES.append(f'[node name="{name}" parent="Motes" instance=ExtResource("lantern")]\nposition = {vec((x, high + 1.35, -y))}\n')


PRIZES = []  # Written once the group they belong to is there.


def spot3(x, y, high):
    px, py = place(x, y)
    return px, high, -py


def chute(parent, name, points, walls):
    """A slippery track swept along the points. Its floor is what counts as chute (PlayerController.Chute.cs)."""
    data = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        reach = [(v - u) / 6 for u, v in zip(a, b)]
        data += [-c for c in reach] + reach + list(p)
    resources.append(f'[sub_resource type="Curve3D" id="{name}"]\n_data = {{\n"points": PackedVector3Array({", ".join(f"{c:.6g}" for c in data)}),\n'
                     f'"tilts": PackedFloat32Array({", ".join("0" for _ in points)})\n}}\npoint_count = {len(points)}\n')
    node(f"{name}Path", "Path3D", parent, f'curve = SubResource("{name}")')
    outline = "-3.3, -0.4, -3.3, 1, -3, 1, -3, 0, 3, 0, 3, 1, 3.3, 1, 3.3, -0.4" if walls else "-3, -0.4, -3, 0, 3, 0, 3, -0.4"
    node(name, "CSGPolygon3D", parent, f'use_collision = true\npolygon = PackedVector2Array({outline})\nmode = 2\n'
         f'path_node = NodePath("../{name}Path")\npath_interval_type = 0\npath_interval = 2.0\npath_simplify_angle = 0.0\npath_rotation = 1\npath_local = false\npath_continuous_u = true\npath_u_distance = 1.0\npath_joined = false\n'
         'material = SubResource("Chute")', ' groups=["chute"]')


def slide_line():
    """The slide's pieces as lists of (point, heading), starting at 0, and where its rings hang. Heading 0 is -z, right is +."""
    x, y, z, way = 0.0, 0.0, 0.0, 0.0
    pieces, rings = [], []
    for gap, drop, walls, stretches in bay.SLIDE:
        if gap > 15:
            rings.append((x + 8 * math.sin(way), y + 7, z - 8 * math.cos(way)))
        x, y, z = x + gap * math.sin(way), y - drop, z - gap * math.cos(way)
        line = [((x, y, z), way)]
        for long, turn, fall in stretches:
            steps = max(1, round(long / 4))
            for _ in range(steps):
                way += math.radians(turn) / steps / 2
                x, y, z = x + long / steps * math.sin(way), y - fall * long / steps, z - long / steps * math.cos(way)
                way += math.radians(turn) / steps / 2
                line.append(((x, y, z), way))
        pieces.append((walls, line))
    return pieces, rings


def cave():
    """A hole in the top of the iceberg, and the ice cave under it. It is far bigger than the iceberg, so it hangs high over the level."""
    high = 1200
    room = "Cave/Room"
    pieces, rings = slide_line()
    up = lambda p: (p[0], p[1] + high, p[2])
    pieces = [(walls, [(up(p), way) for p, way in line]) for walls, line in pieces]
    (ex, ey, ez), way = pieces[-1][1][-1]
    everything = [p for _, line in pieces for p, _ in line]
    middle = [(min(p[k] for p in everything) + max(p[k] for p in everything)) / 2 for k in range(3)]
    wide = max(math.dist(p, middle) for p in everything) + 45
    node("Cave", "Node3D", ".", f'script = ExtResource("secret")\nRoomFall = {ey - 25:.1f}\nRoomDrop = 20.0\nRoomName = "Ice cave"\nOutsideName = "Iceberg"\nRoom = NodePath("Room")', ' node_paths=PackedStringArray("Room")')
    resources.append('[sub_resource type="Gradient" id="CaveShades"]\noffsets = PackedFloat32Array(0, 0.45, 1)\ncolors = PackedColorArray(0.85, 0.97, 1, 1, 0.4, 0.74, 0.9, 1, 0.12, 0.36, 0.66, 1)\n')
    resources.append('[sub_resource type="GradientTexture2D" id="CaveFade"]\ngradient = SubResource("CaveShades")\nfill_to = Vector2(0, 1)\n')
    resources.append('[sub_resource type="StandardMaterial3D" id="CaveWall"]\nshading_mode = 0\nalbedo_texture = SubResource("CaveFade")\ndisable_fog = true\n')
    resources.append(f'[sub_resource type="SphereMesh" id="CaveBall"]\nradius = {wide:.1f}\nheight = {2 * wide:.1f}\nradial_segments = 48\nrings = 24\nflip_faces = true\nmaterial = SubResource("CaveWall")\n')

    def area(name, at):
        node(name, "Area3D", "Cave", f"position = {vec((at[0], at[1] + 1.5, at[2]))}\ncollision_layer = 0")
        node("Shape", "CollisionShape3D", f"Cave/{name}", 'shape = SubResource("DoorTrigger")')

    def mark(name, at, yaw):
        node(name, "Marker3D", "Cave", f"position = {vec((at[0], at[1] + 0.05, at[2]))}\nrotation = {vec((0, yaw, 0))}")

    def floor(name, at, size, yaw=0.0, color="Ice", collide=True):  # at = the middle of its top
        node(name, "CSGBox3D", room, f"position = {vec((at[0], at[1] - size[1] / 2, at[2]))}\nrotation = {vec((0, yaw, 0))}\n" + ("use_collision = true\n" if collide else "") + f'size = {vec(size)}\nmaterial = SubResource("{color}")')

    # The hole on top, and where he comes out: on top again when he turns back, down on the shore when he has done the slide.
    # The last step comes up on the left, so the hole is on the right, past the squeezebox: he must not land in it.
    hx, _, hz = spot3(bay.BERG[0] + 2.8, bay.BERG[1] - 0.9, 0)
    area("Door", (hx, 29, hz))
    node("Hole", "CSGCylinder3D", "Goals", f'position = {vec((hx, 29.03, hz))}\nradius = 1.5\nheight = 0.08\nsides = 20\nmaterial = SubResource("CaveHole")')
    node("HoleRim", "CSGTorus3D", "Goals", f'position = {vec((hx, 29.02, hz))}\ninner_radius = 1.45\nouter_radius = 1.85\nsides = 20\nmaterial = SubResource("IceStep")')
    x, _, z = spot3(bay.BERG[0] - 2.6, bay.BERG[1] + 0.8, 0)
    mark("Outside", (x, 29, z), -math.pi / 2)
    x, y, way_out, _ = SPOTS["Iceberg"]
    x, _, z = spot3(x, y, 0)
    mark("Outlet", (x, BERG_TOP, z), 0)

    node("Room", "Node3D", "Cave")
    mark("Inside", (0, high, 5.5), 0)
    floor("Stage", (0, high, 5.5), (12, 1.5, 11), color="IceStep")
    sign("Goals/CaveSign", (0, high + 6, -3), "SLIPPERY AS A CAPLIN\nstay on, all the way down", 60)
    for i, (walls, line) in enumerate(pieces):
        chute(room, f"Slide{i + 1}", [p for p, _ in line], walls)
    # Bands across the floor show how fast he goes.
    count = 0
    for walls, line in pieces:
        for (p, a), (q, _) in list(zip(line, line[1:]))[1::2]:
            count += 1
            pitch = math.atan2(q[1] - p[1], math.hypot(q[0] - p[0], q[2] - p[2]))
            node(f"Band{count:03}", "CSGBox3D", room, f'position = {vec((p[0], p[1] + 0.02, p[2]))}\nrotation = {vec((pitch, -a, 0))}\nsize = Vector3(5.8, 0.03, 0.5)\nmaterial = SubResource("Ice")')
    for i, at in enumerate(rings):
        nodes.append(f'[node name="Ring{i + 1}" parent="{room}" instance=ExtResource("hook")]\nposition = {vec(up(at))}\n')
    # Pillars of ice close by, so that something rushes past. Never in the way.
    rng, pillars = random.Random(8), []
    for _ in range(4000):
        (px, _, pz), a = rng.choice(rng.choice(pieces)[1])
        off, r = rng.uniform(7, 20) * rng.choice((-1, 1)), rng.uniform(1.4, 3.6)
        cx, cz = px + off * math.cos(a), pz + off * math.sin(a)
        if len(pillars) < 34 and min(math.hypot(cx - p[0], cz - p[2]) for p in everything) > r + 4.2 and all(math.hypot(cx - x, cz - z) > r + s + 7 for x, z, s in pillars) and math.hypot(cx, cz - 5) > 14 + r:
            pillars.append((cx, cz, r))
    for i, (cx, cz, r) in enumerate(pillars):
        node(f"Pillar{i + 1}", "CSGCylinder3D", room, f'position = {vec((cx, middle[1], cz))}\nradius = {r:.2f}\nheight = {wide * 1.5:.0f}\nsides = 7\nsmooth_faces = false\nmaterial = SubResource("IceStep")')
    # The end: a floor to stop on, the squeezebox, and the way out.
    ahead = lambda d: (ex + d * math.sin(way), ey - 0.3, ez - d * math.cos(way))
    floor("End", ahead(15), (16, 2, 31), -way, "IceStep")
    floor("EndWall", (ahead(31)[0], ey + 7, ahead(31)[2]), (16, 9, 1.5), -way)
    nodes.append(f'[node name="Prize" parent="{room}" instance=ExtResource("lantern")]\nposition = {vec((ahead(20)[0], ahead(20)[1] + 1.35, ahead(20)[2]))}\n')
    area("Exit", ahead(28))
    floor("ExitGlow", (ahead(30.1)[0], ey + 3, ahead(30.1)[2]), (2.6, 3.3, 0.1), -way, "StarDoor", collide=False)
    area("WayOut", (-4.6, high, 5.5))
    floor("WayOutGlow", (-5.8, high + 3, 5.5), (0.1, 3, 2.6), color="StarDoor", collide=False)
    node("Walls", "MeshInstance3D", room, f'position = {vec(middle)}\ncast_shadow = 0\nmesh = SubResource("CaveBall")')
    for i, (piece, k, side) in enumerate(((0, 11, 0), (0, 22, 1.8), (0, 40, 1.8), (0, 58, 1.8), (1, -1, 0), (2, 16, -1.5), (3, 14, -1.8), (3, 34, 1.8))):
        (px, py, pz), a = pieces[piece][1][k]
        COINS.append((px + side * math.cos(a), py + 1.1, pz + side * math.sin(a)))
    length = sum(math.dist(p, q) for _, line in pieces for (p, _), (q, _) in zip(line, line[1:]))
    print(f"slide: {length:.0f} m long, {high - ey:.0f} m down, cave {wide:.0f} m round")


COINS = []  # In the cave, x, y, z.


def race():
    ps = [spot3(*p) for p in bay.RACE]
    route = [[q - p for p, q in zip(ps[0], p2)] for p2 in ps[1:]]
    speed = sum(math.dist(p, q) for p, q in zip(ps, ps[1:])) / bay.RACE_SECONDS
    challenge("Race", "race", (158, 27, 7), f'Route = PackedVector3Array({", ".join(f"{c:.4g}" for p in route for c in p)})\nSpeed = {speed:.2f}', ps[0])
    # A puffin, in blocks for now.
    node("Body", "Node3D", "Race")
    for name, kind, props, color in (("Back", "CSGSphere3D", "position = Vector3(0, 0.75, -0.08)\nscale = Vector3(1, 1.25, 1)\nradius = 0.48", "Coal"),
                                     ("Belly", "CSGSphere3D", "position = Vector3(0, 0.7, 0.1)\nscale = Vector3(0.85, 1.15, 0.9)\nradius = 0.46", "White"),
                                     ("Head", "CSGSphere3D", "position = Vector3(0, 1.5, 0)\nradius = 0.34", "Coal"), ("Cheeks", "CSGSphere3D", "position = Vector3(0, 1.5, 0.1)\nradius = 0.3", "White"),
                                     ("Beak", "CSGBox3D", "position = Vector3(0, 1.45, 0.5)\nsize = Vector3(0.14, 0.32, 0.34)", "Orange"),
                                     ("Feet", "CSGBox3D", "position = Vector3(0, 0.05, 0.12)\nsize = Vector3(0.6, 0.1, 0.45)", "Orange")):
        node(name, kind, "Race/Body", f'{props}\nmaterial = SubResource("{color}")')
    x, y, z = ps[0]
    sign("Goals/Race", (x, 4.6, z), "RACE ME TO THE LIGHTHOUSE\nstand here", 60)


def mitts():
    challenge("Mitts", "lostset", (111, 197.5))
    for i, (x, y, up) in enumerate(bay.MITTS):
        nodes.append(f'[node name="Mitt{i + 1}" parent="Mitts" instance=ExtResource("mitt")]\nposition = {vec(spot3(x, y, ground(*place(x, y)) + up))}\n')


def secret():
    """The door under the arch, and its room far overhead: hops, three rings, a ring that carries him, and a wall for the tongue."""
    high = 600
    node("Secret", "Node3D", ".", f'script = ExtResource("secret")\nRoomFall = {high - 14}.0\nRoom = NodePath("Room")', ' node_paths=PackedStringArray("Room")')
    resources.append('[sub_resource type="BoxShape3D" id="DoorTrigger"]\nsize = Vector3(2.4, 3, 2.4)\n')
    resources.append('[sub_resource type="SphereMesh" id="SkyBall"]\nradius = 170.0\nheight = 340.0\nradial_segments = 48\nrings = 24\nflip_faces = true\nmaterial = SubResource("SecretSky")\n')
    x, y, z = spot3(157.6, 78, 0)

    def area(name, at):
        node(name, "Area3D", "Secret", f"position = {vec((at[0], at[1] + 1.5, at[2]))}\ncollision_layer = 0")
        node("Shape", "CollisionShape3D", f"Secret/{name}", 'shape = SubResource("DoorTrigger")')

    def part(name, at, size, color="Pad", collide=True):  # at = the middle of its top
        node(name, "CSGBox3D", "Secret/Room", f"position = {vec((at[0], at[1] - size[1] / 2, at[2]))}\n" + ("use_collision = true\n" if collide else "") + f'size = {vec(size)}\nmaterial = SubResource("{color}")')

    area("Door", (x, y, z))
    node("Outside", "Marker3D", "Secret", f"position = {vec((x - 4, y + 0.05, z + 1))}\nrotation = {vec((0, math.pi / 2, 0))}")
    node("Room", "Node3D", "Secret")
    node("Inside", "Marker3D", "Secret", f"position = {vec((0, high + 0.05, 0))}")
    for i, (dx, size) in enumerate(((-1.6, (0.5, 4, 0.6)), (1.6, (0.5, 4, 0.6)))):
        basis.box(f"Goals/SecretPost{i + 1}", (x - 0.3, x + 0.3), (0, 4), (z + dx - 0.25, z + dx + 0.25), "Wood")
    basis.box("Goals/SecretTop", (x - 0.4, x + 0.4), (4, 4.5), (z - 2.2, z + 2.2), "Wood")
    basis.box("Goals/SecretGlow", (x + 0.05, x + 0.15), (0, 4), (z - 1.4, z + 1.4), "StarDoor", collide=False)
    part("Start", (0, high, 0), (8, 1, 8))
    part("Hop1", (0, high + 1, -10.5), (3, 1, 3))
    part("Hop2", (3, high + 2, -17.5), (3, 1, 3))
    for i, hz in enumerate((-26, -44, -62)):
        nodes.append(f'[node name="Ring{i + 1}" parent="Secret/Room" instance=ExtResource("hook")]\nposition = {vec((1.5, high + 10.5, hz))}\n')
    part("Half", (1.5, high + 2, -79), (8, 1, 9))
    node("Ferry", "AnimatableBody3D", "Secret/Room", f'position = {vec((1.5, high + 10.5, -90))}\nscript = ExtResource("shuttle")\nTravel = Vector3(0, 0, -26)\nOneWaySeconds = 4.5\nDockPauseSeconds = 1.0')
    nodes.append('[node name="Ring" parent="Secret/Room/Ferry" instance=ExtResource("hook")]\n')
    part("Foot", (1.5, high + 3, -131), (9, 1, 9))
    part("Wall", (1.5, high + 9.5, -144), (9, 12, 11), "PadTop")
    for name, at in (("WayOut", (0, high, 5.2)), ("Exit", (1.5, high + 9.5, -148))):
        if name == "WayOut":
            part("Porch", (0, high, 5.5), (4, 1, 3))
        area(name, at)
        part(f"{name}Glow", (at[0], at[1] + 3, at[2] + (0.9 if name == "WayOut" else -0.9)), (2.4, 3, 0.1), "StarDoor", collide=False)
    node("Sky", "MeshInstance3D", "Secret/Room", f'position = {vec((0, high, -72))}\ncast_shadow = 0\nmesh = SubResource("SkyBall")')
    nodes.append(f'[node name="Prize" parent="Secret/Room" instance=ExtResource("lantern")]\nposition = {vec((1.5, high + 10.85, -142.5))}\n')


# ---------------------------------------------------------------- the water


def wharf():
    group("Wharf")
    for i, (x, y, long, wide, turn) in enumerate(bay.WHARF):
        deck(f"Wharf/Deck{i + 1}", *place(x, y), (long, wide), 0.06 + 0.01 * i, -turn)
        for j in range(4):
            u, v = ((j // 2 * 2 - 1) * (long / 2 - 0.4), (j % 2 * 2 - 1) * (wide / 2 - 0.4))
            leg(f"Wharf/Leg{i + 1}{j + 1}", *village.flip(*village.toward(*place(x, y), -turn, u, v)), 1.0, BED)
    for i, (x, y, long, wide, turn, color) in enumerate(bay.STAGES):
        house(f"Stage{i + 1}", *place(x, y), (long, wide), -turn, color, 5 + i * 0.6, 0.7, base=0)


def water():
    group("Rocks", "Ice", "Boats", "Floats")
    rng = random.Random(11)
    for i, (x, y, r) in enumerate(bay.ROCKS):
        prism(f"Rocks/Rock{i + 1}", round_shape(x, y, r, sides=8, rng=rng), BED, (0.4, 1.1, 0.7, 1.5, 0.9)[i % 5], "RedRock")
    for i, (x, y, r) in enumerate(bay.ICE):
        prism(f"Ice/Pan{i + 1}", round_shape(x, y, r, sides=7, rng=rng), BED, (0.2, 0.7)[i % 2], "Ice")
    for i, (x, y, long, turn, color) in enumerate(bay.BOATS):
        wide, ashore = long * bay.BOAT_BEAM, ground(*place(x, y)) == 0 and inside(place(x, y), COAST)
        low, top = (0, 1.2) if ashore else (-2.5, 0.35)
        yaw, (px, py) = -math.radians(turn), place(x, y)
        block(f"Boats/Boat{i + 1}", (px, (low + top) / 2, -py), (long, top - low, wide), yaw, color)
        block(f"Boats/Floor{i + 1}", (px, top + 0.01, -py), (long - 0.5, 0.04, wide - 0.5), yaw, "Wood", collide=False)
        if long >= 12:  # A wheelhouse at one end, clear of the way across.
            cx, cy = village.toward(px, py, -turn, -long * 0.34)
            block(f"Boats/House{i + 1}", (cx, top + 1.2, -cy), (long * 0.18, 2.4, wide * 0.6), yaw, "White")
    for i, (x, y) in enumerate(bay.FLOATS):
        px, py = place(x, y)
        node(f"Float{i + 1}", "CSGCylinder3D", "Floats", f'position = {vec((px, -0.5, -py))}\nuse_collision = true\nradius = {bay.FLOAT_WIDE}\nheight = 1.4\nsides = 16\nmaterial = SubResource("Orange")')
    # The stops of every water route, for the check: where, and how far each reaches along the way.
    group("Routes")
    for name, stops in bay.WATER.items():
        label = name.title().replace(" ", "")
        node(label, "Node3D", "Routes")
        for i, stop in enumerate(stops):
            px, py = place(*stop)
            on, back = (bay.reach(stop, stops[j]) if 0 <= j < len(stops) else 0 for j in (i + 1, i - 1))
            node(f"Stop{i + 1:02}", "Marker3D", f"Routes/{label}", f"position = {vec((px, 0, -py))}\nmetadata/on = {on:.2f}\nmetadata/back = {back:.2f}")


def iceberg():
    """Steps wind once and a half round it, 2.8 m apart, to a squeezebox on top."""
    group("Berg")
    x, y = bay.BERG
    rng = random.Random(3)
    prism("Berg/Shore", round_shape(x, y, bay.BERG_WIDE, bay.BERG_DEEP, 18), BED, BERG_TOP, "Ice")
    cores = [(10, 12), (7.5, 21), (5, 29)]
    for i, (r, top) in enumerate(cores):
        prism(f"Berg/Core{i + 1}", round_shape(x, y, r, sides=11, rng=rng), 0, top, "Ice")
    turn = math.radians(75)  # On the map, clockwise: the first step is by the landing from the beach.
    for k in range(10):
        top = BERG_TOP + 2.8 * (k + 1)
        r = next(r for r, high in cores if top <= high) + 1.6
        sx, sy = place(x + r * math.cos(turn), y + r * math.sin(turn))
        block(f"Berg/Step{k + 1:02}", (sx, top - 0.6, -sy), (4.6, 1.2, 5.0), -turn, "IceStep")
        turn += 8.0 / r
    big.TURN["Berg"] = 0
    big.prize("Berg", at(*place(x, y), 29))


def island():
    """The lighthouse on its crag, the sea arch that carries him over, and the climb from the first village."""
    group("Island")
    rng = random.Random(9)
    prism("Island/Shore", round_shape(*bay.ISLAND, bay.ISLAND_SHORE, sides=22, rng=rng), BED, 0, "RedRock")
    prism("Island/Crag", round_shape(*bay.ISLAND, bay.ISLAND_TOP, sides=22, rng=rng), -0.5, HOUSES_HIGH, "Grass9")
    # Ways up from the water, for whoever comes over the ice or the rocks.
    for name, degrees in (("Ice", 182), ("Rocks", 128)):
        for i in range(2):
            a = math.radians(degrees + i * 13)
            sx, sy = place(bay.ISLAND[0] + 16 * math.cos(a), bay.ISLAND[1] + 16 * math.sin(a))
            block(f"Island/{name}{i + 1}", (sx, 1.2 * (i + 1) - 0.25, -sy), (4, 2.4 * (i + 1) + 0.5, 3.6), -a, "RedRock")
    a, b, c, d = bay.ARCH
    legs = [(place(*a), HOUSES_HIGH, place(*b), ARCH_HIGH), (place(*c), ARCH_HIGH, place(*d), HOUSES_HIGH)]
    for i, (p, low, q, high) in enumerate(legs):
        wedge(f"Island/ArchLeg{i + 1}", (*p, low), (*q, high), ARCH_WIDE, BED, "RedRock")
    wedge("Island/ArchTop", (*place(*b), ARCH_HIGH), (*place(*c), ARCH_HIGH), ARCH_WIDE, ARCH_HIGH - 2.5, "RedRock")
    # The climb. Its raft goes down to the iceberg instead of the wharf.
    light.TOWER, light.GRASS = place(*bay.TOWER), HOUSES_HIGH
    light.LINE, light.DOCK, light.RIDE = 178, (*place(117, 31), BERG_TOP + 0.3), 12.0
    light.tower()


# ---------------------------------------------------------------- where things are

SPOTS = {  # Name: x, y on the map, the way he looks (right, down), height if not the ground's.
    "Start": (*bay.START, (0, -1), None), "Wharf": (57, 91, (1, -0.3), 0.06), "Village": (103, 187, (1, 0.2), None), "Church": (24, 204, (-1, 0), None), "Hill": (100, 251, (0, -1), None),
    "RightBeach": (155.5, 122, (-0.3, -1), None), "Middle": (112, 97, (-0.4, -1), 0.4), "Arch": (166, 87.5, (0, -1), None), "Iceberg": (98, 45.6, (0.2, -1), BERG_TOP),
    "Lighthouse": (163, 23.4, (1, 0.6), None)}


def places():
    for name, (x, y, way, high) in SPOTS.items():
        rest(name, *place(x, y), (way[0], -way[1]), high)
        station(name, *place(x, y), (way[0], -way[1]), high)
    light.stations()
    for number, name, x, y, text, high in ((2, "Roofs", 49, 166, "ROOFTOP RUN\nto come", None), (3, "Wharf", 70, 86, "BIG ENEMY\nto come", 0.08), (4, "Gang", 38, 218, "ROBOT GANG\nto come", None)):
        village.mark(number, name, *place(x, y), text, high)
    crew("Goals", "GangRobots", "clocker", [at(*place(x, y)) for x, y in ((30, 215), (44, 224), (34, 224))], facing=0)
    flies((100, 143, 2.5), (104, 134, 2.6), (99, 124.5, 2), (112, 106, 2.4), (104, 77, 3), (103, 58, 2.4),   # Out over the water.
          (82, 57, 2.2), (129, 36, 3), (145, 32, 3.2), (125, 74, 2.8), (154, 49, 2.8), (133, 110, 2.8),
          (88, 101, 2.5), (68, 72, 2.2),
          (103, 172, 6.5), (164.5, 64, 12), (140, 146, 3.2), (26, 100, 5.5), (25.5, 185.5, 6), (171, 90, 2.2), (69.5, 166.5, 9.5), (103, 207, 5), (110, 246, 2.5), (-8, 106, 2), (203, 128, 2), (66, 213, 2), (166, 199, 2))  # On land.


SCRIPTS = [f'[ext_resource type="Script" path="res://Scripts/Levels/{file}.cs" id="{key}"]' for key, file in
           (("street", "StreetLights"), ("lostset", "LostSet"), ("race", "RaceRival"), ("secret", "SecretDoor"))]
SCRIPTS += ['[ext_resource type="PackedScene" path="res://Scenes/Collectibles/LostMitt.tscn" id="mitt"]', '[ext_resource type="Shader" path="res://Assets/Materials/SecretSky.gdshader" id="secretsky"]']
resources.append('[sub_resource type="ShaderMaterial" id="SecretSky"]\nshader = ExtResource("secretsky")\n')
resources.append('[sub_resource type="StandardMaterial3D" id="StarDoor"]\nshading_mode = 0\nalbedo_color = Color(0.45, 0.5, 1, 1)\n')
resources.append('[sub_resource type="StandardMaterial3D" id="CaveHole"]\nshading_mode = 0\nalbedo_color = Color(0.06, 0.24, 0.5, 1)\n')


def finish():
    """The line that tells how a challenge goes. Added last, as the others under HUD come from the basis builder."""
    text = SCENE.read_text(encoding="utf-8")
    anchor = '[node name="Rewards" type="Label" parent="HUD"]'
    assert text.count(anchor) == 1
    text = text.replace(anchor, '''[node name="Challenge" type="Label" parent="HUD"]
anchor_left = 0.5
anchor_right = 0.5
offset_left = -400.0
offset_top = 90.0
offset_right = 400.0
horizontal_alignment = 1
theme_override_font_sizes/font_size = 30
theme_override_colors/font_outline_color = Color(0.09, 0.07, 0.12, 1)
theme_override_constants/outline_size = 9

''' + anchor)
    SCENE.write_text(text, encoding="utf-8", newline="\n")
    LAST.write_text(village.json.dumps(basis.fingerprint(SCENE)) + "\n", newline="\n")


def main():
    village.refuse(SCENE, LAST, "Bay")
    group("Goals", "Checkpoints", "Stations", "Motes", "Beacons", "Heals")
    land()
    houses()
    wharf()
    water()
    iceberg()
    island()
    race()
    mitts()
    secret()
    cave()
    places()
    big.TURN["Cave"] = 0
    big.flies("Cave", *[(x, y, z) for x, y, z in COINS])
    nodes.extend(PRIZES)
    village.save(SCENE, LAST, "Bay", "THE BAY", 90, "Start", [light.SCRIPT, *SCRIPTS], jars=17)
    finish()


if __name__ == "__main__":
    main()
