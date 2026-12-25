"""Build the six greybox challenge courses in Game/Scenes/Levels/Challenges/.

    python Tools/build_challenges.py            all six
    python Tools/build_challenges.py 3 5        only these courses

This script owns the scenes and overwrites them, so make layout changes here. It writes nothing if any scene
it is about to build was saved by something else since its last build. Compare first (Tools/compare_scenes.gd),
carry real edits into this file, then add --replace, which keeps copies in Temp/. What each course is for is in
Docs/ChallengeCourses.md; Game/Tests/ChallengeCourseCheck.gd drives the real frog along them and reads
places and sizes from the scenes, so moving a pad here needs no change there.
+x is east, +z is south, y is up. Every course starts at the origin and heads north.

Rules the layouts follow (measured limits are in Docs/LevelDesign.md):
  - Easy courses stay at the comfortable distances; only 5 and 6 go near the limits.
  - The tongue holds everything dry. A wall that would skip a beat is slick, or the next deck is out of reach.
  - High places have a "net" below: a ReturnPad area that sends him straight to the fall height, so a miss up
    there is an ordinary fall without the long drop. Keep nets away from anywhere he can stand or jump.
"""
from datetime import datetime
from pathlib import Path
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "Game/Scenes/Levels/Challenges"
TRAILS = ROOT / "Tools/challenge_trails.json"  # Written by record_challenge_trails.py.
LAST = ROOT / "Tools/build_challenges.last"  # Fingerprints of the scenes this script last wrote.
nodes, resources = [], []


def vec(v):
    return "Vector3(" + ", ".join(f"{round(c, 4):g}" for c in v) + ")"


# ---------------------------------------------------------------- pieces


