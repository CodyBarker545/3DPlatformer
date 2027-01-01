"""Step 7 of the harbour's surfaces: broken rock for the cliff's foot, round boulders for the road, and Codex's shore pieces made ready for Godot.

    D:/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P Tools/art/harbour_rocks.py

Broken rock is cut from a block by many planes, stepped along its beds and chipped; boulders are the same with soft edges. Each is about 2 m long and is sized where it is placed.
Codex's pieces are only read, from SourceAssets/Levels/Village/HarbourShoreRock. The shelves get a closed, lighter collision shape: its top stays within 3 cm, and that is measured.
Writes F:/PlatformerScratch/surf/rocks.json and rocks.bin: triangles of position, normal, uv and marks (R open, G worn edge, B tone); Godot axes.
"""
import bpy, json, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = Path(__file__).resolve().parents[2]; FROM = ROOT/'SourceAssets/Levels/Village/HarbourShoreRock'; WORK = Path('F:/PlatformerScratch/surf'); about = {}; blob = []
G = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
def waves(r, size, n=36): k = r.normal(size=(n, 3)); k *= (r.uniform(.6, 1.6, n)/size*3.1/np.linalg.norm(k, axis=1))[:, None]; f = r.uniform(0, 6.28, n); return lambda p: np.sin(p@k.T+f).sum(1)/np.sqrt(n/2)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)
def add(name, v, f): m = bpy.data.meshes.new(name); m.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; return o
def fewer(o, most):
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, most/max(1, sum(len(p.vertices)-2 for p in o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d'); o.data.calc_loop_triangles(); return np.array([v.co for v in o.data.vertices]), np.array([t.vertices for t in o.data.loop_triangles])
def sphere(n): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n, radius=1); o = bpy.context.object; d = np.array([v.co for v in o.data.vertices]); f = np.array([p.vertices for p in o.data.polygons]); bpy.data.objects.remove(o); return d, f
def normals(v, f): c = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, i], c) for i in range(3)]; return n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
def keep(name, v, n, uv, mark, f, solid=None):           # Blender's winding is turned for Godot.
    q = f[:, ::-1].ravel(); blob.append(np.concatenate([G(v)[q], G(n)[q], uv[q], mark[q]], -1).astype('f4')); about[name] = {'points': len(q), 'solid': G(solid[0])[solid[1][:, ::-1].ravel()].round(4).tolist() if solid else None}
def rock(name, half, sharp, cuts, chips, beds, rough, seed, most):
    fresh(); r = np.random.default_rng(seed); d, f = sphere(7); half = np.array(half)
    N = [np.array(a, float) for a in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; N = [a+r.normal(0, .16, 3)*(abs(a[2]) < .5 or .6) for a in N]+[r.normal(size=3) for _ in range(cuts)]; N = [a/np.linalg.norm(a) for a in N]; D = [abs(a)@half*(1. if i < 6 else r.uniform(.66, .86)) for i, a in enumerate(N)]
    def radius(N, D, p): q = np.maximum(d@np.array(N).T, 1e-6)/np.array(D); return (q**p).sum(1)**(-1/p)
    R = radius(N, D, sharp); v = d*R[:, None]
    for _ in range(chips):                               # Corners and edges broken off: a cut just inside the farthest point of some direction.
        a = r.normal(size=3); a /= np.linalg.norm(a); N.append(a); D.append((v@a).max()*r.uniform(.90, .975))
    R = radius(N, D, sharp*1.25); v = d*R[:, None]; w1, w2, w3, w4 = waves(r, .9), waves(r, .25), waves(r, .09), waves(r, .5)
    side = 1-np.abs(normals(v, f)[:, 2]); z = v[:, 2]/beds+.35*w1(v)+.12*w4(v) if beds else v[:, 2]*0; layer = np.floor(z); frac = z-layer; step = np.sin(layer*12.9898+seed)*43758.5; step = step-np.floor(step); out = 1+rough*(.045*w1(v)+.018*w2(v)+.007*w3(v))
    if beds: out = out-side*(.075*step+.05*np.exp(-(np.minimum(frac, 1-frac)/.07)**2))
    v = v*out[:, None]; n = normals(v, f); soft = v.copy(); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); count = np.bincount(e[:, 0], minlength=len(v))[:, None]
    for _ in range(14): s = np.zeros_like(v); np.add.at(s, e[:, 0], soft[e[:, 1]]); soft = s/count
    bulge = ((v-soft)*n).sum(1); edge = np.clip(bulge/.012, 0, 1); open_ = np.clip(1+bulge/.022, .25, 1)*np.clip(.72+.28*(v[:, 2]/half[2]+1), .6, 1)
    o = add(name, v, f); lv, lf = fewer(o, most); tree = BVHTree.FromPolygons([Vector(p) for p in v], f.tolist()); near = []
    for p in lv: i = tree.find_nearest(Vector(p))[2]; t = f[i]; near.append(t[np.argmin(np.linalg.norm(v[t]-p, axis=1))])
    near = np.array(near); nn = n[near]*.6+normals(lv, lf)*.4; nn /= np.linalg.norm(nn, axis=1)[:, None]; mark = np.stack([open_[near], edge[near], np.full(len(near), .5)], -1); hv, hf = fewer(add('hull', v, f), 90); keep(name, lv, nn, lv[:, :2]*0, mark, lf, (hv, hf)); print('ROCK', name, len(lf), 'size', np.ptp(lv, 0).round(2))
