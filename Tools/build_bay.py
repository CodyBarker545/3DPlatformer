"""Build the bay greybox, Game/Scenes/Levels/Bay.tscn: the village's new layout, to run around in and judge its size.

    python Tools/build_bay.py             build it
    python Tools/build_bay.py --replace   also when Godot saved it since; keeps a copy in Temp/

This script owns the scene. Places come from bay_layout.py, which also draws the map. It uses the pieces of build_village.py
and the lighthouse climb of build_village_lighthouse.py. Game/Tests/BayLevelCheck.gd drives the real frog through it.
What it is for: Docs/BayChallenges.md.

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
village.COLOR.update({"FlagGreen": "0.2, 0.62, 0.35", "FlagPink": "0.96, 0.5, 0.66", "Fur": "0.42, 0.25, 0.14", "Ice": "0.74, 0.88, 0.95", "LampOff": "0.45, 0.47, 0.5", "Coal": "0.1, 0.1, 0.13", "Chute": "0.55, 0.8, 0.88", "Pad": "0.95, 0.75, 0.35", "PadTop": "0.55, 0.85, 0.7", "IceStep": "0.9, 0.96, 0.99", "Goal22": "0.6, 0.4, 0.2", "Goal24": "0.2, 0.55, 0.5", "Goal25": "0.3, 0.25, 0.6", "Goal26": "0.95, 0.75, 0.2", "Goal30": "0.8, 0.2, 0.15", "Asphalt": "0.42, 0.4, 0.38", "Slab": "0.55, 0.54, 0.51", "Pink": "1, 0.3, 0.6", "Bronze": "0.8, 0.55, 0.2", "AntRed": "0.45, 0.12, 0.1", "Saw": "0.78, 0.8, 0.84"})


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
    if inside((x, y), BACK):
        return BACK_HIGH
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
    prism("Land/Back", BACK, HILL_HIGH - 0.5, BACK_HIGH, "HillGreen", cuts(BACK_HIGH))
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
    for i in range(100):
        x = rng.uniform(bay.WEST + 4, bay.EAST - 4)
        line = min(bay.curve(bay.BACK), key=lambda p: abs(p[0] - x))[1]
        y = line + rng.uniform(2, 11)
        if near_way(x, y) > 6 and (x < 236 or y < 288):
            village.tree(i, *place(x, y), BACK_HIGH, rng)
    for i, (x, y, wide, high) in enumerate(bay.STONES):
        prism(f"Land/Stone{i + 1}", round_shape(x, y, wide, sides=8, rng=rng), 11.5, high, "RedRock")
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
    challenge("Poles", "street", (*bay.HOUSES["EastC"][:2], 15), f"Sections = PackedInt32Array({floats([1] + [i + 1 for i in bay.KICKS])})")
    for name, (x, y, along, deep, turn, color, eave) in bay.HOUSES.items():
        house(name, *place(x, y), (along, deep), -turn, color, eave, 2.6 if name == "Church" else 0.7, base=0 if name in bay.STILTS else None)
    cx, cy, _, _, turn, _, _ = bay.HOUSES["Church"]
    x, y = village.toward(*place(cx, cy), -turn, 0, -8.6)
    house("Tower", x, y, (4.4, 4.4), -turn, "White", 28, 0, base=UPPER_HIGH, windows=False)
    node("Spire", "CSGCylinder3D", "Houses/Tower", f"position = {vec((0, 31.5, 0))}\nrotation = {vec((0, math.pi / 4, 0))}\nuse_collision = true\nradius = 3.2\nheight = 7\n"
         'sides = 4\ncone = true\nsmooth_faces = false\nmaterial = SubResource("Roof")')
    # Steps up to the roofs.
    for name, x, y, turn, high in (("Perch", 55.3, 165.7, 30, 10), ("Store", 43.4, 133.6, 62, 3), ("Store2", 40.4, 139.6, 62, 6)):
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
    StreetLights.cs lights them one by one; the ground puts them out, back to the last house he kicked off."""
    tops = []
    for i, (x, y, high) in enumerate(bay.LIGHTS):
        a, b = bay.LIGHTS[max(i - 1, 0)], bay.LIGHTS[min(i + 1, len(bay.LIGHTS) - 1)]
        along = math.atan2(b[1] - a[1], b[0] - a[0])
        px, py = place(x, y)
        out = -3 if i + 1 in bay.POST_LEFT else 3
        side = (-out * math.sin(along), out * math.cos(along))
        # One node per lamp, so all of it moves together in Godot. The group mark makes a click on any part pick the whole lamp.
        name, foot = f"Light{i + 1}", ground(px + side[0], py - side[1])
        nodes.append(f'[node name="{name}" parent="Poles" instance=ExtResource("hook")]\nposition = {vec((px, high, -py))}\nmetadata/_edit_group_ = true\n')
        inside = f"Poles/{name}"
        node("Arm", "CSGBox3D", inside, f'position = {vec((side[0] / 2, 1.4, side[1] / 2))}\nrotation = {vec((0, math.atan2(-side[0], -side[1]), 0))}\nsize = {vec((0.3, 0.3, 3))}\nmaterial = SubResource("Concrete")')
        node("Post", "CSGBox3D", inside, f'position = {vec((side[0], (foot - high + 1.5) / 2, side[1]))}\nsize = {vec((0.4, high + 1.5 - foot, 0.4))}\nmaterial = SubResource("Concrete")')
        node("Lamp", "CSGCylinder3D", inside, f'position = {vec((0, 1.0, 0))}\nradius = 0.75\nheight = 0.7\nsides = 12\ncone = true\nmaterial = SubResource("Roof")')
        node("Bulb", "CSGSphere3D", inside, f'position = {vec((0, 0.72, 0))}\nradius = 0.34\nmaterial = SubResource("LampOff")')
        tops.append((px + side[0], high + 1.5, -py + side[1]))
    for i, (a, b) in enumerate(zip(tops, tops[1:])):
        if i + 1 not in bay.KICKS:
            beam(f"Poles/Wire{i + 1}", a, b, 0.08)


# ---------------------------------------------------------------- challenges


