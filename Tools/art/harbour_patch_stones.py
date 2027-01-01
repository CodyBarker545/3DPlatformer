"""Step 1 of the harbour's surfaces: the real stones of the Iron Cove beach, each on its own, for the baked patches and for the stones that lie on the beach.

    D:/Blender/blender.exe -b SourceAssets/Levels/Village/IronCoveShingle.blend --python-exit-code 1 -P Tools/art/harbour_patch_stones.py

The blend file is only read. Writes F:/PlatformerScratch/surf/stones.npz.
"""
import bpy, numpy as np
from pathlib import Path
WORK = Path('F:/PlatformerScratch/surf'); WORK.mkdir(parents=True, exist_ok=True); shapes, paints, faces = [], [], None; rng = np.random.default_rng(4)
for name, want in (('Cove | dry cobbles', 130), ('Strand | sorted tide stones', 90)):
    m = bpy.data.objects[name].data; n = len(m.vertices); at = np.empty(n*3, 'f4'); m.vertices.foreach_get('co', at); at = at.reshape(-1, 3)
    edges = np.empty(len(m.edges)*2, int); m.edges.foreach_get('vertices', edges); edges = edges.reshape(-1, 2); own = np.arange(n)
    while True:
        new = own.copy(); np.minimum.at(new, edges[:, 0], own[edges[:, 1]]); np.minimum.at(new, edges[:, 1], own[edges[:, 0]]); new = new[new]
        if (new == own).all(): break
        own = new
    paint = m.attributes['Paint']; c = np.empty(len(paint.data)*4, 'f4'); paint.data.foreach_get('color', c); c = c.reshape(-1, 4)
    loops = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', loops); tri = loops.reshape(-1, 3) if len(loops) == 3*len(m.polygons) else None
    tint = np.zeros((n, 3)); count = np.zeros(n)
    if paint.domain == 'CORNER': np.add.at(tint, loops, c[:, :3]); np.add.at(count, loops, 1); tint /= np.maximum(count, 1)[:, None]
    else: tint = c[:, :3]
    root, size = np.unique(own, return_counts=True); root = root[size == 42]; whole = [r for r in root if (own[r:r+42] == r).all()]
    for r in rng.permutation(whole)[:want]:
        if faces is None: f = tri[(tri >= r).all(1) & (tri < r+42).all(1)]-r; faces = f
        p = at[r:r+42]; p = p-(p.max(0)+p.min(0))/2; shapes.append(p/np.abs(p).max()); paints.append(tint[r:r+42].mean(0))
print('STONES', len(shapes), 'faces', len(faces), 'sizes', np.ptp(np.array(shapes), 1).mean(0), 'colours', np.array(paints)[:5].round(2).tolist())
np.savez(WORK/'stones.npz', at=np.array(shapes), paint=np.array(paints), faces=faces)