#    name      half sizes         edges cuts chips beds  rough seed triangles
for a in (('Broken0', (1.0, .72, .42), 26, 2, 16, .17, 1.0, 1, 1500), ('Broken1', (1.0, .62, .55), 26, 3, 18, .22, 1.0, 2, 1500), ('Broken2', (1.0, .80, .34), 26, 2, 14, .14, 1.0, 3, 1400), ('Broken3', (.95, .70, .62), 24, 4, 18, .25, 1.1, 4, 1500), ('Broken4', (1.0, .52, .44), 28, 3, 16, .19, 1.0, 5, 1400),
          ('Round0', (1.0, .86, .78), 4.6, 2, 2, 0, 1.0, 11, 1400), ('Round1', (1.0, .78, .70), 5.4, 3, 2, 0, 1.1, 12, 1400), ('Round2', (1.0, .90, .66), 4.2, 2, 2, 0, 1.0, 13, 1400)): rock(*a)
def read(file, first):
    fresh(); bpy.ops.import_scene.gltf(filepath=str(file)); o = next(o for o in bpy.context.scene.objects if o.type == 'MESH' and (o.name.startswith(first) if first else True)); M = np.array(o.matrix_world); me = o.data; me.calc_loop_triangles(); return o, me, M
def codex(name, file, first, solid):
    o, me, M = read(file, first); at = np.array([v.co for v in me.vertices])@M[:3, :3].T+M[:3, 3]; li = np.array([t.loops for t in me.loop_triangles]); vi = np.array([l.vertex_index for l in me.loops]); no = np.array([c.vector for c in me.corner_normals])@M[:3, :3].T; uv = np.array([d.uv for d in me.uv_layers[0].data]); uv = np.stack([uv[:, 0], 1-uv[:, 1]], -1); slot = np.array([t.material_index for t in me.loop_triangles]); names = [s.material.name if s.material else '' for s in o.material_slots]; paint = np.ones((len(vi), 3))
    if me.color_attributes: a = me.color_attributes[0]; c = np.array([d.color[:3] for d in a.data]); paint = c if a.domain == 'CORNER' else c[vi]
    hard = None
    if solid:
        v = at; f = np.array([t.vertices for t in me.loop_triangles]); key = np.unique(v.round(5), axis=0, return_inverse=True); w, back = key[0], key[1].ravel(); f = back[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; real = BVHTree.FromPolygons([Vector(p) for p in w], f.tolist()); lo, hi = w.min(0), w.max(0)
        for most in (700, 1000, 1400, 1900, 2600, 3500):
            hv, hf = fewer(add('h', w, f), most); t2 = BVHTree.FromPolygons([Vector(p) for p in hv], hf.tolist()); off = []
            for x in np.arange(lo[0], hi[0], .06):
                for y in np.arange(lo[1], hi[1], .06):
                    p = Vector((x, y, hi[2]+1)); a, b = real.ray_cast(p, Vector((0, 0, -1))), t2.ray_cast(p, Vector((0, 0, -1)))
                    if a[0] and b[0] and a[1].z > .6: off.append(abs(a[0].z-b[0].z))
            off = np.array(off)
            if np.percentile(off, 99.5) < .03: break
        hard = (hv, hf); print('SOLID', name, len(hf), 'top differs: 199 of 200 places within %.3f m, most %.3f m' % (np.percentile(off, 99.5), off.max()))
    for part in range(max(1, len(names))):
        q = li[slot == part]; label = name+('_fibres' if 'Fibres' in names[part] else ''); keep(label, at[vi], no, uv, paint, q, hard if not part else None); print('PIECE', label, len(q), 'size', np.ptp(at, 0).round(2))
for n in ('Skerry', 'Slip', 'Sound', 'Scree'): codex(n, FROM/f'{n}.glb', n+'_LOD0', True)
codex('Gull', FROM/'round2/Gull_LOD0.glb', '', True)
for n in ('Tuft2', 'Tuft3', 'Tear4', 'Bend'): codex(n, FROM/f'round2/{n}_LOD0.glb', '', False)
(WORK/'rocks.json').write_text(json.dumps(about)); np.concatenate(blob).tofile(WORK/'rocks.bin')
