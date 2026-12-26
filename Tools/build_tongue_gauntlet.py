"""Build Game/Scenes/Levels/TongueGauntlet.tscn: a tongue-aiming course west of the playground meadow.

Every number here is planned around the current player tuning:
  tongue range 12 m from the mouth (~1.3 m above the feet), pull 20 m/s, momentum zeroed on arrival;
  wall kick +12.5 m/s up / 9 m/s out (apex ~3.3 m up and ~4.7 m out after ~0.5 s);
  ordinary jump rise ~2.1 m, so a +2.2 m step can't be jumped and must be shot.
Pink (Tongue material) = shoot this. Gold = checkpoint. Numbers float beside targets in order.
Rerun this script after editing. It stops if Godot saved either scene since; --replace goes ahead.
"""
from pathlib import Path
import math

from scene_guard import remember, stop_if_edited

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Game/Scenes/Levels/TongueGauntlet.tscn"
PLAY = ROOT / "Game/Scenes/Levels/TongueGauntletPlay.tscn"

resources, nodes = [], []


def vec(v):
    return "Vector3(" + ", ".join(f"{c:g}" for c in v) + ")"


def node(name, kind, parent=".", props=""):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"]\n{props}\n')


def group(name):
    node(name, "Node3D")


def box(name, parent, center, size, material, collide=True, rotation=None):
    props = f"position = {vec(center)}\n"
    if rotation:
        props += f"rotation = {vec(rotation)}\n"
    if collide:
        props += "use_collision = true\n"
    props += f'size = {vec(size)}\nmaterial = SubResource("{material}")'
    node(name, "CSGBox3D", parent, props)


def deck(name, parent, x, z, top, w=8.0, d=8.0, material="Deck", support=True):
    box(name, parent, (x, top - 0.3, z), (w, 0.6, d), material)
    if support:  # Visual anchor into the abyss so decks read as solid ground, not floating tiles.
        height = top - 0.6 + 7.0
        box(name + "Support", parent, (x, top - 0.6 - height / 2, z), (1.8, height, 1.8), "Concrete")


def sign(name, parent, position, text, size=45):
    node(name, "Label3D", parent,
         f'position = {vec(position)}\nbillboard = 1\npixel_size = 0.0055\ntext = "{text}"\n'
         f"font_size = {size}\noutline_size = 12")


def order(name, parent, position, text):
    sign(name, parent, position, text, 68)


def checkpoint(name, position):
    node(name, "Area3D", "Checkpoints",
         f'position = {vec(position)}\ncollision_layer = 0', )
    nodes[-1] = nodes[-1].replace('parent="Checkpoints"]', 'parent="Checkpoints" groups=["playground_checkpoints"]]')
    node("Trigger", "CollisionShape3D", f"Checkpoints/{name}",
         'position = Vector3(0, 0.45, 0)\nshape = SubResource("CheckpointTrigger")')
    node("Spawn", "Marker3D", f"Checkpoints/{name}", "position = Vector3(0, 0.08, 0)")
    # Visual only: a colliding pad near a lip would sit on the ledge top and stop the ledge grab.
    node("Pad", "CSGBox3D", f"Checkpoints/{name}",
         'position = Vector3(0, 0.01, 0)\nsize = Vector3(2.8, 0.03, 2.8)\n'
         'material = SubResource("Gold")')


def mote(name, position):
    nodes.append(f'[node name="{name}" parent="Rewards" instance=ExtResource("mote")]\n'
                 f"position = {vec(position)}\n")


# ---------------------------------------------------------------- layout
# Everything after Lily Hops was planned relative to the old lily landing; OX/OY move it as a block.
OX, OY = -7.0, -5.0


def at(x, y, z):
    return (x + OX, y + OY, z)


for g in ["Trailhead", "LilyHops", "Slalom", "OverTheTop", "Ricochet", "LongWayHome", "Checkpoints", "Rewards"]:
    group(g)

box("Abyss", ".", (-100, -7.5, 4), (150, 0.1, 44), "Void", collide=False)

