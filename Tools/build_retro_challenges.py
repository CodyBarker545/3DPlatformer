"""Build the six greybox challenge courses inspired by retro levels, in Game/Scenes/Levels/Challenges/Retro*.tscn.

    python Tools/build_retro_challenges.py            all six
    python Tools/build_retro_challenges.py 3 5        only these courses

Same rules, pieces and overwrite guard as build_challenges.py, whose helpers it uses. What each course is for is in
Docs/RetroChallenges.md in Git history (deleted 31 December 2026). Game/Tests/RetroChallenges.gd drives the real frog along them, reading places and sizes
from the scenes. After moving something: rebuild, run
    python Tools/record_challenge_trails.py retro 3
and rebuild again for the flies.
"""
import math

import build_challenges as basis
from build_challenges import (ROOT, box, checkpoint, goal, gold, group, material, net, node, nodes, pad, ramp, resources,
                              ride, robots, sign, slab, slick_block, vec)


# ---------------------------------------------------------------- pieces


def turned(yaw):
    """Basis numbers for a turn about the vertical, as Transform3D wants them."""
    c, s = math.cos(yaw), math.sin(yaw)
    return f"{c:.6g}, 0, {s:.6g}, 0, 1, 0, {-s:.6g}, 0, {c:.6g}"


def block(path, center, size, yaw=0.0, material="Deck", collide=True):
    """A block turned about the vertical, in radians."""
    parent, name = path.split("/")
    node(name, "CSGBox3D", parent, f"transform = Transform3D({turned(yaw)}, {', '.join(f'{c:.6g}' for c in center)})\n"
         + ("use_collision = true\n" if collide else "") + f'size = {vec(size)}\nmaterial = SubResource("{material}")',
         ' groups=["tongue_slick"]' if material == "Slick" and collide else "")


def wet(path, x, z, top, thick=0.8, edge=None):
    """A ledge the tongue slips off on every side, so only legs reach it."""
    slick_block(path, x, (top - thick, top), z, edge)


def wet_ramp(path, start, end, width):
    ramp(path, start, end, width, "Slick")
    nodes[-1] = nodes[-1].replace('"]\n', '" groups=["tongue_slick"]]\n', 1)
    lift = lambda p: (p[0], p[1] + 0.012, p[2])
    ramp(path + "Top", lift(start), lift(end), width - 0.04)
    nodes[-1] = nodes[-1].replace("use_collision = true\n", "")


def skin(path, offset, size, material):
    """A coloured plate on something that moves. Visual only."""
    name = path.replace("/", "") + material + str(len(nodes))
    resources.append(f'[sub_resource type="BoxMesh" id="{name}"]\nmaterial = SubResource("{material}")\nsize = {vec(size)}\n')
    node(f"Skin{len(nodes)}", "MeshInstance3D", path, f'position = {vec(offset)}\nmesh = SubResource("{name}")')


def shove(path, x, z, top, height, travel, seconds, pause):
    """A wet stone block with a green top that slides out of a wall and pushes whoever is in the way."""
    ride(path, x, z, top, travel, seconds, pause, thick=height, material="Slick")
    parent, name = path.split("/")
    at = next(i for i in range(len(nodes) - 1, -1, -1) if nodes[i].startswith(f'[node name="{name}" type="AnimatableBody3D"'))
    nodes[at] = nodes[at].replace('"]\n', '" groups=["tongue_slick"]]\n', 1) if "groups" not in nodes[at] else nodes[at]
    skin(path, (0, height / 2 - 0.1, 0), (x[1] - x[0] + 0.02, 0.24, z[1] - z[0] + 0.02), "Moving")