def challenge(name, script, prize=None, props="", at=(0, 0, 0), links=None):
    """A node with one of the challenge scripts. prize = where its squeezebox turns up, x, y on the map and a height over the ground.
    links = other nodes its script asks for: property, path."""
    links = {**({"Prize": f"../Motes/{name}"} if prize else {}), **(links or {})}
    link = "".join(f'\n{key} = NodePath("{path}")' for key, path in links.items())
    node(name, "Node3D", ".", f'position = {vec(at)}\nscript = ExtResource("{script}"){link}\n{props}', f' node_paths=PackedStringArray({", ".join(chr(34) + key + chr(34) for key in links)})' if links else "")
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
    challenge("Race", "race", (160.5, 32.5, 7), f'Route = PackedVector3Array({", ".join(f"{c:.4g}" for p in route for c in p)})\nSpeed = {speed:.2f}\nFinishRadius = 3.0', ps[0], {"Flag": "Goal/Flag"})
    # The finish: a flagpole in front of the lighthouse. The flag goes up when he gets there first.
    node("Goal", "Node3D", "Race", f"position = {vec(route[-1])}")
    node("Pole", "CSGCylinder3D", "Race/Goal", 'position = Vector3(0, 4.5, 0)\nradius = 0.14\nheight = 9\nmaterial = SubResource("White")')
    node("Knob", "CSGSphere3D", "Race/Goal", 'position = Vector3(0, 9.1, 0)\nradius = 0.3\nmaterial = SubResource("Yellow")')
    node("Base", "CSGCylinder3D", "Race/Goal", 'position = Vector3(0, 0.02, 0)\nradius = 3\nheight = 0.06\nsides = 24\nmaterial = SubResource("Yellow")')
    node("Flag", "Node3D", "Race/Goal", "position = Vector3(0, 1.2, 0)")
    for i, color in enumerate(("FlagGreen", "White", "FlagPink")):
        node(f"Stripe{i + 1}", "CSGBox3D", "Race/Goal/Flag", f'position = {vec((-0.65 - i, 0, 0))}\nsize = Vector3(1, 1.9, 0.08)\nmaterial = SubResource("{color}")')
    # An ant, in blocks for now. He works for the company.
    node("Body", "Node3D", "Race")
    ball = lambda x, y, z, r: f"position = {vec((x, y, z))}\nradius = {r}"
    for name, kind, props, color in (("Tail", "CSGSphere3D", ball(0, 0.75, -0.75, 0.5), "AntRed"), ("Middle", "CSGSphere3D", ball(0, 0.85, -0.1, 0.32), "AntRed"), ("Head", "CSGSphere3D", ball(0, 1.45, 0.2, 0.42), "AntRed"),
                                     ("EyeA", "CSGSphere3D", ball(-0.2, 1.6, 0.52, 0.13), "White"), ("EyeB", "CSGSphere3D", ball(0.2, 1.6, 0.52, 0.13), "White"),
                                     ("FeelerA", "CSGBox3D", "position = Vector3(-0.2, 2, 0.3)\nrotation = Vector3(0.4, 0, 0.3)\nsize = Vector3(0.07, 0.6, 0.07)", "Coal"), ("FeelerB", "CSGBox3D", "position = Vector3(0.2, 2, 0.3)\nrotation = Vector3(0.4, 0, -0.3)\nsize = Vector3(0.07, 0.6, 0.07)", "Coal"),
                                     ("Vest", "CSGBox3D", "position = Vector3(0, 0.95, -0.1)\nsize = Vector3(0.7, 0.4, 0.55)", "Orange"),
                                     ("Legs", "CSGBox3D", "position = Vector3(0, 0.25, -0.1)\nsize = Vector3(0.5, 0.5, 0.2)", "Coal")):
        node(name, kind, "Race/Body", f'{props}\nmaterial = SubResource("{color}")')
    x, y, z = ps[0]
    sign("Goals/Race", (x, y + 4.6, z), "RACE ME TO THE LIGHTHOUSE\nstand here", 60)


def dash():
    """Coin dash: a pad, and coins along bay.DASH. CoinDash.cs shows them a stretch at a time."""
    coins, counts, seconds = [], [], []
    for _, kind, stops in bay.DASH:
        before = len(coins)
        if kind == "hop":  # One on every stop, and one high over each wide gap to say: jump here.
            for i, stop in enumerate(stops):
                coins.append(spot3(*stop, 2.0))
                if i + 1 < len(stops) and math.dist(stop, stops[i + 1]) > 11:
                    a, b = stop, stops[i + 1]
                    near, far = bay.reach(a, b), math.dist(a, b) - bay.reach(b, a)
                    t = (near + far) / 2 / math.dist(a, b)
                    coins.append(spot3(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 3.2))
        elif kind == "roof":
            coins += [spot3(x, y, high + 1.1) for x, y, high in stops]
        else:
            legs = [math.dist(a[:2], b[:2]) for a, b in zip(stops, stops[1:])]
            count = max(2, round(sum(legs) / 9))
            for k in range(1, count + 1):
                far, i = sum(legs) * k / count, 0
                while i < len(legs) - 1 and far > legs[i]:
                    far, i = far - legs[i], i + 1
                t = min(1, far / legs[i])
                x, y, high = (a + (b - a) * t for a, b in zip(stops[i], stops[i + 1]))
                coins.append(spot3(x, y, high + 1.1))
        counts.append(len(coins) - before)
        seconds.append(DASH_SECONDS[len(counts) - 1])
    x, y, z = spot3(*bay.DASH_PAD, HOUSES_HIGH)
    flat = ", ".join(f"{c:.4g}" for p in coins for c in (p[0] - x, p[1] - y, p[2] - z))
    challenge("Dash", "dash", (111, 200), f'Coin = ExtResource("coinlook")\nPlaces = PackedVector3Array({flat})\nCounts = PackedInt32Array({", ".join(map(str, counts))})\n'
              f'Seconds = PackedFloat32Array({", ".join(map(str, seconds))})', (x, y, z))
    node("DashPad", "CSGCylinder3D", "Goals", f'position = {vec((x, y + 0.03, z))}\nradius = 1.8\nheight = 0.08\nsides = 24\nmaterial = SubResource("Pad")')
    sign("Goals/Dash", (x, y + 4.4, z), "COIN DASH\nstand here, follow the coins", 60)
    print(f"coin dash: {len(coins)} coins, stretches of {counts}")