# Trailhead: flush with the meadow top (y = -2) at its west edge (x = -32).
deck("TrailheadDeck", "Trailhead", -36, 0, -2.0, support=False)
sign("Title", "Trailhead", (-33.5, 1.6, -3.6),
     "TONGUE GAUNTLET\\nPink = shoot it. Click / E.", 53)
sign("LilyInstructions", "Trailhead", (-39.2, 1.2, 3.4),
     "1  LILY HOPS\\nThe pads are too far to jump.\\nShoot the pad tops, chain them fast. Pad 3 drifts.")

# 1. LILY HOPS: pads ~9.5 m apart (7 m gaps from a 2.6 m pad), each top 1 m higher so the camera sees it.
LILY = [(-48.0, -1.0, 0.0), (-57.5, 0.0, 3.0), None, (-76.5, 2.0, 0.0)]
for i, pad in enumerate(LILY):
    if pad:
        x, top, z = pad
        box(f"Pad{i + 1}", "LilyHops", (x, top - 0.3, z), (2.6, 0.6, 2.6), "Tongue")
        order(f"Pad{i + 1}Number", "LilyHops", (x, top + 1.6, z), str(i + 1))
# Pad 3 drifts north/south: lead the shot.
nodes.append('[node name="Pad3" type="AnimatableBody3D" parent="LilyHops"]\n'
             f"position = {vec((-67.0, 0.7, -3.0))}\nscript = ExtResource(\"shuttle\")\n"
             f"Travel = {vec((0, 0, 6))}\nOneWaySeconds = 1.6\nDockPauseSeconds = 0.45\n")
node("Collision", "CollisionShape3D", "LilyHops/Pad3", 'shape = SubResource("PadShape")')
node("Mesh", "MeshInstance3D", "LilyHops/Pad3", 'mesh = SubResource("PadMesh")')
node("Number", "Label3D", "LilyHops/Pad3",
     'position = Vector3(0, 1.9, 0)\nbillboard = 1\npixel_size = 0.0055\ntext = "3"\nfont_size = 68\noutline_size = 12')
deck("LilyLanding", "LilyHops", -82 + OX, 0, 2.6)
sign("SlalomInstructions", "LilyHops", at(-84.5, 11.0, -3.4),
     "2  SLALOM\\nZip a wall, KICK (Space), whip the camera,\\nshoot the next wall at the top of the kick.\\nThe rows are too far apart to zip straight across.")

# 2. SLALOM: alternating north/south walls 7 m apart in x. Faces are 12 m apart, so from a wall the
# next one is just out of range; a kick toward the far row brings it to ~9-10 m.
for i in range(5):
    x = -92 - 7 * i
    z = 6.3 if i % 2 == 0 else -6.3
    bottom = 6.0 + i
    box(f"Wall{i + 1}", "Slalom", at(x, bottom + 3.5, z), (4, 7, 0.6), "Tongue")
    order(f"Wall{i + 1}Number", "Slalom", at(x, bottom + 7.9, z * 0.9), str(i + 1))
deck("SlalomLanding", "Slalom", -130 + OX, 0, 14.0 + OY)
sign("OverInstructions", "Slalom", at(-132.5, 17.4, -3.4),
     "3  OVER THE TOP\\nThe ledge is hidden behind the wall.\\nZip high on the wall, kick back,\\nshoot over it at the peak.")

# 3. OVER THE TOP: the wall hides the lip from the landing and from the wall itself (it is thick
# enough that the frog's mouth can't poke through). The lip sits 4.5 m above the wall top so the
# zip from a kick apex carries the capsule clear over the wall.
box("BlindWall", "OverTheTop", at(-140.3, 17.25, 0.0), (1.2, 6.5, 6.0), "Tongue")
order("BlindWallNumber", "OverTheTop", at(-139.2, 21.6, -3.6), "1")
deck("OverLanding", "OverTheTop", -149 + OX, 0, 25.5 + OY)
# Lips copy GrappleWorks: 0.5 m deep, butted against the deck front, top flush. Measured: the grab
# catches when the tongue tip lands ~0.3 m under the top (the gold band) and slides off when it
# lands much lower, or when the lip is deeper.
box("HiddenLip", "OverTheTop", at(-144.75, 24.5, 0.0), (0.5, 2.0, 6.0), "Tongue")
box("HiddenLipBand", "OverTheTop", at(-144.49, 25.2, 0.0), (0.02, 0.18, 6.0), "Gold", collide=False)
order("HiddenLipNumber", "OverTheTop", at(-144.0, 26.8, -3.6), "2")
sign("RicochetInstructions", "OverTheTop", at(-151.0, 29.0, -3.4),
     "4  RICOCHET SHAFT\\nSouth, north, south, summit.\\nEvery kick needs a 180 camera turn. No kick = out of range.")

