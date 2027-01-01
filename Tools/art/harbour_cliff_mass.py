"""The harbour's west cliff, version 3: the big grey wedges. They are the plan; rock sections are laid over them later.

    D:/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P Tools/art/harbour_cliff_mass.py -- start     Makes the wedge file once. Stops if it exists.
    D:/Blender/blender.exe -b SourceAssets/Levels/Village/HarbourCliff_v03.blend --python-exit-code 1 -P Tools/art/harbour_cliff_mass.py -- read     Reads the wedges as they stand now, for Godot.

Axes: x east, y north, z up, sea at 0. Whoever moves a wedge by hand owns the file: nothing here ever writes over it.
"""
import sys
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Euler
ROOT = Path(__file__).resolve().parents[2]; BLEND = ROOT/'SourceAssets/Levels/Village/HarbourCliff_v03.blend'; LAND = ROOT/'SourceAssets/Levels/Village/HarbourCliff_v03_ground.npz'; WORK = Path('F:/PlatformerScratch/cliff')
DIP = .245          # Iron Cove's own tilt: the beds rise to the east by this much a metre, in every wedge and every section.
# Name: x, y of the middle, wide, deep, foot, top, turn, how far the top is set back, how much narrower the top is.
WEDGES = {
    '01 Headland, main':        (-57.5, 59.0, 23.0, 23.0,  2, 31.0,   6, 5.5, .88),
    '02 Headland, crown':       (-54.0, 68.0, 19.0, 20.0, 16, 38.5,  -7, 4.0, .84),
    '03 Headland, west shoulder': (-68.5, 61.0, 14.0, 19.0, -1, 20.5, 18, 5.5, .80),
    '04 Headland, prow':        (-49.0, 51.5, 10.5, 13.0,  4, 21.0, -10, 4.2, .82),
    '05 Gully, back wall':      (-41.0, 75.0, 13.0, 12.0, 12, 30.5,   4, 4.0, .90),
    '06 Middle, shoulder':      (-36.0, 60.0,  7.6, 15.0,  5, 23.0,  -8, 4.2, .84),
    '07 Middle, tall buttress': (-29.6, 63.6, 10.0, 15.0,  5, 29.4,   8, 4.6, .88),
    '08 Middle, upper step':    (-30.5, 74.0, 13.0, 13.0, 18, 33.2,   5, 3.5, .88),
    '09 Climb, back wall':      (-19.0, 71.0, 16.0, 13.0,  5, 24.6,  -5, 4.0, .90),
    '10 East end, high':        (-12.5, 76.0,  9.0, 19.0,  5, 20.0,   8, 3.0, .84),
    '11 East end, low step':    (-12.6, 65.6,  8.0, 10.5,  5, 16.0,  16, 2.4, .80),
    '12 Foot, west slab':       (-64.0, 48.8, 10.0,  6.0,  0, 10.6,  14, 1.8, .74),
    '13 Foot, prow slab':       (-55.0, 45.8,  7.4,  4.6,  4, 12.6, -14, 1.5, .70),
    '14 Foot, gully block':     (-42.2, 48.6,  4.0,  3.4,  6, 13.0,  28, 0.5, .74),
    '15 Foot, middle slab':     (-36.4, 51.0,  5.6,  3.8,  6, 12.7,  -8, 1.3, .70)}

def wedge(name, x, y, wide, deep, foot, top, turn, back, narrow, seed):
    """One block broken from the mass: uneven corners, sides along two crack directions, its top along the beds."""
    r = np.random.default_rng(seed); w, d, h = wide/2, deep/2, top-foot
    ring = [(-1, -.55), (-.55, -1), (.45, -1), (1, -.45), (1, 1), (-1, 1)]; pts = []
    for cx, cy in ring:
        cx, cy = cx+r.uniform(-.10, .10), cy+r.uniform(-.10, .10)
        pts.append((cx*w*1.06, cy*d*1.05, 0)); mid = .55+.45*narrow
        pts.append((cx*w*mid*1.03+r.uniform(-.2, .2), cy*d*(1-.04)+back*.38, h*r.uniform(.5, .66)))
        tx, ty = cx*w*narrow, cy*d*.86+back; pts.append((tx, ty, h+DIP*tx-r.uniform(0, .05)*h*(cy < 0)))
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for k in range(3):        # Three corners are broken off along the beds and the cracks.
        side = (-1, 1, r.choice((-1, 1)))[k]; no = Vector((side*r.uniform(.5, .9), -r.uniform(.5, .9), r.uniform(.25, .75))).normalized()
        far = max(v.co.dot(no) for v in bm.verts); cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=no*(far-r.uniform(.04, .08)*min(wide, 12)), plane_no=no, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in cut['geom_cut'] if isinstance(e, bmesh.types.BMEdge)], sides=0)
    bmesh.ops.dissolve_limit(bm, angle_limit=.06, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); o.location = (x, y, foot); o.rotation_euler = (0, 0, np.radians(turn)); return o