def node(name, kind, parent=".", props="", extra=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"{extra}]\n{props}\n')


def group(*names):
    for name in names:
        node(name, "Node3D")


def box(path, x, y, z, material="Deck", collide=True):
    """An axis-aligned block from three (low, high) ranges. Pale "Slick" ones refuse the tongue."""
    parent, name = path.split("/") if "/" in path else (".", path)
    center = [(a + b) / 2 for a, b in (x, y, z)]
    size = [b - a for a, b in (x, y, z)]
    node(name, "CSGBox3D", parent, f"position = {vec(center)}\n" + ("use_collision = true\n" if collide else "")
         + f'size = {vec(size)}\nmaterial = SubResource("{material}")',
         ' groups=["tongue_slick"]' if material == "Slick" and collide else "")


def slab(path, x, z, top, material="Deck", thick=0.6):
    box(path, x, (top - thick, top), z, material)


def pad(path, x, z, top, size, material="Deck", thick=0.6):
    slab(path, (x - size / 2, x + size / 2), (z - size / 2, z + size / 2), top, material, thick)


def slick_block(path, x, y, z, edge=None):
    """A block with slippery sides, a normal-looking top and a gold stripe on the side he grabs."""
    box(path, x, y, z, "Slick")
    top = y[1]
    box(path + "Top", x, (top + 0.002, top + 0.012), z, "Deck", collide=False)
    if edge:
        gold(path + "Edge", x, z, top, edge)


def gold(path, x, z, top, side):
    """Gold edge on a ledge. Visual only, so it never gets in the way of a grab. It stands out a little on every
    side: two colors in one plane flicker."""
    ex = {"w": (x[0] - 0.02, x[0] + 0.15), "e": (x[1] - 0.15, x[1] + 0.02)}.get(side, (x[0] - 0.02, x[1] + 0.02))
    ez = {"n": (z[0] - 0.02, z[0] + 0.15), "s": (z[1] - 0.15, z[1] + 0.02)}.get(side, (z[0] - 0.02, z[1] + 0.02))
    box(path, ex, (top - 0.25, top + 0.02), ez, "Gold", collide=False)


def ramp(path, start, end, width, material="Deck"):
    """A slope whose top runs from one point to another, along x or z."""
    parent, name = path.split("/")
    d = [b - a for a, b in zip(start, end)]
    length = math.sqrt(sum(c * c for c in d))
    f = [c / length for c in d]                      # Along the slope, the box's -z.
    side = (-f[2], 0, f[0])
    n = math.hypot(side[0], side[2])
    side = (side[0] / n, 0, side[2] / n)             # The box's +x.
    up = (side[1] * f[2] - side[2] * f[1], side[2] * f[0] - side[0] * f[2], side[0] * f[1] - side[1] * f[0])
    mid = [(a + b) / 2 - u * 0.3 for a, b, u in zip(start, end, up)]
    rows = [(side[i], up[i], -f[i]) for i in range(3)]
    numbers = ", ".join(f"{c:.6g}" for row in rows for c in row) + ", " + ", ".join(f"{c:.6g}" for c in mid)
    node(name, "CSGBox3D", parent, f"transform = Transform3D({numbers})\nuse_collision = true\n"
         f'size = {vec((width, 0.6, length))}\nmaterial = SubResource("{material}")')


def ride(path, x, z, top, travel, seconds, pause, waits=False, thick=0.6, material="Moving"):
    """A ShuttlePlatform from its starting place."""
    parent, name = path.split("/")
    center = ((x[0] + x[1]) / 2, top - thick / 2, (z[0] + z[1]) / 2)
    size = vec((x[1] - x[0], thick, z[1] - z[0]))
    shape, mesh = f"{parent}{name}Shape", f"{parent}{name}Mesh"
    resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {size}\n')
    resources.append(f'[sub_resource type="BoxMesh" id="{mesh}"]\nmaterial = SubResource("{material}")\nsize = {size}\n')
    node(name, "AnimatableBody3D", parent, f'position = {vec(center)}\nscript = ExtResource("shuttle")\n'
         f"Travel = {vec(travel)}\nOneWaySeconds = {seconds}\nDockPauseSeconds = {pause}"
         + ("\nWaitsForRider = true" if waits else ""))
    node("DeckCollision", "CollisionShape3D", path, f'shape = SubResource("{shape}")')
    node("DeckMesh", "MeshInstance3D", path, f'mesh = SubResource("{mesh}")')


def sign(path, position, text, size=60):
    parent, name = path.split("/")
    text = text.replace("\n", "\\n")
    node(name, "Label3D", parent, f"position = {vec(position)}\nbillboard = 1\npixel_size = 0.0055\n"
         f'text = "{text}"\nfont_size = {size}\noutline_size = 14\nvisibility_range_end = 32.0')


def checkpoint(name, position):
    node(name, "Area3D", "Checkpoints", f"position = {vec(position)}\ncollision_layer = 0",
         ' groups=["playground_checkpoints"]')
    node("Trigger", "CollisionShape3D", f"Checkpoints/{name}",
         'position = Vector3(0, 0.45, 0)\nshape = SubResource("CheckpointTrigger")')
    node("Spawn", "Marker3D", f"Checkpoints/{name}", "position = Vector3(0, 0.08, 0)")
    # Visual only: a solid pad near an edge would stop a ledge grab.
    node("Pad", "CSGBox3D", f"Checkpoints/{name}", 'position = Vector3(0, 0.015, 0)\n'
         'size = Vector3(2.8, 0.03, 2.8)\nmaterial = SubResource("Gold")')


def net(name, x, y, z):
    """Ends a fall from high up at once. It drops him to the fall height, so the level treats it like any other fall."""
    shape = f"Net{name}"
    resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {vec((x[1] - x[0], 1.5, z[1] - z[0]))}\n')
    node(name, "Area3D", "Nets", f"position = {vec(((x[0] + x[1]) / 2, y, (z[0] + z[1]) / 2))}\ncollision_layer = 0\n"
         f'script = ExtResource("return")\nDestination = NodePath("../Bottom")')
    node("Trigger", "CollisionShape3D", f"Nets/{name}", f'shape = SubResource("{shape}")')


def robots(name, kind, places, delay=2.0, facing=math.pi, sight=None):
    """Robots that come back after a moment, so a missed chain can be tried again."""
    node(name, "Node3D", ".", f'script = ExtResource("respawn")\nRobot = ExtResource("{kind}")\nDelay = {delay}')
    for i, at in enumerate(places):
        nodes.append(f'[node name="{kind.title()}{i + 1}" parent="{name}" instance=ExtResource("{kind}")]\n'
                     f"position = {vec(at)}\nrotation = Vector3(0, {facing:.6g}, 0)\n" + (f"SightRange = {sight}\n" if sight else ""))


def goal(x, z, top, slick_edge=None):
    """The end of every course: a white deck, the lantern and a tall light to steer by."""
    if slick_edge:
        box("Goal/Deck", x, (top - 1.2, top), z, "Slick")
        gold("Goal/DeckEdge", x, z, top, slick_edge)
    else:
        box("Goal/Deck", x, (top - 1.2, top), z, "Goal")
    mid = ((x[0] + x[1]) / 2, (z[0] + z[1]) / 2)
    box("Goal/Beacon", (mid[0] - 0.5, mid[0] + 0.5), (top + 3.5, top + 20), (mid[1] - 0.5, mid[1] + 0.5), "Beacon", collide=False)
    nodes.append(f'[node name="Star" parent="Motes" instance=ExtResource("lantern")]\nposition = {vec((mid[0], top + 1.35, mid[1]))}\n')
    at = (x[1] - 1.3, z[1] - 1.3)
    node("Again", "Area3D", "Goal", f"position = {vec((at[0], top, at[1]))}\ncollision_layer = 0\n"
         'script = ExtResource("return")\nDestination = NodePath("../../Checkpoints/Start/Spawn")')
    node("Trigger", "CollisionShape3D", "Goal/Again", 'position = Vector3(0, 0.5, 0)\nshape = SubResource("ReturnTrigger")')
    node("Pad", "CSGBox3D", "Goal/Again", 'position = Vector3(0, 0.03, 0)\nsize = Vector3(1.8, 0.06, 1.8)\nmaterial = SubResource("Beacon")')
    sign("Goal/AgainSign", (at[0], top + 1.6, at[1]), "Again", 40)


# ---------------------------------------------------------------- 1. STEPPING STONES


def stepping_stones():
    """Only jumping. The same hop gets narrower, higher, longer and lower, then all of them in a row."""
    group("B1", "B2", "B3", "B4", "B5", "B6", "B7")
    slab("B1/StartDeck", (-5, 5), (-4, 6), 0)
    slab("B1/Floor", (-8, 8), (-28, -4), -1.2, "Concrete")
    for i, z in enumerate([-9, -16, -23]):
        pad(f"B1/Stone{i + 1}", 0, z, 0, 4)
    slab("B1/Rest", (-4, 4), (-34, -28), 0.5)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-4, 2.8, -5), "1  STEPPING STONES\nHop to the white light")
    # Same hop, smaller stones, now over the drop.
    for i, (z, top, size) in enumerate([(-40, 0.8, 4), (-47.5, 1.1, 3), (-54.1, 1.4, 2.2)]):
        pad(f"B2/Stone{i + 1}", 0, z, top, size)
    slab("B2/Rest", (-4, 4), (-66, -59), 1.7)
    checkpoint("Stairs", (0, 1.7, -62.5))
    # Up and round the corner.
    for i, (x, z, top) in enumerate([(0, -71, 3.2), (5.5, -73, 4.7), (11, -71, 6.2), (16.5, -73, 7.7)]):
        pad(f"B3/Step{i + 1}", x, z, top, 3)
    slab("B3/Rest", (20.5, 29.5), (-77, -68), 9.2)
    checkpoint("LongJumps", (24, 9.2, -72.5))
    # 7 m can still be run and jumped; 8 m asks for the long jump.
    sign("B4/Sign", (30, 11.6, -76), "LONG JUMP\nrun, Shift + Space", 48)
    for i, (x0, x1) in enumerate([(36.5, 43.5), (51.5, 58.5), (66.5, 74.5)]):
        slab(f"B4/Island{i + 1}", (x0, x1), (-76, -69), 9.2)
    # Down again: the landing is seen from above.
    for i, z in enumerate([-62.2, -53.7]):
        pad(f"B5/Drop{i + 1}", 70.5, z, 6.7 - 2.5 * i, 3.5)
        box(f"B5/Mark{i + 1}", (69.7, 71.3), (6.7 - 2.5 * i, 6.72 - 2.5 * i), (z - 0.8, z + 0.8), "Gold", collide=False)
    slab("B5/Rest", (65, 76), (-46, -38), 1.7)
    checkpoint("TwoWays", (70.5, 1.7, -42))
    # Two ways: five small hops, or two long jumps by way of one island.
    for i, (x, z) in enumerate([(67.5, -34.5), (66, -30), (67.5, -25.5), (66, -21)]):
        pad(f"B6/Small{i + 1}", x, z, 1.7, 2)
    pad("B6/Quick", 73.5, -28, 1.7, 4)
    sign("B6/Sign", (70.5, 4.4, -37), "Small hops, or long jumps", 48)
    slab("B6/Rest", (64.5, 76), (-18.5, -10), 1.7)
    checkpoint("LastRun", (70, 1.7, -14.5))
    # Short, short, long. Short, short, long.
    for i, (x, z, top) in enumerate([(60.9, -15, 2.5), (56.2, -17, 3.3), (48.5, -16, 3.8), (43.8, -18, 4.6), (39.1, -19, 5.4)]):
        pad(f"B7/Stone{i + 1}", x, z, top, 2.2)
    goal((24.5, 32.5), (-24, -16), 6.2)


