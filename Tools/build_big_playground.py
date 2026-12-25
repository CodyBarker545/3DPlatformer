"""Build the big playground, Game/Scenes/Levels/BigPlayground.tscn.

    python Tools/build_big_playground.py             build it
    python Tools/build_big_playground.py --replace   also when Godot saved it since; keeps a copy in Temp/

This script owns the scene and overwrites it, so make layout changes here. What it is for and what each area holds is in
Docs/BigPlayground.md. Game/Tests/BigPlayground.gd drives the real frog through it and reads places from the scene.
It uses the pieces of build_challenges.py and build_retro_challenges.py.

Six areas stand round a six-sided green, each in a frame of its own: -z runs outward from the Tower, +x is to the right
when looking outward, and the green ends at z = -30. A frame is a turned Node3D, so everything in it is written as if it
faced north. "Turn" is that angle in degrees: 0 north, 90 west, 180 south (the start), -90 east.

Reach (Docs/Movement.md): jump 2.1 m up, ledge 3.7 m, side somersault and ledge 5.4 m, long jump 10.4 m, tongue 8.5 m
from the mouth, so a jump and a shot get 11.9 m straight up. Swings land 13 to 19 m past the edge.
"""
from datetime import datetime
import json
import math
import sys

import build_challenges as basis
import build_retro_challenges as retro
from build_challenges import (GLOW, ROOT, box, gold, group, material, node, nodes, pad, ramp, resources, ride, slab,
                              slick_block, vec)
from build_retro_challenges import block, shove, skin, turner, wet, wheel

SCENE = ROOT / "Game/Scenes/Levels/BigPlayground.tscn"
LAST = ROOT / "Tools/build_big_playground.last"
PARTS = {"heal": "Collectibles/HealPickup.tscn", "menu": "Debug/PlaygroundMenu.tscn"}  # Made by the menu's builder.
SEA, FALL, BED = -11.5, -12, -13
GREEN = 30                       # Middle of the green to the middle of each side.
TAN = math.tan(math.radians(30))
TURN = {"Yard": 180, "Stones": 120, "Swings": 60, "Works": 0, "Climb": -60, "Robots": -120, "Tower": 0}
COLOR = {  # Deck, ground.
    "Yard": ("0.86, 0.71, 0.5", "0.68, 0.6, 0.46"), "Stones": ("0.3, 0.55, 0.72", "0.45, 0.72, 0.82"),
    "Swings": ("0.58, 0.48, 0.78", "0.44, 0.4, 0.58"), "Works": ("0.86, 0.5, 0.27", "0.6, 0.46, 0.38"),
    "Climb": ("0.56, 0.4, 0.27", "0.42, 0.52, 0.3"), "Robots": ("0.76, 0.38, 0.38", "0.58, 0.42, 0.42"),
    "Tower": ("0.42, 0.5, 0.68", "0.7, 0.72, 0.76")}


# ---------------------------------------------------------------- frames


