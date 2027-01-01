"""Cuts closed rock sections out of the front of the Iron Cove cliff and bakes the sculpt onto light game meshes. Step 2 of the harbour's west cliff, version 3.

    D:/Blender/blender.exe -b SourceAssets/Levels/Village/IronCoveFractures.blend --python-exit-code 1 -P Tools/art/harbour_cliff_cut.py -- Shoulder Tall [size=2048] [tris=26000]

IronCoveFractures.blend is only read, never saved. Each section is cut along the sculpt's own cracks. Its sides, which Iron Cove does not have, are built here
with the front's own beds and the same tilt. Work files go to F:/PlatformerScratch/cliff: one .npz a section, holding three weights of mesh and the baked pictures.
Normals are baked in the section's own space, so every weight can use the same picture. The material's fine cracks are not baked: at this size they blur to speckle. The game lays the same crack picture on live, along the beds.
"""
import sys, time
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
WORK = Path('F:/PlatformerScratch/cliff'); DIP = .245
CRACK = [(-5, 2.5), (-1, 2.4), (2, 2.25), (4, 1.9), (5.3, 1.2), (7, .6), (9, .2), (11, 0), (13, 0), (15, -.4), (18, -1), (23, -1.6)]   # Height and x of the crack that runs up the middle.
# Left edge and right edge (height, x), foot, top. The face looks to -y.
SECTIONS = {'Shoulder': ([(-5, -9.6), (2, -9.0), (7, -8.3), (12, -7.6), (20, -6.5)], CRACK, -3.0, 17.0),
            'Tall': (CRACK, [(-5, 10.0), (3, 9.5), (8, 9.3), (12, 8.9), (17, 8.3), (23, 7.0)], -3.0, 21.0)}
STONES = ('Coastal ledges', 'Scree and flakes', 'Bank | outcrops', 'Ironstone | fractured shelf edges')
args = sys.argv[sys.argv.index('--')+1:]; names = [a for a in args if '=' not in a]; opt = dict(a.split('=') for a in args if '=' in a); size, tris = int(opt.get('size', 2048)), int(opt.get('tris', 42000))
s = bpy.data.scenes['Iron coast']; bpy.context.window.scene = s; t0 = time.time(); dg = bpy.context.evaluated_depsgraph_get(); BACK = 11.0
said = lambda *a: print(*a, '%.0f s' % (time.time()-t0), flush=True)
def only(*objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]
def put(name, m): o = bpy.data.objects.new(name, m); s.collection.objects.link(o); return o
def applied(o, kind, **values):
    d = o.modifiers.new('m', kind); [setattr(d, k, v) for k, v in values.items()]; only(o); bpy.ops.object.modifier_apply(modifier='m'); return o
def points(m, what='vertices', key='co', n=3): a = np.empty(len(getattr(m, what))*n, 'f'); getattr(m, what).foreach_get(key, a); return a.reshape(-1, n)
at = lambda line, z: np.interp(z, [p[0] for p in line], [p[1] for p in line])

def solid_front():
    """The sculpt's open sheet as a closed solid: its edge is carried straight back, and the whole is skinned again at 3.6 cm."""
    m = bpy.data.meshes.new_from_object(s.objects['WestCut'].evaluated_get(dg)); bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.dissolve_degenerate(bm, dist=.0005, edges=bm.edges[:])
    out = [f for f in bm.faces if (c := f.calc_center_median()).x < -12 or c.x > 12.5 or c.z > 24 or c.z < -3.4]; bmesh.ops.delete(bm, geom=out, context='FACES')
    edge = [e for e in bm.edges if e.is_boundary]; got = bmesh.ops.extrude_edge_only(bm, edges=edge)['geom']
    for v in got:
        if isinstance(v, bmesh.types.BMVert): v.co.y = 30
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(m); bm.free(); o = put('solid', m)
    applied(o, 'REMESH', mode='VOXEL', voxel_size=.036, adaptivity=0); return o