# ---------------------------------------------------------------- 2. SKIPPING STONE


def skipping_stone():
    """Speed. Long jumps, chained from slide to slide, and slopes that throw him further."""
    group("B1", "B2", "B3", "B4", "B5", "B6")
    slab("B1/StartDeck", (-5, 5), (-6, 9), 0)
    slab("B1/Floor", (-8, 8), (-28, -6), -1.3, "Concrete")
    slab("B1/Deck1", (-4, 4), (-20, -12), 0)
    slab("B1/Deck2", (-4, 4), (-38, -28), 0)
    checkpoint("Start", (0, 0, 5))
    sign("B1/Sign", (-4.4, 2.8, -7), "2  SKIPPING STONE\nLong jump: run, Shift + Space")
    # A slope aims the long jump: 12 m across and 1 m up, over a floor.
    ramp("B2/Ramp", (0, 0, -38), (0, 2.2, -46), 5)
    slab("B2/Floor", (-8, 8), (-58, -38), -1.3, "Concrete")
    slab("B2/Rest", (-5, 5), (-71, -58), 3.2)
    gold("B2/RestEdge", (-5, 5), (-71, -58), 3.2, "s")
    sign("B2/Sign", (4.4, 3.6, -40), "Long jump off the slope", 48)
    checkpoint("Skips", (0, 3.2, -62))
    # Land with Shift held and he slides: jump again before the edge.
    for i, z in enumerate([-79, -94, -109]):
        slab(f"B3/Stone{i + 1}", (-3, 3), (z - 7, z), 3.0 - 0.2 * i)
    sign("B3/Sign", (-4, 5.6, -70), "Keep Shift down.\nJump again as you slide", 48)
    slab("B3/Rest", (-5, 8), (-135, -124), 2.4)
    checkpoint("Ramps", (-1, 2.4, -129.5))
    # Two slopes in a row, climbing east.
    ramp("B4/Ramp1", (8, 2.4, -129.5), (16, 5.3, -129.5), 6)
    ramp("B4/Ramp2", (26, 6.0, -129.5), (36, 9.6, -129.5), 6)
    slab("B4/Rest", (46, 58), (-135, -124), 10.6)
    checkpoint("Downhill", (52, 10.6, -130))
    # A broken road downhill. A level launch over falling ground flies a long way.
    ramp("B5/Road1", (52, 10.6, -124), (52, 7.9, -114), 7)
    ramp("B5/Road2", (52, 4.7, -102), (52, 1.75, -91), 7)
    slab("B5/Rest", (47, 57), (-79, -63), -1)
    checkpoint("LastLaunch", (52, -1, -72))
    # Skip, skip, slope, star.
    slab("B6/Stone", (49, 55), (-55, -48), -1)
    slab("B6/RunUp", (49, 55), (-40, -33), -1)
    ramp("B6/Ramp", (52, -1, -33), (52, 2.7, -25), 6)
    goal((47, 57), (-13, -3), 5)