DASH_SECONDS = [20, 20, 18, 22, 40, 26, 30]


def school():
    """The bell in the yard between the church and the school. BellWaves.cs sends the robots."""
    challenge("School", "bell", (52, 243), 'Clocker = ExtResource("clocker")\nLookout = ExtResource("lookout")\nStamper = ExtResource("stamper")')
    x, y, z = spot3(52, 229, UPPER_HIGH)
    beam("Goals/BellArm", (x - 1.8, y + 5.6, z), (x + 1.8, y + 5.6, z), 0.35)
    for i, side in enumerate((-1.8, 1.8)):
        leg(f"Goals/BellPost{i + 1}", x + side, z, y + 5.8, UPPER_HIGH - 0.5)
    resources.append('[sub_resource type="SphereShape3D" id="BellShape"]\nradius = 0.95\n')
    node("Bell", "StaticBody3D", "School", f"position = {vec((x, y + 5.3, z))}")
    node("Shape", "CollisionShape3D", "School/Bell", 'position = Vector3(0, -0.9, 0)\nshape = SubResource("BellShape")')
    node("Cup", "CSGCylinder3D", "School/Bell", 'position = Vector3(0, -0.9, 0)\nradius = 1.0\nheight = 1.5\nsides = 20\ncone = false\nmaterial = SubResource("Bronze")')
    node("Rim", "CSGCylinder3D", "School/Bell", 'position = Vector3(0, -1.6, 0)\nradius = 1.2\nheight = 0.25\nsides = 20\nmaterial = SubResource("Pink")')
    waves = ([("Clocker", 46, 244, 0), ("Clocker", 52, 247, 0), ("Clocker", 58, 246, 0)],
             [("Lookout", 47, 243, 3.2), ("Lookout", 53, 246, 3.6), ("Lookout", 58, 249, 3.2), ("Clocker", 52, 256, 0)],
             [("Stamper", 52, 254, 0), ("Clocker", 45, 249, 0), ("Clocker", 60, 252, 0), ("Lookout", 51, 243, 3.4)])
    for i, wave in enumerate(waves):
        node(f"Wave{i + 1}", "Node3D", "School")
        for k, (kind, wx, wy, up) in enumerate(wave):
            node(f"{kind}{k + 1}", "Marker3D", f"School/Wave{i + 1}", f"position = {vec(spot3(wx, wy, UPPER_HIGH + 0.1 + up))}")
    sign("Goals/School", (x, y + 8, z), "GO ON, HIT THE BELL", 60)


def site():
    """The company's broken building site. The boss room is the round floor in the middle."""
    group("Site")
    x, y, r = bay.BOSS
    prism("Site/Floor", round_shape(x, y, r, sides=36), HOUSES_HIGH - 0.4, HOUSES_HIGH + 0.06, "Asphalt")
    for i, (x, y, long, wide, turn) in enumerate(bay.SCRAP):
        block(f"Site/Scrap{i + 1}", (place(x, y)[0], ground(*place(x, y)) + 0.8, -place(x, y)[1]), (long, 2.0, wide), -math.radians(turn), "Slab")
    for i, (x, y) in enumerate(bay.SITE):
        px, _, pz = spot3(x, y, 0)
        leg(f"Site/Fence{i + 1}", px, pz, ground(*place(x, y)) + 3.5, ground(*place(x, y)) - 0.5)
    for i, (x, y, turn, long) in enumerate(bay.CRANES):
        px, _, pz = spot3(x, y, 0)
        a, top = math.radians(turn), HOUSES_HIGH + 26 + 5 * i
        leg(f"Site/Crane{i + 1}", px, pz, top, HOUSES_HIGH - 0.5)
        beam(f"Site/Jib{i + 1}", (px - 7 * math.cos(a), top, pz - 7 * math.sin(a)), (px + long * math.cos(a), top, pz + long * math.sin(a)), 0.9)


def floats(values):
    return ", ".join(f"{v:.4g}" for v in values)


def ball_body(path, at, radius, slick=True):
    """Something for the tongue to hit. Robots' layer, so he does not bump into it. slick = it strikes but does not pull him."""
    parent, name = path.rsplit("/", 1)
    key = f"Ball{str(radius).replace('.', 'p')}"
    if not any(f'id="{key}"' in line for line in resources):
        resources.append(f'[sub_resource type="SphereShape3D" id="{key}"]\nradius = {radius}\n')
    node(name, "StaticBody3D", parent, f"position = {vec(at)}\ncollision_layer = 2\ncollision_mask = 0", ' groups=["tongue_slick"]' if slick else "")
    node("Shape", "CollisionShape3D", path, f'shape = SubResource("{key}")')


def hazard(path, at, travel, seconds, half, spin=0.0, returns=False, ahead=0.0, radius=0.6, long=4.6, color="Wood", sides=8):
    """A log or a saw blade: a round thing lying across z that MovingHazard.cs moves and turns."""
    parent, name = path.rsplit("/", 1)
    node(name, "Node3D", parent, f'position = {vec(at)}\nscript = ExtResource("hazard")\nTravel = {vec(travel)}\nSeconds = {seconds}\nReturns = {str(returns).lower()}\nAhead = {ahead}\nHalf = {vec(half)}\nSpin = {vec((0, 0, spin))}')
    node("Look", "Node3D", path)
    node("Round", "CSGCylinder3D", f"{path}/Look", f'rotation = {vec((math.pi / 2, 0, 0))}\nradius = {radius}\nheight = {long}\nsides = {sides}\nsmooth_faces = false\nmaterial = SubResource("{color}")')


