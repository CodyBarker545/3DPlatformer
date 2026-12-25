"""Build the greybox lobster arena, Game/Scenes/Levels/BossArena.tscn.

    python Tools/build_boss_arena.py             with the boss, if his scene exists
    python Tools/build_boss_arena.py --no-boss   the empty arena

This script owns the scene and overwrites it, so make layout changes here. It writes nothing if the scene was saved
by something else since the last build: carry those edits into this file, then add --replace, which keeps a copy in Temp/.
The rules of the fight are in Docs/BossLobster.md. Game/Tests/BossArenaCheck.gd drives the real frog around it and
reads places and sizes from the scene.

Bearings are degrees around the middle: 0 is the pier (south, +z), 90 is east. Every piece faces the middle.
What the layout keeps to:
  - Nothing inside 11 m of the middle: he fills 3.6 m and the tail snap moves him 6 m.
  - The outer ring alternates low, low, high, 9 to 10 m apart, so each hop is under 5 m. Later rounds rise on an
    inner ring, so a piece can rise next to one that was never smashed. A step stands 5.8 m (center to center) from
    its table: at 4.5 m he jumped into the slab's underside. Bearing 0 stays empty, so he sees the boss when put back.
  - Pink is his weak joint. Only the buoys share it.
  - Nowhere is safe from everything. The pier is out of reach of the sweep, so the slam breaks it.
"""
from datetime import datetime
from pathlib import Path
import hashlib
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SCENE = ROOT / "Game/Scenes/Levels/BossArena.tscn"
BOSS = ROOT / "Game/Scenes/Enemies/LobsterBoss.tscn"

RADIUS = 23
WATER = -1.6
LOW, HIGH = 1.8, 4.5
CRATE, TUB = (4, LOW, 4), (5, LOW, 3)  # x runs along the ring, z toward the middle.
TABLE = (3.8, HIGH, 3.8)
STEP = (3.2, LOW, 3.2)

# Name, bearing, metres out, size, first round (0 to 2), unbreakable.
PIECES = [
    ("Low015", 15, 17.5, CRATE, 0, False),
    ("High045", 45, 15.5, TABLE, 0, True),
    ("Low075", 75, 17.5, TUB, 0, False),
    ("Low105", 105, 18.5, CRATE, 0, False),
    ("High135", 135, 15.5, TABLE, 0, False),
    ("Low165", 165, 18.5, TUB, 0, False),
    ("Low195", 195, 19, CRATE, 0, False),
    ("High225", 225, 15.5, TABLE, 0, True),
    ("Low255", 255, 17.5, TUB, 0, False),
    ("Low285", 285, 18.5, CRATE, 0, False),
    ("High315", 315, 15.5, TABLE, 0, False),
    ("Low345", 345, 17.5, TUB, 0, False),
    ("Rise2Low085", 85, 12.8, STEP, 1, False),
    ("Rise2High180", 180, 14, TABLE, 1, False),
    ("Rise2Low265", 265, 12.8, STEP, 1, False),
    ("Rise2Low336", 336, 12.8, STEP, 1, False),
    # A chain of three hops from each table he cannot break: step, table, step, step.
    ("Rise3Low024", 24, 12.8, STEP, 2, False),
    ("Rise3Low066", 66, 12.8, STEP, 2, False),
    ("Rise3Low104", 104, 12.8, STEP, 2, False),
    ("Rise3Low204", 204, 12.8, STEP, 2, False),
    ("Rise3Low246", 246, 12.8, STEP, 2, False),
    ("Rise3Low284", 284, 12.8, STEP, 2, False),
]
BUOYS = [60, 180, 300]                       # Hung over the water: a third tongue height, and a way back from a miss.
BOLLARDS = [30, 90, 150, 210, 270, 330]      # Below the sweep's safe height on purpose.

nodes, resources = [], {}


def vec(v):
    return "Vector3(" + ", ".join(f"{round(c, 4):g}" for c in v) + ")"


def polar(bearing, out, y=0.0):
    a = math.radians(bearing)
    return (out * math.sin(a), y, out * math.cos(a))


def facing(bearing):
    return f"rotation = Vector3(0, {math.radians(bearing):.5f}, 0)"