# ---------------------------------------------------------------- 3. ALL CHANGE


def all_change():
    """Everything that carries him moves: sideways, up, past hurdles, and from one ride to the next."""
    group("B1", "B2", "B3", "B4", "B5", "B6", "Nets")
    slab("B1/StartDeck", (-5, 5), (-4, 6), 0)
    slab("B1/Floor", (-6, 6), (-21.4, -4), -3, "Concrete")
    box("B1/WayBack", (3.5, 6), (-3, -1.5), (-20, -17), "Concrete")
    slab("B1/WayBackLedge", (4, 6), (-26, -21.4), 0)
    ride("B1/Ferry", (-2.5, 2.5), (-9.2, -4.2), 0, (0, 0, -12), 3.0, 0.6, waits=True)
    slab("B1/Rest", (-4, 4), (-30, -21.4), 0)
    checkpoint("Start", (0, 0, 2.5))
    checkpoint("Crossing", (0, 0, -25.5))
    sign("B1/Sign", (-4, 2.8, -5), "3  ALL CHANGE\nGreen things move. Climb on")
    # Three sliding across, each against the last. Hop as they pass.
    for i, z in enumerate([-34.5, -41, -47.5]):
        way = 1 if i % 2 == 0 else -1
        ride(f"B2/Slider{i + 1}", (-5 * way - 2, -5 * way + 2), (z - 2, z + 2), 0, (10 * way, 0, 0), 3.4, 0.4)
    slab("B2/Rest", (-5, 5), (-61, -52), 0)
    checkpoint("Throw", (0, 0, -56))
    # The lift stops 4.4 m short of the ledge. Jumping while it rises adds its speed.
    ride("B3/Lift", (-2, 2), (-65.2, -61.2), 0, (0, 6, 0), 1.5, 0.8, waits=True)
    slick_block("B3/Tower", (-4.5, 4.5), (-2, 10.4), (-76, -65.5), "s")
    sign("B3/Sign", (4.4, 4, -60), "It throws you.\nJump while it rises", 48)
    checkpoint("Hurdles", (0, 10.4, -71))
    # Hurdles come at him while he rides: jump, step left, step right, jump.
    ride("B4/Train", (4.7, 11.2), (-73.2, -67.8), 10.2, (26, 0, 0), 7.0, 0.8, waits=True)
    for i, (x, z0, z1, high) in enumerate([(14.5, -74, -67, 1.2), (19.5, -74, -70.5, 4), (25, -70.5, -67, 4), (30.5, -74, -67, 1.3)]):
        box(f"B4/Hurdle{i + 1}", (x, x + 0.4), (10.35, 10.2 + high), (z0, z1), "Concrete" if high < 2 else "Slick")
    slab("B4/Rest", (37.4, 47), (-76, -65), 10.2)
    checkpoint("Lifts", (43.5, 10.2, -71.5))
    net("Train", (-10, 60), 6, (-90, -66))
    net("Lifts", (8, 60), 6, (-65, -35))
    # One lift comes up as the other comes down. They wait together half way.
    ride("B5/Lift1", (40, 44), (-64.8, -60.8), 10.2, (0, 5, 0), 2.6, 1.4)
    ride("B5/Lift2", (40, 44), (-58.3, -54.3), 20.2, (0, -5, 0), 2.6, 1.4)
    slab("B5/Catch", (37, 47), (-60.4, -52), 9.2, "Concrete")
    slab("B5/Rest", (37, 47), (-54.1, -45), 20.2)
    checkpoint("Express", (42, 20.2, -50))
    # Change trains twice, catch a small one, and home. Each is there when the last one pulls in.
    ride("B6/Train1", (40, 44), (-44.8, -40.8), 20.2, (0, 0, 12), 3.6, 1.2)
    ride("B6/Train2", (19, 23), (-26.4, -22.4), 20.2, (14, 0, 0), 3.6, 1.2)
    ride("B6/Small", (12.8, 15.6), (-29.8, -27), 20.2, (0, 0, 7), 2.6, 0.4)
    net("High", (-15, 70), 14.5, (-42, 10))
    goal((0, 8.5), (-29, -20), 20.6)