def lights_out():
    """The first visit to the building site: lights over the ground, blocks to hide on and behind, crane hooks over the middle, the office at the end.
    The blocks are the ones the boss smashes later."""
    x, y, _ = bay.BOSS
    cx, _, cz = middle = spot3(x, y, HOUSES_HIGH + 0.06)
    group("Pieces")
    for bearing, out, kind in bay.SMASH:
        a, table = math.radians(bearing), kind.startswith("Table")
        size = (3.8, 4.5, 3.8) if table else (4, 1.8, 4) if kind == "Crate" else (5, 1.8, 3)
        name, color = f"{kind}{bearing:03}", "Slab" if kind == "TableHard" else "Wood"
        node(name, "AnimatableBody3D", "Pieces", f'position = {vec((cx + out * math.sin(a), middle[1] + size[1] / 2, cz + out * math.cos(a)))}\nrotation = {vec((0, a, 0))}\nsync_to_physics = false\n'
             f'script = ExtResource("smash")\nUnbreakable = {str(kind == "TableHard").lower()}\nSize = {vec(size)}')
        parts = [("Slab", (size[0], 0.7, size[2]), size[1] / 2 - 0.35), ("Leg", (1.3, size[1] - 0.7, 1.3), -0.35)] if table else [("Block", size, 0)]
        for label, dims, up in parts:
            key = "Smash" + label + "x".join(f"{d:g}" for d in dims).replace(".", "p")
            if not any(f'id="{key}"' in line for line in resources):
                resources.append(f'[sub_resource type="BoxShape3D" id="{key}"]\nsize = {vec(dims)}\n')
            node(f"{label}Shape", "CollisionShape3D", f"Pieces/{name}", f'position = {vec((0, up, 0))}\nshape = SubResource("{key}")')
            node(label, "CSGBox3D", f"Pieces/{name}", f'position = {vec((0, up, 0))}\nsize = {vec(dims)}\nmaterial = SubResource("{color}")')
    group("CraneHooks")
    for i, (dx, dz) in enumerate(bay.SITE_RINGS):
        at = (cx + dx, middle[1] + 10, cz + dz)
        hook("CraneHooks", f"Hook{i + 1}", at)
        beam(f"CraneHooks/Cable{i + 1}", (at[0], at[1] + 1.2, at[2]), (at[0], HOUSES_HIGH + 28, at[2]), 0.12)
        beam(f"CraneHooks/Beam{i + 1}", (at[0] - 3, at[1] + 1.4, at[2] - 3), (at[0] + 3, at[1] + 1.4, at[2] + 3), 0.5)
    ox, oy, wide, deep = bay.OFFICE
    px, _, pz = spot3(ox, oy, 0)
    high = HOUSES_HIGH
    basis.box("Site/OfficeBack", (px - wide / 2, px + wide / 2), (high - 0.5, high + 4), (pz - deep / 2, pz - deep / 2 + 0.4), "Yellow")
    for i, side in enumerate((-1, 1)):
        basis.box(f"Site/OfficeSide{i + 1}", tuple(sorted((px + side * wide / 2, px + side * (wide / 2 - 0.4)))), (high - 0.5, high + 4), (pz - deep / 2, pz + deep / 2), "Yellow")
        basis.box(f"Site/OfficeFront{i + 1}", tuple(sorted((px + side * wide / 2, px + side * 1.6))), (high - 0.5, high + 4), (pz + deep / 2 - 0.4, pz + deep / 2), "Yellow")
    basis.box("Site/OfficeRoof", (px - wide / 2 - 0.4, px + wide / 2 + 0.4), (high + 4, high + 4.5), (pz - deep / 2 - 0.4, pz + deep / 2 + 0.4), "Roof")
    sign("Goals/Office", (px, high + 6, pz + deep / 2), "SITE OFFICE\nkeep out", 60)
    way = [spot3(x + a, y + b, 0) for a, b in [pair[0] for pair in bay.LIGHTS_OUT] + [pair[1] for pair in bay.LIGHTS_OUT]]
    flat = [c for p in way for c in (p[0] - cx, 0, p[2] - cz)]
    half = len(flat) // 2
    lamps = [c for (a, b, _, _) in bay.LIGHTS_OUT for c in ((a[0] + b[0]) * 0.9, 17, (a[1] + b[1]) * 0.9)]
    challenge("LightsOut", "searchlights", (ox, oy - 1), f'From = PackedVector3Array({floats(flat[:half])})\nTo = PackedVector3Array({floats(flat[half:])})\nSeconds = PackedFloat32Array({floats(l[2] for l in bay.LIGHTS_OUT)})\n'
              f'Radius = PackedFloat32Array({floats(l[3] for l in bay.LIGHTS_OUT)})\nLamps = PackedVector3Array({floats(lamps)})\nGuards = PackedVector3Array({floats(c for a, b in bay.GUARDS for c in (a, 0.1, b))})\nRobot = ExtResource("clocker")', middle)
    resources.append(f'[sub_resource type="BoxShape3D" id="OfficeArea"]\nsize = {vec((wide - 1.4, 3, deep - 1.6))}\n')
    node("Office", "Area3D", "LightsOut", f"position = {vec((px - cx, 1.5, pz - cz - 0.4))}\ncollision_layer = 0")
    node("Shape", "CollisionShape3D", "LightsOut/Office", 'shape = SubResource("OfficeArea")')
    sx, _, sz = spot3(249, 84, 0)
    sign("Goals/LightsOut", (sx, high + 4.2, sz), "LIGHTS OUT\nstay out of the light, get to the office", 60)
    # The boss comes when the office has been broken into. The lobster stands in: which boss it is, is open.
    challenge("Boss", "bossgate", (x, y + 13, HOUSES_HIGH + 0.06), 'Boss = ExtResource("lobster")', middle, links={"After": "../LightsOut", "Clears": "../CraneHooks"})