def turner(path, place, size, pivot, axis, seconds, swing=0, phase=0, upright=True, stops=0, rest=0, drum=False, arm=None,
           material="Moving", cross=False, brass=False):
    """A TurningPlatform. place is the middle of its deck, pivot the point it goes round, both in the level.
    Brass ones are polished: green above and below, but the tongue slips off."""
    material = "Slick" if brass else material
    parent, name = path.split("/")
    offset = [b - a + 0.0 for a, b in zip(place, pivot)]
    props = [f"position = {vec(place)}", 'script = ExtResource("turning")', f"Pivot = {vec(offset)}", f"Axis = {vec(axis)}",
             f"SecondsPerTurn = {seconds}"]
    props += [f"SwingDegrees = {swing}"] * bool(swing) + [f"Phase = {phase}"] * bool(phase)
    props += ["StaysUpright = false"] * (not upright) + [f"Stops = {stops}\nStopSeconds = {rest}"] * bool(stops)
    props += [f'Arm = NodePath("../{arm}")'] * bool(arm)
    node(name, "AnimatableBody3D", parent, "\n".join(props), (' node_paths=PackedStringArray("Arm")' if arm else "")
         + (' groups=["tongue_slick"]' if brass else ""))
    shape, mesh = f"{parent}{name}Shape", f"{parent}{name}Mesh"
    if drum:  # size = (length, radius, _), lying along x.
        resources.append(f'[sub_resource type="CylinderShape3D" id="{shape}"]\nheight = {size[0]}\nradius = {size[1]}\n')
        resources.append(f'[sub_resource type="CylinderMesh" id="{mesh}"]\nmaterial = SubResource("{material}")\n'
                         f"top_radius = {size[1]}\nbottom_radius = {size[1]}\nheight = {size[0]}\nradial_segments = 24\n")
        lie = "rotation = Vector3(0, 0, 1.570796)\n"
    else:
        resources.append(f'[sub_resource type="BoxShape3D" id="{shape}"]\nsize = {vec(size)}\n')
        resources.append(f'[sub_resource type="BoxMesh" id="{mesh}"]\nmaterial = SubResource("{material}")\nsize = {vec(size)}\n')
        lie = ""
    for extra, spin in [("", lie)] + ([("Cross", "rotation = Vector3(0, 1.570796, 0)\n")] if cross else []):
        node("DeckCollision" + extra, "CollisionShape3D", path, f'{spin}shape = SubResource("{shape}")')
        node("DeckMesh" + extra, "MeshInstance3D", path, f'{spin}mesh = SubResource("{mesh}")')
        if brass:
            long, wide = size[0] - 0.3, size[2] - 0.3
            skin(path, (0, 0, 0), (wide, size[1] + 0.03, long) if extra else (long, size[1] + 0.03, wide), "Moving")
    if drum:  # Stripes, so the turning can be seen.
        for i in range(4):
            a = i * math.pi / 4
            name = f"{parent}{path[-1]}Stripe"
            if i == 0:
                resources.append(f'[sub_resource type="BoxMesh" id="{name}"]\nmaterial = SubResource("Gold")\nsize = {vec((size[0] - 0.4, 2 * size[1] + 0.03, 0.25))}\n')
            node(f"Stripe{i}", "MeshInstance3D", path, f'rotation = Vector3({a:.6g}, 0, 0)\nmesh = SubResource("{name}")')


def wheel(parent, name, center, radius, cars, seconds, axis, first=0.0, size=(3.4, 0.6, 3), lip=False):
    """A big wheel. Its cars stay level. The axis points along x or z; angles go the way the wheel turns."""
    along = 0 if axis[2] else 2
    spokes = f"{name}Spokes"
    node(spokes, "Node3D", parent, f"position = {vec(center)}")
    for i in range(cars):
        a = first + 2 * math.pi * i / cars
        sideways = math.cos(a) * radius
        place = [center[0], center[1] + math.sin(a) * radius, center[2]]
        place[along] += sideways
        if not i:
            mesh = f"{parent}{name}Spoke"
            resources.append(f'[sub_resource type="BoxMesh" id="{mesh}"]\nmaterial = SubResource("Concrete")\nsize = '
                             + (vec((radius, 0.2, 0.2)) if along == 0 else vec((0.2, 0.2, radius))) + "\n")
        # Behind the cars, so the frog and the camera see past them.
        middle = [0, math.sin(a) * radius / 2, 0]
        middle[along] = math.cos(a) * radius / 2
        middle[2 - along] = -(1.9 if along == 0 else -1.9)
        turn = vec((0, 0, a)) if along == 0 else vec((-a, 0, 0))
        node(f"Spoke{i + 1}", "MeshInstance3D", f"{parent}/{spokes}", f'position = {vec(middle)}\nrotation = {turn}\nmesh = SubResource("{mesh}")')
    for i in range(cars):
        a = first + 2 * math.pi * i / cars
        place = [center[0], center[1] + math.sin(a) * radius, center[2]]
        place[along] += math.cos(a) * radius
        path = f"{parent}/{name}{i + 1}"
        turner(path, place, size, center, axis, seconds, arm=spokes if i == 0 else None)
        if lip:
            # Pink goes 2 cm below the green deck: level with it, the underside flickers.
            skin(path, (0, -0.07, 0), (size[0] + 0.04, size[1] - 0.1, size[2] + 0.04), "Tongue")


def cable(path, at, top):
    """A thin line up from something that hangs. Visual only."""
    box(path, (at[0] - 0.07, at[0] + 0.07), (at[1], top), (at[2] - 0.07, at[2] + 0.07), "Concrete", collide=False)


def pink_rim(path, x, z, top):
    """The place to shoot on a crate that is grabbed by its edge. Visual only: the crate itself is one solid piece."""
    box(path, (x[0] - 0.03, x[1] + 0.03), (top - 0.72, top - 0.02), (z[0] - 0.03, z[1] + 0.03), "Tongue", collide=False)