def spin(p, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return (c * p[0] + s * p[2], p[1], -s * p[0] + c * p[2])


def frame(name, degrees):
    node(name, "Node3D", ".", f"rotation = {vec((0, math.radians(degrees), 0))}")


def polar(turn, r, y=0.0):
    """A place round the Tower, in the level: how far round, and how far out."""
    return spin((0, y, -r), turn)


def painted(area, build):
    """Runs one area's builder and gives its decks that area's colour."""
    first, made = len(nodes), len(resources)
    build()
    for things, start in ((nodes, first), (resources, made)):
        for i in range(start, len(things)):
            things[i] = things[i].replace('SubResource("Deck")', f'SubResource("Deck{area}")').replace(
                'SubResource("Ground")', f'SubResource("Ground{area}")')


# ---------------------------------------------------------------- pieces


def land(path, near, far, top=0.0, material="Ground", hole=None):
    """A slice of ground between two distances from the Tower, down into the sea. hole = x, z ranges and depth of a pit."""
    parent, name = path.split("/")
    points = [(-near * TAN, near), (near * TAN, near), (far * TAN, far), (-far * TAN, far)]
    flat = ", ".join(f"{c:.4f}" for p in points for c in p)
    node(name, "CSGPolygon3D", parent, f"position = {vec((0, top, 0))}\nrotation = {vec((-math.pi / 2, 0, 0))}\nuse_collision = true\n"
         f'polygon = PackedVector2Array({flat})\ndepth = {top - BED:g}\nmaterial = SubResource("{material}")')
    if hole:
        x, z, deep = hole
        node("Pit", "CSGBox3D", path, f"position = {vec(((x[0] + x[1]) / 2, -(z[0] + z[1]) / 2, -deep / 2 + 0.5))}\noperation = 2\n"
             f'size = {vec((x[1] - x[0], z[1] - z[0], deep + 1))}\nmaterial = SubResource("Concrete")')


def hexagon(path, apothem, y, material="Deck", slick=False):
    """A six-sided block round the Tower's middle. Its sides face the areas."""
    parent, name = path.split("/")
    node(name, "CSGCylinder3D", parent, f"position = {vec((0, (y[0] + y[1]) / 2, 0))}\nrotation = {vec((0, HEX, 0))}\nuse_collision = true\n"
         f'radius = {apothem / math.cos(math.radians(30)):.5g}\nheight = {y[1] - y[0]:g}\nsides = 6\nsmooth_faces = false\nmaterial = SubResource("{material}")',
         ' groups=["tongue_slick"]' if slick else "")


HEX = 0.0  # Godot's six-sided cylinder already has a flat side to the north.


def beam(path, a, b, wide=0.2, material="Concrete"):
    """A thin straight bar between two points. Only to look at."""
    parent, name = path.split("/")
    d = [q - p for p, q in zip(a, b)]
    length = math.sqrt(sum(c * c for c in d))
    yaw, pitch = math.atan2(-d[0], -d[2]), math.asin(d[1] / length)
    mid = [(p + q) / 2 for p, q in zip(a, b)]
    node(name, "CSGBox3D", parent, f"position = {vec(mid)}\nrotation = {vec((pitch, yaw, 0))}\nsize = {vec((wide, wide, length))}\n"
         f'material = SubResource("{material}")')


def leg(path, x, z, top, foot=0.0):
    """A thin post under something high, so it does not float. Not solid."""
    box(path, (x - 0.2, x + 0.2), (foot, top), (z - 0.2, z + 0.2), "Concrete", collide=False)


def hook(area, name, at, post=None, foot=BED):
    """A ring to swing from. post = sideways steps to a gallows post; without one it hangs from something else."""
    nodes.append(f'[node name="{name}" parent="{area}" instance=ExtResource("hook")]\nposition = {vec(at)}\n')
    if post:
        beam(f"{area}/{name}Arm", (at[0], at[1] + 1.4, at[2]), (at[0] + post[0], at[1] + 1.4, at[2] + post[1]), 0.3)
        leg(f"{area}/{name}Post", at[0] + post[0], at[2] + post[1], at[1] + 1.5, foot)


def lip(path, x, y, z):
    """A solid pink edge to shoot: he is pulled to it and climbs on."""
    box(path, x, y, z, "Tongue")


def crew(area, name, kind, places, facing=math.pi, sight=None, delay=2.0):
    """Robots that come back after a moment."""
    node(name, "Node3D", area, f'script = ExtResource("respawn")\nRobot = ExtResource("{kind}")\nDelay = {delay}')
    for i, at in enumerate(places):
        nodes.append(f'[node name="{kind.title()}{i + 1}" parent="{area}/{name}" instance=ExtResource("{kind}")]\n'
                     f"position = {vec(at)}\nrotation = {vec((0, facing, 0))}\n" + (f"SightRange = {sight}\n" if sight else ""))


def rest(name, area, at, way):
    """A checkpoint. After a fall he looks along way = (x, z)."""
    turn = TURN[area]
    basis.checkpoint(name, spin(at, turn))
    nodes[-4] = nodes[-4].replace("\ncollision_layer", f"\nrotation = {vec((0, math.radians(turn), 0))}\ncollision_layer", 1)
    node("WayOn", "Marker3D", f"Checkpoints/{name}", f"position = {vec((way[0], 0, way[1]))}")


def sign(path, at, text, size=60, scale=1.7):
    """Bigger than in the courses, because here he reads them from across the green. Gone up close, where it would
    cover the view."""
    basis.sign(path, at, text, size)
    nodes[-1] = nodes[-1].replace("pixel_size = 0.0055", f"pixel_size = {0.0055 * scale:.4f}").replace("range_end = 32.0", "range_begin = 6.0\nvisibility_range_end = 45.0")


def station(area, at, way):
    """Where the menu puts him down, looking along way = (x, z)."""
    yaw = math.atan2(-way[0], -way[1]) + math.radians(TURN[area])
    node(area, "Marker3D", "Stations", f"position = {vec(spin(at, TURN[area]))}\nrotation = {vec((0, yaw, 0))}", ' groups=["playground_station"]')


def prize(area, at):
    """The squeezebox, over the middle of what he stands on, with a tall light to steer by."""
    x, y, z = spin(at, TURN[area])
    nodes.append(f'[node name="{area}" parent="Motes" instance=ExtResource("lantern")]\nposition = {vec((x, y + 1.35, z))}\n')
    box(f"Beacons/{area}", (x - 0.3, x + 0.3), (y + 4, y + 16), (z - 0.3, z + 0.3), "Beacon", collide=False)


def heal(area, *places):
    for at in places:
        if "heal" in have:
            count = sum('ExtResource("heal")' in n for n in nodes)
            nodes.append(f'[node name="Heal{count + 1}" parent="Heals" instance=ExtResource("heal")]\nposition = {vec(spin(at, TURN[area]))}\n')


def flies(area, *places):
    for at in places:
        count = sum('ExtResource("mote")' in n for n in nodes)
        nodes.append(f'[node name="Fly{count + 1:02}" parent="Motes" instance=ExtResource("mote")]\nposition = {vec(spin(at, TURN[area]))}\n')


have = {key for key, file in PARTS.items() if (ROOT / "Game/Scenes" / file).exists()}


# ---------------------------------------------------------------- THE GREEN


def green():
    points = [spin((0, 0, -GREEN / math.cos(math.radians(30))), 30 + 60 * i) for i in range(6)]
    flat = ", ".join(f"{c:.4f}" for p in points for c in (p[0], -p[2]))
    node("Lawn", "CSGPolygon3D", "Green", f"rotation = {vec((-math.pi / 2, 0, 0))}\nuse_collision = true\npolygon = PackedVector2Array({flat})\n"
         f'depth = {-BED}\nmaterial = SubResource("Lawn")')
    box("Green/Sea", (-400, 400), (SEA - 0.1, SEA), (-400, 400), "Sea", collide=False)


# ---------------------------------------------------------------- YARD


def yard():
    """Practice, in any order. The lap over the roofs ends on the arch he saw from the start."""
    a = "Yard"
    land("Yard/Floor", GREEN, 66)
    station(a, (0, 0, -58), (0, 1))
    rest("Start", a, (0, 0, -58), (0, 1))
    sign("Yard/Hello", (-4.5, 3, -53), "Run anywhere.\nThe Tower is the way up.", 60)
    # How far a jump goes, painted on the floor of the lane.
    for i, (d, text) in enumerate([(0, "jump here"), (5, "5"), (8, "8"), (10, "10")]):
        box(f"Yard/Line{i}", (-4, 4), (0, 0.02), (-49.1 + d, -48.9 + d), "Goal", collide=False)
        sign(f"Yard/LineSign{i}", (4.8, 0.6, -49 + d), text, 44)
    # The range: how far the tongue goes. Three in reach and one not.
    box("Yard/RangeLine", (9.5, 22), (0, 0.02), (-54.1, -53.9), "Gold", collide=False)
    for i, (x, d) in enumerate([(11, 4), (14.2, 6), (17.4, 8), (20.6, 13)]):
        z = -54 + d
        box(f"Yard/Post{i + 1}", (x - 1.1, x + 1.1), (0, 4), (z, z + 0.6), "Concrete")
        box(f"Yard/Range{i + 1}", (x - 0.9, x + 0.9), (1, 2.8), (z - 0.1, z), "Tongue")
        sign(f"Yard/RangeSign{i + 1}", (x, 4.7, z), f"{d} m" if d < 9 else f"{d} m\ntoo far", 54)
    # The lap: step, high ledge, kicks between two walls, a dash across to the arch.
    box("Yard/Step", (-16.5, -11.5), (0, 1.6), (-57, -53))
    box("Yard/Ledge", (-17, -11), (0, 4.8), (-50.5, -44.5))
    gold("Yard/LedgeEdge", (-17, -11), (-50.5, -44.5), 4.8, "n")
    box("Yard/Wall", (-18, -17), (0, 15.5), (-50.5, -44.5))
    box("Yard/House", (-11, -6), (0, 13), (-50.5, -44.5))
    gold("Yard/HouseEdge", (-11, -6), (-50.5, -44.5), 13, "w")
    sign("Yard/KickSign", (-14, 7.6, -51), "Kick wall to wall", 44)
    # A hill to slide down and leap from.
    ramp("Yard/Hill", (-14, 0, -27), (-14, 3.4, -37), 5)
    box("Yard/HillTop", (-16.5, -11.5), (0, 3.4), (-42, -37))
    # The arch. Pale wet stone, so his legs have to do it.
    slick_block("Yard/Arch", (-10, 10), (12, 13), (-36, -31.5), "n")
    for i, x in enumerate([-10, 8.8]):
        box(f"Yard/ArchLeg{i + 1}", (x, x + 1.2), (0, 12), (-35.4, -32.1), "Slick")
    prize(a, (6.5, 13, -33.75))
    # Home: one big swing to the foot of the Tower.
    hook(a, "HomeHook", (0, 20, -26))
    for i, x in enumerate([-3.5, 3.5]):
        leg(f"Yard/Mast{i + 1}", x, -31.9, 21.5, 13)
        beam(f"Yard/MastArm{i + 1}", (x, 21.4, -31.9), (0, 21.4, -26), 0.25)
    flies(a, (-14, 2.6, -55), (-14, 6.2, -49), (-14, 9, -47.5), (-8, 15.4, -40.2), (0, 14.4, -32.5), (0, 16.2, -30))


# ---------------------------------------------------------------- STONES


def stones():
    """Two lines over one pool: small hops, or a slope and two leaps. They cross, meet, and go on together."""
    a = "Stones"
    land("Stones/Pool", GREEN, 74, -1)
    station(a, (-6.5, 0, -18), (0, -1))
    rest("Stones", a, (-8.5, 0, -26), (0.15, -1))
    sign("Stones/Sign", (-5.5, 3, -29), "Hop, or launch off the slope", 54)
    # Small ones. They pass under the first leap, go round, and cross in front of the second.
    for i, (x, z, top) in enumerate([(-9.5, -34, 0.3), (-3.8, -35.6, 0.9), (1.8, -36.6, 1.6), (5.2, -41.3, 2.3), (4.8, -47, 3.0),
                                     (0.5, -50.6, 3.7), (-4.5, -53.6, 4.3)]):
        pad(f"Stones/Hop{i + 1}", x, z, top, 2.5)
        leg(f"Stones/HopLeg{i + 1}", x, z, top - 0.6, -1)
    # Fast ones.
    ramp("Stones/Slope", (-1.5, 0, -19), (-1.5, 2.2, -27), 5)
    slab("Stones/Skip1", (-8, 0.8), (-48, -39), 3.2)
    slab("Stones/Meet", (-22, -8), (-66, -55), 5)
    gold("Stones/MeetEdge", (-22, -8), (-66, -55), 5, "e")
    for i, (x, z, top) in enumerate([(-6, -45, 2.6), (-1, -41, 2.6), (-20, -57, 4.4), (-11, -64, 4.4)]):
        leg(f"Stones/Leg{i + 1}", x, z, top, -1)
    rest("StonesMeet", a, (-15, 5, -59), (1, -0.1))
    heal(a, (-19, 5, -64))
    # Together: two slopes in a row along the back, to the squeezebox.
    ramp("Stones/Climb1", (-8.6, 5, -62), (-1, 7.9, -62), 5.5)
    ramp("Stones/Climb2", (9, 8.6, -62), (19, 12.2, -62), 5.5)
    slab("Stones/High", (28.5, 39.5), (-66.5, -57.5), 13.2)
    for i, (x, top) in enumerate([(-1.6, 7), (9.6, 8.1), (18.4, 11.3), (33, 12.6)]):
        leg(f"Stones/BackLeg{i + 1}", x, -62, top, -1)
    rest("StonesHigh", a, (31, 13.2, -64), (-0.4, 1))
    prize(a, (34.5, 13.2, -62))
    # Home: down, over the gap, and off the kicker to the foot of the Tower.
    out = math.hypot(32, 57.5)
    at = lambda r, y: (32 / out * r, y, -57.5 / out * r)
    ramp("Stones/Road1", at(65, 13.2), at(54, 9.2), 5)
    ramp("Stones/Road2", at(43, 6.2), at(36, 6.2), 5)
    ramp("Stones/Kicker", at(36.1, 6.2), at(27.5, 8.8), 5)
    for i, (r, top) in enumerate([(54.5, 8.7), (42, 5.6), (36, 5.6), (28.2, 8)]):
        x, _, z = at(r, 0)
        leg(f"Stones/RoadLeg{i + 1}", x, z, top, BED if r > 30 else 0)
    flies(a, (-9.5, 1.8, -34), (-3.8, 2.4, -35.6), (1.8, 3.1, -36.6), (-1.5, 5.2, -31), (-1.5, 6, -34), (4, 11.3, -62), (23.5, 15.6, -62), at(49, 10.8))


# ---------------------------------------------------------------- SWINGS


def swings():
    """A canyon: out along the low rings, back over the top along the high ones."""
    a = "Swings"
    station(a, (-9, 0, -24), (-0.1, -1))
    rest("Swings", a, (-9, 0, -26.5), (-0.1, -1))
    sign("Swings/Sign", (-5, 3, -29), "Shoot a ring. Space lets go", 54)
    hook(a, "Ring1", (-10.2, 7, -35.5), (-6, 0))
    slab("Swings/Rest1", (-18, -8.5), (-51, -44), -1, thick=1)
    # Three round a bend.
    hook(a, "Ring2", (-13.2, 6.6, -57), (-7, 0))
    hook(a, "Ring3", (-7.5, 7, -65.3), (-5, -5))
    hook(a, "Ring4", (1.7, 7.6, -69.2), (0, -7))
    slab("Swings/Rest2", (10.5, 18.5), (-74, -65), 1.5, thick=1)
    rest("SwingsTurn", a, (14.5, 1.5, -71), (0, 1))
    heal(a, (17, 1.5, -72.5))
    # The hard way: a ring on a trolley goes straight there and rises.
    node("Trolley", "AnimatableBody3D", a, 'position = Vector3(-3.4, 5.6, -44.8)\nscript = ExtResource("shuttle")\nTravel = Vector3(7, 5, 0)\n'
         "OneWaySeconds = 2.2\nDockPauseSeconds = 1.0")
    nodes.append('[node name="Ring" parent="Swings/Trolley" instance=ExtResource("hook")]\n')
    resources.append('[sub_resource type="BoxMesh" id="Trolley"]\nmaterial = SubResource("Moving")\nsize = Vector3(1.6, 0.4, 0.8)\n')
    node("Truck", "MeshInstance3D", "Swings/Trolley", 'position = Vector3(0, 1.4, 0)\nmesh = SubResource("Trolley")')
    beam("Swings/Rail", (-5.4, 5.85, -44.8), (6.4, 14.28, -44.8), 0.25)
    leg("Swings/RailLeg1", -5.4, -44.8, 6, BED)
    leg("Swings/RailLeg2", 6.4, -44.8, 14.3, BED)
    # Up, then left across the middle onto a wet lift, then the pink edge.
    hook(a, "Ring5", (14.5, 9.5, -59.5), (6, 0))
    slab("Swings/Rest3", (10.5, 18.5), (-54, -44), 5, thick=1)
    gold("Swings/Rest3Edge", (10.5, 18.5), (-54, -44), 5, "n")
    hook(a, "Ring6", (5, 12.2, -50), (0, 7))
    ride("Swings/Lift", (-9, -3.5), (-52.8, -47.2), 5, (0, 4.5, -2.5), 2.4, 1.0, material="Slick")
    nodes_group("Lift", "Swings")
    skin("Swings/Lift", (0, 0, 0), (5.2, 0.63, 5.3), "Moving")
    slick_block("Swings/High", (-12, -4), (13.3, 14.5), (-67, -59))
    lip("Swings/Lip", (-10.5, -5.5), (13.8, 14.505), (-59, -58.4))
    beam("Swings/Ring3Rope", (-7.5, 8.2, -65.3), (-7.5, 13.3, -65.3), 0.1)
    for i, (x, z, top) in enumerate([(-17.5, -47.5, -2), (-10.5, -47.5, -2), (11, -73.5, 0.5), (18, -65.5, 0.5), (18, -53.5, 4), (18, -44.5, 4),
                                     (-11.6, -66.6, 13.3), (-4.4, -66.6, 13.3)]):
        leg(f"Swings/Leg{i + 1}", x, z, top, BED)
    prize(a, (-8, 14.5, -64))
    rest("SwingsHigh", a, (-6, 14.5, -61.5), (0, 1))
    # Home on the high line, to the first ledge of the Tower's west way. Past it he comes down on the Tower's foot.
    line = [(-8, 21.3, -53), (-6, 21.3, -43.8), (-4, 21.3, -34.6), (-2, 21.3, -25.6)]
    rope = [(-8, 25, -66.5)] + [(x, y + 1.4, z) for x, y, z in line] + [(-0.5, 23.5, -5.2)]
    leg("Swings/Mast", -8, -66.5, 25, 14.5)
    for i, at in enumerate(line):
        hook(a, f"Home{i + 1}", at)
    for i in range(len(rope) - 1):
        beam(f"Swings/Rope{i + 1}", rope[i], rope[i + 1], 0.12, "Gold")
    flies(a, (-9.3, 3, -32), (-13.4, 2.5, -53.5), (-10.2, 6.2, -61.2), (14.5, 5, -62.5), (9, 8, -50), (-6.3, 12.5, -55.5), (-8, 17.6, -57))


def nodes_group(name, parent):
    """Makes something that moves refuse the tongue."""
    at = next(i for i in range(len(nodes) - 1, -1, -1) if nodes[i].startswith(f'[node name="{name}" ') and f'parent="{parent}"]' in nodes[i])
    nodes[at] = nodes[at].replace('"]\n', '" groups=["tongue_slick"]]\n', 1)


# ---------------------------------------------------------------- WORKS


def works():
    """One machine. Each part hands him to the next: thrown, carried over, stairs, round, thrown again."""
    a = "Works"
    land("Works/Floor", GREEN, 50)
    station(a, (-9, 0, -24), (-0.1, -1))
    rest("Works", a, (-9, 0, -27), (0, -1))
    sign("Works/Sign", (-4.5, 3, -30.5), "Green moves.\nJump while the lift rises", 54)
    ride("Works/Lift1", (-12, -8), (-36.2, -32.2), 0.1, (0, 6, 0), 1.5, 0.8, waits=True)
    slick_block("Works/Shed", (-14, -6), (0, 10.4), (-44, -36.5), "s")
    # The wheel: on at the left, over the top, off at the right.
    wheel("Works", "Car", (5.3, 12, -40), 8, 6, 14.0, (0, 0, -1), lip=True)
    for i, x in enumerate([2.6, 8]):
        beam(f"Works/WheelLeg{i + 1}", (x, 0, -42.6), (5.3, 12, -42.6), 0.4)
    slab("Works/Loft", (14.2, 21.8), (-44, -36), 17)
    rest("WorksLoft", a, (18.5, 17, -39.5), (0, -1))
    heal(a, (20.8, 17, -37))
    # Drawers become stairs, over the drop.
    box("Works/Cabinet", (22, 28), (BED, 24), (-60, -44), "Slick")
    for i, (z, top) in enumerate([(-47, 18.2), (-52, 19.4), (-57, 20.6)]):
        shove(f"Works/Drawer{i + 1}", (22.15, 27.6), (z - 1.7, z + 1.7), top, 1.4, (-5.8, 0, 0), 0.9, 2.4)
    slick_block("Works/Desk", (14, 22), (21, 21.6), (-68, -60), "s")
    # A clock hand to the other side.
    turner("Works/Hand", (3, 21.4, -64), (17, 0.6, 2.6), (3, 21.4, -64), (0, 1, 0), 13.2, stops=12, rest=0.55, upright=False, cross=True)
    leg("Works/HandPost", 3, -64, 21, BED)
    slab("Works/Shelf", (-16, -8), (-68, -60), 21.6)
    rest("WorksThrow", a, (-12, 21.6, -65), (0, 1))
    ride("Works/Lift2", (-14, -10), (-59.8, -55.8), 21.6, (0, 6, 0), 1.5, 0.8, waits=True)
    slick_block("Works/High", (-16, -8), (30.8, 32), (-55.5, -47.5), "n")
    prize(a, (-12, 32, -51.5))
    for i, (x, z, top) in enumerate([(14.8, -36.6, 16.4), (21.2, -36.6, 16.4), (14.6, -67.4, 21), (21.4, -67.4, 21), (-15.4, -67.4, 21),
                                     (-8.6, -67.4, 21), (-15.4, -48.1, 30.8), (-8.6, -48.1, 30.8)]):
        leg(f"Works/Leg{i + 1}", x, z, top, 0 if z > -50 else BED)
    # Home by air.
    dock = spin((-2.6, 22.5, -13.8), -60)
    start = (-12, 32, -45.2)
    ride("Works/Home", (-14, -10), (-47.2, -43.2), 32, [q - p for p, q in zip(start, dock)], 6.0, 1.0, waits=True)
    flies(a, (-10, 6, -34.2), (-10, 9, -34.6), (-10, 12, -36), (-2.7, 14.5, -40), (18.5, 20.4, -47), (12.5, 23.6, -64), (-12, 30.5, -57), (-11, 33.6, -45))


# ---------------------------------------------------------------- CLIMB

TRUNK = (0, -50)
BARK, HOLLOW = 9.5, 6.0


def about(theta, r):
    """Round the trunk. 0 faces the green, 90 is on the right."""
    t = math.radians(theta)
    return TRUNK[0] + math.sin(t) * r, TRUNK[1] + math.cos(t) * r


def shelf(path, theta, top, along, outer=13.6, inner=BARK - 0.3, wet_edge=False):
    x, z = about(theta, (inner + outer) / 2)
    block(path, (x, top - 0.3, z), (along, 0.6, outer - inner), math.radians(theta), "Slick" if wet_edge else "Deck")
    if wet_edge:
        block(path + "Top", (x, top + 0.005, z), (along, 0.02, outer - inner), math.radians(theta), "Deck", collide=False)


def climb():
    """Round the outside, through the door, up the inside, out of the window, and up between the trees."""
    a = "Climb"
    land("Climb/Floor", GREEN, 70)
    station(a, (4, 0, -24), (0.2, -1))
    rest("Climb", a, (8, 0, -28), (0.3, -1))
    sign("Climb/Sign", (3, 3, -32), "Round the trunk, or behind it\nkick up the wet chimney", 54)
    node("Trunk", "CSGCylinder3D", a, f"position = {vec((TRUNK[0], 14.5, TRUNK[1]))}\nuse_collision = true\nradius = {BARK}\nheight = 29.0\n"
         'sides = 24\nmaterial = SubResource("Slick")', ' groups=["tongue_slick"]')
    node("Hollow", "CSGCylinder3D", "Climb/Trunk", f"position = {vec((0, 11, 0))}\noperation = 2\nradius = {HOLLOW}\nheight = 36.0\nsides = 24\n"
         'material = SubResource("Bark")')
    for name, at, size in [("Door", (0, 10, -8), (4, 5, 6)), ("Window", (-8, 18.3, 0), (6, 6, 5)), ("Look", (0, 21.5, 8), (4, 7, 6)),
                           ("Look2", (8, 24, 0), (6, 5, 4))]:
        node(name, "CSGBox3D", "Climb/Trunk", f'position = {vec((at[0], at[1] - 14.5, at[2]))}\noperation = 2\nsize = {vec(size)}\nmaterial = SubResource("Bark")')
    # Right: shelves round to the back. Left of the back: a wet chimney, legs only.
    for i, theta in enumerate([42, 73, 104, 135]):
        shelf(f"Climb/Shelf{i + 1}", theta, 1.6 * (i + 1), 3.2)
    slick_block("Climb/Root", (-3.5, 3), (0, 7.5), (-66, -58.9), "w")
    gold("Climb/RootEdge2", (-3.5, 3), (-66, -58.9), 7.5, "e")
    box("Climb/Stump", (-9.5, -8.5), (0, 13), (-66, -60), "Slick")
    rest("ClimbDoor", a, (0, 7.5, -63), (0, 1))
    heal(a, (-2, 7.5, -65))
    # Inside: straight ahead, a quarter turn, the window.
    box("Climb/Pink1", (-1.3, 1.3), (11.4, 14), (-44.3, -44.0), "Tongue")
    box("Climb/Pink2", (5.7, 6.0), (16, 18.6), (-51.3, -48.7), "Tongue")
    slab("Climb/Sill", (-5.9, -2.5), (-54, -46), 15.3)
    slick_block("Climb/Balcony", (-14, -5.9), (14.7, 15.3), (-52.3, -47.7))
    gold("Climb/SillEdge", (-5.9, -2.5), (-54, -46), 15.3, "e")
    rest("ClimbTrees", a, (-11.5, 15.3, -50), (-0.9, 0.55))
    # Outside: kick off one tree, then the next.
    for i, (theta, near, y) in enumerate([(-66, 17.8, 20.3), (-21, 17.6, 26.3)]):
        x, z = about(theta, near + 1.5)
        block(f"Climb/Tree{i + 1}", (x, 15.5, z), (3, 31, 3), math.radians(theta), "Slick")
        node(f"Leaves{i + 1}", "CSGSphere3D", a, f'position = {vec((x, 34, z))}\nradius = 4.6\nradial_segments = 12\nrings = 6\nsmooth_faces = false\nmaterial = SubResource("Lawn")')
        x, z = about(theta, near)
        block(f"Climb/TreePink{i + 1}", (x, y, z), (2.6, 3, 0.4), math.radians(theta), "Tongue")
    shelf("Climb/High1", -64, 20.9, 4, 14.3, wet_edge=True)
    shelf("Climb/High2", -42, 22.2, 3.4, 14.3, wet_edge=True)
    shelf("Climb/High3", -21, 27.4, 5, 14.3, wet_edge=True)
    slab("Climb/Crown", (-6.2, 6.2), (-56.2, -43.8), 29.2, "Goal", 0.8)
    prize(a, (0, 29.2, -50))
    # Home: a long slide to the Tower.
    ramp("Climb/Slide", (3, 29, -41.4), (2, 22.8, -17.5), 5)
    leg("Climb/SlideLeg", 2.4, -27, 24.6)
    flies(a, about(42, 11.4)[:1] + (3, about(42, 11.4)[1]), (0, 9, -57), (0, 10.5, -49), (-1, 15.4, -50), (-13.5, 18, -46.5), (-7.5, 24.8, -36), (2.6, 28.3, -36))


# ---------------------------------------------------------------- ROBOTS


def robots():
    """A road in the air made of robots, over an open pen for anything the menu puts in it."""
    a = "Robots"
    land("Robots/Floor", GREEN, 66, hole=((-13, 13), (-60, -36), 2.5))
    station(a, (-12, 0, -26), (-0.35, -1))
    rest("Robots", a, (-15, 0, -31.5), (-0.2, -1))
    sign("Robots/Sign", (-13.4, 3.6, -36), "Lead one to the wall.\nLand on him, press Space", 54)
    node("Arena", "Marker3D", a, "position = Vector3(0, -2.5, -48)", ' groups=["enemy_arena"]')
    for i, x in enumerate([-13, 11]):
        ramp(f"Robots/WayOut{i + 1}", (x + 1, -2.5, -41 - 6 * i), (x + 1, 0, -35.9 - 6 * i) if not i else (x + 1, 0, -36), 2)
    crew(a, "Clockers", "clocker", [(-18.5, 0.05, -42), (-21, 0.05, -46)])
    slick_block("Robots/Wall", (-26, -14), (0, 5.6), (-59, -50.5), "s")
    rest("RobotsStairs", a, (-19, 5.6, -55), (1, 0))
    crew(a, "Stairs", "lookout", [(-9.5, 5.8, -55), (-5, 7.4, -55), (-0.5, 9.0, -55), (4, 10.6, -55)], facing=math.pi / 2)
    slab("Robots/Deck", (9, 17), (-59.5, -50), 11.5)
    rest("RobotsRing", a, (12.2, 11.5, -54), (0, -1))
    heal(a, (15.8, 11.5, -51.2))
    # Or the hard way: two, far apart, straight to the squeezebox.
    crew(a, "Ladder", "lookout", [(9.6, 12.4, -46.2), (7.4, 15.0, -42.6)])
    # A Stamper on a stump: hop his ring, then he is the way up.
    slab("Robots/Stump", (10, 14.5), (-67.4, -62.6), 12.5)
    crew(a, "Stamper", "stamper", [(12.2, 12.55, -65)], facing=math.pi)
    slick_block("Robots/Top", (17.5, 27), (11, 18.2), (-71, -61), "w")
    rest("RobotsZips", a, (22, 18.2, -65.5), (-0.1, 1))
    crew(a, "Zips", "lookout", [(20.5, 19.3, -56.5), (16.5, 19.8, -52), (18.6, 20.3, -46.6), (13.4, 20.8, -42.8)], facing=math.pi)
    slick_block("Robots/High", (4, 14), (18.8, 20), (-38.8, -30.5), "n")
    prize(a, (9, 20, -34.5))
    for i, (x, z, top, foot) in enumerate([(9.6, -50.6, 10.9, -2.5), (16.4, -50.6, 10.9, 0), (9.6, -59, 10.9, -2.5), (12.2, -65, 11.9, BED), (4.6, -31, 18.8, 0),
                                           (13.4, -31, 18.8, 0), (13.4, -38.2, 18.8, -2.5), (18, -61.6, 11, 0), (26.4, -61.6, 11, 0), (22, -70, 11, BED)]):
        leg(f"Robots/Leg{i + 1}", x, z, top, foot)
    # Home: a dive to the foot of the Tower.
    box("Robots/DiveMark", (8.2, 9.8), (20.013, 20.03), (-31.6, -30.6), "Gold", collide=False)
    box("Robots/DiveSpot", (0, 3), (8, 8.02), (-10.4, -7.4), "Gold", collide=False)
    flies(a, (-19, 3.4, -49), (-19, 6, -49.8), (-7.2, 9.2, -55), (12.2, 15.6, -61.5), (15, 17.6, -66), (18.5, 22, -54.3), (7, 21, -27))


# ---------------------------------------------------------------- TOWER

COLLAR, GALLERY, ROOF = 8.0, 22.5, 37.0


def around(path, turn, r, top, size, material="Slick", thick=0.8, edge=False):
    """A ledge round the Tower: size = (along, outward). Pale and wet, so only legs reach it, unless it has a pink edge."""
    x, _, z = polar(turn, r)
    yaw = math.radians(turn)
    block(path, (x, top - thick / 2, z), (size[0], thick, size[1]), yaw, material)
    if material == "Slick":
        block(path + "Top", (x, top + 0.006, z), (size[0] - 0.3, 0.02, size[1] - 0.3), yaw, "Deck", collide=False)


def lip_at(path, turn, r, top, along):
    x, _, z = polar(turn, r + 0.3)
    block(path, (x, top - 0.345, z), (along, 0.71, 0.6), math.radians(turn), "Tongue")


def tower():
    """Three ways up, each in two halves with a balcony between. Everything on it is pale and wet but the pink."""
    a = "Tower"
    hexagon("Tower/Foot", 11, (0, COLLAR), "Ground")
    hexagon("Tower/Shaft", 5, (COLLAR, ROOF - 1.4), "Slick", True)
    hexagon("Tower/Roof", 7, (ROOF - 1.4, ROOF), "Slick", True)
    hexagon("Tower/RoofTop", 6.8, (ROOF - 0.1, ROOF + 0.012), "Deck")
    nodes[-1] = nodes[-1].replace("use_collision = true\n", "")
    ramp("Tower/Ramp", (0, 0, 27), (0, COLLAR, 10.95), 6, "Ground")
    station(a, (0, COLLAR, 9), (0, -1))
    rest("Tower", a, (0, COLLAR, 9), (-1, 0.1))
    sign("Tower/Sign", (-5.5, COLLAR + 3.2, 9.5), "Three ways up.\nPink wall: left\nLift: round the back\nRobots: right", 54, 1)
    for name, turn in [("West", 148), ("East", -60), ("South", -150)]:
        wide = 9 if name == "East" else 6
        around(f"Tower/{name}", turn, 7.7, GALLERY, (wide, 5.6))
        x, _, z = polar(turn, 7.4)
        rest(f"Tower{name}", a, (x, GALLERY, z), {"West": (-1, 0.1), "East": (0.5, 1), "South": (-0.87, 0.6)}[name])
        heal(a, polar(turn - 14, 9.3, GALLERY) if wide == 6 else polar(turn - 32, 6.6, GALLERY))
    lip_at("Tower/WestLip", 148, 10.5, GALLERY, 4)
    lip_at("Tower/SouthLip", -150, 10.5, GALLERY, 4)

    # West, lower: shoot, kick out to a ledge, swing up, shoot the balcony.
    x, _, z = polar(60, 5.05)
    block("Tower/Pink1", (x, 13.5, z), (2.8, 2.6, 0.3), math.radians(60), "Tongue")
    around("Tower/West1", 62, 14.3, 14, (5, 4.6))
    x, y, z = polar(97, 13.6, 22)
    hook(a, "Ring1", (x, y, z))
    around("Tower/West2", 130, 16, 17.5, (5.5, 4.6))
    # West, upper: three rings round the Tower onto a lift that throws him to the roof.
    for i, (turn, y) in enumerate([(106, 29.6), (70, 31), (34, 32.4)]):
        hook(a, f"High{i + 1}", polar(turn, 14.8, y))
    for name, turn, r, y in [("Ring1", 97, 13.6, 22), ("High1", 106, 14.8, 29.6), ("High2", 70, 14.8, 31), ("High3", 34, 14.8, 32.4)]:
        beam(f"Tower/{name}Arm", polar(turn, 4.5, y + 1.4), polar(turn, r, y + 1.4), 0.3)
    ride("Tower/Thrower", (-2.6, 2.6), (-12, -7.3), 26.6, (0, 6, 0), 1.5, 0.8, waits=True, material="Slick")
    nodes_group("Thrower", a)
    skin("Tower/Thrower", (0, 0, 0), (4.9, 0.63, 4.4), "Moving")
    gold("Tower/RoofEdge", (-4, 4), (-7, 0), ROOF, "n")

    # East, lower: thrown to a shelf, a stone that sways, the balcony.
    frame("TowerLift", 30)
    ride("TowerLift/Lift", (-2, 2), (-10.6, -6.6), COLLAR + 0.1, (0, 6, 0), 1.5, 0.8, waits=True)
    wet("TowerLift/Shelf", (2.3, 8.6), (-12.5, -7), COLLAR + 10.4, edge="w")
    x, _, z = polar(-35, 13.2)
    turner("Tower/Sway", (x, 19.8, z), (3.4, 0.5, 3.2), (0, 19.8, 0), (0, 1, 0), 6.0, swing=16, upright=False, brass=True)
    retro.nodes_yaw("Sway", a, math.radians(-35))
    # East, upper: the big wheel.
    frame("TowerWheel", -120)
    wheel("TowerWheel", "Car", (0, 29.4, -13.2), 6.5, 5, 12.0, (0, 0, -1), lip=True)
    beam("TowerWheel/Axle", (0, 29.4, -4), (0, 29.4, -15.2), 0.5)

    # South, lower: a Stamper throws him up, then robots round the side.
    x, _, z = polar(-68, 8.6)
    crew(a, "Stamper", "stamper", [(x, COLLAR + 0.05, z)], facing=math.radians(-68 + 60), sight=6)
    around("Tower/South1", -97, 14.2, COLLAR + 5.7, (5, 5))
    crew(a, "Stairs", "lookout", [polar(t, r, y) for t, r, y in [(-117, 17, 15.0), (-131, 17.4, 16.8), (-145, 17, 18.6), (-157, 15, 20.4)]],
         facing=math.radians(-140))
    # South, upper: three robots straight up, then the pink edge.
    crew(a, "Ladder", "lookout", [polar(t, r, y) for t, r, y in [(-168, 12.5, 24.4), (-180, 13.4, 27.2), (-168, 12.5, 30.0)]], facing=math.pi)
    lip_at("Tower/RoofLip", 180, 7, ROOF, 4.5)

    for i, (turn, r, top, foot) in enumerate([(54, 14.5, 13.2, 0), (70, 14.5, 13.2, 0), (122, 16.2, 16.7, 0), (138, 16.2, 16.7, 0), (-89, 14.4, 12.9, 0),
                                              (-105, 14.4, 12.9, 0), (10, 8.6, 17.6, COLLAR), (-6, 9.6, 17.6, COLLAR)]):
        x, _, z = polar(turn, r)
        leg(f"Tower/Leg{i + 1}", x, z, top, foot)
    prize(a, (0, ROOF, 0))
    sign("Tower/DiveSign", (-5.4, ROOF + 1.6, 0), "Dive!", 54)
    box("Tower/DiveSpot", (-26, -22), (0, 0.02), (-2, 2), "Goal", collide=False)
    flies(a, polar(60, 8.5, 11.4), polar(60, 10.5, 15.6), polar(28, 9, 13.5), polar(28, 8.6, 17), polar(-75, 10.5, 13), polar(-86, 12, 15.5),
          polar(120, 11.5, 25.5), polar(88, 14, 26.5), polar(-84, 12, 24.4), polar(-170, 12, 27))


# ---------------------------------------------------------------- write


def main():
    known = json.loads(LAST.read_text()) if LAST.exists() else ""
    if SCENE.exists() and known != basis.fingerprint(SCENE):
        if "--replace" not in sys.argv:
            sys.exit("STOPPED, nothing written. BigPlayground.tscn was saved by something else since the last build. "
                     "Carry real edits into this script, then add --replace.")
        copy = ROOT / f"Temp/BigPlayground-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(SCENE.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")
    for key in sorted(PARTS.keys() - have):
        print(f"WARNING: left out {PARTS[key]}, which does not exist yet. Build again once it does.")
    group("Checkpoints", "Stations", "Motes", "Beacons", "Heals", "Green")
    green()
    for area, build in [("Yard", yard), ("Stones", stones), ("Swings", swings), ("Works", works), ("Climb", climb), ("Robots", robots),
                        ("Tower", tower)]:
        frame(area, TURN[area])
        painted(area, build)
    if "menu" in have:
        nodes.append('[node name="PlaygroundMenu" parent="." instance=ExtResource("menu")]\n')

    text = basis.scene("BigPlayground", "THE BIG PLAYGROUND", 0, FALL, COLOR["Yard"][0])
    extra = '[ext_resource type="PackedScene" path="res://Scenes/Interactables/SwingHook.tscn" id="hook"]\n'
    extra += "".join(f'[ext_resource type="PackedScene" path="res://Scenes/{PARTS[key]}" id="{key}"]\n' for key in sorted(have))
    anchor = '[sub_resource type="Environment"'
    text = text.replace(anchor, extra + "\n" + anchor, 1)
    colors = "".join(material(f"Deck{area}", deck) + "\n" + material(f"Ground{area}", ground) + "\n" for area, (deck, ground) in COLOR.items())
    colors += material("Lawn", "0.36, 0.58, 0.36") + "\n" + material("Sea", "0.2, 0.6, 0.75", "roughness = 0.3\n") + "\n" + material("Bark", "0.72, 0.58, 0.42") + "\n"
    anchor = '[sub_resource type="BoxShape3D" id="CheckpointTrigger"]'
    text = text.replace(anchor, colors + anchor, 1)
    text = text.replace("background_color = Color(0.28, 0.43, 0.6, 1)", "background_color = Color(0.56, 0.78, 0.93, 1)")
    text = text.replace(f"FallHeight = {FALL}.0", f"FallHeight = {FALL}.0\nSplashTime = 0.45")
    text = text.replace("directional_shadow_max_distance = 110.0", "directional_shadow_max_distance = 90.0")
    # No list of keys: he knows them by now. Only where he is and what he has found, with an edge so it reads on the sky.
    start, end = text.index('[node name="Help"'), text.index('[node name="Status"')
    text = text[:start] + text[end:]
    edge = "\ntheme_override_colors/font_outline_color = Color(0.09, 0.07, 0.12, 1)\ntheme_override_constants/outline_size = 7"
    for old, new in (("offset_top = 95.0", "offset_top = 14.0" + edge), ("offset_top = 121.0", "offset_top = 44.0" + edge)):
        assert text.count(old) == 1
        text = text.replace(old, new)
    SCENE.write_text(text, encoding="utf-8", newline="\n")
    LAST.write_text(json.dumps(basis.fingerprint(SCENE)) + "\n", newline="\n")
    print(f"wrote {SCENE.relative_to(ROOT)} ({len(nodes)} nodes)")


if __name__ == "__main__":
    main()
