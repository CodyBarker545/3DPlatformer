"""The yellow cottage by the start and the long red barn, built from house_kit.py like the houses on the rooftop route.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_cottages.py -- [NAME ...]

They were cut and glued together from the Meshy houses (house_copies.py), and the cuts showed as white lines and holes. Only the solid
shapes still come from there: he stands on exactly what he stood on before. The roofs drawn here lie on those shapes. Only their gable ends moved, in to the drawn walls.
Writes Game/Assets/Props/VillageHouses/NAME.glb. Their paint is in build_dressing.py.
"""
import math
import os
import sys
import time

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from house_copies import Copy  # noqa: E402
from house_wood import light  # noqa: E402
from house_kit import DARK, FOOT, FRONT, HEAD, ROOF, STONE, TIP, TRIM, UPV, WALL, WOOD, Face, House, smooth, unit  # noqa: E402
from village_houses import OUT, land  # noqa: E402

MADE = {}


def gables(solids, west, east, thick=.27):
    """The old solid roof was one block out to the ends of its overhang, so he bumped into air in front of the gables.
    Now it ends at the walls, west and east, and what stands out beyond them is a slab, thick metres deep. Its top stays as it was, face for face."""
    one = next(o for o in solids if o[1][:, 0].min() < west - .3 and o[1][:, 0].max() > east + .3 and np.ptp(o[1][:, 2]) > 2)
    b = bmesh.new()
    vs = [b.verts.new(p) for p in one[1]]
    if one[2]:
        for f in one[2]:
            b.faces.new([vs[i] for i in f])
    else:
        hull = bmesh.ops.convex_hull(b, input=vs)
        bmesh.ops.delete(b, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    for x in (west, east):
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-5, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    b.normal_update()
    down, faces = np.array([0, 0, thick]), []
    out = lambda f: not west < f.calc_center_median().x < east
    rims = {west: ({}, {}), east: ({}, {})}  # At each wall: the roof's line and the underside's, height by place.
    for f in b.faces:
        top, pts = f.normal.z > .1, [np.array(v.co) for v in f.verts]
        for p in pts:
            for x, lines in rims.items():
                if abs(p[0] - x) < 1e-4 and not out(f) and abs(f.normal.x) < .9:
                    if top:
                        lines[0][round(p[1], 4)] = p
                    elif f.normal.z < -.1:
                        lines[1][round(p[1], 4)] = p
        if top or not out(f):
            faces.append(pts)
        if top and out(f):
            faces.append([p - down for p in pts[::-1]])
            for e in f.edges:  # Its outer rim.
                p, q = (np.array(v.co) for v in e.verts)
                if all(g.normal.z > .1 for g in e.link_faces) or min(abs(p[0] - west) + abs(q[0] - west), abs(p[0] - east) + abs(q[0] - east)) < 1e-3:
                    continue
                faces.append([p, q, q - down, p - down])
    for x, (roof, low) in rims.items():
        line = [roof[y] - down for y in sorted(roof)] + [low[y] for y in sorted(low, reverse=True)]
        gap = min(roof[y][2] - thick - low[y][2] for y in roof if y in low)
        assert gap > 0, f"the slab is {-gap:.3f} m too thick at the eave"
        faces += [[line[i] for i in t] for t in tessellate_polygon([[Vector(p) for p in line]])]
    b.free()
    b = bmesh.new()
    for pts in faces:
        b.faces.new([b.verts.new(p) for p in pts])
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    bmesh.ops.triangulate(b, faces=b.faces)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.verts.index_update()
    one[1:] = [np.array([v.co for v in b.verts]), [[v.index for v in f.verts] for f in b.faces]]
    b.free()


class Cottage(House):
    """A house under a pitched roof whose ridge runs along x. west, east, south, north = where its walls stand."""

    def __init__(s, name, west, east, south, north, seed, eave, ground):
        super().__init__(name, (east - west, north - south), seed, eave, ground, 0.)
        x, y = (west + east) / 2, (south + north) / 2
        s.S, s.E, s.N, s.W = Face((0, -1), -south, x), Face((1, 0), east, y), Face((0, 1), north, -x), Face((-1, 0), -west, -y)
        s.wide = {s.S: east - west, s.N: east - west, s.E: north - south, s.W: north - south}
        s.sides = (s.S, s.E, s.N, s.W)
        s.old = []

    def solid_mesh(s):
        s.solids += [p.tolist() for _, p, faces in s.old if faces is None]
        s.copied = (None, s.old)
        return super().solid_mesh()

    def buried(s, p, slack=.2):
        """The land's own height is a guess behind the barn: only what lies well under it is left out."""
        return super().buried(p, slack + 1.5)

    def unseen(s, make, *a, **k):
        """A part whose solid shape is among the old ones already."""
        n = len(s.solids)
        make(*a, **k)
        del s.solids[n:]

    def scallop(s, low, up, out, long, wide):
        """A shingle with a round end. low = the middle of its lower edge, on the surface he walks on. up = the way to its head."""
        _, Q, uv, _, P0, kinds = light(f"shingle{s.r.integers(8)}")
        front = kinds == FRONT
        spots, uv = P0[Q[front]].reshape(-1, 3), uv[front].reshape(-1, 2)
        grain = np.linalg.lstsq(np.c_[np.ones(len(spots)), spots[:, 0], spots[:, 2]], uv, rcond=None)[0]  # Its place in the shared picture.
        across, tone = np.cross(up, out), s.r.uniform(.25, .75)
        t, back = np.array([-1, -.74, 0, .74, 1]), np.array([.23, .055, 0, .055, .23]) * wide
        edge = [low + across * wide / 2 * k + up * e + out * .012 for k, e in zip(t, back)]
        head = [low + across * wide / 2 * k + up * long - out * .05 for k in t]
        look = lambda k, x: np.array([1, .43 - .86 * x, .35 * k]) @ grain
        for i in range(4):
            j = i + 1
            s.flat([edge[i], edge[j], head[j], head[i]], ROOF, tone, (1, 1, .85, .85), [look(t[i], back[i] / long), look(t[j], back[j] / long), look(t[j], 1), look(t[i], 1)])
            s.flat([edge[i] - out * .05, edge[j] - out * .05, edge[j], edge[i]], ROOF, tone, (.6, .6, .85, .85), [look(t[i], .03), look(t[j], .03), look(t[j], .06), look(t[i], .06)])

    def pitch(s, x0, x1, low_s, low_n, ridge, style, bow=None):
        """The roof from x0 to x1. low_s, low_n, ridge = (y, z) of the surface he walks on. bow(points) = how far it rises over the plain slopes there. Call it before the walls."""
        start, level = len(s.P), set()
        s.slopes, paint = [], np.random.default_rng(5)
        for (y, z), way in ((low_s, 1), (low_n, -1)):
            a, b, c, d = (np.array(p, float) for p in ((x0, y, z), (x1, y, z), (x1, *ridge), (x0, *ridge)))
            if way < 0:
                a, b, c, d = b, a, d, c
            up, across = unit(d - a), unit(b - a)
            n = unit(np.cross(across, up))
            s.slopes.append((a, n))
            long, wide = np.linalg.norm(d - a), np.linalg.norm(b - a)
            if style == "shingle":  # From the eave up, each lying over the one below.
                rows, m = round(long / .56), round(wide / .82)
                deep = long / rows
                for i in range(rows):
                    cuts = np.linspace(0, wide, m + 1)
                    cuts[1:-1] += (.2 if i % 2 else -.2) + s.r.uniform(-.06, .06, m - 1)
                    for p, q in zip(cuts, cuts[1:]):
                        s.scallop(a + across * (p + q) / 2 + up * (deep * i + s.r.uniform(-.02, .02) * (i > 0)), up, n, min(deep + .30, long - deep * i), q - p - .015)
            else:
                m = round(wide / .92)
                for i in range(m):
                    joint = long * ((.40, .64, .52)[i % 3] + s.r.uniform(-.04, .04))  # Two long boards from the eave to the ridge, never joined where their neighbours are.
                    for p, q in ((0, joint), (joint, long)):
                        s.put(f"roof{s.r.integers(4)}", a + across * wide * (i + .5) / m + up * (p + q) / 2 - n * (.062 + s.r.uniform(-.008, .012)), -up, n, ROOF, q - p + (.02 if p else 0), wide / m / .925, fine=np.arange(p - q, q - p, 1.6) / 2 if bow else None,
                              shade=lambda t: .62 + .38 * smooth(1.05, .8, abs(t[:, 2])))
                        tar = paint.uniform()  # No two boards are tarred alike.
                        s.C[-1] *= (0, 1, .70 + .30 * tar)
                        s.C[-1][:, 0] = tar
            _, _, uv, _, _, kinds = light("trim0")
            clean = uv[kinds == FRONT].reshape(-1, 2).mean(0)  # The middle of a painted face, where nothing is worn.
            rows, cols = (9, 8) if bow else (1, 1)  # In pieces, so that it can bow with the boards.
            at = lambda i, j: a + (b - a) * i / cols + (d - a) * j / rows
            for i in range(cols):
                for j in range(rows):
                    q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
                    s.under([p - n * (.075 if bow else .055) for p in q])
                    s.flat([p - n * .20 + up * .02 for p in q[::-1]], TRIM, shade=.95, uv=clean)  # What one sees from under the eave.
            for p, q, o in ((a, b, -up), (b, c, across), (d, a, -across)):  # A white board, and a cap in the roof's colour over it.
                k = max(1, math.ceil(np.linalg.norm(q - p) / 3.6))
                for j in range(k):
                    u, v = p + (q - p) * j / k, p + (q - p) * (j + 1) / k
                    s.put(f"trim{s.r.integers(3)}", (u + v) / 2 - n * .245 + o * .01, v - u, o, TRIM, np.linalg.norm(v - u) + .02, .72, 1.3)
                    s.put(f"frame{s.r.integers(4)}", (u + v) / 2 - n * .10 + o * .06, v - u, o, ROOF, np.linalg.norm(v - u) + .02, .62, 1.3, tone=.45)
                    if q is b:
                        level |= {len(s.P) - 2, len(s.P) - 1}
            m = round((x1 - x0) / 2.6)
            for i in range(m):  # The ridge: a board down each side, so that no light shows under it.
                s.put(f"frame{s.r.integers(4)}", c + (d - c) * (i + .5) / m - up * .13 - n * .064, across, n, ROOF, (x1 - x0) / m + .02, 1.25, tone=.3)
        if bow:
            for i in range(start, len(s.P)):
                p = s.P[i]
                p[:, 2] += bow(np.c_[p[:, 0], np.full(len(p), p[:, 1].mean())] if i in level else p)  # A board along the eave stays square.

    def walls(s, foot, row):
        """Lapped boards all round, up under the roof."""
        height = lambda y: min(a[2] - (y - a[1]) * n[1] / n[2] for a, n in s.slopes)
        for f in s.sides:
            w = s.wide[f] / 2 - .06
            if f in (s.S, s.N):
                top = height(f.at(0, 0)[1]) - .24
                s.boards(f, -w, w, foot, top, row)
                s.run(f, -w - .05, w + .05, top - .14, .03, wide=.8)
                continue
            us = np.linspace(-w, w, 241)
            hs = np.array([height(f.at(u, 0)[1]) for u in us]) - .20
            peak, mid = hs.max(), us[hs.argmax()]
            under = lambda u: float(np.interp(u, us, hs))

            def span(z):
                k = us[hs > z]
                return (float(k[0]), float(k[-1])) if len(k) else (0., 0.)
            for u0, u1 in ((-w, mid), (mid, w)):
                s.flat([f.at(u0, foot, -.2), f.at(u1, foot, -.2), f.at(u1, under(u1), -.2), f.at(u0, under(u0), -.2)], DARK, shade=.6)
            s.boards(f, -w, w, foot, peak + .1, row, trim_at=span, planes=[(a - n * .11, n) for a, n in s.slopes], top=height(f.at(mid, 0)[1]) - .11)
        start = len(s.P)
        s.corners(foot - .1, min(a[2] for a, _ in s.slopes) + .9, .95)
        s.cut_under(start, s.S, s.slopes, clear=.19, drop=True)


def cottage(x, y, turn, base, *shape):
    def wrap(make):
        def run():
            h = Cottage(make.__name__, *shape, lambda u, v, f=land(x, y, turn): f(u, v) - base)
            make(h)
            h.finish(OUT, .025)
        MADE[make.__name__] = run
        return run
    return wrap


@cottage(81, 22, 160, 14, -3.70, 5.94, -2.42, 2.36, 21, 4.9)
def YellowSmall(h):
    """One storey under a steep roof of round shingles, a porch at its west end, a big crooked chimney up the other."""
    c = Copy("HouseYellow")  # For its solid shapes only: the upper floor and the stairs taken out, and made longer.
    c.remove((-3.35, -5.4, -1), (3.4, -2.35, 6.9), solids=(9, 10, 11, 12, 13, 14, 15))
    c.take_out("z", 4.45, 6.85)
    c.lay_in("x", -1.0, 1.1)
    gables(c.solids, -3.71, 5.971)
    h.old = c.solids
    h.sway, h.flare = (.10, 0), .07
    h.pitch(-4.2, 6.42, (-3.14, 5.047), (3.06, 5.046), (-.032, 7.327), "shingle")
    h.stones(-.5, .30)
    h.sill(.37)
    h.walls(.56, .40)
    h.window(h.S, -2.73, 2.7, 1.15, 1.35)
    h.window(h.S, 1.97, 2.7, 1.15, 1.35, wide=2, shutters=True)
    h.window(h.N, 1.93, 2.7, 1.1, 1.3, lit=False)
    h.window(h.E, -1.3, 2.7, .95, 1.2)
    h.window(h.W, 0, 5.72, .46, .50, tilt=0)
    start = len(h.P)
    h.chimney(6.45, .55, -.4, 8.6, 1.25, code=STONE)
    for p in h.P[start:]:  # Laid by eye.
        z = p[:, 2].mean()
        p[:, :2] += np.array([math.sin(z * 1.3), math.sin(z * .9 + 2)]) * .04
    # The porch.
    h.door(h.W, -.30, .78, 1.25, 2.35, code=WALL, steps=False)
    h.window(h.W, 1.40, 2.25, .55, .95, tilt=0)
    start = len(h.P)
    for i in range(10):  # Its boards run out from the wall.
        h.put(f"plank{h.r.integers(3)}", (-4.93, -4.07 + .634 * (i + .5), .75 - .068 + h.r.uniform(-.01, .006)), (1, 0, 0), UPV, WOOD, 2.44 + h.r.uniform(-.03, .03), .634 / .59, shade=lambda t: .6 + .4 * smooth(1.05, .8, abs(t[:, 2])))
    for f, w in ((Face((-1, 0), 6.10, .90), 3.13), (Face((0, -1), 4.0, -4.93), 1.2), (Face((0, 1), 2.2, 4.93), 1.2)):
        h.run(f, -w, w, .42, 0, "plank", WOOD, .7, 3.2, shade=.8)
    h.flat([(-6.05, 2.15, .55), (-3.75, 2.15, .55), (-3.75, -3.95, .55), (-6.05, -3.95, .55)], DARK, shade=.5)
    for y in (-3.8, -1.9, .2, 2.0):
        low = h.ground(-5.95, y) - .4
        h.put(f"post{h.r.integers(3)}", (-5.95, y, (.55 + low) / 2), UPV, (0, -1, 0), WOOD, .55 - low, .95, .95)
    for f, w in ((Face((-1, 0), 6.10, -.05), 2.4), (Face((0, -1), 4.07, -4.88), 2.05)):  # Two steps down, where the old ones were.
        for z, o, deep in ((.49, .25, .55), (.25, .74, .54)):
            h.put(f"plank{h.r.integers(3)}", f.at(0, z - .075, o), f.a, UPV, WOOD, w * h.r.uniform(.98, 1.02), deep / .59)
        for k in (-1, 1):
            a, b = f.at(k * (w / 2 - .12), .50, .02), f.at(k * (w / 2 - .12), -.10, .98)
            h.put("plank0", (a + b) / 2, b - a, f.a * k, WOOD, np.linalg.norm(b - a), .6, shade=.8)
    for k in (-2.03, 2.03):
        h.put(f"post{h.r.integers(3)}", (-5.95, k, 2.32), UPV, (-1, 0, 0), WOOD, 3.2, .75, .75)
        h.put("post1", (-5.95, k, 2.32), UPV, (1, 0, 0), WOOD, 3.2, .74, .75, keep=(FRONT, FOOT, HEAD))  # Its back, for who stands on the porch.
    h.run(Face((-1, 0), 5.90), -2.2, 2.2, 3.72, 0, "frame", WOOD, 1.1)
    h.stiff.append((start, len(h.P)))
    h.slope_roof([(-6.13, 2.15, 4.03), (-6.13, -2.15, 4.03), (-3.72, -2.15, 4.29), (-3.72, 2.15, 4.29)], WOOD, solid=False)


# How far the roof he stood on before rises over two plain slopes, in cm: a soft bow, and an old crooked ridge. Rows are the places y, columns the places x.
BARN_X = np.linspace(-4.2, 6.4, 9)
BARN_Y = (-3.45, -2.9, -1.6, -0.2, 0.9, 1.45, 1.75, 2, 2.5, 3.2, 4.6, 7.2)
BARN_BOW = np.array([
    (-4, 2, 6, 9, 6, 1, 1, 1, -5),
    (-2, 3, 6, 6, 7, 2, 2, 2, -3),
    (1, 3, 3, 3, 3, 3, 3, 3, 2),
    (1, 1, 1, 1, 1, 1, 1, 1, 0),
    (0, -2, -3, -3, -3, -2, -1, -1, 0),
    (6, 4, 2, 2, 2, 4, 4, 4, 7),
    (10, 6, 3, 1, 2, 6, 7, 7, 11),
    (5, -1, -6, -9, -7, -2, 0, 1, 5),
    (22, 15, 12, 8, 10, 14, 14, 18, 22),
    (10, 10, 10, 10, 9, 10, 10, 9, 10),
    (7, 7, 7, 7, 7, 7, 7, 7, 7),
    (1, 1, 1, 1, 1, 1, 1, 1, 1)]) / 100


def barn_bow(p):
    """How far to lift each point of p."""
    y = np.array([np.interp(p[:, 0], BARN_X, row) for row in BARN_BOW])  # One row for each place y.
    return np.array([np.interp(v, BARN_Y, y[:, i]) for i, v in enumerate(p[:, 1])])


@cottage(-1, 46, -115, 9, -3.79, 5.99, -2.76, 6.70, 23, 4.3)
def RedLong(h):
    """A barn: two big doors side by side with a hoist over them, a long plain board roof, and a cart shed on its end."""
    c = Copy("HouseTeal")  # For its solid shapes only: without the ramp, and longer.
    c.remove((2.1, -6.0, -1), (4.7, -2.88, 4.32), solids=(3, 2))
    c.lay_in("x", 2.2, 3.3, 2)
    gables(c.solids, -3.791, 5.991, .34)
    h.old = c.solids
    h.sway, h.flare = (-.08, 0), .07
    h.pitch(-4.34, 6.54, (-3.50, 4.487), (7.37, 4.708), (1.97, 8.77), "board", barn_bow)
    h.stones(-.6, .12)
    h.sill(.17)
    h.walls(.36, .42)
    front = Face((0, -1), h.S.h + .06, h.S.c)
    h.flat([front.at(-3.1, .3, -.02), front.at(.45, .3, -.02), front.at(.45, 3.25, -.02), front.at(-3.1, 3.25, -.02)], DARK, shade=.6)  # No red wall between their planks.
    for u in (-2.28, -.38):
        h.door(front, u, .30, 1.72, 2.95, double=True, steps=False)
    h.window(h.S, 2.9, 2.1, 1.0, 1.2)
    # A hoist under the eave: a beam, a rope and a block.
    h.put("post0", h.S.at(-1.33, 4.0, .45), (0, -1, 0), (0, 0, -1), WOOD, 1.7, .62, .62)
    for out in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
        h.put("bar", h.S.at(-1.33, 3.45, 1.1), UPV, out, WOOD, 1.0, .8, tone=1.)
        h.put("frame0", h.S.at(-1.33, 2.85, 1.1) + np.array(out) * .10, UPV, out, WOOD, .36, .9, tone=.3)
    h.window(h.W, 1.9, 2.1, 1.25, 1.35)
    h.window(h.W, -2.0, 2.1, 1.0, 1.35)
    h.window(h.W, 0, 5.6, .95, 1.15)
    h.window(h.E, 0, 5.6, .95, 1.15)
    h.window(h.E, -3.65, 2.2, .85, 1.1, lit=False)
    h.window(h.N, 1.7, 2.1, 1.1, 1.3)
    h.leanto(Face((1, 0), 6.02), 2.0, 5.2, 2.6, 2.3, 3.4)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or MADE:
        t0 = time.time()
        MADE[name]()
        print(f"  {time.time() - t0:.0f}s")
