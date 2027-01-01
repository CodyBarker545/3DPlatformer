"""Step 2 of the harbour land study. Builds the layers in Blender from the shapes of step 1, and takes the review pictures.

    D:/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P Tools/art/harbour_land_v2_blender.py -- [save] [views=bay,high] [paint]

Each layer is a collection of its own, so that an edit to one cannot harm another. "save" writes HarbourLand_v2.blend; keep hand
edits under another name and hand that file to harbour_land_v2_export.py. Without "save" it only takes pictures, in a minute.
"""
import sys, json, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, str(Path(__file__).parent))
import harbour_land_v2 as land
from harbour_land_v2 import WORK, ROOT, X0, X1, Y0, Y1, CHUNK, CELL

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
only = next((a[6:].split(',') for a in args if a.startswith('views=')), None)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.name = 'Harbour land v2'
def layer(name, parent=None):
    c = bpy.data.collections.new(name); (parent or scene.collection).children.link(c); return c
GROUND, FAR, WATER, CLIFFS, CAPS, PROTO, LOOSE, PLANTS, HOUSES, VIEWS = [layer(n) for n in (
    '01 Terrain', '02 Terrain, lighter for far away', '03 Water', '04 Cliff rocks', '05 Turf caps', '06 Prototypes', '07 Loose rock', '08 Plants', '09 Houses', '10 Views and light')]

def paint(name, color, attribute=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value = .9; bs.inputs['Base Color'].default_value = (*color, 1)
    m.diffuse_color = (*color, 1)
    return m
GREY, GREYTURF, SEA = paint('Grey rock', (.42, .41, .40)), paint('Grey turf', (.50, .51, .47)), paint('Sea', (.05, .24, .33))

def mesh(name, verts, faces, where, mat, normals=None, color=None, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(verts).tolist(), [], np.asarray(faces).tolist()); m.materials.append(mat)
    m.polygons.foreach_set('use_smooth', np.full(len(m.polygons), smooth))
    if color is not None: m.color_attributes.new('Paint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.asarray(color, 'f').ravel())
    m.update()
    if normals is not None: m.normals_split_custom_set_from_vertices(np.asarray(normals).tolist())
    o = bpy.data.objects.new(name, m); where.objects.link(o); return o

def thin(verts, quads, triangles, voxel): # One reduction over the whole rock: flat planes need few triangles, edges keep theirs.
    o = mesh('tmp', verts, quads, CLIFFS, GREY)
    r = o.modifiers.new('closed', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel   # A clean closed skin first. Without it the reduction crumples narrow cracks.
    count = len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    d = o.modifiers.new('thin', 'DECIMATE'); d.ratio = min(1, triangles/(2*count)); d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(e.vertices)*3, 'f'); e.vertices.foreach_get('co', v); e.calc_loop_triangles()
    f = np.empty(len(e.loop_triangles)*3, 'i'); e.loop_triangles.foreach_get('vertices', f)
    bpy.data.objects.remove(o); return v.reshape(-1, 3).astype(float), f.reshape(-1, 3)

# -------------------------------------------------------------- terrain
stored = np.load(WORK/'land.npz'); z = stored['z']; land.use_land(z); ny, nx = z.shape
cell = (X1-X0)/(nx-1); n_ = int(round(CHUNK/cell)); xs, ys = X0+np.arange(nx)*cell, Y0+np.arange(ny)*cell
gy, gx = np.gradient(z, cell); slope = np.degrees(np.arctan(np.hypot(gx, gy))); bend = np.hypot(*np.gradient(gx, cell))+np.hypot(*np.gradient(gy, cell))
def crisp(v, f, limit=34):                 # A corner's direction: the mean of the faces there that turn less than the limit. Planes stay flat, breaks stay sharp.
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); big = np.linalg.norm(n, axis=1); n /= np.maximum(big, 1e-9)[:, None]
    face = np.repeat(np.arange(len(f)), 3); order = np.argsort(f.ravel(), kind='stable'); vert = f.ravel()[order]; face = face[order]
    first = np.searchsorted(vert, np.arange(len(v))); count = np.diff(np.append(first, len(vert))); out = np.zeros((len(f)*3, 3))
    for k in range(count.max()):
        ok = k < count[f.ravel()]; other = face[np.minimum(first[f.ravel()]+k, len(face)-1)]; mine = np.repeat(np.arange(len(f)), 3)
        w = big[other]*(ok & ((n[mine]*n[other]).sum(1) > np.cos(np.radians(limit)))); out += w[:, None]*n[other]
    return out/np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]
