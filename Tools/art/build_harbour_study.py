"""Writes Game/Scenes/Levels/HarbourStudy.tscn: the harbour land with houses, village light, sea, checkpoints and the normal player.

    python Tools/art/build_harbour_study.py      after harbour_land_v2_bake.gd. It overwrites the scene.
"""
import json, math
import numpy as np
import harbour_land_v2 as L
L.use_land(np.load(L.WORK/'land.npz')['z'])
houses = json.loads((L.WORK/'scene.json').read_text())['houses']
ext, body, sub = {}, [], []
def res(kind, path):
    if path not in ext: ext[path] = (f'e{len(ext)+1}', kind)
    return f'ExtResource("{ext[path][0]}")'
def node(name, kind=None, parent='.', inst=None, **values):
    head = f'[node name="{name}"'+(f' type="{kind}"' if kind else '')+(f' parent="{parent}"' if parent is not None else '')+(f' instance={inst}' if inst else '')
    if 'groups' in values: head += ' groups='+values.pop('groups')
    body.append(head+']\n'+''.join(f'{k.replace("__", "/")} = {v}\n' for k, v in values.items()))
def at(x, y, z, turn=0):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return f'Transform3D({c:.5g}, 0, {s:.5g}, 0, 1, 0, {-s:.5g}, 0, {c:.5g}, {x:.4g}, {y:.5g}, {z:.4g})'
def on(x, y, h=None): return (x, float(L.land(x, y)) if h is None else h, -y)
S = 'res://Scenes/'
start = on(float(L.road(8)), 8)
ahead = math.degrees(math.atan2(-(L.road(14)-L.road(8)), 6))
node('HarbourStudy', 'Node3D', None, script=res('Script', 'res://Scripts/Levels/Playground.cs'), FallHeight='-0.5', SplashTime='0.45')
# The village's air without SSIL, the soft bounce between near surfaces: it cost 1 ms here and hardly showed.
air = (L.ROOT/'Game/Scenes/Levels/VillageAir.tres').read_text(encoding='utf-8').replace(' uid="uid://dunhww2280nvw"', '').replace('ssil_enabled = true', 'ssil_enabled = false')
(L.ROOT/'Game/Assets/Props/Harbour/HarbourAir.tres').write_text(air, encoding='utf-8', newline='\n')
node('WorldEnvironment', 'WorldEnvironment', environment=res('Environment', 'res://Assets/Props/Harbour/HarbourAir.tres'))
node('Sun', 'DirectionalLight3D', transform='Transform3D(0.4694716, -0.4008498, 0.78671205, 0, 0.8910065, 0.4539905, -0.88294756, -0.21313564, 0.41830227, 0, 0, 0)',
     light_color='Color(1, 0.87, 0.68, 1)', light_energy='1.95', light_angular_distance='0.25', shadow_enabled='true', directional_shadow_mode='1', directional_shadow_max_distance='80.0')
node('Land', inst=res('PackedScene', 'res://Assets/Props/Harbour/HarbourLand.scn'))
sub += ['[sub_resource type="PlaneMesh" id="NearSea"]\nsize = Vector2(300, 300)\nsubdivide_width = 120\nsubdivide_depth = 120\n', '[sub_resource type="PlaneMesh" id="FarSeaLong"]\nsize = Vector2(1600, 670)\nsubdivide_width = 40\nsubdivide_depth = 16\n',
        '[sub_resource type="PlaneMesh" id="FarSeaSide"]\nsize = Vector2(670, 260)\nsubdivide_width = 16\nsubdivide_depth = 8\n',
        '[sub_resource type="BoxShape3D" id="Trigger"]\nsize = Vector3(2.6, 1.4, 2.6)\n']