def arrow(path, at, yaw):
    """A painted arrow. At yaw 0 it points north."""
    parent, name = path.split("/")
    s, c = math.sin(yaw), math.cos(yaw)
    block(path, (at[0] + s * 0.6, at[1] + 0.02, at[2] + c * 0.6), (0.6, 0.03, 1.6), yaw, "Gold", collide=False)
    node(name + "Head", "CSGCylinder3D", parent, f"position = {vec((at[0] - s * 0.8, at[1] + 0.02, at[2] - c * 0.8))}\n"
         f'rotation = {vec((0, yaw + math.pi / 2, 0))}\nradius = 1.0\nheight = 0.03\nsides = 3\nmaterial = SubResource("Gold")')


# ---------------------------------------------------------------- 1. WHOMP'S FORTRESS


def whomps_fortress():
    """A path folded one and a quarter times round a wet stone block. Blocks shove out of the walls: first a danger, then stairs."""
    group("B1", "B2", "B3", "B4", "B5")
    box("B1/Fortress", (-8, 8), (-5, 15.75), (-36, -20), "Slick")
    # The yard, and one block to learn the beat on.
    slab("B1/Yard", (-14, 8), (-13, 6), 0)
    slab("B1/Strip", (8, 14), (-20, -6), 0)
    slab("B1/Moat", (-14, 8), (-20, -13), -1.4, "Concrete")
    box("B1/Gatehouse", (14.2, 20.5), (-3, 3.4), (-17, -10.6), "Slick")
    shove("B1/Shove", (14.3, 20.3), (-15.2, -12.2), 2.7, 2.6, (-6.1, 0, 0), 0.8, 1.3)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (5, 2.8, -4), "1  WHOMP'S FORTRESS\\nGreen tops move. Wait, then go")
    wet_ramp("B1/Ramp", (10.9, 0, -20), (10.9, 3, -31), 5.8)
    wet("B1/Corner", (8, 14), (-42, -31), 3)
    checkpoint("Shoves", (11, 3, -38.8))
    # Three of them on a ledge, every other one out.
    wet("B2/Ledge", (-14, 8), (-42, -36), 3)
    for i, x in enumerate([5, -0.5, -6]):
        out = i % 2
        z = (-41.9, -35.95) if out else (-35.9, -29.95)
        shove(f"B2/Shove{i + 1}", (x - 1.3, x + 1.3), z, 5.7, 2.6, (0, 0, 5.95 if out else -6), 0.8, 1.2)
    checkpoint("Stamp", (-11, 3, -39.2))
    # Someone guards the next ramp.
    wet("B3/Landing", (-14, -8), (-36, -28), 3)
    robots("Stampers1", "stamper", [(-11, 3.05, -30.5)], facing=0, sight=6)
    wet_ramp("B3/Ramp", (-11, 3, -28), (-11, 6.6, -20), 6)
    wet("B3/Corner", (-14, -8), (-20, -14), 6.6)
    checkpoint("Steps", (-11, 6.6, -17))
    # The same blocks again, but now they are the only way over. All three come out together.
    sign("B4/Sign", (-8.5, 9.6, -19), "Now they are stairs.\\nGo when they come out", 48)
    for i, (x, top) in enumerate([(-4.6, 7.5), (0.2, 8.5), (5.0, 9.5)]):
        shove(f"B4/Step{i + 1}", (x - 1.7, x + 1.7), (-25.6, -20.05), top, 1.4, (0, 0, 5.4), 0.9, 2.4)
    wet("B4/Corner", (8.3, 14.3), (-20, -13.4), 10.3)
    checkpoint("Top", (11.3, 10.3, -16.6))
    # Faster ones on a slope, then hop round the last corner to the roof.
    wet_ramp("B5/Ramp", (11.2, 10.3, -20), (11.2, 13.2, -36), 5.8)
    for i, z in enumerate([-24.5, -31]):
        shove(f"B5/Shove{i + 1}", (8.1, 14.1) if i else (2.0, 7.95), (z - 1.4, z + 1.4), 14.4 + i, 3.0, (-6.1 if i else 6.1, 0, 0), 0.6, 1.0)
    wet("B5/Corner", (8.2, 14.2), (-42, -36), 13.2)
    wet("B5/Step1", (2.6, 5.8), (-41, -37.8), 14.6)
    wet("B5/Step2", (-3, 0.2), (-41, -37.8), 15.9)
    goal((-8, 8), (-36, -20), 17, "n")


# ---------------------------------------------------------------- 2. RICCO HARBOR