def thief():
    """The gull and its perches, half a metre over the ridges."""
    spots = []
    for name in bay.THIEF:
        x, y, _, _, turn, _, eave = bay.HOUSES[name]
        off = 2.2 if name == "Perch" else 0  # A dash coin has the middle of that roof.
        spots.append(spot3(x - off * math.cos(math.radians(turn)), y - off * math.sin(math.radians(turn)), eave + 0.7 + 0.8))
    challenge("Thief", "gull", (78, 179), f'Perches = PackedVector3Array({floats(c for p in spots for c in p)})\nEnds = PackedInt32Array({", ".join(map(str, bay.THIEF_ENDS))})')
    ball_body("Thief/Gull", spots[0], 0.95)
    node("Look", "Node3D", "Thief/Gull")
    for name, kind, props, color in (("Body", "CSGSphere3D", "position = Vector3(0, 0, -0.1)\nradius = 0.55", "White"), ("Head", "CSGSphere3D", "position = Vector3(0, 0.55, 0.4)\nradius = 0.35", "White"), ("Beak", "CSGBox3D", "position = Vector3(0, 0.5, 0.85)\nsize = Vector3(0.16, 0.16, 0.5)", "Orange"),
                                     ("WingA", "CSGBox3D", "position = Vector3(-0.9, 0.15, -0.1)\nrotation = Vector3(0, 0, -0.35)\nsize = Vector3(1.3, 0.1, 0.6)", "Grey"), ("WingB", "CSGBox3D", "position = Vector3(0.9, 0.15, -0.1)\nrotation = Vector3(0, 0, 0.35)\nsize = Vector3(1.3, 0.1, 0.6)", "Grey"),
                                     ("Hat", "CSGCylinder3D", "position = Vector3(0, 1, 0.35)\nradius = 0.32\nheight = 0.35", "Pink"), ("Brim", "CSGCylinder3D", "position = Vector3(0, 0.84, 0.35)\nradius = 0.6\nheight = 0.06", "Pink")):
        node(name, kind, "Thief/Gull/Look", f'{props}\nmaterial = SubResource("{color}")')
    x, y, z = spot3(51.5, 168.5, HOUSES_HIGH)
    sign("Goals/Thief", (x, y + 4.4, z), "STOP, THIEF!\nup on this roof", 60)


def big_one():
    """The raft at the end of the wharf, the cod before it, and the way they go."""
    way = [spot3(x, y, 0) for x, y, _ in bay.COD]
    along = [0.0]
    for a, b in zip(way, way[1:]):
        along.append(along[-1] + math.dist(a, b))
    at = lambda i: along[int(i)] + (along[min(int(i) + 1, len(along) - 1)] - along[int(i)]) * (i % 1)
    height = -0.15  # Of the raft's middle; its top is a little over the water.
    challenge("BigOne", "cod", (157.5, 81), f'Way = PackedVector3Array({floats(c for x, _, z in way for c in (x, height, z))})\nDrift = PackedFloat32Array({floats(d for _, _, d in bay.COD)})\n'
              f'Buoys = PackedVector2Array({floats(c for i, side in bay.COD_BUOYS for c in (at(i), side))})\nLogs = PackedFloat32Array({floats(at(i) for i in bay.COD_LOGS)})')
    resources.append('[sub_resource type="BoxShape3D" id="RaftShape"]\nsize = Vector3(4.2, 0.5, 4.2)\n')
    node("Raft", "AnimatableBody3D", "BigOne", f"position = {vec((way[0][0], height, way[0][2]))}\nsync_to_physics = false")
    node("Shape", "CollisionShape3D", "BigOne/Raft", 'shape = SubResource("RaftShape")')
    node("Lid", "CSGBox3D", "BigOne/Raft", 'size = Vector3(4.2, 0.5, 4.2)\nmaterial = SubResource("Pad")')
    ball_body("BigOne/Cod", way[0], 1.0)
    for name, kind, props, color in (("Fin", "CSGPolygon3D", "position = Vector3(0.12, 0, 0)\nrotation = Vector3(0, -1.5708, 0)\npolygon = PackedVector2Array(-1, 0, 0.9, 0, -0.7, 1.7)\ndepth = 0.24", "Teal"), ("Back", "CSGSphere3D", "position = Vector3(0, -0.5, 0)\nradius = 1.0", "Teal"),
                                     ("Tail", "CSGBox3D", "position = Vector3(0, 0.1, -2.4)\nrotation = Vector3(0.6, 0, 0)\nsize = Vector3(0.2, 1.2, 0.8)", "Teal")):
        node(name, kind, "BigOne/Cod", f'{props}\nmaterial = SubResource("{color}")')
    node("Line", "CSGBox3D", "BigOne", 'visible = false\nsize = Vector3(0.12, 0.12, 4.2)\nmaterial = SubResource("Pink")')
    dx, _, dz = spot3(70.5, 80.6, 0)
    node("Dock", "Marker3D", "BigOne", f"position = {vec((dx, 0.15, dz))}")
    sign("Goals/BigOne", (way[0][0], 4.6, way[0][2]), "HOOK THE BIG ONE\nstand on the lid, tongue the fin", 60)
    print(f"cod ride: {along[-1]:.0f} m")


