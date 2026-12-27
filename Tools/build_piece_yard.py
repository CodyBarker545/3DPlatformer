"""Write the scenes of the Newfoundland level pieces: the company metal panels, the three hooks, the hangers and the yard to try them in.

    python Tools/build_piece_yard.py             build them
    python Tools/build_piece_yard.py --replace   also when Godot saved the yard since; keeps a copy in Temp/

Owns Game/Scenes/Props/Pieces/*.tscn, the three *Hook.tscn beside SwingHook.tscn, and Game/Scenes/Levels/PieceYard.tscn.
The models come from SourceAssets/Props/Pieces/scripts/. Game/Tests/PieceYardCheck.gd drives the real frog through the yard.
What each piece means is in Docs/LevelPieces.md.
"""
from datetime import datetime
import json
import sys

import build_challenges as basis
from build_challenges import ROOT, box, checkpoint, group, node, nodes, sign, slab, vec

SCENE = ROOT / "Game/Scenes/Levels/PieceYard.tscn"
LAST = ROOT / "Tools/build_piece_yard.last"
PIECES = ROOT / "Game/Scenes/Props/Pieces"
HOOKS = ROOT / "Game/Scenes/Interactables"
MODELS = "res://Assets/Props/Pieces"
METAL = {"CompanyMetal2x2": (2, 2), "CompanyMetal2x4": (2, 4), "CompanyMetal4x4": (4, 4), "CompanyMetal4x4B": (4, 4), "CompanyMetal1x4": (1, 4)}
HOOK_TOPS = {"Jigger": 0.62, "Pulley": 0.78, "Killick": 0.62}  # Where the rope starts over the hook's middle.
TIE = 1.4  # Every hook is tied this far above its middle.
used = {}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def metal(name, w, h):
    """The metal refuses the tongue. The old boards behind it do not, so from the back it is an ordinary wall."""
    write(PIECES / f"{name}.tscn", f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="{MODELS}/{name}.glb" id="model"]

[sub_resource type="BoxShape3D" id="Metal"]
size = {vec((w, h, 0.18))}

[sub_resource type="BoxShape3D" id="Boards"]
size = {vec((w, h, 0.12))}

[node name="{name}" type="Node3D"]

[node name="Model" parent="." instance=ExtResource("model")]

[node name="Metal" type="StaticBody3D" parent="." groups=["tongue_slick"]]
position = {vec((0, h / 2, 0.21))}

[node name="Shape" type="CollisionShape3D" parent="Metal"]
shape = SubResource("Metal")

[node name="Boards" type="StaticBody3D" parent="."]
position = {vec((0, h / 2, 0.06))}

[node name="Shape" type="CollisionShape3D" parent="Boards"]
shape = SubResource("Boards")
''')


MADE = ("Killick", "Jigger", "Pulley", "CellarRound")  # Rebuilt up to the frog: their models are in Assets/Props/Made.
model = lambda name: f"res://Assets/Props/Made/{name}.glb" if name in MADE else f"{MODELS}/{name}.glb"


def hook(name, top):
    """The same as SwingHook.tscn: its script, layer 2 and 0.5 m target. Only the look differs."""
    write(HOOKS / f"{name}Hook.tscn", f'''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/SwingHook.cs" id="hook"]
[ext_resource type="PackedScene" path="{model(name)}" id="model"]
[ext_resource type="PackedScene" path="{MODELS}/HookRope.glb" id="rope"]

[sub_resource type="SphereShape3D" id="Target"]
radius = 0.5

[node name="{name}Hook" type="StaticBody3D"]
collision_layer = 2
collision_mask = 0
script = ExtResource("hook")

[node name="Target" type="CollisionShape3D" parent="."]
shape = SubResource("Target")

[node name="Model" parent="." instance=ExtResource("model")]

[node name="Rope" parent="." instance=ExtResource("rope")]
transform = Transform3D(1, 0, 0, 0, {TIE + 0.04 - top:.3f}, 0, 0, 0, 1, 0, {top}, 0)
''')


def hanger(name, at):
    """The model with a marker where the hook goes."""
    write(PIECES / f"{name}.tscn", f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="{MODELS}/{name}.glb" id="model"]

[node name="{name}" type="Node3D"]

[node name="Model" parent="." instance=ExtResource("model")]

[node name="HookPoint" type="Marker3D" parent="."]
position = {vec((0, at, 0))}
''')