# ---------------------------------------------------------------- 4. ROBOT RUN


def robot_run():
    """The robots are the road: springboards, stairs, and a chain of zips."""
    group("B1", "B2", "B3", "B4", "B5", "Nets")
    slab("B1/StartDeck", (-6, 6), (-24, 6), 0)
    slick_block("B1/Ledge", (-6, 6), (-1, 5.2), (-34, -24), "s")
    robots("Clockers1", "clocker", [(-2.5, 0.05, -14), (2.5, 0.05, -17)])
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-5, 2.8, -4), "4  ROBOT RUN\nLead one to the wall, stomp him\nwith Space held, grab the gold edge")
    checkpoint("Stairs", (0, 5.2, -30))
    # A staircase of Lookouts, by stomping or by zipping.
    robots("Lookouts1", "lookout", [(0, 5.8, -38.5), (0, 7.4, -43), (0, 9.0, -47.5), (0, 10.6, -52)])
    slab("B2/Rest", (-5, 5), (-68, -57), 11.5)
    checkpoint("Stamp", (0, 11.5, -62.5))
    net("Stairs", (-20, 8), 1.2, (-57, -34.6))
    # The Stamper is the only way up, and only between his slams.
    slab("B3/Island", (9, 13.5), (-65, -60), 12.5)
    robots("Stampers1", "stamper", [(11.2, 12.55, -62.5)], facing=math.pi / 2)
    slick_block("B3/Tower", (16.5, 27), (11, 18.2), (-68, -57), "w")
    sign("B3/Sign", (4.5, 14.6, -67), "Jump the ring, then shoot", 48)
    checkpoint("Zigzag", (22, 18.2, -62.5))
    net("Stamp", (8, 50), 6, (-85, -57))
    # Zips from side to side.
    robots("Lookouts2", "lookout", [(20, 19.3, -52), (24.2, 19.8, -47.5), (20, 20.3, -43), (24.2, 20.8, -38.5)])
    slab("B4/Rest", (16, 28), (-33.5, -16), 20)
    checkpoint("Everyone", (22, 20, -30))
    net("Zigzag", (14, 50), 10, (-56.5, -33.6))
    # All of them: Clocker, ledge, two Lookouts, Stamper, star.
    robots("Clockers2", "clocker", [(20, 20.05, -22), (24.5, 20.05, -20.5)])
    slick_block("B5/Ledge", (16, 28), (19, 25.2), (-16, -9), "n")
    robots("Lookouts3", "lookout", [(22, 25.8, -4), (18, 26.6, 0.8)])
    # Long enough to land clear of the stamp he plants in front of him.
    slab("B5/Island", (8.5, 16.5), (1, 7), 26)
    robots("Stampers2", "stamper", [(11.5, 26.05, 4)], facing=-math.pi / 2, sight=5.5)  # He starts once the frog has landed, not before.
    net("Last", (-20, 50), 14, (-9, 30))
    goal((-3, 5.8), (-0.5, 8.5), 31.7, "e")


# ---------------------------------------------------------------- 5. CORKSCREW