def sawmill():
    """In the woods: stumps, a belt with a log rolling down it, a moving deck, three rings over the saws and a wall for the tongue, to the lever."""
    x0, y0 = bay.SAW
    px, high, pz = spot3(x0, y0, BACK_HIGH)
    top = high + 11.6
    back, belt = bay.SAW_BACK - y0, bay.SAW_BELT - y0
    group("Saw")

    def floor(name, xs, zs, up, low=high - 0.5, color="Wood"):  # Right and down from the pad.
        basis.box(f"Saw/{name}", (px + xs[0], px + xs[1]), (low, up), (pz + zs[0], pz + zs[1]), color)

    for i, (x, y, up) in enumerate(bay.STUMPS):
        sx, _, sz = spot3(x, y, 0)
        node(f"Stump{i + 1}", "CSGCylinder3D", "Saw", f'position = {vec((sx, (high - 0.5 + up) / 2, sz))}\nuse_collision = true\nradius = 1.6\nheight = {up - high + 0.5:g}\nsides = 10\nmaterial = SubResource("Wood")')
    floor("Foot", (31.5, 39), (-3, 3), high + 6.6)
    wedge("Saw/Belt", (*place(x0 + 39, y0), high + 6.6), (*place(x0 + 57, y0), top), 5, high - 0.5, "Coal")
    floor("Turn", (57, 65), (-4, 4), top)
    resources.append('[sub_resource type="BoxShape3D" id="SawDeck"]\nsize = Vector3(4, 0.6, 4)\n')
    node("Ferry", "AnimatableBody3D", "Saw", f'position = {vec((px + 61, top - 0.3, pz + 8))}\nsync_to_physics = false\nscript = ExtResource("shuttle")\nTravel = Vector3(0, 0, 10)\nOneWaySeconds = 2.6\nDockPauseSeconds = 1.6')
    node("Collision", "CollisionShape3D", "Saw/Ferry", 'shape = SubResource("SawDeck")')
    node("Deck", "CSGBox3D", "Saw/Ferry", 'size = Vector3(4, 0.6, 4)\nmaterial = SubResource("Pad")')
    floor("Corner", (57, 65), (back - 4, back + 4), top)
    for i, off in enumerate((50.5, 36.5, 22.5)):
        hook("Saw", f"Ring{i + 1}", (px + off, top + 5.5, pz + back), (0, 5.5), high)
    floor("Land", (6, 15), (back - 3.5, back + 3.5), top)
    floor("Wall", (-6, 3), (back - 4.5, back + 4.5), top + 6.5, color="PadTop")
    floor("AnimalBelt", (4, 61), (belt - 1.7, belt + 1.7), high + 0.6, high - 0.2, "Coal")
    stops = [(35, 6.6, 0), (60, 11.6, -1), (61, 11.6, back), (11, 11.6, back)]
    challenge("Sawmill", "sawrun", (x0 - 1, y0 + back - 2.5, top + 6.5), f"Ride = {vec((-50, 0, 0))}\nSeconds = {SAW_SECONDS}\nStops = PackedVector3Array({floats(c for s in stops for c in s)})", (px, high, pz))
    # One log at a time: with a second one 9 m behind, he comes down from the jump right on it.
    hazard("Sawmill/Log1", (57, 12, 0), (-18, -5, 0), 3.0, (0.3, 0.35, 2.4), 2.5, radius=0.4)
    hazard("Sawmill/Edge", (58.2, 11.9, 3), (5.6, 0, 0), 1.8, (0.8, 0.8, 0.3), 2.5, returns=True, radius=1.0, long=0.2, color="Saw", sides=12)
    for i, off in enumerate((43.5, 29.5)):
        hazard(f"Sawmill/Saw{i + 1}", (off - 4, 1.5, back), (8, 0, 0), 2.2, (3, 3, 0.5), 2.0, returns=True, radius=4.0, long=0.3, color="Saw", sides=16)
    hazard("Sawmill/Blade", (5, 1.6, belt), (0, 0, 0), 1.0, (2.6, 3, 0.4), 2.0, radius=3.4, long=0.3, color="Saw", sides=16)
    # A beaver made of blocks. It sits on its log and looks where the belt goes, toward the blade.
    node("Rider", "Node3D", "Sawmill", f"position = {vec((58, 1.1, belt))}")
    node("Log", "CSGCylinder3D", "Sawmill/Rider", f'rotation = {vec((0, 0, math.pi / 2))}\nradius = 0.6\nheight = 5\nsides = 10\nmaterial = SubResource("Wood")')
    for name, x, y, z, r, color in (("Body", 0, 1.3, 0, 0.85, "Fur"), ("Belly", -0.25, 1.2, 0, 0.7, "Wood"), ("Head", -0.25, 2.35, 0, 0.6, "Fur"), ("Snout", -0.7, 2.2, 0, 0.34, "Wood"), ("Nose", -1.0, 2.35, 0, 0.13, "Coal"),
                                    ("EarA", -0.1, 2.85, -0.42, 0.18, "Fur"), ("EarB", -0.1, 2.85, 0.42, 0.18, "Fur"), ("EyeA", -0.72, 2.6, -0.25, 0.1, "Coal"), ("EyeB", -0.72, 2.6, 0.25, 0.1, "Coal")):
        node(name, "CSGSphere3D", "Sawmill/Rider", f'position = {vec((x, y, z))}\nradius = {r}\nmaterial = SubResource("{color}")')
    for name, at, size, turn, color in (("Tail", (1.35, 0.95, 0), (1.5, 0.16, 0.95), 0.25, "Coal"), ("Teeth", (-0.95, 1.92, 0), (0.1, 0.34, 0.3), 0, "White")):
        node(name, "CSGBox3D", "Sawmill/Rider", f'position = {vec(at)}\nrotation = {vec((0, 0, turn))}\nsize = {vec(size)}\nmaterial = SubResource("{color}")')
    ball_body("Sawmill/Lever", (-4.5, 19.7, back), 0.8)
    node("Rod", "CSGBox3D", "Sawmill/Lever", 'position = Vector3(0, -0.8, 0)\nsize = Vector3(0.25, 1.6, 0.25)\nmaterial = SubResource("Slab")')
    node("Knob", "CSGSphere3D", "Sawmill/Lever", 'radius = 0.6\nmaterial = SubResource("Pink")')
    node("SawPad", "CSGCylinder3D", "Goals", f'position = {vec((px, high + 0.03, pz))}\nradius = 1.8\nheight = 0.08\nsides = 24\nmaterial = SubResource("Pad")')
    sign("Goals/Sawmill", (px, high + 4.4, pz), "SAVE THE BEAVER\nstand here, then over the stumps to the pink lever", 60)
    # The woods round it all, clear of his way and of the camera behind him.
    rng, trees = random.Random(12), []
    for _ in range(3000):
        x, y = rng.uniform(212, 315), rng.uniform(243, 332)
        off = min(abs(y - y0) if x < 306 else 99, abs(y - bay.SAW_BACK) if x < 306 else 99, math.dist((x, y), (301, 309)) - 6)
        if len(trees) == 75:
            break
        if off > 7 and near_way(x, y) > 6 and abs(y - bay.SAW_BELT) > 4 and all(math.dist((x, y), t) > 5 for t in trees) and min(math.dist((x, y), bay.HOUSES[h][:2]) for h in ("Mill", "MillShed")) > 11:
            trees.append((x, y))
            village.tree(300 + len(trees), *place(x, y), ground(*place(x, y)), rng)


SAW_SECONDS = 60.0


def near_way(x, y):
    """How far a place is from the lanes and slopes up to the sawmill."""
    points = [p for name in ("MillYard", "MillWoods") for p in bay.LANES[name]]
    low, high = next((a, b) for name, a, _, b, _ in bay.RAMPS if name == "ToWoods")
    points += [tuple(a + (b - a) * k / 8 for a, b in zip(low, high)) for k in range(9)]
    return min(math.dist((x, y), p) for p in points)