def put(name, at, scene=None, parent="Pieces", turn=0, as_name=None):
    scene = scene or model(name)
    used[name] = scene
    turned = f"\nrotation_degrees = {vec((0, turn, 0))}" if turn else ""
    nodes.append(f'[node name="{as_name or name}" parent="{parent}" instance=ExtResource("p_{name}")]\nposition = {vec(at)}{turned}\n')


def yard():
    group("Ground", "Hangers", "Hooks", "Metal", "Pieces", "Signs")
    slab("Ground/Yard", (-60, 60), (-132, 14), 0, "Yard", 1)

    checkpoint("Start", (0, 0, 6))
    # The hooks. He swings north; every post stands off to the side.
    for name, hanger_name, x in (("Jigger", "CraneArm", -16), ("Pulley", "PoleBracket", 0), ("Killick", "LinePosts", 16)):
        put(hanger_name, (x, 0, -12), f"res://Scenes/Props/Pieces/{hanger_name}.tscn", "Hangers")
        put(f"{name}Hook", (x, 7.5, -12), f"res://Scenes/Interactables/{name}Hook.tscn", "Hooks")
    # The ring of today, for comparison, under a beam on a plain frame.
    put("BeamBracket", (32, 9.75, -12), "res://Scenes/Props/Pieces/BeamBracket.tscn", "Hangers")
    put("SwingHook", (32, 7.5, -12), "res://Scenes/Interactables/SwingHook.tscn", "Hooks")
    box("Hangers/Frame", (26.8, 37.2), (9.75, 10.15), (-14, -10), "Concrete")
    for x in (27, 37):
        box(f"Hangers/Frame{x}", (x - 0.2, x + 0.2), (0, 9.75), (-12.2, -11.8), "Concrete")
    sign("Signs/Jigger", (-16, 2.6, -2), "Cod jigger on a crane arm")
    sign("Signs/Pulley", (0, 2.6, -2), "Pulley on a pole")
    sign("Signs/Killick", (16, 2.6, -2), "Killick on a clothesline")
    sign("Signs/Ring", (32, 2.6, -2), "The ring we have now, on a roof beam")

    # Company metal beside an ordinary wall.
    checkpoint("Metal", (-28, 0, -26))
    wall = -36
    box("Metal/OldWall", (-52, -14), (0, 8), (wall - 0.5, wall), "Boards")
    x = -43
    for i, (name, w) in enumerate((("CompanyMetal4x4", 4), ("CompanyMetal2x4", 2), ("CompanyMetal1x4", 1), ("CompanyMetal4x4B", 4), ("CompanyMetal2x4", 2))):
        put(name, (x + w / 2, 0, wall), f"res://Scenes/Props/Pieces/{name}.tscn", "Metal", as_name=f"Low{i + 1}")
        x += w
    x = -43
    for i, (name, w, up) in enumerate((("CompanyMetal2x4", 2, 4), ("CompanyMetal4x4B", 4, 4), ("CompanyMetal2x2", 2, 4), ("CompanyMetal2x2", 2, 4), ("CompanyMetal1x4", 1, 4), ("CompanyMetal2x4", 2, 4))):
        put(name, (x + w / 2, up, wall), f"res://Scenes/Props/Pieces/{name}.tscn", "Metal", as_name=f"High{i + 1}")
        x += w
    put("CompanyMetal2x2", (-36, 6, wall), "res://Scenes/Props/Pieces/CompanyMetal2x2.tscn", "Metal", as_name="Top1")
    put("CompanyMetal2x2", (-34, 6, wall), "res://Scenes/Props/Pieces/CompanyMetal2x2.tscn", "Metal", as_name="Top2")
    sign("Signs/Metal", (-36.5, 9.2, wall + 1), "Company metal: the tongue slips off")
    sign("Signs/OldWall", (-21, 9.2, wall + 1), "Old boards: the tongue sticks")

    checkpoint("Cellars", (8, 0, -26))
    put("CellarRound", (-2, 0, -38))
    put("CellarSteps", (16, 0, -38))
    put("Wheelbarrow", (24, 0, -34), turn=-25)
    sign("Signs/CellarRound", (-2, 6.3, -36), "Root cellar, round")
    sign("Signs/CellarSteps", (16, 6.0, -36), "Root cellar with steps")

    checkpoint("Houses", (0, 0, -52))
    put("HouseRed", (-24, 0, -66))
    put("HouseYellow", (0, 0, -66))
    put("HouseTeal", (25, 0, -66))
    sign("Signs/HouseRed", (-24, 13.3, -66), "Red house: run under it")
    sign("Signs/HouseYellow", (0, 11.2, -66), "Yellow house: stairs outside")
    sign("Signs/HouseTeal", (25, 10.3, -66), "Teal house: run up the back roof")

    checkpoint("Far", (0, 0, -84))
    for name, x, r in (("IcebergArch", -32, 13.5), ("IcebergSlide", 32, 14.5)):
        node(f"Sea{name}", "CSGCylinder3D", "Ground", f"position = {vec((x, 0.02, -106))}\nradius = {r}\nheight = 0.04\nsides = 40\nmaterial = SubResource(\"Sea\")")
        put(name, (x, 0, -106))
    put("Lighthouse", (0, 0, -106))
    sign("Signs/IcebergArch", (-32, 17, -106), "Iceberg with an arch")
    sign("Signs/IcebergSlide", (32, 17, -106), "Iceberg with a slide")
    sign("Signs/Lighthouse", (0, 5, -92), "Lighthouse: walk to the top")