skins = np.load(WORK/'skins.npz') if land.SHAPED else None
def skin(i, j):                            # One tile of the ground as the skin of a solid, so that steps in a bank have clean edges.
    if not land.SHAPED:
        a, b = np.arange(j*n_, j*n_+n_+1), np.arange(i*n_, i*n_+n_+1); w = len(b); g = np.meshgrid(a, b, indexing='ij'); k = (np.arange(w-1)[:, None]*w+np.arange(w-1)).ravel()
        return np.stack([xs[g[1]], ys[g[0]], z[g[0], g[1]]], -1).reshape(-1, 3), np.stack([k, k+1, k+w+1, k+w], -1)
    return skins[f'{i}_{j}|v'].astype(float), skins[f'{i}_{j}|q']
def tile(i, j):                            # The fine squares, thinned where the ground is plain. Brinks keep their corners, and the rim keeps every second point.
    v, quads = skin(i, j); cut = (slice(j*n_, j*n_+n_+1), slice(i*n_, i*n_+n_+1)); busy = (bend[cut] > .35) & (z[cut] > -1.5); target = np.clip(500+busy.sum()*cell**2*26, 500, 6400)
    o = mesh('tmp', v, quads, GROUND, GREYTURF); sides = np.sort(np.concatenate([quads[:, [0, 1]], quads[:, [1, 2]], quads[:, [2, 3]], quads[:, [3, 0]]]), 1); u, c = np.unique(sides, axis=0, return_counts=True)
    rim = np.zeros(len(v), bool); rim[u[c == 1].ravel()] = True; q = o.vertex_groups.new(name='free'); q.add(np.nonzero(~rim)[0].tolist(), 1., 'REPLACE'); q.add(np.nonzero(rim)[0].tolist(), .0, 'REPLACE')
    d = o.modifiers.new('thin', 'DECIMATE'); d.vertex_group = 'free'; d.vertex_group_factor = 60; d.use_collapse_triangulate = True; all_ = 2*len(quads)
    for part in (1, .3, .1):
        d.ratio = target*part/all_; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
        p = np.empty(len(e.vertices)*3, 'f'); e.vertices.foreach_get('co', p); p = p.reshape(-1, 3).astype(float); f = np.empty(len(e.loop_triangles)*3, 'i'); e.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3)
        nrm = crisp(p, f, 24); edges = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = np.sort(edges, 1); _, first, count = np.unique(key, axis=0, return_index=True, return_counts=True); ring = edges[first[count == 1]]
        s0 = len(p); low = p[ring.ravel()]-[0, 0, .3 if part == 1 else .8]; r = np.arange(len(ring))*2+s0; top_n = np.zeros((len(p), 3)); np.add.at(top_n, f.ravel(), nrm); top_n /= np.maximum(np.linalg.norm(top_n, axis=1), 1e-9)[:, None]
        skirt = np.concatenate([np.stack([ring[:, 1], ring[:, 0], r], -1), np.stack([ring[:, 1], r, r+1], -1)]); sn = np.concatenate([np.stack([top_n[ring[:, 1]], top_n[ring[:, 0]], top_n[ring[:, 0]]], 1), np.stack([top_n[ring[:, 1]], top_n[ring[:, 0]], top_n[ring[:, 1]]], 1)]).reshape(-1, 3)
        yield np.concatenate([p, low]), np.concatenate([f, skirt]), np.concatenate([nrm, sn])
    bpy.data.objects.remove(o)
cols, rows = (X1-X0)//CHUNK, (Y1-Y0)//CHUNK
for i in range(cols):
    for j in range(rows):
        if z[j*n_:j*n_+n_+1, i*n_:i*n_+n_+1].max() < -1.5: continue
        for (v, f, n), end, where in zip(tile(i, j), ('', '_far1', '_far2'), (GROUND, FAR, FAR)):
            mesh(f'Ground_{i}_{j}{end}', v, f, where, GREYTURF).data.normals_split_custom_set(n.tolist())