def caplin():
    """The beach by the farm: waves throw caplin up on the sand, a buddy explains and starts it. CaplinRun.cs makes the fish and the waves."""
    bx, _, bz = spot3(*bay.CAPLIN_BUDDY, 0)
    left, right = bay.CAPLIN
    edge = [p for p in bay.curve(bay.COAST) if left <= p[0] <= right]
    shore = [spot3(x, y, 0) for x, y in edge[::max(1, len(edge) // 14)]]
    x, y = bay.CAPLIN_BUDDY
    challenge("Caplin", "caplin", (x - 3.5, y - 1.5), f"Shore = PackedVector3Array({floats(c for px, py, pz in shore for c in (px - bx, 0, pz - bz))})\nSeaHeight = {SEA}", (bx, 0, bz))
    # The buddy: a puffin in a yellow hat, in simple shapes for now. His front is +Z.
    ball_body("Caplin/Buddy", (0, 1, 0), 1.0)
    ball = lambda x, y, z, r: f"position = {vec((x, y, z))}\nradius = {r}"
    for name, kind, props, color in (("Body", "CSGSphere3D", ball(0, 0, 0, 0.75), "Coal"), ("Belly", "CSGSphere3D", ball(0, -0.05, 0.22, 0.62), "White"), ("Head", "CSGSphere3D", ball(0, 0.95, 0.05, 0.48), "Coal"), ("Face", "CSGSphere3D", ball(0, 0.93, 0.18, 0.4), "White"),
                                     ("EyeA", "CSGSphere3D", ball(-0.17, 1.05, 0.53, 0.07), "Coal"), ("EyeB", "CSGSphere3D", ball(0.17, 1.05, 0.53, 0.07), "Coal"),
                                     ("Beak", "CSGBox3D", "position = Vector3(0, 0.85, 0.7)\nsize = Vector3(0.16, 0.36, 0.5)", "Orange"),
                                     ("Hat", "CSGCylinder3D", "position = Vector3(0, 1.4, 0)\nradius = 0.42\nheight = 0.4\nsides = 12", "Yellow"), ("Brim", "CSGCylinder3D", "position = Vector3(0, 1.22, -0.05)\nradius = 0.68\nheight = 0.08\nsides = 12", "Yellow"),
                                     ("Feet", "CSGBox3D", "position = Vector3(0, -0.92, 0.2)\nsize = Vector3(0.8, 0.16, 0.7)", "Orange")):
        node(name, kind, "Caplin/Buddy", f'{props}\nmaterial = SubResource("{color}")')
    qx, _, qz = spot3(*bay.CAPLIN_BOARD, 0)
    node("Board", "Node3D", "Caplin", f"position = {vec((qx - bx, 0, qz - bz))}\nrotation = {vec((0, math.pi, 0))}")
    node("Plank", "CSGBox3D", "Caplin/Board", 'position = Vector3(0, 2.25, 0)\nsize = Vector3(3.2, 3.4, 0.2)\nmaterial = SubResource("Slab")')
    node("Post", "CSGBox3D", "Caplin/Board", 'position = Vector3(0, 0.3, 0)\nsize = Vector3(0.3, 0.8, 0.2)\nmaterial = SubResource("Wood")')
    sign("Goals/Caplin", (bx, 5.2, bz), "CAPLIN ROLL", 60)


def mitts():
    challenge("Mitts", "lostset", (115, 209))
    for i, (x, y, up) in enumerate(bay.MITTS):
        nodes.append(f'[node name="Mitt{i + 1}" parent="Mitts" instance=ExtResource("mitt")]\nposition = {vec(spot3(x, y, ground(*place(x, y)) + up))}\n')


def secret():
    """The door under the arch, and its room far overhead: hops, three rings, a ring that carries him, and a wall for the tongue."""
    high = 600
    node("Secret", "Node3D", ".", f'script = ExtResource("secret")\nRoomFall = {high - 14}.0\nRoom = NodePath("Room")', ' node_paths=PackedStringArray("Room")')
    resources.append('[sub_resource type="BoxShape3D" id="DoorTrigger"]\nsize = Vector3(2.4, 3, 2.4)\n')
    resources.append('[sub_resource type="SphereMesh" id="SkyBall"]\nradius = 170.0\nheight = 340.0\nradial_segments = 48\nrings = 24\nflip_faces = true\nmaterial = SubResource("SecretSky")\n')
    x, y, z = spot3(*bay.STAR)
    sx, _, sz = spot3(153.6, 79, 0)

    def area(name, at):
        node(name, "Area3D", "Secret", f"position = {vec((at[0], at[1] + 1.5, at[2]))}\ncollision_layer = 0")
        node("Shape", "CollisionShape3D", f"Secret/{name}", 'shape = SubResource("DoorTrigger")')

    def part(name, at, size, color="Pad", collide=True):  # at = the middle of its top
        node(name, "CSGBox3D", "Secret/Room", f"position = {vec((at[0], at[1] - size[1] / 2, at[2]))}\n" + ("use_collision = true\n" if collide else "") + f'size = {vec(size)}\nmaterial = SubResource("{color}")')

    # Up under the arch, higher than he can jump. The tongue pulls him in.
    area("Door", (x, y - 1.2, z))
    rx, ry, wide = bay.STAR_ROCK
    prism("Rocks/StarRock", round_shape(rx, ry, wide, sides=7), BED, 0.8, "RedRock")
    resources.append('[sub_resource type="CylinderShape3D" id="StarShape"]\nradius = 1.5\nheight = 0.4\n')
    node("Star", "StaticBody3D", "Secret", f'position = {vec((x, y, z))}\ncollision_layer = 2\ncollision_mask = 0\nscript = ExtResource("starhole")')
    node("Shape", "CollisionShape3D", "Secret/Star", 'shape = SubResource("StarShape")')
    node("In", "Marker3D", "Secret/Star", "position = Vector3(0, -0.6, 0)")
    node("Glow", "CSGCylinder3D", "Secret/Star", 'radius = 1.5\nheight = 0.3\nsides = 5\nmaterial = SubResource("StarDoor")')
    beam("Goals/StarString", (x, y, z), (x, ARCH_HIGH - 2.4, z), 0.15)
    node("Outside", "Marker3D", "Secret", f"position = {vec((sx, 0.05, sz))}\nrotation = {vec((0, math.pi / 2, 0))}")
    node("Room", "Node3D", "Secret")
    node("Inside", "Marker3D", "Secret", f"position = {vec((0, high + 0.05, 0))}")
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
    group("Rocks", "Ice", "Boats", "Floats", "Slabs")
    rng = random.Random(11)
    for i, (x, y, r) in enumerate(bay.ROCKS):
        prism(f"Rocks/Rock{i + 1}", round_shape(x, y, r, sides=8, rng=rng), BED, (0.4, 1.1, 0.7, 1.5, 0.9)[i % 5], "RedRock")
    for i, (x, y, r) in enumerate(bay.SLABS):
        prism(f"Slabs/Slab{i + 1}", round_shape(x, y, r, sides=5, rng=rng), BED, (0.6, 1.2, 0.8)[i], "Slab")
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
    for name, degrees in (("Ice", 182), ("Rocks", 149)):
        for i in range(2):
            a = math.radians(degrees + i * 13)
            sx, sy = place(bay.ISLAND[0] + 16 * math.cos(a), bay.ISLAND[1] + 16 * math.sin(a))
            block(f"Island/{name}{i + 1}", (sx, (1.8, 4.4)[i] / 2 - 0.25, -sy), (4, (1.8, 4.4)[i] + 0.5, 3.6), -a, "RedRock")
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
    "Start": (*bay.START, (1, -0.8), None), "Beach": (*bay.BEACH, (0, -1), None), "Wharf": (57, 91, (1, -0.3), 0.06), "Village": (108, 206, (1, 0), None), "Church": (24, 238, (1, 0.3), None), "Hill": (71, 290, (0, -1), None),
    "Party": (254, 194, (-0.3, -1), None), "Farm": (-14, 112, (1, 0), None), "Caplin": (-16, 79, (-1, 0.2), None), "Site": (240, 93, (1, -0.8), None), "RightBeach": (155.5, 122, (-0.3, -1), None), "Middle": (112, 97, (-0.4, -1), 0.4),
    "Arch": (166, 87.5, (0, -1), None), "Iceberg": (98, 45.6, (0.2, -1), BERG_TOP), "Lighthouse": (163, 23.4, (1, 0.6), None)}


def challenge_stations():
    """Where F4 puts him to try each challenge, by its number: near it, never on what starts it."""
    spots = {"Light the street": (-3, 141, (0.6, 0.8)), "School bell": (46, 222, (0.6, 0.8)), "Caplin roll": (-16, 79, (-1, 0.2)), "Race to the lighthouse": (60.5, 90, (1, -0.35), 0.06), "Coin dash": (22, 185, (0, -1)),
             "Stop, thief!": (55.3, 165.7, (0.5, -0.8), 10), "Hook the big one": (69, 80, (1, 0), 0.06), "Iceberg climb and slide": SPOTS["Iceberg"], "Lighthouse": SPOTS["Lighthouse"],
             "Sawmill": (240, 288, (0, 1), BACK_HIGH), "Secret level": SPOTS["Arch"], "Lights out": SPOTS["Site"]}
    for number, _, _, name in bay.GOALS:
        if name in spots:
            x, y, way, *high = spots[name]
            station(f"{number:02} {name}", *place(x, y), (way[0], -way[1]), high[0] if high else None)


def places():
    challenge_stations()
    for name, (x, y, way, high) in SPOTS.items():
        rest(name, *place(x, y), (way[0], -way[1]), high)
        if name != "Caplin":
            station(name, *place(x, y), (way[0], -way[1]), high)
    light.stations()
    flies((100, 143, 2.5), (104, 134, 2.6), (99, 124.5, 2), (112, 106, 2.4), (104, 77, 3), (103, 58, 2.4),   # Out over the water.
          (82, 57, 2.2), (129, 36, 3), (145, 32, 3.2), (125, 74, 2.8), (154, 49, 2.8), (133, 110, 2.8),
          (88, 101, 2.5), (68, 72, 2.2),
          (111.5, 119.5, 2), (142, 92.5, 2), (124, 26.3, 2), (79, 80, 2), (211, 50, 2),
          (164.5, 64, 12), (140, 146, 3.2), (26, 100, 5.5), (171, 95, 2.2), (69.5, 166.5, 9.5), (72, 282, 3), (-2, 95, 2), (203, 132, 2), (66, 213, 2), (166, 199, 2), (-30, 170, 2), (262, 196, 2), (212, 268, 2), (300, 100, 2), (84, 196.5, 15.8))  # On land.


SCRIPTS = [f'[ext_resource type="Script" path="res://Scripts/Levels/{file}.cs" id="{key}"]' for key, file in
           (("street", "StreetLights"), ("lostset", "LostSet"), ("race", "RaceRival"), ("secret", "SecretDoor"), ("dash", "CoinDash"), ("bell", "BellWaves"), ("searchlights", "Searchlights"), ("bossgate", "BossGate"), ("smash", "SmashPlatform"), ("gull", "GullChase"), ("cod", "CodRide"), ("sawrun", "SawRun"), ("caplin", "CaplinRun"), ("hazard", "MovingHazard"), ("allcoins", "AllCoins"), ("starhole", "StarHole"))]
SCRIPTS += ['[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ChallengeCoin.tscn" id="coinlook"]', '[ext_resource type="PackedScene" path="res://Scenes/Collectibles/LostMitt.tscn" id="mitt"]', '[ext_resource type="PackedScene" path="res://Scenes/Enemies/LobsterBoss.tscn" id="lobster"]', '[ext_resource type="Shader" path="res://Assets/Materials/SecretSky.gdshader" id="secretsky"]']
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
    # Nothing else is written on the screen here but the frame rate (developer, 31 December 2026). The labels stay, as Playground.cs fills them.
    for line in ('[node name="Status" type="Label" parent="HUD"]', '[node name="Rewards" type="Label" parent="HUD"]', '[node name="PlaygroundMenu" parent="." instance=ExtResource("menu")]'):
        assert text.count(line) == 1
        text = text.replace(line, line + ("\nShowHint = false" if "Menu" in line else "\nvisible = false"))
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
    dash()
    school()
    site()
    lights_out()
    thief()
    big_one()
    sawmill()
    caplin()
    challenge("AllCoins", "allcoins", (119, 208))
    mitts()
    secret()
    cave()
    places()
    big.TURN["Cave"] = 0
    big.flies("Cave", *[(x, y, z) for x, y, z in COINS])
    nodes.extend(PRIZES)
    village.save(SCENE, LAST, "Bay", "THE BAY", 39, "Start", [light.SCRIPT, *SCRIPTS], jars=17)
    finish()


if __name__ == "__main__":
    main()