def ricco_harbor():
    """Up the crates, along the beams, and off the end of the crane. Everything is dry here: the tongue works anywhere."""
    group("B1", "B2", "B3", "B4", "B5")
    resources.append(material("Water", "0.13, 0.27, 0.36", "roughness = 0.2\n"))
    box("B1/Water", (-60, 110), (-2.4, -2.2), (-110, 40), "Water", collide=False)
    slab("B1/Quay", (-6, 6), (-4, 6), 0, "Concrete", 2.6)
    arrow("B1/Arrow1", (0, 0, -1.8), 0)
    slab("B1/Raft", (-6, 13), (-30, -9), -0.8, "Concrete", 1)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-4, 2.8, -3), "2  RICCO HARBOR\\nShoot the pink rim of a crate, climb on.\\nFollow the arrows")
    # Two crates on hooks, each a shot above the last.
    for i, (x, z, y) in enumerate([((-3, 1), (-18, -14), (1.6, 5.2)), ((2.5, 6.5), (-23, -19), (7, 10.6))]):
        box(f"B1/Crate{i + 1}", x, y, z)
        pink_rim(f"B1/Rim{i + 1}", x, z, y[1])
        cable(f"B1/Cable{i + 1}", ((x[0] + x[1]) / 2, y[1], (z[0] + z[1]) / 2), 27)
    slab("B1/Cab", (9.5, 16), (-28, -22), 15, thick=1.2)
    pink_rim("B1/Rim3", (9.5, 16), (-28, -22), 15)
    checkpoint("Beams", (13, 15, -25))
    # Narrow beams, 17 m over the water.
    arrow("B2/Arrow", (15, 15, -25), -math.pi / 2)
    for i, (x, z, top) in enumerate([((18.5, 28), -25.5, 15), ((31.5, 40.5), -27.5, 15.8)]):
        slab(f"B2/Beam{i + 1}", x, (z - 0.7, z + 0.7), top)
    slab("B2/Hook", (44.5, 55), (-28, -22), 15, thick=1.2)
    checkpoint("Hook", (49, 15, -25))
    # The lower layer under the second half, with a crane lift back up.
    slab("B3/Barge", (37, 74), (-33, -17), -0.8, "Concrete", 1)
    arrow("B3/Arrow", (49.5, -0.8, -26), 0 + math.pi)
    ride("B3/Lift", (48, 51), (-21.8, -18.8), -0.5, (0, 15.4, 0), 4.0, 0.8, waits=True)
    # A crate swings across the gap.
    turner("B3/Crate", (63.5, 13.5, -25), (3.5, 0.8, 3.5), (63.5, 23, -25), (0, 0, 1), 6.5, swing=33, arm="Rope")
    node("Rope", "Node3D", "B3", "position = Vector3(63.5, 23, -25)")
    box("B3/Gantry", (54, 73), (23, 23.4), (-25.2, -24.8), "Concrete", collide=False)
    resources.append('[sub_resource type="BoxMesh" id="Rope"]\nmaterial = SubResource("Concrete")\nsize = Vector3(0.14, 9, 0.14)\n')
    node("Line", "MeshInstance3D", "B3/Rope", 'position = Vector3(0, -4.5, 0)\nmesh = SubResource("Rope")')
    slab("B3/Pier", (72, 79), (-33, -22), 15, thick=1.2)
    slab("B4/Pier", (74, 77), (-48, -37.5), 15, thick=1.2)
    checkpoint("Throw", (75.5, 15, -26))
    arrow("B4/Arrow", (75.5, 15, -31), 0)
    # Another, with nothing on the far side but a crate to shoot.
    turner("B4/Crate", (75.5, 13.5, -56.4), (3.5, 0.8, 3.5), (75.5, 23, -56.4), (1, 0, 0), 6.9, swing=36, arm="Rope")
    node("Rope", "Node3D", "B4", "position = Vector3(75.5, 23, -56.4)")
    node("Line", "MeshInstance3D", "B4/Rope", 'position = Vector3(0, -4.5, 0)\nmesh = SubResource("Rope")')
    box("B4/Stack", (71.5, 79.5), (16.5, 21.5), (-76.8, -68.8))
    pink_rim("B4/Rim", (71.5, 79.5), (-76.8, -68.8), 21.5)
    checkpoint("Crane", (76, 21.5, -72.8))
    # Out along the crane, and off the end.
    arrow("B5/Arrow", (73.6, 21.5, -72.8), math.pi / 2)
    for i, (x, top) in enumerate([((58.5, 67.5), 22.4), ((45, 54.5), 23.4), ((30, 41), 24.4)]):
        slab(f"B5/Jib{i + 1}", x, (-73.6, -72), top)
    box("B5/Pulley", (49.4, 50.2), (23.4, 24.3), (-73.6, -72), "Gold")
    sign("B5/Sign", (31, 27.4, -72.8), "Jump. It is a soft deck", 48)
    goal((13, 23), (-77.8, -67.8), 0)
    box("B5/Mark", (16.4, 19.6), (0.0, 0.02), (-74.4, -71.2), "Gold", collide=False)


