"""Writes the look of a Meshy model that keeps its own picture, in CalmPicture.gdshader. Plain Python, no Blender.

    python Tools/art/calm_look.py NAME paint=Assets/....png bake=Assets/Props/VillageArt/Anchor [out=FOLDER] [calm=0.8 rough=0.42 metal=0.55 ...]

bake: the start of its _Normal.png and _Dark.png, from bake_depth.py. Without out it goes to Game/Assets/Materials/Carved. The other numbers are the shader's own.
"""
import os
import sys

GAME = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Game")
name = sys.argv[1]
have = dict(w.split("=", 1) for w in sys.argv[2:])
paint, bake, out = have.pop("paint"), have.pop("bake"), have.pop("out", os.path.join(GAME, "Assets/Materials/Carved"))
pictures = [paint, bake + "_Normal.png", bake + "_Dark.png"]
for p in pictures:
    assert os.path.exists(os.path.join(GAME, p)), p
text = '[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="res://Assets/Materials/Carved/CalmPicture.gdshader" id="1"]\n'
text += "".join(f'[ext_resource type="Texture2D" path="res://{p}" id="{i + 2}"]\n' for i, p in enumerate(pictures))
text += '\n[resource]\nshader = ExtResource("1")\nshader_parameter/paint = ExtResource("2")\nshader_parameter/bumps = ExtResource("3")\nshader_parameter/dark = ExtResource("4")\n'
text += "".join(f"shader_parameter/{k} = {float(v)}\n" for k, v in have.items())
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, name + ".tres"), "w", encoding="utf-8", newline="\n") as f:
    f.write(text)
print("LOOK", os.path.join(out, name + ".tres"))
