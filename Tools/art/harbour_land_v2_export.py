"""Step 2b: reads the layers of a harbour .blend, hand edits included, and writes plain numbers for the Godot step.

    D:/Blender/blender.exe -b SourceAssets/Levels/Village/HarbourLand_v2.blend --python-exit-code 1 -P Tools/art/harbour_land_v2_export.py
"""
import json
from pathlib import Path
import bpy, numpy as np
WORK = Path('F:/PlatformerScratch/harbour'); SEA = ('03 Water', '08 Plants', '09 Houses', '10 Views and light')
turn = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])          # Blender's north-east-up to Godot's.
out, place, blob = [], {}, open(WORK/'meshes.bin', 'wb')
def write(o, layer):
    m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles)*3
    loops = np.empty(n, 'i'); m.loop_triangles.foreach_get('loops', loops); vert = np.empty(len(m.loops), 'i'); m.loops.foreach_get('vertex_index', vert)
    co = np.empty(len(m.vertices)*3, 'f'); m.vertices.foreach_get('co', co); nrm = np.empty(len(m.loops)*3, 'f'); m.corner_normals.foreach_get('vector', nrm)
    at = co.reshape(-1, 3)[vert[loops]]
    if not layer.startswith('06'): at = at@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)
    nn = nrm.reshape(-1, 3)[loops]
    col = np.ones((n, 4), 'f'); paint = m.color_attributes.get('Paint')
    if paint: c = np.empty(len(m.vertices)*4, 'f'); paint.data.foreach_get('color', c); col = c.reshape(-1, 4)[vert[loops]]
    rows = np.concatenate([at@turn.T, nn@turn.T, col], 1).astype('f'); keep, where = np.unique(np.round(rows, 4), axis=0, return_index=False, return_inverse=True)
    index = where.reshape(-1, 3)[:, [0, 2, 1]].astype('i')     # Godot's front faces turn the other way.
    blob.write(keep.astype('f').tobytes()); blob.write(index.tobytes()); out.append(dict(name=o.name, layer=layer, verts=len(keep), tris=len(index)))
view = bpy.context.view_layer
for c in bpy.context.scene.collection.children:
    if c.name in SEA: continue
    for o in c.objects:
        if o.type != 'MESH': continue
        if c.name.startswith('07'):
            m = np.array(o.matrix_basis); flip = np.eye(4); flip[:3, :3] = turn; place.setdefault(next(k.name for k in bpy.data.collections['06 Prototypes'].objects if k.data == o.data), []).append((flip@m@flip.T).ravel().tolist())
        elif not c.name.startswith('06') or o.name.startswith(('Kit_', 'Wall_')): write(o, c.name)
blob.close()
from mathutils import Vector
from mathutils.bvhtree import BVHTree
trees = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for n in ('01 Terrain', '04 Cliff rocks', '05 Turf caps') for o in bpy.data.collections[n].objects]
lost = 0
def rest(kind, m):                                            # On the thinned shapes that are really seen. None: nothing under it.
    global lost
    m = np.array(m, float).reshape(4, 4); hits = [t.ray_cast(Vector((m[0, 3], m[1, 3], m[2, 3]+.2)), Vector((0, 0, -1)), .4) for t in trees]; hits = [h[0].z for h in hits if h[0] and h[1].z > .2]
    if not hits: lost += 1; return None
    m[2, 3] = max(hits)-(.06 if kind == 'Spruce' else .02); return m
plants = json.loads((WORK/'placed.json').read_text()); flip = np.eye(4); flip[:3, :3] = turn
for kind, spots in plants.items():
    if not kind.startswith(('Kit_', 'Wall_')): place[kind] = [(flip@m@flip.T).ravel().tolist() for m in (rest(kind, s) for s in spots) if m is not None]
houses = {}
for o in bpy.data.collections['09 Houses'].objects:
    if o.parent is None and o.type == 'MESH' and 'Solid' not in o.name: houses[o.name] = [round(v, 4) for v in turn@np.array(o.matrix_basis.translation)]
(WORK/'scene.json').write_text(json.dumps(dict(walls=json.loads((WORK/'walls.json').read_text())['boxes'] if (WORK/'walls.json').exists() else [], meshes=out, place=place, houses=houses)))
print('EXPORT plants without ground left out', lost)
print('EXPORT', len(out), 'meshes', {k: sum(m['tris'] for m in out if m['layer'] == k) for k in {m['layer'] for m in out}}, 'houses', houses, {k: len(v) for k, v in place.items()})