# 4. RICOCHET SHAFT: panels 12.6 m apart, each 8 m higher. Out of range from a wall, in range from a kick apex.
SHAFT_X = -163.0 + OX
SY = 3.0 + OY  # The shaft is planned relative to a 22.5 m deck.
for i, (z, y) in enumerate([(-6.3, 24.0), (6.3, 32.0), (-6.3, 40.0)]):
    box(f"Panel{i + 1}", "Ricochet", (SHAFT_X, y + SY, z), (4, 1.6, 0.6), "Tongue")
    order(f"Panel{i + 1}Number", "Ricochet", (SHAFT_X + 2.8, y + SY + 0.3, z * 0.85), str(i + 1))
box("Summit", "Ricochet", (SHAFT_X, 46.7 + SY, 10.0), (8, 0.6, 8), "Deck")
box("SummitLip", "Ricochet", (SHAFT_X, 46.0 + SY, 5.75), (6, 2.0, 0.5), "Tongue")
box("SummitLipBand", "Ricochet", (SHAFT_X, 46.7 + SY, 5.49), (6, 0.18, 0.02), "Gold", collide=False)
order("SummitNumber", "Ricochet", (SHAFT_X + 3.6, 48.0 + SY, 5.5), "4")
sign("SummitSign", "Ricochet", (SHAFT_X - 2.5, 49.6 + SY, 12.5),
     "SUMMIT\\nRide the long ramp east to get home.", 53)

# Return: a walkable 21 degree ramp back to the meadow, offset north so it never blocks shots.
x0, y0, x1, y1, rz = SHAFT_X + 4.0, 47.0 + SY, -32.0, -2.0, 10.0
run, rise = x1 - x0, y1 - y0
angle = math.atan2(rise, run)
length = math.hypot(run, rise)
normal = (-math.sin(angle), math.cos(angle))
mid = ((x0 + x1) / 2 - normal[0] * 0.3, (y0 + y1) / 2 - normal[1] * 0.3)
box("Ramp", "LongWayHome", (mid[0], mid[1], rz), (length + 0.4, 0.6, 4.0), "Concrete", rotation=(0, 0, angle))

checkpoint("GauntletStart", (-37.5, -2.0, 0.0))
checkpoint("LilyHops", at(-80.5, 7.6, 0.0))  # Where the tongue drops you on the deck.
checkpoint("Slalom", at(-128.5, 14.0, 0.0))
checkpoint("OverTheTop", at(-146.6, 25.5, 0.0))
checkpoint("Summit", (SHAFT_X, 47.0 + SY, 7.0))  # Lip climbs land at the front edge.

mote("SlalomMote", at(-106.5, 15.2, 0.0))      # Fly through it on the kick off wall 3.
mote("BlindWallMote", at(-140.3, 21.3, 0.0))   # Ledge-grab the top of the blind wall.
mote("SummitMote", (SHAFT_X + 2.5, 47.8 + SY, 12.5))