def bed_profile(tree):
    """How far each bed of the front stands out or lies back, by its height in the pile. The built sides use the same numbers, so the beds run round the corner."""
    h = np.arange(-8, 24, .04); xs = np.arange(-4, 8.1, .5); r = np.full((len(xs), len(h)), np.nan)
    for i, x in enumerate(xs):
        for j, a in enumerate(h):
            hit = tree.ray_cast(Vector((x, -40, a+DIP*x)), Vector((0, 1, 0)))
            if hit[0] is not None: r[i, j] = hit[0].y
    wide = np.ones(41)/41; smooth = np.array([np.convolve(np.pad(np.nan_to_num(q, nan=np.nanmean(q)), 20, 'edge'), wide, 'valid') for q in r]); q = np.nanmean(np.where(np.isnan(r), 0, r-smooth), 0)
    return h, np.clip(q/np.std(q), -2.4, 2.4)
def hash2(a, b, k): n = np.sin(a*127.1+b*311.7+k*74.7)*43758.5453; return n-np.floor(n)
def side(line, z, y, sign, h_pile, pile, seed, inner):
    """One built side: x for each height and depth. Broad flat faces between a few cracks, beds that step in and out, its front corner broken away."""
    x = at(line, z); h = z-DIP*x; rng = np.random.default_rng(seed); out = np.zeros_like(x)
    beds = [-9.0]
    while beds[-1] < 25: beds.append(beds[-1]+float(rng.choice((.22, .5, 1.1, 2.4, 4.4), p=(.26, .2, .18, .18, .18))))
    b = np.searchsorted(beds, h+.10*np.sin(y*.9+seed)); b2 = b//3; shift = hash2(b, 0, seed)*5.1; wide = 1.3+5.2*hash2(b, 1, seed)**2; u = (y+shift)/wide; c = np.floor(u); f = u-c    # Blocks: each bed is cracked in its own places.
    turn = (hash2(b//2, c, seed+5)-.5)*.46; gone = np.floor(y/2.9+hash2(b2, 21, seed)*3); out -= 1.15*(hash2(b2, gone, seed+13) > .78)*np.clip(np.minimum(y/2.9+hash2(b2, 21, seed)*3-gone, 1-(y/2.9+hash2(b2, 21, seed)*3-gone))*9, 0, 1)      # Great blocks that fell out.
    out += (hash2(b, c, seed)-.5)*.8+turn*(f-.5)*wide; low = np.minimum(f, 1-f)*wide; out -= .16*np.exp(-(low/.07)**2)*(hash2(b, c, seed+2) > .35)
    lo, hi = np.take(beds, b-1), np.take(beds, np.minimum(b, len(beds)-1)); out -= .13*np.exp(-((h-lo)/.06)**2)*(hash2(b, c, seed+7) > .3); out += (hash2(b, 3, seed)-.55)*.34*np.minimum((hi-lo)/.9, 1)
    out += np.interp(h, h_pile, pile)*.06
    front = -7.4+.28*np.maximum(z, 0); near = np.maximum(y-front, -2); out -= (.75+.8*hash2(b//3, 9, seed))*np.exp(-np.maximum(near, 0)/.75)*(np.clip((z-10)/3, 0, 1) if inner else 1)      # An inner side keeps its sharp edge low down: it is one wall of the cleft.
    if inner: out -= .55*hash2(b//2, 4, seed)*np.clip(near/1.2, 0, 1)
    out -= .10*np.maximum(-near, 0)
    out += .035*np.sin(3.1*y+5*hash2(b, 2, seed))*np.sin(4.3*z+1.7*y); return x+sign*(out-.02*np.maximum(z, 0))
def blank(left, right, foot, top, pile):
    """A closed block with the two built sides. The sculpt is cut to its shape."""
    y = np.arange(-22, BACK+.01, .05); z = np.arange(foot, top+.01, .05); Y, Z = np.meshgrid(y, z); n, m = Y.shape; verts = []; faces = []
    for k, (line, sign) in enumerate(((left, -1), (right, 1))): verts.append(np.stack((side(line, Z, Y, sign, *pile, 11+k*6, line is CRACK), Y, Z), -1).reshape(-1, 3))
    i = np.arange(n*m).reshape(n, m); q = lambda a, b, c, d: np.stack((a, b, c, d), -1).reshape(-1, 4); o = n*m
    faces += [q(i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]), q(i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])+o]
    for a, flip in ((i[0], 0), (i[-1], 1), (i[:, 0], 1), (i[:, -1], 0)): faces.append(q(a[:-1], a[1:], a[1:]+o, a[:-1]+o) if not flip else q(a[:-1], a[:-1]+o, a[1:]+o, a[1:]))
    me = bpy.data.meshes.new('blank'); me.from_pydata(np.concatenate(verts).tolist(), [], np.concatenate(faces).tolist()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); return put('blank', me)
def within(solid, p):
    n = 0
    while n < 40 and (q := solid.ray_cast(p, Vector((.03, 1, .02)))[0]) is not None: p = q+Vector((.00003, .001, .00002)); n += 1
    return n % 2 == 1
def cut_stones(left, right, foot, top, solid):
    """The larger loose slabs of the sculpt that lie on the section, whole. Small chips are left out: they turn to shards in a light mesh, and the harbour has its own stones."""
    whole = []
    for k in STONES:
        m = bpy.data.meshes.new_from_object(s.objects[k].evaluated_get(dg)); m.transform(s.objects[k].matrix_world); co = points(m); e = np.empty(len(m.edges)*2, 'i'); m.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); part = np.arange(len(co))
        while True:       # Which corners hang together.
            low = np.minimum(part[e[:, 0]], part[e[:, 1]]); new = part.copy(); np.minimum.at(new, e[:, 0], low); np.minimum.at(new, e[:, 1], low); new = new[new]
            if (new == part).all(): break
            part = new
        ids, back = np.unique(part, return_inverse=True); n = np.bincount(back); mid = np.stack([np.bincount(back, co[:, a])/n for a in range(3)], 1)
        good = (mid[:, 0] > at(left, mid[:, 2])+.35) & (mid[:, 0] < at(right, mid[:, 2])-.35) & (mid[:, 2] > foot+.3) & (mid[:, 2] < top-.5)
        lo = np.full((len(n), 3), 1e9); hi = -lo; np.minimum.at(lo, back, co); np.maximum.at(hi, back, co); good &= np.sort(hi-lo, 1)[:, 1] > .55
        for i in np.nonzero(good)[0]:        # It has to sit in the rock: nearly half of its corners inside, or it would float.
            p = co[back == i]; p = p[::max(1, len(p)//24)]; inside = [within(solid, Vector(c)) for c in p]; good[i] = np.mean(inside) > .3
        if not good.any(): continue
        bm = bmesh.new(); bm.from_mesh(m); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~good[back])[0]], context='VERTS'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(m); bm.free(); whole.append(put(k+' part', m))
    return whole
def through(mat, pick):                 # Shows one socket of a material as plain light, for baking.
    nt = mat.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.get('bake') or nt.nodes.new('ShaderNodeEmission'); e.name = 'bake'; got = pick(nt)
    if isinstance(got, bpy.types.NodeSocket): nt.links.new(got, e.inputs['Color'])
    else: e.inputs['Color'].default_value = got
    nt.links.new(e.outputs[0], out.inputs['Surface'])
def own_look(mat): nt = mat.node_tree; [nt.links.remove(l) for n in nt.nodes if n.type == 'BSDF_PRINCIPLED' for l in list(n.inputs['Normal'].links)]; nt.links.new(next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
def base(nt): b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']; return b.links[0].from_socket if b.links else tuple(b.default_value)
def turf(nt):
    a = nt.nodes.get('turf') or nt.nodes.new('ShaderNodeVertexColor'); a.name = 'turf'; a.layer_name = 'Cavity'; q = nt.nodes.get('turfs') or nt.nodes.new('ShaderNodeSeparateColor'); q.name = 'turfs'; nt.links.new(a.outputs[0], q.inputs[0]); return q.outputs[2]
def arrays(o):
    m = o.data; m.calc_loop_triangles(); l = np.empty(len(m.loop_triangles)*3, 'i'); m.loop_triangles.foreach_get('loops', l); v = np.empty(len(m.loops), 'i'); m.loops.foreach_get('vertex_index', v)
    uv = np.empty(len(m.loops)*2, 'f'); m.uv_layers[0].data.foreach_get('uv', uv); return points(m)[v[l]], points(m, 'corner_normals', 'vector')[l], uv.reshape(-1, 2)[l]

s.render.engine = 'CYCLES'; s.cycles.use_denoising = False
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.get_devices(); [setattr(d, 'use', d.type == 'CUDA') for d in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no graphics card', e)
from mathutils.bvhtree import BVHTree
front = solid_front(); said('closed solid', len(front.data.polygons)); tree = BVHTree.FromObject(front, dg := bpy.context.evaluated_depsgraph_get()); pile = bed_profile(tree); said('beds read')
src = s.objects['WestCut'].data; sp = points(bpy.data.meshes.new_from_object(s.objects['WestCut'].evaluated_get(dg))); kd = KDTree(len(sp)); [kd.insert(p, i) for i, p in enumerate(sp)]; kd.balance(); paint = {k: points(src.color_attributes[k], 'data', 'color', 4) for k in ('Cavity', 'Paint')}
rockmat = s.objects['WestCut'].active_material
def buried(name, c, no):      # The side that lies against the neighbour. Drawing it would only waste the picture.
    return name == 'Shoulder' and no.x > .5 and c.x > at(CRACK, c.z)-1.1 and c.y > -6 or name == 'Tall' and no.x < -.5 and c.x < at(CRACK, c.z)+1.1 and c.y > -1 and c.z < 15
for name in names:
    left, right, foot, top = SECTIONS[name]; high = front.copy(); high.data = front.data.copy(); s.collection.objects.link(high); b = blank(left, right, foot, top, pile)
    applied(high, 'BOOLEAN', operation='INTERSECT', solver='MANIFOLD', object=b); said(name, 'cut', len(high.data.polygons)); assert len(high.data.polygons) > 50000
    co = points(high.data); near = [kd.find(p) for p in co]; idx = np.array([n[1] for n in near]); far = np.array([n[2] for n in near]); built = np.clip((far-.06)/.10, 0, 1)[:, None]
    for k, a in paint.items():
        c = a[idx].copy()
        if k == 'Cavity': usual = np.array((np.median(a[:, 0]), np.median(a[:, 1]), 0, 1)); c = c*(1-built)+usual*built
        else: bare = a[(paint['Cavity'][:, 2] < .1)]; c = c*(1-built)+np.median(bare, 0)*built
        col = high.data.color_attributes.new(k, 'FLOAT_COLOR', 'POINT'); col.data.foreach_set('color', c.astype('f').ravel())
    high.data.materials.clear(); high.data.materials.append(rockmat); high.data.polygons.foreach_set('use_smooth', np.ones(len(high.data.polygons), bool)); bpy.data.objects.remove(b)
    hard = BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())      # Only where it lies on the solid: elsewhere it would hang in front and shade it.
    skin = bpy.data.meshes.new_from_object(s.objects['WestCut'].evaluated_get(dg)); bm = bmesh.new(); bm.from_mesh(skin)        # The sculpt's own surface lies over the solid for the bake: the solid's new skin rounds the chips.
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (at(left, (c := f.calc_center_median()).z)+.25 < c.x < at(right, c.z)-.25 and foot < c.z < top and hard.find_nearest(c, .06)[0] is not None)], context='FACES'); bm.to_mesh(skin); bm.free(); skin = put('skin', skin)
    stones = cut_stones(left, right, foot, top, BVHTree.FromObject(high, bpy.context.evaluated_depsgraph_get())); said('loose slabs', sum(len(o.data.polygons) for o in stones))
    low = high.copy(); low.data = high.data.copy(); s.collection.objects.link(low); n = points(high.data, 'vertex_normals', 'vector'); high.data.vertices.foreach_set('co', (co-n*.03*(1-built)).astype('f').ravel()); high.data.update(); loose = stones; stones = stones+[skin]
    bm = bmesh.new(); bm.from_mesh(low.data)      # What lies inside the hill is not drawn.
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (c := f.calc_center_median()).y > BACK-.1 or c.z < foot+.05 or c.y > 8+.3*max(c.z-9, 0) or buried(name, c, f.normal)], context='FACES'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(low.data); bm.free()
    some = [o.copy() for o in loose]
    for o in some: o.data = o.data.copy(); s.collection.objects.link(o)
    count = sum(len(o.data.polygons) for o in some); share = min(1, tris*.2/max(count, 1))
    for o in some:
        if share < 1: applied(o, 'DECIMATE', ratio=share)
    applied(low, 'DECIMATE', ratio=(tris-count*share)/len(low.data.polygons), use_collapse_triangulate=True); only(*some, low); bpy.ops.object.join(); low = bpy.context.object
    for c in list(low.data.color_attributes): low.data.color_attributes.remove(c)
    low.data.polygons.foreach_set('use_smooth', np.ones(len(low.data.polygons), bool)); only(low); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.3, island_margin=.0015, area_weight=.4); bpy.ops.uv.pack_islands(margin=.0016, rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new('bake '+name); mat.use_nodes = True; low.data.materials.clear(); low.data.materials.append(mat); low.data.polygons.foreach_set('material_index', np.zeros(len(low.data.polygons), 'i')); img = mat.node_tree.nodes.new('ShaderNodeTexImage'); mat.node_tree.nodes.active = img; said('light mesh', len(low.data.polygons))
    for o in s.objects: o.hide_render = o not in [high, low]+stones
    mats = {m for o in [high]+stones for m in o.data.materials if m}; data = {}; 
    def bake(kind, key, px, samples, **more):
        im = bpy.data.images.new(name+key, px, px, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; img.image = im; s.cycles.samples = samples; only(high, *stones, low); k = s.render.bake
        k.use_selected_to_active = True; k.cage_extrusion = .3; k.max_ray_distance = .9; k.margin = 10; bpy.ops.object.bake(type=kind, use_clear=True, **more); a = np.empty(px*px*4, 'f'); im.pixels.foreach_get(a); data['pic_'+key] = a.reshape(px, px, 4)[::-1, :, :3].copy(); said('  baked', key)
    [own_look(m) for m in mats]; bake('NORMAL', 'normal', size, 4, normal_space='OBJECT'); s.world.light_settings.distance = 2.4; bake('AO', 'shade', size//2, 256)
    [through(m, turf) for m in mats]; bake('EMIT', 'turf', size//2, 2); [through(m, base) for m in mats]; bake('EMIT', 'color', size, 4); [own_look(m) for m in mats]
    for k, ratio in enumerate((1, .4, .12)):  # Three weights of the same skin.
        o = low.copy(); o.data = low.data.copy(); s.collection.objects.link(o)
        if ratio < 1: applied(o, 'DECIMATE', ratio=ratio)
        data[f'v{k}'], data[f'n{k}'], data[f'u{k}'] = arrays(o); bpy.data.objects.remove(o)
    np.savez(WORK/f'{name}.npz', **data); said('SECTION', name, [len(data[f'v{k}'])//3 for k in range(3)])
    for o in [high, low]+stones: bpy.data.objects.remove(o)