# ---------------------------------------------------------------- 3. CLICK CLOCK WOOD

TRUNK = (0, -18)


def around(theta, radius):
    """Round the trunk. 0 is south, where he starts; 90 is east."""
    a = math.radians(theta)
    return TRUNK[0] + math.sin(a) * radius, TRUNK[1] + math.cos(a) * radius


def shelf(path, theta, top, along, inner=7.3, outer=12.3, material="Deck"):
    x, z = around(theta, (inner + outer) / 2)
    block(path, (x, top - 0.3, z), (along, 0.6, outer - inner), math.radians(theta), material)
    if material == "Slick":  # Wet edges, ordinary top.
        block(path + "Top", (x, top + 0.005, z), (along, 0.02, outer - inner), math.radians(theta), "Deck", collide=False)


def click_clock_wood():
    """Round and round a trunk too thick to see past or shoot past, through the middle once, and out on the leaves."""
    group("B1", "B2", "B3", "B4", "B5", "Nets")
    slab("B1/StartDeck", (-6, 6), (-10.4, 6), 0)
    # The trunk: wet bark, with a sloping tunnel from the north side to the south side.
    node("Trunk", "CSGCylinder3D", "B1", f"position = {vec((TRUNK[0], 14.3, TRUNK[1]))}\nuse_collision = true\nradius = 7.5\nheight = 40.8\n"
         'sides = 24\nmaterial = SubResource("Slick")', ' groups=["tongue_slick"]')
    rise, run = 6.1, 15.0
    tilt = math.atan2(rise, run)
    # Its floor passes through (z -25.5, y 7.4) and (z -10.5, y 13.5).
    high = 5.0
    mid = (0, 10.45 + high / 2 * math.cos(tilt) - 14.3, -high / 2 * math.sin(tilt))
    node("Hollow", "CSGBox3D", "B1/Trunk", f"position = {vec(mid)}\nrotation = {vec((-tilt, 0, 0))}\noperation = 2\n"
         f'size = {vec((4, high, 22))}\nmaterial = SubResource("Deck")')
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (4, 2.8, -4), "3  CLICK CLOCK WOOD\\nGo round. The tree hides what is next")
    # Round the east side.
    for i, (theta, top) in enumerate([(57, 1.4), (86, 2.9), (115, 4.4)]):
        shelf(f"B1/Shelf{i + 1}", theta, top, 3.2)
    x, z = around(147, 10)
    # A leaf sways along the ring.
    turner("B2/Leaf", (x, 5.6, z), (3.2, 0.5, 3.2), (0, 5.6, -18), (0, 1, 0), 5.0, swing=11, upright=False)
    shelf("B2/Nest", 184, 7.4, 6.5)
    x, z = around(184, 10.6)
    checkpoint("Hollow", (x, 7.4, z))
    # Out of the tunnel, high over the start.
    slab("B3/Porch", (-4, 4), (-10.6, -5), 13.5)
    checkpoint("Trees", (1.5, 13.5, -7.6))
    sign("B3/Sign", (-3, 16, -5.4), "Kick off the next tree\\nback to this one", 48)
    # Shoot the neighbour, kick, land on this tree. The other way round now.
    for i, (theta, near, y) in enumerate([(-34, 16.8, 18.5), (-85, 16.0, 24.5)]):
        a = math.radians(theta)
        x, z = around(theta, near + 1.5)
        block(f"B3/Tree{i + 1}", (x, 12, z), (3, 40, 3), a, "Slick")
        x, z = around(theta, near)
        block(f"B3/Pink{i + 1}", (x, y, z), (2.6, 3, 0.4), a, "Tongue")
    shelf("B3/Shelf1", -34, 19.1, 4, material="Slick")
    shelf("B3/Shelf2", -61, 20.4, 3.4, material="Slick")
    shelf("B3/West", -85, 25.6, 5, material="Slick")
    x, z = around(-85, 10)
    checkpoint("Leaves", (x, 25.6, z))
    shelf("B4/Step", -114, 27.6, 3.4, material="Slick")
    # Four leaves go round for ever. Ride one past the branch, and get off where the way goes on.
    for i in range(4):
        x, z = around(-114 + 90 * i, 14.2)
        turner(f"B4/Leaf{i + 1}", (x, 28.95, z), (3.2, 0.5, 2.8), (0, 28.95, -18), (0, 1, 0), -19.0, upright=False)
        nodes_yaw(f"Leaf{i + 1}", "B4", math.radians(-114 + 90 * i))
    x, z = around(180, 11.6)
    block("B4/Branch", (x, 29.75, z), (0.8, 0.7, 8.6), math.pi)
    sign("B4/Sign", (-11, 30.2, -23), "Hop on", 48)
    shelf("B5/East", 88, 30.6, 6)
    shelf("B5/Step", 58, 32.6, 3.4)
    node("Crown", "CSGCylinder3D", "B5", f'position = {vec((TRUNK[0], 34.6, TRUNK[1]))}\nradius = 7.56\nheight = 0.24\nsides = 24\nmaterial = SubResource("Gold")')
    goal((-5, 5), (-23, -13), 34.8)
    net("West", (-34, -7.5), 6, (-50, 12))