def corkscrew():
    """Tongue and kick, straight up. Shoot, kick, turn a quarter, shoot again."""
    group("B1", "B2", "B3", "B4", "B5", "B6", "Nets")

    def panel(path, face, at, y, size=2.6):
        """Pink plate on a slick wall, facing into the room."""
        h = size / 2
        rng = {"n": ((at[0] - h, at[0] + h), (at[1], at[1] + 0.12)), "s": ((at[0] - h, at[0] + h), (at[1] - 0.12, at[1])),
               "w": ((at[0], at[0] + 0.12), (at[1] - h, at[1] + h)), "e": ((at[0] - 0.12, at[0]), (at[1] - h, at[1] + h))}[face]
        box(path, rng[0], (y - h, y + h), rng[1], "Tongue")

    # 1. One shot, one kick, one ledge.
    slab("B1/StartDeck", (-6, 6), (-6, 10), 0)
    slab("B1/Floor", (-5, 2), (-16, -6), 0)
    box("B1/West", (-6, -5), (0, 11), (-16, -6), "Slick")
    panel("B1/Pink1", "w", (-5, -11), 5.6)
    slick_block("B1/Ledge", (2, 10), (-0.6, 6), (-16, -6), "w")
    checkpoint("Start", (0, 0, 5))
    sign("B1/Sign", (-5.4, 3, -4.5), "5  CORKSCREW\nShoot the pink, then kick (Space)\nacross to the gold edge")
    # 2. The same with a quarter turn in the middle.
    slab("B2/Floor", (1, 10), (-25, -16), 4)
    box("B2/North", (1, 10), (3.4, 21), (-26, -25), "Slick")
    box("B2/East", (10, 11), (3.4, 21), (-25, -16), "Slick")
    panel("B2/Pink1", "n", (5.5, -25), 9.6)
    panel("B2/Pink2", "e", (10, -20.5), 17.0, 2.4)
    slick_block("B2/Ledge", (-8, 1), (3.4, 14.8), (-25, -16), "e")
    checkpoint("Chimney", (-3.5, 14.8, -18.5))
    # 3. No tongue at all: wet walls, kicks only.
    slab("B3/Floor", (-5.8, -1.3), (-31, -25), 14.8)
    box("B3/West", (-6.8, -5.8), (14, 28), (-31, -25), "Slick")
    box("B3/Back", (-6.8, -1.3), (14, 28), (-32, -31), "Slick")
    slick_block("B3/Ledge", (-1.3, 8), (14, 24), (-32, -25), "w")
    checkpoint("Tower", (3.5, 24, -28.5))
    # 4. The corkscrew: north, east, south, west. The corners are open, so he sees out.
    base, low = 24, 23.6
    slab("B4/Floor", (-1, 8), (-41, -32), low)
    top = 66
    box("B4/North", (0.4, 6.6), (low, 58.4), (-42, -41), "Slick")
    box("B4/West", (-2, -1), (low, top), (-39.6, -33.4), "Slick")
    box("B4/South", (0.4, 6.6), (base + 7, top), (-32, -31), "Slick")
    slick_block("B4/Ledge", (8, 17), (base - 0.6, base + 14.8), (-46, -34.5), "w")
    for i, (face, at) in enumerate([("n", (3.5, -41)), ("e", (8, -36.5)), ("s", (3.5, -32)), ("w", (-1, -36.5))]):
        panel(f"B4/Pink{i + 1}", face, at, base + 5 + 3.5 * i)
    checkpoint("Sign", (14.5, base + 14.8, -37.5))
    # 5. A sign that slides past over the drop. Kick back from it to a higher ledge.
    high = base + 14.8                                  # 38.8
    ride("B5/Sign", (9, 12.5), (-30.8, -30.2), high + 8.7, (5, 0, 0), 2.6, 0.5, thick=3.4, material="Tongue")
    slick_block("B5/Ledge", (9.5, 17), (high, high + 5.9), (-46, -39.5), "s")
    slab("B5/Bridge", (8, 9.5), (-41.4, -39.5), high + 5.8, thick=0.4)
    sign("B5/Text", (16.8, high + 3, -34.6), "Jump, shoot, kick back", 48)
    checkpoint("Top", (14, high + 5.9, -43))
    net("Sign1", (17.5, 45), high - 7, (-60, -10))
    net("Sign2", (8.5, 17.5), high - 7, (-34, -10))
    # Round the tower, never inside it.
    for i, (x, z) in enumerate([((-30, 8), (-60, -42.8)), ((-30, -2.8), (-42.8, -30.5)), ((-30, 8), (-30.5, -10))]):
        net(f"Top{i + 1}", x, high + 6.2, z)
    net("Tower1", (-30, 17), 15, (-60, -42.8))
    net("Tower2", (17.5, 45), 15, (-42.8, -32.2))
    # 6. The other way round, smaller, and the star's own ledge to finish.
    roof = high + 5.7                                   # 44.5
    slab("B6/Floor", (-1, 8), (-41, -32), roof, thick=0.4)
    for i, (face, at) in enumerate([("n", (3.5, -41)), ("w", (-1, -36.5)), ("s", (3.5, -32))]):
        panel(f"B6/Pink{i + 1}", face, at, roof + 5 + 3.5 * i, 1.8)
    goal((-0.5, 7.5), (-50, -41), roof + 16.4)
    box("Goal/Lip", (1, 6), (roof + 15.7, roof + 16.415), (-41.6, -41), "Tongue")


# ---------------------------------------------------------------- 6. THE WHOLE KETTLE