def ground():
    """The land under and behind the cliff: the old one stood up as a wall. This one climbs back into the hill, with the gully cut into it."""
    sys.path.insert(0, str(ROOT/'Tools/art')); import harbour_land_v2 as L
    z = np.load(str(LAND))['z'][288::2, :385:2].astype(float); ax, ay = np.arange(-84, 12.1, .5), np.arange(48, 120.1, .5); x, y = np.meshgrid(ax, ay)
    inside = L.within(x, y, L.WEST+L.WEST_BACK[1:-1]); d = np.where(inside, L.from_line(x, y, L.WEST), 0); foot = np.interp(x, (-76, -70, -64, -56, -48, -36, -9), (3, 5, 7.5, 9.5, 11, 11.5, 12.5))
    new = np.where(inside, foot+np.maximum(z-foot, 0)*L.ramp((d-1.5)/17), z)
    line = [(-42.6, 44), (-42.4, 56), (-41.2, 69)]; off = L.from_line(x, y, line); floor = np.interp(y, (48, 54, 69, 78), (11, 11.6, 17.5, 30)); cut = floor+np.maximum(off-1.8, 0)*2.1
    new = np.where(inside & (cut < new), cut, new); w = np.clip((-12-x)/4, 0, 1); new = new*w+z*(1-w); return ax, ay, new
def grid_mesh(name, ax, ay, z):
    x, y = np.meshgrid(ax, ay); n, m = z.shape; i = np.arange(n*m).reshape(n, m); a = bpy.data.meshes.new(name)
    a.from_pydata(np.stack((x, y, z), -1).reshape(-1, 3).tolist(), [], np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4).tolist()); return a

def start():
    assert not BLEND.exists(), f'{BLEND.name} exists. Move wedges there by hand, or save a new number.'
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.name = 'Harbour cliff'
    new = lambda n: (c := bpy.data.collections.new(n), s.collection.children.link(c))[0]
    mass, ref = new('WEDGES - move these'), new('For reference - leave alone')
    def grey(name, v):
        m = bpy.data.materials.new(name); m.diffuse_color = (*v, 1); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*v, 1); return m
    rock, land, wood = grey('Wedge grey', (.5, .5, .49)), grey('Land', (.36, .38, .33)), grey('House', (.45, .36, .28))
    for k, (name, v) in enumerate(WEDGES.items()): o = wedge(name, *v, 40+k); o.data.materials.append(rock); mass.objects.link(o)
    ax, ay, z = ground(); g = bpy.data.objects.new('Ground behind the cliff', grid_mesh('Ground', ax, ay, z)); near = np.load(str(LAND))['z'][192:289:2, :385:2]
    f = bpy.data.objects.new('Ground and road in front', grid_mesh('Front', ax, np.arange(24, 48.1, .5), near)); houses = []
    for n, x, y, h, w, d in (('House, red long', -1, 44, 10, 8, 4), ('House, teal', -31, 28, 8.3, 7, 4)):
        bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, h+3)); o = bpy.context.object; o.name = n; o.scale = (w, d, 3); houses.append(o)
    bpy.ops.mesh.primitive_cylinder_add(radius=.45, depth=1.5, location=(-18.5, 45.5, 11.9)); o = bpy.context.object; o.name = 'Frog, 1.5 m, at the foot of the climb'; houses.append(o)
    for o in [g, f]+houses:
        for c in list(o.users_collection): c.objects.unlink(o)
        ref.objects.link(o); o.data.materials.append(wood if o in houses else land); o.hide_select = True; o.lock_location = (True,)*3
    for name, at, to, lens in (('Whole cliff', (-30, -4, 22), (-38, 58, 20), 28), ('Foot of the climb', (-16.5, 38, 14.5), (-29, 60, 20), 24)):
        c = bpy.data.objects.new('View: '+name, bpy.data.cameras.new(name)); c.location = at; c.rotation_euler = (Vector(to)-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 500; ref.objects.link(c); s.camera = c
    sun = bpy.data.objects.new('Sun as in the game', bpy.data.lights.new('Sun', 'SUN')); sun.rotation_euler = Vector((.787, -.418, .454)).to_track_quat('Z', 'Y').to_euler(); sun.data.energy = 3; ref.objects.link(sun)
    t = bpy.data.texts.new('READ ME'); t.write('Click a grey wedge. G moves it, R then Z turns it, S sizes it. Ctrl+S saves. Keep the names.\nThen run in the project folder: python Tools/art/build_harbour_cliff.py\nOpen HarbourStudyCliff.tscn to see it. The land and houses are locked: they are only for scale.\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True); print('saved', BLEND)

def read():
    blob, info = [], []
    for o in sorted(bpy.data.collections['WEDGES - move these'].all_objects, key=lambda o: o.name):
        if o.type != 'MESH': continue
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.transform(o.matrix_world); e.calc_loop_triangles()
        p = np.array([e.vertices[i].co for t in e.loop_triangles for i in t.vertices]); blob.append(p); info.append((o.name, len(p))); lo, hi = p.min(0), p.max(0); print('  %-28s x %5.1f to %5.1f  y %4.1f to %4.1f  top %4.1f' % (o.name, lo[0], hi[0], lo[1], hi[1], hi[2]))
    ax, ay, z = ground(); np.savez(WORK/'mass.npz', v=np.concatenate(blob), names=[i[0] for i in info], counts=[i[1] for i in info], ax=ax, ay=ay, z=z); print('READ', len(info), 'wedges')

if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True); (start if 'start' in sys.argv else read)()