def nodes_yaw(name, parent, yaw):
    """Turns a TurningPlatform that was just placed, for one that turns with its arm."""
    at = next(i for i, n in enumerate(nodes) if n.startswith(f'[node name="{name}" ') and f'parent="{parent}"' in n)
    nodes[at] = nodes[at].replace('script = ExtResource("turning")', f'rotation = {vec((0, yaw, 0))}\nscript = ExtResource("turning")')


# ---------------------------------------------------------------- 4. PINNA PARK


def pinna_park():
    """Big wheels: ride one, climb from one to the next, and let the last one throw him."""
    group("B1", "B2", "B3", "B4", "Nets")
    slab("B1/StartDeck", (-6, 6), (-13, 6), 0)
    slab("B1/Floor", (-10, 10), (-24, -13), -1.2, "Concrete")
    wheel("B1", "Car", (0, 6.7, -17), 6, 5, 14.0, (0, 0, 1), first=math.pi / 2)
    slab("B1/Exit", (-4.5, 4.5), (-30, -19), 12.7)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-4, 2.8, -10), "4  PINNA PARK\\nRide over the top")
    checkpoint("Coaster", (0, 12.7, -26))
    # The long, easy crossing: down the coaster and past its carts at full speed.
    ramp("B2/Drop", (0, 12.7, -30), (0, 8.5, -42), 5)
    slab("B2/Track1", (-2.5, 2.5), (-62, -42), 8.5)
    ride("B2/Cart1", (-2.4, 2.4), (-47, -45), 9.65, (0, 0, -14), 2.4, 0.4, thick=1.1)
    slab("B2/Track2", (-3.2, 3.2), (-88, -67), 8.5)
    for i, x in enumerate([-1.65, 1.65]):
        ride(f"B2/Cart{i + 2}", (x - 1.4, x + 1.4), (-73, -71) if i else (-85, -83), 11.4, (0, 0, -12 if i else 12), 2.0, 0.8, thick=2.8)
    slab("B2/Rest", (-5, 5), (-102, -92), 8.5)
    checkpoint("Wheels", (0, 8.5, -97))
    # Two wheels turn the same way: where one goes down, the other comes up.
    sign("B3/Sign", (-4, 11.2, -101), "Shoot a car.\\nChange to the next wheel", 48)
    wheel("B3", "Low", (-19, 15.5, -97), 8, 6, 18.0, (0, 0, 1), lip=True)
    wheel("B3", "High", (-40, 23.5, -97), 8, 6, 18.0, (0, 0, 1), first=math.radians(-15), lip=True)
    slab("B3/Rest", (-61, -51), (-102, -92), 30)
    checkpoint("Runaway", (-56, 30, -97))
    net("Wheels", (-75, -6.5), 2, (-112, -82))
    # The runaway: fast, and the lantern is too far for any jump that it does not help.
    sign("B4/Sign", (-59.5, 32.6, -101.5), "Jump off as it goes over.\\nIt throws you", 48)
    wheel("B4", "Fast", (-56, 37, -116), 8, 4, 11.0, (-1, 0, 0), size=(4, 0.6, 3.6), lip=True)
    goal((-62, -50), (-141, -131), 41.5, "s")
    net("Runaway", (-90, -30), 18, (-160, -102.5))


# ---------------------------------------------------------------- 5. HILLSIDE CAVE


