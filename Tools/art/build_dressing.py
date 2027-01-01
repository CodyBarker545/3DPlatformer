"""Puts houses and props we already have over the greybox village, for Village.tscn. Writes Game/Scenes/Levels/VillageDressing.tscn and its looks.

    python Tools/art/build_dressing.py

Places are map places as in Tools/build_village.py: x east, y north, height up, turn in degrees to the left. It overwrites that scene: edit here, not in Godot.
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAME = os.path.join(ROOT, "Game")
LOOKS = "Assets/Materials/VillageArt/"
ART = "Assets/Props/VillageArt/"
CARVED, CARVEDLOOKS = "Assets/Props/Carved/", "Assets/Materials/Carved/"  # Props up to the frog, one file each in Tools/art/props. Their looks are written there.
HOUSES, HOUSELOOKS = "Assets/Props/VillageHouses/", "Assets/Materials/VillageHouses/"
SCENE = "Scenes/Levels/VillageDressing.tscn"
ids, ext, nodes = {}, [], []


def use(kind, path):
    if path not in ids:
        assert os.path.exists(os.path.join(GAME, path)), path
        ids[path] = f"r{len(ids) + 1}"
        ext.append(f'[ext_resource type="{kind}" path="res://{path}" id="{ids[path]}"]')
    return f'ExtResource("{ids[path]}")'


def look(name, paint, bake=None, folder=LOOKS, **numbers):
    """One material. bake = whose _Normal and _Dark it wears."""
    have = [("Shader", "Assets/Materials/VillageArt/VillageProp.gdshader"), ("Texture2D", paint)]
    lines = ['shader = ExtResource("1")', 'shader_parameter/paint = ExtResource("2")']
    if bake:
        where = HOUSES if os.path.exists(os.path.join(GAME, f"{HOUSES}{bake}_Normal.png")) else ART
        have += [("Texture2D", f"{where}{bake}_Normal.png"), ("Texture2D", f"{where}{bake}_Dark.png")]
        lines += ['shader_parameter/bumps = ExtResource("3")', 'shader_parameter/dark = ExtResource("4")']
    lines += [f"shader_parameter/{k} = {v}" for k, v in numbers.items()]
    text = "[gd_resource type=\"ShaderMaterial\" format=3]\n\n" + "\n".join(f'[ext_resource type="{t}" path="res://{p}" id="{i + 1}"]' for i, (t, p) in enumerate(have))
    path = f"{folder}{name}.tres"
    open(os.path.join(GAME, path), "w", encoding="utf-8", newline="\n").write(text + "\n\n[resource]\n" + "\n".join(lines) + "\n")
    return path


def paint(name, wall, roof, door, trim="d2ccba", **numbers):
    """The look of a house from village_houses.py: its own colours and wear on the shared carved wood."""
    colour = lambda c: "Color(" + ", ".join(f"{int(c[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4)) + ", 1)"
    path = f"{HOUSELOOKS}{name}.tres"
    lines = [f"shader_parameter/{k} = {colour(v)}" for k, v in (("wall", wall), ("roof", roof), ("door", door), ("trim", trim))] + [f"shader_parameter/{k} = {colour(v) if isinstance(v, str) else v}" for k, v in numbers.items()]
    open(os.path.join(GAME, path), "w", encoding="utf-8", newline="\n").write(
        '[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="res://Assets/Materials/VillageHouses/VillageHouse.gdshader" id="1"]\n'
        f'[ext_resource type="Texture2D" path="res://{HOUSES}HouseWood_Normal.png" id="2"]\n[ext_resource type="Texture2D" path="res://{HOUSES}HouseWood_Surface.png" id="3"]\n\n'
        '[resource]\nshader = ExtResource("1")\nshader_parameter/normal_map = ExtResource("2")\nshader_parameter/surface = ExtResource("3")\n' + "\n".join(lines) + "\n")
    return path


def carved(name, thing, x, y, up, turn=0, shade=True, look=None, **more):
    """A prop from Tools/art/props, at its true size, solid by itself. shade: off for one that stands on another. look: the thing whose look it shares."""
    put(name, f"{CARVED}{thing}.glb", x, y, up, turn, wear=f"{CARVEDLOOKS}{look or thing}.tres", shade=shade, **more)


def put(name, model, x, y, up, turn=0, size=1, wear=None, box=None, tip=0, solid=False, metal=None, copy=None, firm=False, shade=False):
    """shade: a soft dark patch on a level floor under it. metal, copy: the look of parts whose name ends so. firm: a house, never turned clear before the camera. box: None if the model is solid by itself, True for its unit box, or (low, size)."""
    sx, sy, sz = (size,) * 3 if isinstance(size, (int, float)) else size
    a, t = math.radians(turn), math.radians(tip)
    X, Y, Z = (math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))
    Y, Z = tuple(math.cos(t) * p + math.sin(t) * q for p, q in zip(Y, Z)), tuple(math.cos(t) * q - math.sin(t) * p for p, q in zip(Y, Z))
    rows = [f"{c * s:.5g}" for i in range(3) for c, s in ((X[i], sx), (Y[i], sy), (Z[i], sz))]
    lines = [f'[node name="{name}" parent="." instance={use("PackedScene", model)}]', f"transform = Transform3D({', '.join(rows)}, {x:g}, {up:g}, {-y:g})"]
    if wear:
        lines.append(f"metadata/look = {use('Material', wear)}")
    for label, other in (("metal", metal), ("copy", copy)):
        if other:
            lines.append(f"metadata/{label} = {use('Material', other)}")
    if firm:
        lines.append("metadata/firm = true")
    if solid:
        lines.append("metadata/solid = true")
    if shade:
        lines.append("metadata/shade = true")
    if box:
        low, big = ((-0.5, 0, -0.5), (1, 1, 1)) if box is True else box
        lines.append(f"metadata/box = AABB({', '.join(f'{v:g}' for v in low + big)})")
    nodes.append("\n".join(lines))


W, C = "Assets/Props/Wharf/", "Assets/Props/Corner/"
# ---------------------------------------------------------------- LOOKS
wharf = lambda name, bake=True, **k: look(name, f"{W}{name}_{name}_Color.png", name if bake else None, **k)
coil, anchor = wharf("RopeCoil"), wharf("Anchor", rough=0.45)
buoy = wharf("Buoy", False)  # Its baked shade came out nearly black.
MADE = "Assets/Props/Made/"  # Rebuilt from Meshy models, one script each in SourceAssets/Props/*/scripts. Each wears its own look.
timber = paint("Timber", "a8584a", "565d5e", "474c52", "d2ccba", worn=0.3, faded=0.3, seed=14.0)  # Tables, poles: carved wood, dark iron.
DECK = LOOKS + "VillageDeck.tres"  # The same carved wood, bleached, salted and damp in broad patches.
WOOD, IRON, ROPE, RUBBER = (f"Assets/Materials/Corner/Corner{n}.tres" for n in ("Wood", "Iron", "Rope", "Rubber"))

# ---------------------------------------------------------------- HOUSES
# hides: grey parts that go, with what he stands on. hides_look: only their look goes, he still stands on them.
hides = ["Houses/" + n for n in ("Red", "Store")] + [f"Wharf/{n}{i}" for n in ("Boat", "Seat") for i in (1, 2)] + [f"Wharf/StageLeg{i}" for i in (1, 2, 3)]
hides_look = ["Wharf/Deck", "Steps/TealRamp"] + ["Houses/" + n for n in ("Shed1", "Orange", "Blue", "TealLong", "Yellow")] + ["Chain/" + n for n in ("Porch", "PorchTop", "PorchBrace1", "PorchBrace2")] \
    + [f"Steps/{n}{i}" for n in ("Store", "StoreLeg") for i in (1, 2)]

# The rooftop route: village_houses.py builds these to the greybox's own sizes.
METAL = HOUSELOOKS + "VillageMetal.tres"
open(os.path.join(GAME, METAL), "w", encoding="utf-8", newline="\n").write('[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="res://Assets/Materials/VillageHouses/VillageMetal.gdshader" id="1"]\n\n[resource]\nshader = ExtResource("1")\n')
route = lambda name, x, y, turn, *colours, **k: put(name, f"{HOUSES}{name}.glb", x, y, 0, turn, wear=paint(name, *colours, **k), metal=METAL if name == "Yellow" else None, firm=True)
route("Store", 21, -6.5, -10, "74352b", "5d4f49", "3e5a5c", worn=0.55, faded=0.35, seed=1.0)
route("Shed1", 13.5, 2.2, 0, "2f7773", "4e5b5e", "a8563a", worn=0.42, faded=0.2, seed=2.0, handmade=1.0, quiet=1.0, foot=0.2, damp_height=1.6, bleached=0.7)
route("Orange", 9.5, 13.6, 6, "b06b3c", "664940", "4a6472", worn=0.3, faded=0.25, seed=3.0, handmade=1.0, quiet=1.0, foot=4.0, bleached=0.8)
route("Blue", -2.5, 12.6, -12, "49688c", "535a66", "b98a45", worn=0.36, faded=0.4, seed=4.0, handmade=1.0, quiet=1.0, foot=4.0, bleached=0.8)
route("TealLong", -25, 18, -62, "478a80", "4d6a69", "8c4636", worn=0.25, faded=0.35, seed=6.0, handmade=1.0, quiet=1.0, foot=8.9, bleached=0.75)
route("Red", -31, 4.5, 12, "913a30", "6a443f", "3f6460", worn=0.33, faded=0.2, seed=7.0)
route("Yellow", 25, 1.6, -16, "bf9a52", "94784a", "56707c", worn=0.4, faded=0.3, seed=8.0, handmade=1.0, quiet=1.0, foot=0.0, damp_height=1.7, bleached=0.6)


# The two built by village_cottages.py. Their own faces are what he stands on: their simple solids leave out what was added.
for name, x, y, up, turn, colours, numbers in (
        ("YellowSmall", 81, 22, 14, 160, ("cda968", "8c745d", "4e6b74"), dict(wood="866649", worn=0.36, faded=0.3, seed=10.0, depth=0.7, bleached=0.7)),
        ("RedLong", -1, 46, 9, -115, ("9a473b", "80695a", "4b6467"), dict(corner_shade="a38c99", worn=0.38, faded=0.12, seed=11.0, depth=0.75, bleached=0.35))):
    put(name, f"{HOUSES}{name}.glb", x, y, up, turn, wear=paint(name, *colours, handmade=1.0, quiet=1.0, foot=0.1, **numbers), firm=True, solid=True)


def new_house(name, x, y, up, turn, replaces=(), stands_on="model", size=1, glow=0.16, depth=0.9, box=None, **k):
    """A house made from a raw Meshy model by bake_depth.py, its front toward local -y. replaces = the grey houses it goes over, such as ["Plum"].
    stands_on = "grey" for a house on the rooftop route: the grey one stays solid under it, and its roof has to match within 10 cm. "model": his feet are on the new one."""
    (hides if stands_on == "model" else hides_look).extend(f"Houses/{n}" for n in replaces)
    put(name, f"{HOUSES}{name}.glb", x, y, up, turn, size, look(name, f"{HOUSES}{name}_Color.png", name, HOUSELOOKS, glow=glow, depth=depth, strength=0.88, **k), box=box, firm=True)


# The houses drawn and modelled with Meshy.
new_house("HouseTall", -8, 34, 9, -12, ["Plum"])                     # Over the upper lane, where it bends.
new_house("HouseWhite", 66, 22, 14, 8, ["TealHigh"])                 # The first one after the start.
new_house("HouseOrange", -10.5, 12.97, 4.75, 0, ["Shed2"], "grey", box=((-.74, 4.9, -1.12), (.48, 1.7, .56)))  # On the rooftop route, on a stone foot. The box is its stovepipe.
put("StoneFoot", HOUSES + "StoneFoot.glb", -10.5, 12.97, 0, wear=paint("StoneFoot", "a8a294", "535a66", "4d7468", seed=5.0), firm=True)
new_house("HousePorch", -44.4, 12.8, 4, 20, ["YellowSmall"])           # On the lower lane, behind the red house.
new_house("HouseHalves", -52, 40, 9, 72, ["RedLong"])                # Where the upper lane ends.
new_house("StageRed", -3.8, -17.5, -2.3, -37, ["Stage"])             # Its platform meets the wharf.
new_house("ShedTeal", -41.5, -12.6, 0, 62)                           # New, on the shore by the way to the point.
new_house("Church", 41, 30.3, 14, -70, ["Church", "Tower"])

# ---------------------------------------------------------------- WHARF
along, side = (0.8, -0.6), (-0.6, -0.8)  # Down the wharf, and across it to the southwest.
spot = lambda u, v: (-26 + along[0] * u + side[0] * v, -6 + along[1] * u + side[1] * v)
for i in range(4):
    x, y = spot(-1.2 + i * 7.62, 0)
    put(f"Deck{i + 1}", C + "CornerDeck.glb", x, y, 0.07, -36.87, (0.945, 1, 0.9), DECK)
    put(f"Bolts{i + 1}", C + "CornerDeckBolts.glb", x, y, 0.07, -36.87, (0.945, 1, 0.9), IRON)
for i, (u, v) in enumerate([(6, 6.9), (20, 6.9), (27.6, 6.6), (13, 0.5)]):
    x, y = spot(u, v)
    carved(f"Post{i + 1}", "CarvedPostBare" if i == 3 else "CarvedPost", x, y, 0.07, 40 * i, shade=False, look="CarvedPost")  # No shade: the rope's end would stretch it.
# He runs down the wharf 4 to 5 m from its northeast edge, and back a little further out: only small things stand there, none longer than 2 m.
x, y = -17.4, -3.6
carved("FishBox", "CarvedFishBox", x, y, 0, 24, shade=False)
for i, (u, v, up, turn) in enumerate([(14.6, 6.1, 0.07, -30), (16.9, 6.0, 0.07, -44), (15.8, 6.05, 1.02, -28), (3.2, 6.3, 0.07, 10)]):
    carved(f"Pot{i + 1}", "CarvedPot", *spot(u, v), up, turn, shade=i != 2)
put("Boot", W + "Boot.glb", *spot(11.9, 6.3), 0.07, 200, (0.95, 1.75, 1.9), RUBBER, True)
put("Coil1", W + "RopeCoil.glb", *spot(21.4, 5.7), 0.07, 0, (1.35, 0.5, 1.6), coil)
own = lambda name, thing, x, y, up, turn, size=1, wear=timber: put(name, f"{HOUSES}{thing}.glb", x, y, up, turn, size, wear)  # From village_props.py.
carved("Barrel1", "CarvedBarrel", *spot(18.7, 6.2), 0.07, 0)  # Only this one wears the rope.
carved("Barrel2", "CarvedBarrelHoops", *spot(4.8, 0.9), 0.07, 50, look="CarvedBarrel")
carved("Crate1", "CarvedCrate", *spot(24.4, 1.45), 0.07, -26)  # Across from the coil, clear of the raft and both running lines.
put("Buoy1", W + "Buoy.glb", *spot(13, 0.95), 1.0, 40, (0.42, 0.62, 0.42), buoy)  # A float hangs on the mooring post.
put("Anchor", W + "Anchor.glb", *spot(29.3, 3.0), 0.07, 60, (1.9, 2.4, 0.65), anchor, True, tip=-14)
put("Skiff1", MADE + "Boat.glb", -24, -23.5, -1.75, -37, 0.14, MADE + "Boat.tres")
put("Skiff2", MADE + "Boat.glb", 10, -14, -1.75, 160, 0.14, MADE + "Boat.tres")
# Dories lie upside down on the shore, as they do in winter.
put("Dory1", MADE + "Dory.glb", -35.2, -13.4, 0, 34, wear=MADE + "Dory.tres")
put("Dory2", MADE + "Dory.glb", 30.5, -11, 0.03, -40, wear=MADE + "Dory.tres")
put("Longliner", MADE + "Boat.glb", 14, -33, -2.1, 28, 0.3, MADE + "Boat.tres")
# A sea stack out at sea, its foot half a metre under. Over 25 m from the wharf, its sunkers and the lighthouse island, so that it is no way over: keep it there.
put("SeaStack", MADE + "SeaStack.glb", 22, -48, -2.0, 25, wear=MADE + "SeaStack.tres")

# ---------------------------------------------------------------- TREES
# Old crooked spruces to land on. Not near the red or the yellow house: from their tops he could skip a part of the route.
spruce = look("SpruceOld", HOUSES + "SpruceOld_Color.png", "SpruceOld", HOUSELOOKS)
for i, (x, y, up, turn, size) in enumerate([(-24, 35.5, 9, 30, 1), (11, 26.5, 9, 200, 0.9), (75.5, 15, 14, 110, 1), (-44, 27, 9, 280, 0.85)]):
    put(f"Spruce{i + 1}", HOUSES + "SpruceOld.glb", x, y, up, turn, size, spruce)

# ---------------------------------------------------------------- ROUND THE LANE
# Nothing he can stand on within 5 m of the red house: from the ground a jump and a shot end 0.4 m under its roof, and it is to be reached by the teal one.
carved("Barrow", "CarvedBarrow", -40.6, 8.4, 4.02, 205)
carved("Barrel3", "CarvedBarrelHoops", -47.6, 34.6, 9.02, 20, look="CarvedBarrel")
put("Woodpile", MADE + "Woodpile.glb", -40.2, 14.6, 4, 110, 0.36, MADE + "Woodpile.tres")
for i in range(3):
    carved(f"Fence{i + 1}", "CarvedFence", -41.6 + 0.1 * i, 0.2 + 3.02 * i, 3.98, (88, 270, 92)[i], shade=False, tip=(-4, -3, 7)[i])  # Leaning, as old ones do.
# By the teal shed on the shore: pots stacked two high, floats against its wall. The stack stays low, so that it is no way up.
for i, (u, v, up, turn) in enumerate([(-3.3, -1.0, 0, 8), (-3.3, .75, 0, -6), (-3.25, -.1, .93, 14)]):
    a = math.radians(62)
    carved(f"ShedPot{i + 1}", "CarvedPot", -41.5 + u * math.cos(a) - v * math.sin(a), -12.6 + u * math.sin(a) + v * math.cos(a), up + .02, 62 + 90 + turn, shade=i != 2)
carved("Washing", "CarvedWashing", -48.6, 5.2, 4.0, 14, shade=False)
# The three tables for drying fish on the beach, and the poles of the road: the grey ones stay solid.
for i in range(3):
    own(f"Flake{i + 1}", "Flake", -9.5 + i * 6.4, -3, 0, 0)
    hides_look += [f"Steps/Flake{i + 1}"] + [f"Steps/FlakeLeg{i + 1}{j}" for j in (1, 2, 3, 4)]
for i, (x, y, up, turn) in enumerate([(80, 11, 14, 60), (54, 23, 14, 70), (38, 20, 9, 95), (20, 21, 9, 95), (2, 24, 9, 80), (-20, 31, 9, 60)]):
    own(f"Pole{i + 1}", "Pole", x, y, up, turn)
    hides_look.append(f"Poles/Pole{i + 1}")
for i, (x, y, turn) in enumerate([(-10.6, -4.0, 20), (-13.6, -5.0, -15)]):
    carved(f"BeachPot{i + 1}", "CarvedPot", x, y, 0.02, turn)

quote = lambda names: ", ".join(f'"{n}"' for n in names)
shade = use("Material", LOOKS + "FootShade.tres")
patch = use("Material", CARVEDLOOKS + "PropShade.tres")
script = use("Script", ART + "VillageDressing.cs")
head = f'[node name="Dressing" type="Node3D"]\nscript = {script}\nFootShade = {shade}\nPropShade = {patch}\nHides = PackedStringArray({quote(hides)})\nHidesLook = PackedStringArray({quote(hides_look)})'
open(os.path.join(GAME, SCENE), "w", encoding="utf-8", newline="\n").write("[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + head + "\n\n" + "\n\n".join(nodes) + "\n")
print(len(nodes), "things,", len(ext), "resources")