def main():
    known = json.loads(LAST.read_text()) if LAST.exists() else ""
    if SCENE.exists() and known != basis.fingerprint(SCENE):
        if "--replace" not in sys.argv:
            sys.exit("STOPPED, nothing written. PieceYard.tscn was saved by something else since the last build. "
                     "Carry real edits into this script, then add --replace.")
        copy = ROOT / f"Temp/PieceYard-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(SCENE.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")
    for name, (w, h) in METAL.items():
        metal(name, w, h)
    for name, top in HOOK_TOPS.items():
        hook(name, top)
    for name in ("CraneArm", "PoleBracket", "LinePosts"):
        hanger(name, 7.5)
    hanger("BeamBracket", -2.25)
    group("Checkpoints", "Motes", "Goal")
    yard()
    text = basis.scene("PieceYard", "PIECE YARD", 0, -6, "0.4, 0.46, 0.42")
    # The wharf's own clear sky and sun, so colors here are the ones the real level will show.
    start, end = text.index('[sub_resource type="Environment"'), text.index('[sub_resource type="StandardMaterial3D"')
    text = text[:start] + text[end:]
    links = '[ext_resource type="Environment" path="res://Scenes/Levels/WharfClear.tres" id="sky"]\n' \
            '[ext_resource type="Material" path="res://Assets/Materials/PaintedWarmPlanks.tres" id="boards"]\n' \
            + "".join(f'[ext_resource type="PackedScene" path="{path}" id="p_{name}"]\n' for name, path in used.items())
    spot = text.index('[sub_resource type="StandardMaterial3D"')
    text = text[:spot] + links + "\n" + basis.material("Yard", "0.42, 0.50, 0.30") + "\n" + basis.material("Sea", "0.10, 0.42, 0.50") + "\n" + text[spot:]
    text = text.replace('SubResource("Environment")', 'ExtResource("sky")').replace('SubResource("Boards")', 'ExtResource("boards")')
    sun = text.index("transform = Transform3D(0.8660254")
    text = text[:sun] + "transform = Transform3D(0.46947518, 0.40081832, -0.78672594, 0, 0.8910242, 0.45395583, 0.88294566, -0.213121, 0.41831374, 0, 0, 0)\n" \
        "light_color = Color(1, 0.95, 0.86, 1)" + text[text.index("\n", sun):]
    text = text.replace("light_energy = 1.1", "light_energy = 1.7").replace("shadow_max_distance = 110.0", "shadow_max_distance = 120.0")
    write(SCENE, text)
    LAST.write_text(json.dumps(basis.fingerprint(SCENE)) + "\n", newline="\n")
    print(f"wrote {SCENE.relative_to(ROOT)} ({len(nodes)} nodes)")


if __name__ == "__main__":
    main()