def hillside_cave():
    """A straight line over nothing. Every stretch is one new shape."""
    group("B1", "B2", "B3", "B4", "B5", "B6")
    box("B1/Abyss", (-90, 110), (-11, -10.9), (-300, -170), "Void", collide=False)
    slab("B1/StartDeck", (-5, 5), (-4, 6), 0)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-4, 2.8, -3), "5  HILLSIDE CAVE\\nStraight on")
    # Planks on edge: across, along, across, along, across.
    for i, (x, z, top) in enumerate([(2.5, (-9.2, -7.8), 0.5), (0.5, (-17.2, -12.4), 1.0), (2.5, (-21.8, -20.8), 1.6),
                                     (0.45, (-29.8, -25), 2.2), (2.2, (-34, -33.1), 2.7)]):
        box(f"B1/Plank{i + 1}", (-x, x), (top - 3, top), z)
    slab("B1/Rest", (-4, 4), (-46, -37.5), 3)
    # Rollers. The first two push him back, the last one runs away with him.
    for i, (z, top, seconds) in enumerate([(-51, 3.2, 4.4), (-57.4, 3.7, 4.0), (-63.8, 4.2, -3.2)]):
        turner(f"B2/Roller{i + 1}", (0, top - 1.6, z), (6, 1.6, 0), (0, top - 1.6, z), (1, 0, 0), seconds, upright=False, drum=True)
    slab("B2/Rest", (-4, 4), (-79, -69.5), 4.5)
    checkpoint("Ropes", (0, 4.5, -74.5))
    # A long narrow bridge with three turning bars to skip over.
    slab("B3/Bridge", (-1.4, 1.4), (-114, -79), 4.5)
    for i, z in enumerate([-88, -97, -106]):
        x = 7 if i % 2 == 0 else -7
        turner(f"B3/Bar{i + 1}", (x, 5.0, z), (17.2, 0.5, 0.5), (x, 5.0, z), (0, 1, 0), 6.4 if i % 2 else -6.4, phase=0.17 * i, upright=False)
        box(f"B3/Post{i + 1}", (x - 0.4, x + 0.4), (1, 4.7), (z - 0.4, z + 0.4), "Concrete", collide=False)
    slab("B3/Rest", (-3, 3), (-120, -114), 4.5)
    # Two crosses, turning against each other.
    for i, z in enumerate([-128, -140]):
        turner(f"B4/Cross{i + 1}", (0, 4.2, z), (9.4, 0.6, 2.2), (0, 4.2, z), (0, 1, 0), 9.0 if i else -9.0, upright=False, cross=True)
    slab("B4/Rest", (-4, 4), (-158, -148), 4.5)
    checkpoint("Plates", (0, 4.5, -153))
    # Three plates, left and right. Forward through the air without a floor.
    for i, (x, z, y) in enumerate([(4.4, -164.6, 8.2), (-4.4, -170.8, 10), (4.4, -177.3, 12.6)]):
        box(f"B5/Pink{i + 1}", (x - 0.25, x + 0.25), (y - 1.9, y + 1.9), (z - 1.9, z + 1.9), "Tongue")
    sign("B5/Sign", (-3.4, 7.4, -157), "Shoot, kick, shoot, kick", 48)
    slab("B5/Rest", (-5, 5), (-194, -185), 9)
    checkpoint("Last", (0, 9, -189))
    # One plank and one roller, both quicker.
    turner("B6/Plank", (0, 8.7, -202), (11, 0.6, 2), (0, 8.7, -202), (0, 1, 0), 5.6, upright=False)
    turner("B6/Roller", (0, 7.6, -214), (5, 1.6, 0), (0, 7.6, -214), (1, 0, 0), 2.8, upright=False, drum=True)
    goal((-5, 5), (-230, -220), 9.4)


# ---------------------------------------------------------------- 6. TICK TOCK CLOCK