def whole_kettle():
    """All of it. Every beat joins two things the other courses kept apart."""
    group("B1", "B2", "B3", "B4", "B5", "Nets")
    # 1. Two skips onto something that will not wait.
    slab("B1/StartDeck", (-5, 5), (-8, 8), 0)
    slab("B1/Stone1", (-3, 3), (-23, -16.5), 0)
    slab("B1/Stone2", (-3, 3), (-38, -31.5), 0)
    ride("B1/Slider", (-7, -2.5), (-51.5, -45.5), 0, (9.5, 0, 0), 2.8, 0.4)
    slab("B1/Rest", (-5, 5), (-65, -57.5), 0)
    checkpoint("Start", (0, 0, 4))
    sign("B1/Sign", (-4.4, 2.8, -7), "6  THE WHOLE KETTLE\nEverything you know")
    checkpoint("Chimney", (0, 0, -61.5))
    # 2. A ride into a wet chimney.
    ride("B2/Ferry", (-2, 2), (-69.2, -65.2), 0, (0, 3, -10), 2.8, 0.5, waits=True)
    slab("B2/Floor", (-2.5, 2.5), (-87, -79.5), 3)
    box("B2/West", (-3.5, -2.5), (1, 17), (-87, -78), "Slick")
    box("B2/Back", (-3.5, 2.5), (1, 17), (-88, -87), "Slick")
    slick_block("B2/Ledge", (2.5, 12), (1, 12.5), (-88, -78), "w")
    checkpoint("Lamps", (7.5, 12.5, -83))
    # 3. Lamp, lamp, quarter turn, pink, kick.
    robots("Lookouts1", "lookout", [(17.2, 13.6, -83), (22.6, 14.8, -83)], facing=math.pi / 2)
    box("B3/Wall", (23.5, 31), (14, 25), (-88.5, -87.5), "Slick")
    box("B3/Pink", (25, 28.6), (18.2, 21.2), (-87.5, -87.38), "Tongue")
    slick_block("B3/Ledge", (20, 32), (18, 20.8), (-79.5, -69), "n")
    net("Lamps", (12.5, 50), 7, (-105, -69))
    checkpoint("Splash", (26, 20.8, -73))
    # 4. Small pads around a Stamper. His wave rolls over all of them.
    slab("B4/Island", (23.5, 28.5), (-54.5, -49.5), 20.8)
    robots("Stampers1", "stamper", [(26, 20.85, -52)], facing=0.0)
    for i, (x, z) in enumerate([(26, -64.6), (21.2, -61.2), (18.6, -56), (18.8, -50.2), (21.6, -45)]):
        pad(f"B4/Pad{i + 1}", x, z, 20.8, 2.4)
    slab("B4/Rest", (20, 32), (-41, -26), 20.8)
    sign("B4/Sign", (30.5, 23.4, -69.5), "Be in the air when the ring passes", 48)
    net("Splash", (5, 50), 14, (-68.9, -41))
    checkpoint("Launch", (26, 20.8, -37))
    # 5. Slope, lamp, lamp, quarter turn, pink, kick, star.
    ramp("B5/Ramp", (26, 20.8, -26), (26, 24, -18), 6)
    robots("Lookouts2", "lookout", [(26, 26.6, -3), (26, 28.5, 2.5)], facing=math.pi)
    box("B5/Wall", (18.6, 19.6), (29, 40), (0.5, 9), "Slick")
    box("B5/Pink", (19.6, 19.72), (33.1, 36.1), (3, 6.6), "Tongue")
    net("Launch", (5, 60), 15, (-26, 25))
    goal((27.8, 36), (0.5, 9.5), 35.2, "w")


# ---------------------------------------------------------------- write

COURSES = [  # Function, node and file name, title, camera yaw at the start, fall height, deck colour.
    (stepping_stones, "Challenge1_SteppingStones", "STEPPING STONES", -38, -7, "0.24, 0.42, 0.46"),
    (skipping_stone, "Challenge2_SkippingStone", "SKIPPING STONE", -30, -11, "0.25, 0.36, 0.55"),
    (all_change, "Challenge3_AllChange", "ALL CHANGE", 0, -8, "0.36, 0.38, 0.52"),
    (robot_run, "Challenge4_RobotRun", "ROBOT RUN", 0, -7, "0.44, 0.36, 0.32"),
    (corkscrew, "Challenge5_Corkscrew", "CORKSCREW", 0, -7, "0.38, 0.31, 0.5"),
    (whole_kettle, "Challenge6_WholeKettle", "THE WHOLE KETTLE", -30, -8, "0.27, 0.4, 0.42"),
]


def material(name, color, extra="roughness = 0.82\n"):
    return f'[sub_resource type="StandardMaterial3D" id="{name}"]\nalbedo_color = Color({color}, 1)\n{extra}\n'


GLOW = "emission_enabled = true\nemission = Color({})\nemission_energy_multiplier = {}\n"


def scene(name, title, yaw, fall, deck):
    turning = '[ext_resource type="Script" path="res://Scripts/Levels/TurningPlatform.cs" id="turning"]\n'
    turning = turning if any('ExtResource("turning")' in n for n in nodes) else ""
    first = next(n for n in nodes if n.startswith('[node name="Start"'))  # He begins on the first pad.
    start = first.split("position = Vector3(")[1].split(")")[0].split(", ")[2]
    turn = math.radians(yaw)
    return f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/Playground.cs" id="level"]