mesh('Sea', [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [(0, 1, 2, 3)], WATER, SEA)

# -------------------------------------------------------------- rocks and turf caps
raw = np.load(WORK/'rocks.npz'); names = [k[:-2] for k in raw.files if k.endswith('|v')]
solids = {('Rock_'+(s.name or f'{s.index:02d}')): s for s in land.SOLIDS}; kits = {'Kit_'+s.name: s for s in land.KITS}
turfs = {'Turf_'+(s.name or f'{s.index:02d}'): land.Turf(s) for s in land.SOLIDS if s.cap}
everything = {**solids, **turfs}
def area(v, q): a, b, c, d = (v[q[:, k]] for k in range(4)); return .5*np.linalg.norm(np.cross(c-a, d-b), axis=1).sum()
lows = {}                                 # The low rocks of one 24 m square become one mesh: fewer things to draw.
for name in names:
    f = everything.get(name) or kits[name]; v, q = raw[name+'|v'], raw[name+'|q']
    size = area(v, q); kit = name in kits; cap = name in turfs
    v, tri = thin(v, q, int(np.clip(size*11+220, 320, 1000) if getattr(f, 'low', False) else np.clip(size*7+900, 1500, 7000) if not cap else np.clip(size*14, 500, 2200)) if not kit else 420, .085 if getattr(f, 'low', False) else .17 if not kit and not cap else .12 if cap else .07)
    if not kit:                           # Nothing is kept that is buried in the ground.
        tri = tri[~(v[:, 2] < land.land(v[:, 0], v[:, 1])-.7)[tri].all(1)]; used = np.unique(tri); new = np.zeros(len(v), int); new[used] = np.arange(len(used)); v, tri = v[used], new[tri]
    if not len(tri): print('wholly buried, left out:', name); continue
    if cap and f.under.level: near_top = np.abs(v[:, 2]-f.under.top) < .13; v[near_top, 2] = f.under.top   # He lands here: exactly level.
    if getattr(f, 'low', False) and f.level: 
        c_, s_ = np.cos(np.radians(f.turn)), np.sin(np.radians(f.turn)); a_, b_ = v[:, 0]-f.x, v[:, 1]-f.y; inner = np.hypot((a_*c_+b_*s_)/f.w, (b_*c_-a_*s_)/f.d) < .78
        near_top = (np.abs(v[:, 2]-f.top) < .1) | inner & (v[:, 2] > f.top-.5); v[near_top, 2] = f.top   # He lands here: exactly level.
    n = land.normal_of(f, v, .07 if not kit else .04)
    near = [f] if kit else [g for g in everything.values() if np.all(g.lo < f.hi+4) and np.all(g.hi > f.lo-4)]
    shade = land.shade_at(v, n, near, not kit); reach = .4 if not kit else .15
    wear = np.clip(1+f(*(v-n*reach).T)/reach, 0, 1)
    bed = land.bedding(*v.T)+getattr(f, 'shift', 0); k = np.clip(np.searchsorted(land.BEDS, bed)-1, 0, len(land.HARD)-1)
    color = np.stack([shade, wear, np.where(land.HARD[k], .35+.65*land.rnd(k, 5), .1), np.full(len(v), float(cap))], -1)
    if getattr(f, 'low', False): lows.setdefault((int((f.x-X0)//CHUNK), int((f.y-Y0)//CHUNK)), []).append((v, tri, color, crisp(v, tri))); continue
    mesh(name, v, tri, PROTO if kit else CAPS if cap else CLIFFS, GREYTURF if cap else GREY, None, color).data.normals_split_custom_set(crisp(v, tri, 34 if not cap else 50).tolist())
for (i, j), parts in lows.items():
    base = np.cumsum([0]+[len(p[0]) for p in parts]); v, c, n = (np.concatenate([p[k] for p in parts]) for k in (0, 2, 3)); t = np.concatenate([p[1]+b for p, b in zip(parts, base)])
    mesh(f'Low_{i}_{j}', v, t, CLIFFS, GREY, None, c).data.normals_split_custom_set(n.tolist())
if (WORK/'walls.json').exists() and land.SHAPED:            # Three squared stones with knocked-off corners. Walls and cobbles are built from them.
    for k in (1, 2, 3):
        r = np.random.default_rng(300+k); v, t = [], []
        corners = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]); hull = np.concatenate([co*(np.array([.5, .5, .5])-np.eye(3)[a]*0-(1-np.eye(3)[a])*r.uniform(.07, .17)) for co in corners for a in range(3)]).reshape(-1, 3)+r.normal(0, .012, (24, 3))
        import bmesh
        bm = bmesh.new(); [bm.verts.new(p) for p in hull]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); bm.verts.index_update(); bm.normal_update()
        v = np.array([p.co for p in bm.verts]); t = np.array([[q.index for q in f.verts] for f in bm.faces]); bm.free()
        edge = np.sort(np.abs(v), 1)[:, 1]; c = np.stack([np.where(v[:, 2] < -.3, .7, .95), np.full(len(v), .55), np.full(len(v), .3+.25*k), np.zeros(len(v))], -1)
        mesh(f'Wall_Stone{k}', v, t, PROTO, GREY, None, c).data.normals_split_custom_set(crisp(v, t, 20).tolist())
print('layers %.0f s' % (time.time()-t0), {c.name: (len(c.objects), sum(len(o.data.polygons) for o in c.objects if o.type == 'MESH')) for c in scene.collection.children})

# -------------------------------------------------------------- placed things, from harbour_land_v2_scatter.py
place = json.loads((WORK/'placed.json').read_text()) if (WORK/'placed.json').exists() else {}
for kind, spots in place.items():
    proto = bpy.data.objects.get(kind)
    if proto is None:
        path = ROOT/'Game/Assets/Props/VillageArt'/(kind+'.glb')
        if not path.exists(): continue
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(path)); new = [o for o in bpy.data.objects if o not in before]
        proto = next(o for o in new if o.type == 'MESH'); proto.name = kind
        for o in new:
            for c in list(o.users_collection): c.objects.unlink(o)
        PROTO.objects.link(proto)
    where = LOOSE if kind.startswith(('Kit_', 'Wall_')) else PLANTS
    if where is PLANTS and 'paint' not in args and 'save' not in args: continue
    for k, m in enumerate(spots):
        o = bpy.data.objects.new(f'{kind}_{k:04d}', proto.data); o.matrix_world = Matrix(np.array(m).reshape(4, 4).tolist()); where.objects.link(o)