def tick_tock_clock():
    """Inside a tall clock case. Everything he stands on is part of the works, and a floor catches most misses."""
    group("B1", "B2", "B3", "B4", "Case")
    for name, x, z in [("North", (-13, 13), (-27, -26)), ("East", (12, 13), (-26, -4)), ("West", (-13, -12), (-26, -4))]:
        box(f"Case/{name}", x, (-1, 46), z, "Slick")
    slab("B1/StartDeck", (-12, 12), (-26, 6), 0, "Concrete", 1)
    checkpoint("Start", (0, 0, 2.5))
    sign("B1/Sign", (-4, 2.8, -2), "6  TICK TOCK CLOCK\\nFloor, hand, weight, floor")
    # The first hand: hop on as it points at him, ride or run along it.
    wet("B1/Shelf1", (-12, -8.6), (-10, -4.5), 1.7)
    turner("B1/Hand", (0, 2.9, -13), (17, 0.6, 2.4), (0, 2.9, -13), (0, 1, 0), 14.4, stops=12, rest=0.6, upright=False, cross=True, brass=True)
    wet("B1/Shelf2", (8.8, 12), (-22, -10), 4.4)
    # A pendulum, back across.
    turner("B1/Bob", (0, 4.9, -20.5), (3.2, 0.8, 3.2), (0, 12, -20.5), (0, 0, 1), 5.6, swing=40, arm="Rod", brass=True)
    node("Rod", "Node3D", "B1", "position = Vector3(0, 12, -20.5)")
    resources.append('[sub_resource type="BoxMesh" id="Rod"]\nmaterial = SubResource("Gold")\nsize = Vector3(0.2, 7, 0.2)\n')
    node("Line", "MeshInstance3D", "B1/Rod", 'position = Vector3(0, -3.5, 0)\nmesh = SubResource("Rod")')
    wet("B1/Shelf3", (-12, -7.8), (-23.5, -18.5), 7.6)
    # Two plates that turn over.
    for i, (z, top, phase) in enumerate([(-14.4, 9.3, 0.0), (-9.6, 11, 0.25)]):
        turner(f"B1/Flip{i + 1}", (-9.6, top - 0.2, z), (3.2, 0.4, 3.2), (-9.6, top - 0.2, z), (0, 0, 1), 7.0, phase=phase, stops=2, rest=2.7, upright=False, brass=True)
    wet("B1/Floor2", (-5.5, 12), (-26, -7), 13)
    gold("B1/Floor2Edge", (-5.5, 12), (-26, -7), 13, "w")
    checkpoint("Weights", (-1.5, 13, -10.5))
    # A weight goes up and down. Shoot its plate, kick across to the shelf in the middle.
    ride("B2/Weight", (-11.8, -10.8), (-6.6, -3.4), 18.6, (0, 3.2, 0), 1.8, 0.4, thick=3.4)
    skin("B2/Weight", (0.45, 0, 0), (0.16, 3.0, 2.8), "Tongue")
    wet("B2/Shelf1", (-4.4, 2), (-7.5, -2.5), 18.7)
    turner("B2/Hand", (0, 19.9, -15.6), (15, 0.6, 2.4), (0, 19.9, -15.6), (0, 1, 0), -16.8, stops=12, rest=0.7, upright=False, cross=True, brass=True)
    wet("B2/Shelf2", (-8, 2), (-26, -23.4), 21.4)
    for i, (z, top, phase) in enumerate([(-21.6, 23, 0.0), (-16.6, 24.7, 0.25)]):
        turner(f"B2/Flip{i + 1}", (-10.2, top - 0.2, z), (3.2, 0.4, 3.2), (-10.2, top - 0.2, z), (0, 0, 1), 7.0, phase=phase, stops=2, rest=2.7, upright=False, brass=True)
    wet("B2/Floor3", (-6, 12), (-20, -4), 27)
    gold("B2/Floor3Edge", (-6, 12), (-20, -4), 27, "w")
    checkpoint("Last", (2, 27, -8))
    # Everything again, with no floor in between: weight, drawer, pendulum, hand, weight, lantern.
    ride("B3/Weight", (-11.8, -10.8), (-9.6, -6.4), 32.5, (0, 3, 0), 1.7, 0.3, thick=3.4)
    skin("B3/Weight", (0.45, 0, 0), (0.16, 3.0, 2.8), "Tongue")
    shove("B3/Drawer", (0.5, 5.5), (-10.5, -5.5), 32.6, 0.6, (-6, 0, 0), 1.6, 0.4)  # In step with the weight.
    wet("B3/Shelf1", (8.6, 12), (-20, -8), 33.6)
    turner("B3/Bob", (3.2, 34.0, -18), (3.2, 0.8, 3.2), (3.2, 41, -18), (0, 0, 1), 5.2, swing=24, arm="Rod", brass=True)
    node("Rod", "Node3D", "B3", "position = Vector3(3.2, 41, -18)")
    node("Line", "MeshInstance3D", "B3/Rod", 'position = Vector3(0, -3.5, 0)\nmesh = SubResource("Rod")')
    wet("B3/Shelf2", (-12, -3.6), (-21, -16.4), 35.8)
    ride("B4/Weight", (-11.8, -10.8), (-14.2, -11), 40.2, (0, 2.6, 0), 1.6, 0.3, thick=3.4)
    skin("B4/Weight", (0.45, 0, 0), (0.16, 3.0, 2.8), "Tongue")
    goal((-4, 6), (-15.5, -6), 41.5, "w")


# ----------------------------------------------------------------

COURSES = [
    (whomps_fortress, "Retro1_WhompsFortress", "WHOMP'S FORTRESS", -20, -7, "0.42, 0.4, 0.34"),
    (ricco_harbor, "Retro2_RiccoHarbor", "RICCO HARBOR", -10, -4, "0.5, 0.33, 0.25"),
    (click_clock_wood, "Retro3_ClickClockWood", "CLICK CLOCK WOOD", -20, -7, "0.42, 0.33, 0.24"),
    (pinna_park, "Retro4_PinnaPark", "PINNA PARK", 0, -7, "0.45, 0.32, 0.45"),
    (hillside_cave, "Retro5_HillsideCave", "HILLSIDE CAVE", 0, -6, "0.3, 0.36, 0.55"),
    (tick_tock_clock, "Retro6_TickTockClock", "TICK TOCK CLOCK", 0, -7, "0.36, 0.34, 0.42"),
]

if __name__ == "__main__":
    basis.main(COURSES, ROOT / "Tools/build_retro_challenges.last", ROOT / "Tools/retro_challenge_trails.json")
