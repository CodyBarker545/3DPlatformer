"""Iron Cove in grey from the same place, lens and sun as a game picture of the harbour's west cliff, to judge the two side by side.

    D:/Blender/blender.exe -b SourceAssets/Levels/Village/IronCoveFractures.blend -P Tools/art/harbour_cliff_match.py -- OUTFOLDER
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector
out = sys.argv[sys.argv.index('--')+1]; one = json.loads(Path('F:/PlatformerScratch/cliff/cliff.json').read_text())['sections']['Tall']; G = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.)))
B = np.array(one['basis']).reshape(3, 3).T; M = G.T@B@G; t = G.T@np.array(one['at']); size = np.linalg.norm(M[:2, 0]); R = np.eye(3); R[:2, :2] = M[:2, :2]/size
back = lambda p: R.T@(G.T@np.array(p)-np.array((t[0], t[1], t[2]+(M[2]@np.array((4, -7, 0))))))/size+np.array((0, 0, 0))
s = bpy.data.scenes['Iron coast']; bpy.context.window.scene = s; keep = {'WestCut', 'Coastal ledges', 'Scree and flakes', 'Bank | outcrops', 'Ironstone | fractured shelf edges'}
for o in s.objects:
    if o.type == 'MESH': o.hide_render = o.name not in keep
    if o.type == 'LIGHT': o.hide_render = o.data.type != 'SUN'
for m in {m for k in keep for m in s.objects[k].data.materials if m}:
    i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; [m.node_tree.links.remove(l) for l in list(i.links)]; i.default_value = (.319, .312, .296, 1)
sun = s.objects['Village directional sun']; sun.rotation_mode = 'QUATERNION'; sun.rotation_quaternion = Vector(R.T@np.array((.787, -.418, .454))).to_track_quat('Z', 'Y'); sun.data.energy = 4.2; sun.data.color = (1, .87, .68)
w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; n = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); n.inputs[0].default_value = (.42, .55, .92, 1); n.inputs[1].default_value = .75
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0; s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices(); s.cycles.device = 'GPU'
except Exception: pass
c = bpy.data.objects.new('match', bpy.data.cameras.new('match')); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.clip_end = 900
for name, v in json.loads(Path(out+'/views.json').read_text()).items():
    at, to = back(v['at']), back(v['to']); c.location = at; c.rotation_euler = Vector(to-at).to_track_quat('-Z', 'Y').to_euler(); c.data.angle_y = np.radians(v['fov']); s.render.filepath = f'{out}/iron_{name}.png'; bpy.ops.render.render(write_still=True)