SINK = {'TealLong': 4.8}              # Made for a steep bank: its storey-high bare footing goes under the ground, its doorstep on it.
for name, a, b, h, w, l in land.PADS:
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ROOT/f'Game/Assets/Props/VillageHouses/{name}.glb')); new = [o for o in bpy.data.objects if o not in before]
    body = [o for o in new if o.type == 'MESH' and 'Solid' not in o.name]; bpy.context.view_layer.update()
    pts = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in body]); lo, hi = pts.min(0), pts.max(0)
    print('HOUSE', name, 'size', (hi-lo).round(2), 'foot', lo.round(2), [o.name for o in body])
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        HOUSES.objects.link(o)
        if o.parent is None: o.matrix_world = Matrix.Translation((a-(lo[0]+hi[0])/2, b-(lo[1]+hi[1])/2, h-.35-SINK.get(name, 0)-lo[2])) @ o.matrix_world
frog = mesh('Frog, 1.5 m', [(sx*.3, sy*.3, sz) for sz in (0, 1.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], VIEWS, paint('Frog', (.9, .25, .05)), smooth=False)
frog.location = (-20.5, 50, 12.5)

# -------------------------------------------------------------- pictures
def aim(name, data, at, look):
    o = bpy.data.objects.new(name, data); VIEWS.objects.link(o); o.location = at; o.rotation_euler = (Vector(look)-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 3.6; sun.angle = .02; sun.color = (1, .9, .76); aim('Sun', sun, (78.7, -41.8, 45.4), (0, 0, 0))
scene.world = bpy.data.worlds.new('Sky'); scene.world.use_nodes = True
bg = next(n for n in scene.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.5, .66, .95, 1); bg.inputs[1].default_value = .55
SHOTS = {'top': ((0, 47.9, 300), (0, 48, 0), 0), 'bay': ((29, -84, 30), (-7, 24, 14), 35), 'high': ((62, -67, 81), (-4, 30, 9), 38),
 'lane': ((-14, 18, 9.5), (-20, 52, 17), 24), 'corner': ((-4, 33, 17), (-26, 54, 20), 24), 'west': ((-52, 22, 13), (-54, 52, 21), 24),
 'crown': ((-17, 70, 32.5), (-10, 20, 12), 22), 'saddle': ((-12, 53, 15.5), (16, 58, 21), 20), 'back': ((-30, 150, 70), (-5, 70, 15), 32), 'foot': ((-24, 41, 12.6), (-33, 53, 17), 22)}
for name, (at, look, lens) in SHOTS.items():
    d = bpy.data.cameras.new(name); d.clip_end = 2000
    if lens: d.lens = lens
    else: d.type = 'ORTHO'; d.ortho_scale = 175
    o = aim(name, d, at, look)
    if name == 'top': o.rotation_euler = (0, 0, 0)
scene.camera = bpy.data.objects['bay']
if 'save' in args:
    PROTO.hide_render = True; scene.view_layers[0].layer_collection.children[PROTO.name].exclude = True; scene.view_layers[0].layer_collection.children[FAR.name].exclude = True
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'SourceAssets/Levels/Village/HarbourLand_v2.blend'), compress=True)
for c in (FAR, PROTO): scene.view_layers[0].layer_collection.children[c.name].exclude = True
scene.render.engine = 'CYCLES'; scene.cycles.samples = 10; scene.cycles.max_bounces = 2; scene.cycles.use_denoising = True
try:
    pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'OPTIX'; pref.get_devices()
    for d in pref.devices: d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception as e: print('no GPU:', e)
scene.render.resolution_x, scene.render.resolution_y = 1120, 630; scene.view_settings.view_transform = 'Standard'
for name in SHOTS:
    if only and name not in only: continue
    scene.camera = bpy.data.objects[name]; scene.render.filepath = str(WORK/f'v_{name}.png'); bpy.ops.render.render(write_still=True)
print('all %.0f s' % (time.time()-t0))