def node(name, kind, parent=".", props="", extra=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"{extra}]\n{props}\n')


def shape(size):
    key = "Box_" + "_".join(f"{c:g}" for c in size).replace(".", "p")
    resources[key] = f'[sub_resource type="BoxShape3D" id="{key}"]\nsize = {vec(size)}\n'
    return key


def mesh(size, material):
    key = f"Mesh{material}_" + "_".join(f"{c:g}" for c in size).replace(".", "p")
    resources[key] = (f'[sub_resource type="BoxMesh" id="{key}"]\nmaterial = SubResource("{material}")\n'
                      f"size = {vec(size)}\n")
    return key


def solid(parent, name, size, y, material, collide=True):
    if collide:
        node(name + "Shape", "CollisionShape3D", parent, f'position = {vec((0, y, 0))}\nshape = SubResource("{shape(size)}")')
    node(name, "MeshInstance3D", parent, f'position = {vec((0, y, 0))}\nmesh = SubResource("{mesh(size, material)}")')


def smash(name, at, bearing, size, from_round=0, unbreakable=False):
    """The body his attacks look for. Its origin is its center."""
    node(name, "AnimatableBody3D", "Pieces", f"position = {vec(at)}\n{facing(bearing)}\nsync_to_physics = false\n"
         f'script = ExtResource("smash")\nFromRound = {from_round}\nUnbreakable = {str(unbreakable).lower()}\nSize = {vec(size)}')
    return f"Pieces/{name}"


def piece(name, bearing, out, size, from_round, unbreakable):
    w, h, d = size
    path = smash(name, polar(bearing, out, h / 2), bearing, size, from_round, unbreakable)
    body = "Iron" if unbreakable else ("Wood", "Rise2", "Rise3")[from_round]
    if h == LOW:
        solid(path, "Block", size, 0, body)
        solid(path, "Top", (w - 0.3, 0.02, d - 0.3), h / 2 + 0.005, body + "Top", collide=False)
        return
    # A table, not a block: he, his marks and the way round stay in view under it. The light edge is the slab itself,
    # so a pull there ends in a ledge grab.
    solid(path, "Slab", (w, 0.7, d), h / 2 - 0.35, body + "Edge")
    solid(path, "Top", (w - 0.3, 0.02, d - 0.3), h / 2 + 0.005, body + "Top", collide=False)
    leg = 1.3 if unbreakable else 0.7
    solid(path, "Leg", (leg, h - 0.7, leg), -0.35, body)


def buoy(bearing):
    name = f"Buoy{bearing:03}"
    node(name, "StaticBody3D", "Tongue", f"position = {vec(polar(bearing, 24.2, 5.9))}\n{facing(bearing)}")
    path = f"Tongue/{name}"
    solid(path, "Float", (1.8, 2.6, 1.8), 0, "Tongue")
    # Too steep to stand on, so nobody can wait up here.
    node("Cap", "CSGCylinder3D", path, "position = Vector3(0, 3.8, 0)\nrotation = Vector3(0, 0.785398, 0)\n"
         'use_collision = true\nradius = 1.27\nheight = 5.0\nsides = 4\ncone = true\nmaterial = SubResource("Iron")',
         ' groups=["tongue_slick"]')
    node("Rope", "MeshInstance3D", path, f'position = Vector3(0, 6.6, 0)\nmesh = SubResource("{mesh((0.12, 0.8, 0.12), "Iron")}")')
    node("Arm", "MeshInstance3D", path, f'position = Vector3(0, 6.9, 1.6)\nmesh = SubResource("{mesh((0.5, 0.5, 4), "Iron")}")')
    node("Mast", "MeshInstance3D", path, f'position = Vector3(0, -0.4, 3.4)\nmesh = SubResource("{mesh((0.6, 15, 0.6), "Iron")}")')


def bollard(bearing):
    name = f"Bollard{bearing:03}"
    node(name, "StaticBody3D", "Tongue", f"position = {vec(polar(bearing, 22.3, 0.45))}\n{facing(bearing)}")
    solid(f"Tongue/{name}", "Post", (0.8, 0.9, 0.8), 0, "Iron")


def build(with_boss):
    for name in ("Pieces", "Tongue"):
        node(name, "Node3D")
    node("Floor", "CSGCylinder3D", ".", f"position = Vector3(0, -0.5, 0)\nuse_collision = true\nradius = {RADIUS}.0\n"
         'height = 1.0\nsides = 64\nmaterial = SubResource("Floor")')
    # Rings to judge distance by: where he stands, and the edge.
    for name, outer, inner, tone in (("Middle", 10.0, 9.8, "Ring"), ("Edge", 23.0, 22.6, "Ring")):
        node(name, "CSGTorus3D", ".", f"position = Vector3(0, 0.0, 0)\nscale = Vector3(1, 0.1, 1)\ninner_radius = {inner}\n"
             f'outer_radius = {outer}\nsides = 64\nring_sides = 6\nmaterial = SubResource("{tone}")')
    for i in range(12):
        node(f"Pile{i + 1}", "MeshInstance3D", ".", f"position = {vec(polar(i * 30 + 15, 22, -2.5))}\n"
             f'mesh = SubResource("{mesh((1, 3, 1), "Iron")}")')
    for spec in PIECES:
        piece(*spec)
    # The gangplank lies on the rim, so its center is near enough for a slam at the edge to break all of it.
    path = smash("Pier", polar(0, 24.5, -0.24), 0, (4.4, 0.6, 7))
    solid(path, "Block", (4.4, 0.6, 7), 0, "Wood")
    for b in BUOYS:
        buoy(b)
    for b in BOLLARDS:
        bollard(b)
    # Outside the distance that wakes him, 18 m.
    node("Edge", "Marker3D", ".", "position = Vector3(0, 0.1, 21.6)")
    if with_boss:
        nodes.append('[node name="Boss" parent="." instance=ExtResource("boss")]\n')


def material(name, color, extra="roughness = 0.82\n"):
    return f'[sub_resource type="StandardMaterial3D" id="{name}"]\nalbedo_color = Color({color}, 1)\n{extra}\n'


def scene(with_boss):
    boss = '[ext_resource type="PackedScene" path="res://Scenes/Enemies/LobsterBoss.tscn" id="boss"]\n' if with_boss else ""
    glow = "emission_enabled = true\nemission = Color(0.45, 0.05, 0.19, 1)\nemission_energy_multiplier = 0.35\n"
    return f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/BossArena.cs" id="level"]
[ext_resource type="Script" path="res://Scripts/Levels/SmashPlatform.cs" id="smash"]
[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
{boss}
[sub_resource type="Environment" id="Environment"]
background_mode = 1
background_color = Color(0.28, 0.43, 0.6, 1)
ambient_light_source = 2
ambient_light_color = Color(0.86, 0.91, 1, 1)
ambient_light_energy = 0.65
reflected_light_source = 1

{material("Floor", "0.36, 0.41, 0.47")}
{material("Ring", "0.25, 0.29, 0.35")}
{material("Water", "0.08, 0.24, 0.32", "roughness = 0.3" + chr(10))}
{material("Tongue", "0.8, 0.25, 0.5", glow)}
{material("Iron", "0.13, 0.15, 0.19")}
{material("IronTop", "0.24, 0.27, 0.33")}
{material("Wood", "0.3, 0.2, 0.16")}
{material("WoodTop", "0.47, 0.34, 0.28")}
{material("Rise2", "0.1, 0.33, 0.34")}
{material("Rise2Top", "0.2, 0.52, 0.52")}
{material("IronEdge", "0.38, 0.42, 0.5")}
{material("WoodEdge", "0.58, 0.45, 0.39")}
{material("Rise2Edge", "0.34, 0.64, 0.64")}
{material("Rise3", "0.25, 0.2, 0.42")}
{material("Rise3Top", "0.42, 0.36, 0.64")}
[sub_resource type="PlaneMesh" id="WaterMesh"]
material = SubResource("Water")
size = Vector2(400, 400)

{chr(10).join(resources.values())}
[node name="BossArena" type="Node3D"]
script = ExtResource("level")
FallHeight = {WATER - 0.6:g}
SplashTime = 0.7
Edge = NodePath("Edge")

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Environment")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.8660254, 0.40957603, -0.28678823, 0, 0.57357645, 0.81915206, 0.5, -0.7094065, 0.49673176, 0, 0, 0)
light_energy = 1.1
shadow_enabled = true
directional_shadow_max_distance = 110.0

[node name="Water" type="MeshInstance3D" parent="."]
position = Vector3(0, {WATER}, 0)
mesh = SubResource("WaterMesh")

{chr(10).join(nodes)}
[node name="Player" parent="." instance=ExtResource("player")]
position = Vector3(0, 0.1, 26)

[node name="CameraPivot" parent="Player"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.26, 0)

[node name="SpringArm3D" parent="Player/CameraPivot"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)

[node name="VisualRoot" parent="Player" index="3"]
rotation = Vector3(0, 3.141593, 0)

[node name="HUD" type="CanvasLayer" parent="."]

[node name="Help" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 14.0
theme_override_font_sizes/font_size = 18
text = "THE LOBSTER  (pink = shoot it, dark iron = he cannot break it, the tongue holds any dry edge)
WASD: run | Space: jump / wall kick | Click / E: tongue
Shift: crouch, slide | Tab: air dash | R: back to the edge | Esc: mouse"

[editable path="Player"]
'''


def stamp(text):
    """Fingerprint of everything but the fingerprint. Kept in the scene, so an edit saved in Godot shows."""
    return hashlib.sha256(re.sub(r'metadata/built = "\w*"\n', "", text).encode()).hexdigest()[:16]


def main():
    if SCENE.exists():
        old = SCENE.read_text(encoding="utf-8")
        if f'metadata/built = "{stamp(old)}"' not in old:
            if "--replace" not in sys.argv:
                sys.exit("STOPPED, nothing written. BossArena.tscn was saved by something else since the last build, "
                         "probably Godot. Carry real edits into this script, then add --replace.")
            copy = ROOT / f"Temp/BossArena-{datetime.now():%Y%m%d-%H%M%S}.tscn"
            copy.parent.mkdir(exist_ok=True)
            copy.write_text(old, encoding="utf-8", newline="\n")
            print(f"kept the old scene as {copy.relative_to(ROOT)}")
    with_boss = BOSS.exists() and "--no-boss" not in sys.argv
    build(with_boss)
    text = scene(with_boss)
    text = text.replace("SplashTime = 0.7\n", f'SplashTime = 0.7\nmetadata/built = "{stamp(text)}"\n', 1)
    SCENE.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {SCENE.relative_to(ROOT)} ({len(nodes)} nodes, {'with' if with_boss else 'WITHOUT'} the boss)")


if __name__ == "__main__":
    main()