# ---------------------------------------------------------------- write
HEADER = '''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/ShuttlePlatform.cs" id="shuttle"]
[ext_resource type="PackedScene" path="res://Scenes/Collectibles/ExplorationMarker.tscn" id="mote"]

[sub_resource type="StandardMaterial3D" id="Concrete"]
albedo_color = Color(0.33, 0.37, 0.43, 1)
roughness = 0.82

[sub_resource type="StandardMaterial3D" id="Deck"]
albedo_color = Color(0.24, 0.42, 0.46, 1)
roughness = 0.82

[sub_resource type="StandardMaterial3D" id="Tongue"]
albedo_color = Color(0.8, 0.25, 0.5, 1)
roughness = 0.82
emission_enabled = true
emission = Color(0.45, 0.05, 0.19, 1)
emission_energy_multiplier = 0.35

[sub_resource type="StandardMaterial3D" id="Gold"]
albedo_color = Color(0.74, 0.62, 0.29, 1)
roughness = 0.82

[sub_resource type="StandardMaterial3D" id="Void"]
albedo_color = Color(0.07, 0.09, 0.16, 1)
roughness = 1.0

[sub_resource type="BoxShape3D" id="CheckpointTrigger"]
size = Vector3(2.6, 1.4, 2.6)

[sub_resource type="BoxShape3D" id="PadShape"]
size = Vector3(2.6, 0.6, 2.6)

[sub_resource type="BoxMesh" id="PadMesh"]
material = SubResource("Tongue")
size = Vector3(2.6, 0.6, 2.6)

[node name="TongueGauntlet" type="Node3D"]

'''

stop_if_edited(OUT, PLAY)
OUT.write_text(HEADER + "\n".join(nodes), encoding="utf-8", newline="\n")
print(f"wrote {OUT.relative_to(ROOT)} ({len(nodes)} nodes)")

# ---------------------------------------------------------------- standalone play scene
# TongueGauntlet.tscn is only the course; playing it alone shows a grey screen (no camera).
# TongueGauntletPlay.tscn wraps it with the frog, light, sky, HUD and checkpoint/reset manager.
# The player body stays unrotated (the controller assumes that); only the camera pivot and the
# frog's visual are turned to face west, toward the course.
PLAY.write_text('''[gd_scene format=3]

[ext_resource type="Script" path="res://Scripts/Levels/Playground.cs" id="level"]
[ext_resource type="PackedScene" path="res://Scenes/Player/PlayerController.tscn" id="player"]
[ext_resource type="PackedScene" path="res://Scenes/Levels/TongueGauntlet.tscn" id="gauntlet"]

[sub_resource type="Environment" id="Environment"]
background_mode = 1
background_color = Color(0.28, 0.43, 0.6, 1)
ambient_light_source = 2
ambient_light_color = Color(0.86, 0.91, 1, 1)
ambient_light_energy = 0.65
reflected_light_source = 1

[node name="TongueGauntletPlay" type="Node3D"]
script = ExtResource("level")

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("Environment")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.8660254, 0.40957603, -0.28678823, 0, 0.57357645, 0.81915206, 0.5, -0.7094065, 0.49673176, 0, 0, 0)
light_energy = 1.1
shadow_enabled = true
directional_shadow_max_distance = 110.0

[node name="TongueGauntlet" parent="." instance=ExtResource("gauntlet")]

[node name="Player" parent="." instance=ExtResource("player")]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -37, -1.96, 0)

[node name="CameraPivot" parent="Player"]
transform = Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, 0, 1.26, 0)

[node name="VisualRoot" parent="Player" index="3"]
rotation = Vector3(0, -1.570796, 0)

[node name="TongueGrapple" parent="Player"]
Range = 12.0

[node name="HUD" type="CanvasLayer" parent="."]

[node name="Help" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 14.0
theme_override_font_sizes/font_size = 18
text = "TONGUE GAUNTLET  (pink = shoot it)
Click / E: tongue | Space: jump / wall kick | Tab: air dash | R: checkpoint | Esc: mouse"

[node name="Status" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 66.0
theme_override_font_sizes/font_size = 18
text = "Checkpoint: Start | R / falls return here"

[node name="Rewards" type="Label" parent="HUD"]
offset_left = 18.0
offset_top = 92.0
theme_override_font_sizes/font_size = 18
text = "Dream motes: 0 / 3"
''', encoding="utf-8", newline="\n")
remember(OUT, PLAY)
print(f"wrote {PLAY.relative_to(ROOT)}")