[ext_resource type="Script" path="res://Scripts/Levels/ShuttlePlatform.cs" id="shuttle"]
[ext_resource type="Script" path="res://Scripts/Levels/ReturnPad.cs" id="return"]
[ext_resource type="Script" path="res://Scripts/Levels/RobotRespawner.cs" id="respawn"]
{turning}[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/LanternReward.tscn" id="lantern"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Clocker.tscn" id="clocker"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Lookout.tscn" id="lookout"]
[ext_resource type="PackedScene" path="res://Scenes/Enemies/Stamper.tscn" id="stamper"]

[sub_resource type="Environment" id="Environment"]
background_mode = 1
background_color = Color(0.28, 0.43, 0.6, 1)
ambient_light_source = 2
ambient_light_color = Color(0.86, 0.91, 1, 1)
ambient_light_energy = 0.65
reflected_light_source = 1

{material("Concrete", "0.33, 0.37, 0.43")}
{material("Deck", deck)}
{material("Moving", "0.5, 0.78, 0.2")}
{material("Tongue", "0.8, 0.25, 0.5", GLOW.format("0.45, 0.05, 0.19, 1", 0.35))}
{material("Gold", "0.74, 0.62, 0.29")}
{material("Slick", "0.8, 0.9, 0.95", "roughness = 0.08" + chr(10) + "metallic_specular = 0.9" + chr(10))}
{material("Goal", "0.75, 0.78, 0.82")}
{material("Beacon", "1, 1, 1", GLOW.format("0.9, 0.95, 1, 1", 1.0))}
{material("Void", "0.07, 0.09, 0.16")}
[sub_resource type="BoxShape3D" id="CheckpointTrigger"]
size = Vector3(2.6, 1.4, 2.6)

[sub_resource type="BoxShape3D" id="ReturnTrigger"]
size = Vector3(1.4, 1, 1.4)

{chr(10).join(resources)}
[node name="{name}" type="Node3D"]
script = ExtResource("level")
FallHeight = {fall}.0

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Environment")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.8660254, 0.40957603, -0.28678823, 0, 0.57357645, 0.81915206, 0.5, -0.7094065, 0.49673176, 0, 0, 0)
light_energy = 1.1
shadow_enabled = true
directional_shadow_max_distance = 110.0

{chr(10).join(nodes)}
[node name="Player" parent="." instance=ExtResource("player")]
position = Vector3(0, 0.04, {start})

[node name="CameraPivot" parent="Player"]
transform = Transform3D({math.cos(turn):.6f}, 0, {math.sin(turn):.6f}, 0, 1, 0, {-math.sin(turn):.6f}, 0, {math.cos(turn):.6f}, 0, 1.26, 0)

[node name="SpringArm3D" parent="Player/CameraPivot"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)

[node name="VisualRoot" parent="Player" index="3"]
rotation = Vector3(0, 3.141593, 0)

[node name="HUD" type="CanvasLayer" parent="."]

[node name="Help" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 14.0
theme_override_font_sizes/font_size = 18
text = "{title}  (pink = shoot, gold = land or grab, pale and shiny = the tongue slips, green = moves)
WASD: run | Space: jump / wall kick | Click / E: tongue
Shift: crouch, slide | Tab: air dash | R: checkpoint | Esc: mouse"

[node name="Status" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 95.0
theme_override_font_sizes/font_size = 18
text = "Checkpoint: Start | R / falls return here"

[node name="Rewards" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 121.0
theme_override_font_sizes/font_size = 18
text = "Flies: 0"

[editable path="Player"]
'''


def fingerprint(path):
    return hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()


def main(courses=COURSES, last=LAST, saved_trails=TRAILS):
    """Also used by build_retro_challenges.py, with its own courses and files."""
    wanted = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(range(1, len(courses) + 1))
    known = json.loads(last.read_text()) if last.exists() else {}
    picked = [courses[n - 1] for n in wanted]
    changed = [FOLDER / f"{c[1]}.tscn" for c in picked]
    changed = [p for p in changed if p.exists() and known.get(p.name) != fingerprint(p)]
    if changed and "--replace" not in sys.argv:
        sys.exit("STOPPED, nothing written. Saved by something else since the last build, probably Godot: "
                 + ", ".join(p.name for p in changed)
                 + "\nCompare first with Tools/compare_scenes.gd, carry real edits into this script, then add --replace.")
    for path in changed:
        copy = ROOT / f"Temp/{path.stem}-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(path.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")
    FOLDER.mkdir(parents=True, exist_ok=True)
    for build, name, title, yaw, fall, deck in picked:
        nodes.clear()
        resources.clear()
        group("Checkpoints", "Motes", "Goal")
        box("Abyss", (-90, 110), (fall - 5, fall - 4.9), (-170, 60), "Void", collide=False)
        build()
        trails = json.loads(saved_trails.read_text()) if saved_trails.exists() else {}
        for i, at in enumerate(trails.get(str([c[1] for c in courses].index(name) + 1), [])):
            nodes.append(f'[node name="Fly{i + 1:02}" parent="Motes" instance=ExtResource("mote")]\nposition = {vec(at)}\n')
        if any('parent="Nets"' in n for n in nodes):
            node("Bottom", "Marker3D", "Nets", f"position = {vec((0, fall - 3, 0))}")
        path = FOLDER / f"{name}.tscn"
        path.write_text(scene(name, title, yaw, fall, deck), encoding="utf-8", newline="\n")
        known[path.name] = fingerprint(path)
        last.write_text(json.dumps(known, indent=1) + "\n", newline="\n")
        print(f"wrote {path.relative_to(ROOT)} ({len(nodes)} nodes)")


if __name__ == "__main__":
    main()
