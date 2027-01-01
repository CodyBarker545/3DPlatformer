"""Bring the flat broken planes back to the west cliff without moving its composition.

The hand-placed slabs of west_bluff.py lost their edges when west_coast.py and
west_transition.py warped the mesh. This filters the face normals so that nearly flat
areas become flat and real corners stay corners, then moves the vertices to match.
Turf is left alone, so the planting stays rooted.

Run in Blender on a copy of WestCliffGame.blend. WestCut is hidden, never edited;
the result is "WestCut | planes", replaced on each run.
"""
import bpy, bmesh
import numpy as np

# ---- the dials -----------------------------------------------------------------
PASSES = 120       # how far a plane spreads: more gives bigger, calmer faces
CORNER = .23       # what counts as an edge: lower keeps more small creases
FIT = 55           # vertex passes that follow the flattened normals
LIMIT = .28        # metres; nothing moves farther than this
SPALL = .17       # metres; depth of the blocks that broke away along the beds
CRACK = .10       # metres; depth of the open joints between them
RISE, LEAN = .29, .12   # the tilt every bed shares
CREVICE = .16      # metres; how much deeper the sheltered cracks are cut
TINT = .45         # 0 keeps the old salmon, 1 goes fully to dusky rose and plum


def sat(v): return np.clip(v, 0, 1)
def ease(v):
    v = sat(v)
    return v*v*(3-2*v)
def read(items, key, n, kind='f'):
    a = np.empty(len(items)*n, kind)
    items.foreach_get(key, a)
    return a.reshape(-1, n)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
def gather(index, values, n):
    return np.column_stack([np.bincount(index, values[:, k], n) for k in range(values.shape[1])])


def field(p, scale, seed):
    """Smooth value noise, -1 to 1."""
    g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32))
    q = p*scale+40.3; i = np.floor(q).astype(int); f = ease(q-i); out = 0
    for c in np.ndindex(2, 2, 2):
        w = np.prod(np.where(np.array(c), f, 1-f), axis=1)
        out = out+w*g[tuple(((i+c) & 31).T)]
    return out


def fractures(p):
    """Blocks broken off along the shared bed tilt, only in patches, so big faces stay calm.
    Returns how far to push in, and where the open joints run (0 to 1)."""
    rng = np.random.default_rng(12)
    warp = field(p, .55, 1); x = p[:, 0]+.35*warp
    w = p[:, 2]-RISE*p[:, 0]+LEAN*p[:, 1]+.28*warp
    tops = np.cumsum(rng.choice([.45, .6, .95, 1.5, 2.1], 60)*rng.uniform(.8, 1.2, 60))-13
    bed = np.clip(np.searchsorted(tops, w), 1, 59)
    low, high = tops[bed-1], tops[bed]
    span = rng.uniform(1.3, 3.4, 60)[bed]; lean = rng.uniform(-.5, .5, 60)[bed]
    along = (x+lean*(w-low))/span+rng.uniform(0, 9, 60)[bed]+50
    cell = np.floor(along).astype(int); frac = along-cell
    lift = rng.uniform(0, 1, (60, 128))[bed, cell & 127]
    slant = rng.normal(0, .5, (60, 128))[bed, cell & 127]
    patch = ease((field(p, .3, 5)+.12)*2.6)
    push = SPALL*patch*ease((lift-.35)*2)*(1+slant*(frac-.5)*2)
    side = np.minimum(frac, 1-frac)*span; seam = np.minimum(w-low, high-w)
    open_ = ease((field(p, .5, 8)+.25)*2.5)                 # joints open and close along their length
    joint = np.maximum(1-side/.15, .8*(1-seam/.13))
    return push, sat(joint)*open_*patch


def finer(me, turfless):
    """Halve the triangles on bare rock so a broken edge has something to sit on."""
    bm = bmesh.new(); bm.from_mesh(me)
    layer = bm.verts.layers.float_color['Cavity']
    edges = [e for e in bm.edges if e.calc_length() > .075 and min(v[layer][2] for v in e.verts) < turfless]
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); me.update()