# The far sea is a frame round the near one: under it, every pixel of water was drawn twice.
for name, x, y, z, shape in (('NearSea', 0, 0, 0, 'NearSea'), ('FarSeaN', 0, -.85, -465, 'FarSeaLong'), ('FarSeaS', 0, -.85, 465, 'FarSeaLong'), ('FarSeaW', -465, -.85, 0, 'FarSeaSide'), ('FarSeaE', 465, -.85, 0, 'FarSeaSide')):
    node(name, 'MeshInstance3D', transform=at(x, y, z), material_override=res('Material', 'res://Assets/Props/Harbour/HarbourSea.tres'), cast_shadow='0', mesh=f'SubResource("{shape}")')
node('Houses', 'Node3D')
for name, (x, y, z) in houses.items():
    node(name, parent='Houses', inst=res('PackedScene', f'res://Assets/Props/VillageHouses/{name}.glb'), transform=f'Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {x}, {y}, {z})')
    look = f'res://Assets/Materials/VillageHouses/{name}.tres'
    node(name, parent=f'Houses/{name}', surface_material_override__0=res('Material', look)); body[-1] = body[-1].replace(']', ' index="0"]', 1)
    node(f'{name}Walls', 'StaticBody3D', 'Houses', transform=f'Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {x}, {y}, {z})')
    node('Shape', 'CollisionShape3D', f'Houses/{name}Walls', shape=res('Shape3D', f'res://Assets/Props/Harbour/Walls{name}.res'))
node('Checkpoints', 'Node3D')
for name, x, y, h, turn in (('Road', float(L.road(8)), 8, None, ahead), ('Climb', -19.5, 46.3, L.START, 20), ('Top', -18.6, 64.9, 28.3, -150)):
    node(name, 'Area3D', 'Checkpoints', transform=at(*on(x, y, h)), collision_layer='0', groups='["playground_checkpoints"]')
    node('Trigger', 'CollisionShape3D', f'Checkpoints/{name}', transform=at(0, .45, 0), shape='SubResource("Trigger")')
    node('Spawn', 'Marker3D', f'Checkpoints/{name}', transform=at(0, .08, 0))
    node('WayOn', 'Marker3D', f'Checkpoints/{name}', transform=at(-math.sin(math.radians(turn)), 0, -math.cos(math.radians(turn))))
node('Player', inst=res('PackedScene', S+'Player/PlayerController.tscn'), transform=at(start[0], start[1]+.05, start[2]))
node('CameraPivot', parent='Player', transform=at(0, 1.26, 0, ahead)); body[-1] = body[-1].replace(']', ' index="2"]', 1)
node('FrogEffects', inst=res('PackedScene', S+'Effects/FrogEffects.tscn'))
node('FrogFill', 'OmniLight3D', light_color='Color(1, 0.96, 0.9, 1)', light_specular='0.3', omni_range='7.0', omni_attenuation='0.6', script=res('Script', 'res://Scripts/Effects/FrogFill.cs'), Player='NodePath("../Player")', Sun='NodePath("../Sun")')
node('HUD', 'CanvasLayer')
text = dict(offset_left='18.0', theme_override_colors__font_outline_color='Color(0.09, 0.07, 0.12, 1)', theme_override_constants__outline_size='7', theme_override_font_sizes__font_size='18')
node('Status', 'Label', 'HUD', offset_top='14.0', **text, text='"Checkpoint: Road   |   R / falls return here"')
node('Hint', 'Label', 'HUD', offset_top='44.0', **text, text='"H: all land in plain grey"')
body.append('[editable path="Player"]\n'); body += [f'[editable path="Houses/{n}"]\n' for n in houses]
head = '[gd_scene format=3]\n\n'+''.join(f'[ext_resource type="{k}" path="{p}" id="{i}"]\n' for p, (i, k) in ext.items())+'\n'
(L.ROOT/'Game/Scenes/Levels/HarbourStudy.tscn').write_text(head+'\n'.join(sub)+'\n'+'\n'.join(body), encoding='utf-8', newline='\n')
print('scene written; start', [round(v, 2) for v in start], 'houses', list(houses))
