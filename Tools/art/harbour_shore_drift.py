"""Driftwood and kelp for the harbour beach, from ShoreKit's two CC0 pieces (Mint): fewer triangles and a small picture.

    D:/Blender/blender.exe -b --factory-startup -P Tools/art/harbour_shore_drift.py

Writes <name>.bin (position, normal, uv; Godot axes, one metre long) and <name>.png. ShoreKit is only read.
"""
import bpy, numpy as np
from pathlib import Path
KIT = Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/ShoreKit'; WORK = Path('F:/PlatformerScratch/surf')
for file, name, most in (('driftwood-branch.glb', 'Driftwood', 2200), ('kelp-seaweed.glb', 'Kelp', 1800)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(KIT/file)); parts = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in bpy.context.scene.objects: o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; n = len(o.data.polygons); move = o.matrix_world.copy(); o.parent = None; o.data.transform(move); o.matrix_world.identity()
    m = o.modifiers.new('fewer', 'DECIMATE'); m.ratio = min(1, most/n); bpy.ops.object.modifier_apply(modifier='fewer'); me = o.data; me.calc_loop_triangles()
    at = np.array([v.co for v in me.vertices]); at -= [*(at.min(0)+at.max(0))[:2]/2, at[:, 2].min()]; at /= np.ptp(at, 0).max()
    li = np.array([t.loops for t in me.loop_triangles]).ravel(); vi = np.array([l.vertex_index for l in me.loops])[li]; no = np.array([c.vector for c in me.corner_normals])[li]; uv = np.array([d.uv for d in me.uv_layers.active.data])[li]
    g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1); order = np.arange(len(li)).reshape(-1, 3)[:, ::-1].ravel()
    np.concatenate([g(at[vi]), g(no), np.stack([uv[:, 0], 1-uv[:, 1]], -1)], -1)[order].astype('f4').tofile(WORK/f'{name}.bin')
    tex = next(k.image for s in o.material_slots for k in s.material.node_tree.nodes if k.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in k.outputs[0].links)); tex.scale(512, 512); tex.filepath_raw = str(WORK/f'{name}.png'); tex.file_format = 'PNG'; tex.save()
    print('DRIFT', name, n, '->', len(me.loop_triangles), 'size', np.ptp(at, 0).round(2))