def build():
    s = bpy.context.scene
    old = s.objects['WestCut']
    gone = s.objects.get('WestCut | planes')
    if gone:
        me = gone.data; bpy.data.objects.remove(gone); bpy.data.meshes.remove(me)
    ob = old.copy(); ob.data = old.data.copy()
    ob.name = 'WestCut | planes'; ob.data.name = 'West | flat planes'
    s.collection.objects.link(ob)
    me = ob.data
    finer(me, .4)
    nv, nf = len(me.vertices), len(me.polygons)
    assert len(me.loops) == nf*3, 'triangles only'
    p0 = read(me.vertices, 'co', 3).astype('d'); p = p0.copy()
    tri = read(me.loops, 'vertex_index', 1, 'i').reshape(-1, 3)
    cav = read(me.color_attributes['Cavity'].data, 'color', 4)
    rock = 1-ease((cav[:, 2]-.12)/.4)

    # faces that share an edge
    e = np.sort(np.concatenate((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]])), axis=1)
    owner = np.tile(np.arange(nf), 3)
    key = e[:, 0].astype('q')*nv+e[:, 1]
    order = np.argsort(key, kind='stable'); k = key[order]
    same = np.where(k[1:] == k[:-1])[0]
    a, b = owner[order[same]], owner[order[same+1]]
    edge = np.unique(key); ea, eb = edge//nv, edge % nv

    def normals(q):
        c = np.cross(q[tri[:, 1]]-q[tri[:, 0]], q[tri[:, 2]]-q[tri[:, 0]])
        area = np.linalg.norm(c, axis=1)
        return c/np.maximum(area, 1e-12)[:, None], area
    n, area = normals(p)
    # break the blocks away first, so the filter below cleans their edges too
    vn = unit(sum(gather(tri[:, j], n*area[:, None], nv) for j in range(3)))
    push, joint = fractures(p)
    # spread each cut over a few vertices, or it tears into a zigzag
    links = np.bincount(ea, minlength=nv)+np.bincount(eb, minlength=nv)
    for _ in range(5):
        push, joint = [(v+np.bincount(ea, v[eb], nv)+np.bincount(eb, v[ea], nv))/(1+links) for v in (push, joint)]
    steep = rock*(1-ease((vn[:, 2]-.55)*3))
    p -= vn*(push*steep)[:, None]
    n, area = normals(p); first = n.copy()
    for i in range(PASSES):
        # start tolerant so ripples join up, finish strict so corners sharpen
        width = CORNER*(1.5-.9*i/PASSES)
        w = np.exp(-((n[a]-n[b])**2).sum(1)/(2*width*width))
        out = n*(area+1e-6)[:, None]
        out += gather(a, n[b]*(w*area[b])[:, None], nf)+gather(b, n[a]*(w*area[a])[:, None], nf)
        n = unit(out)
    frock = rock[tri].mean(1)[:, None]
    n = unit(first*(1-frock)+n*frock)

    count = np.maximum(np.bincount(tri.ravel(), minlength=nv), 1)[:, None]
    for i in range(FIT):
        c = p[tri].mean(1)
        move = np.zeros((nv, 3))
        for j in range(3):
            v = tri[:, j]
            move += gather(v, n*((c-p[v])*n).sum(1)[:, None], nv)
        p += move/count*rock[:, None]
        d = p-p0; far = np.linalg.norm(d, axis=1)[:, None]
        p = p0+d*np.minimum(1, LIMIT/np.maximum(far, 1e-9))

    # cut the sheltered seams deeper, along a softened normal so they stay clean
    fn, area = normals(p)
    vn = unit(sum(gather(tri[:, j], fn*area[:, None], nv) for j in range(3)))
    shade = cav[:, 0].copy(); deg = np.bincount(ea, minlength=nv)+np.bincount(eb, minlength=nv)
    for _ in range(3):
        shade = (shade+np.bincount(ea, shade[eb], nv)+np.bincount(eb, shade[ea], nv))/(1+deg)
    p -= vn*(CREVICE*rock*ease((.42-shade)/.34)+CRACK*steep*joint)[:, None]
    me.vertices.foreach_set('co', p.astype('f').ravel())

    # colour: turn the rock from salmon to dusky rose, seams to plum, worn edges pale
    at = me.color_attributes['Paint'].data
    c = read(at, 'color', 4); rgb = c[:, :3]
    lum = (rgb @ np.array([.3, .59, .11]))[:, None]
    # lichen and moss are greener than stone, keep them
    stone = (rock*ease((rgb[:, 0]-1.55*rgb[:, 1])/np.maximum(rgb[:, 0], 1e-4)*4))[:, None]
    rose = lum*np.array([1.62, .73, .76])
    rgb = rgb*(1-TINT*stone)+rose*TINT*stone
    lap = (gather(ea, p[eb], nv)+gather(eb, p[ea], nv))/np.maximum(deg, 1)[:, None]-p
    curve = -(lap*vn).sum(1)
    for _ in range(2):
        curve = (curve+np.bincount(ea, curve[eb], nv)+np.bincount(eb, curve[ea], nv))/(1+deg)
    worn = (rock*ease((curve-.004)/.014))[:, None]
    seam = np.maximum(rock*ease((.40-shade)/.36), .8*steep*joint)[:, None]
    rgb = rgb*(1+.42*worn)+np.array([.03, .018, .015])*worn
    rgb = rgb*(1-.62*seam)+np.array([.030, .012, .022])*.62*seam
    c[:, :3] = sat(rgb)
    at.foreach_set('color', c.astype('f').ravel())
    me.update(); me.shade_smooth()
    # split shading only at true corners
    me.set_sharp_from_angle(angle=.62)
    old.hide_render = True; old.hide_set(True)
    ob.hide_render = False; ob.hide_set(False)
    far = np.linalg.norm(p-p0, axis=1)
    print('moved: mean %.3f  95%% %.3f  max %.3f m' % (far.mean(), np.percentile(far, 95), far.max()))
    return ob


if __name__ == '__main__':
    build()
