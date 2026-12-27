"""The plank swing he rides, and the crooked beam it hangs from: three honey boards on fat twisted ropes, dark timber above with two iron bands.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedSwing.py -- [outfolder]

Writes two models and two looks, CarvedSwing and CarvedSwingBeam, whose meshes keep the old names PlankSwing and SwingBeam.
PlankSwing.tscn turns the swing about its own point (0, 0, 6), the middle of the beam. The seat is dead level at 0.24 m; the scene owns its solid box.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(1, "D:/SoftwareEng/Platformer/Tools/art")  # Also from a scratch folder.
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import prop_kit as kit
from prop_kit import Prop, X, Y, Z, WOOD, IRON, ROPE, PAINT_A, PAINT_C, SPOT, PX, SIZE, curve, frames, look, unit

TOP, PIVOT, HANG, FEET = .24, 6., 1.35, .55
tau = np.pi * 2


def atlas(name, side, along, across):
    """A place in the houses' wood picture, true to scale: metres from that side's corner."""
    x, y, _, turn = SPOT[name, side]
    return (np.array([x, y]) + np.stack([across, along] if turn else [along, across], -1) * PX) / SIZE


def twisted(p, C, r, pitch, fat=False, phase=0., label="rope", tone=0., taper=False):
    """One skin for a three-strand rope along the points C. fat: two points on each strand, not one."""
    C = np.asarray(C, float)
    T, A, B = frames(C)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    third = [(0, .84, 0), (.72, 1., 1), (1.38, 1., .84)] if fat else [(0, .89, 0), (tau / 6, 1.01, 1)]
    a = np.array([k * tau / 3 + t for k in range(3) for t, _, _ in third])
    d = np.tile([q for _, q, _ in third], 3) * r
    crest = np.tile([q for _, _, q in third], 3)
    th = a[None] + (tau * far / pitch + phase)[:, None]
    d = d[None] * (np.r_[.7, np.ones(len(C) - 2), .7] if taper else np.ones(len(C)))[:, None]
    P = C[:, None] + (d * np.cos(th))[..., None] * A[:, None] + (d * np.sin(th))[..., None] * B[:, None]
    p.add(P.reshape(-1, 3), p.tube_quads(len(C), len(a))[:, [1, 2, 3, 0]], np.tile(.02 + .86 * crest + tone, len(C)), ROPE, label=label, shade=np.tile(.62 + .38 * crest, len(C)))  # Cut along the twist: the other diagonal dents it.


def line(a, b, step, bow=(0, 0, 0)):
    t = np.linspace(0, 1, round(np.linalg.norm(np.subtract(b, a)) / step) + 1)[:, None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t + np.sin(np.pi * t) * np.asarray(bow)


def knot(p, at, axis, rings, lobes=3, turn=1.5, label="knot", phase=0.):
    """A fat knot: strands that lie slanting round a ball. rings = (radius, height)."""
    axis = unit(axis)
    a = unit(np.cross(axis, X if abs(axis[0]) < .9 else Y))
    b = np.cross(axis, a)
    crest = np.tile([0, 1, .9], lobes)
    lo, hi = rings[0][1], rings[-1][1]
    rows, tone = [], []
    for r, h in rings:
        th = np.arange(lobes * 3) * tau / (lobes * 3) + turn * (h - lo) / (hi - lo) + phase
        q = r * (.84 + .16 * crest)
        rows.append(np.asarray(at, float) + axis * h + (q * np.cos(th))[:, None] * a + (q * np.sin(th))[:, None] * b)
        tone.append(.02 + .84 * crest)
    p.add(np.concatenate(rows), p.tube_quads(len(rings), lobes * 3)[:, [1, 2, 3, 0]], np.concatenate(tone), ROPE, label=label, shade=np.tile(.60 + .40 * crest, len(rings)))


def tail(p, points, r, phase=0.):
    """A loose end, bound with red twine."""
    C = curve(points, .085)
    twisted(p, C, r, .50, label="tail", phase=phase)
    p.turned(C[-1], C[-1] - C[-2], [(r * 1.10, -.085), (r * 1.16, -.012), (r * .85, .010), (.001, .012)], 6, PAINT_C, label="whipping")


def export_as(name, most):
    """The kit's mesh, under its old name: in triangles, without those that hardly a ray from outside can reach."""
    plain = kit.mesh

    def write(_, P, Q, uv, cols, weld=False):
        t = Q[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3)
        uv = uv[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3, 2)
        a, b, c = P[t].transpose(1, 0, 2)
        ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-7
        tree = BVHTree.FromPolygons([Vector(v) for v in P], t[ok].tolist(), all_triangles=True)
        ways = [Vector(d).normalized() for d in np.random.default_rng(1).normal(size=(72, 3))]

        def seen(f):
            a, b, c = map(Vector, P[f])
            n, m = (b - a).cross(c - a).normalized(), (a + b + c) / 3
            return sum(tree.ray_cast(o + n * .002, w)[0] is None for o in (m, *(m.lerp(v, .75) for v in (a, b, c))) for w in ways if w.dot(n) > .02) > 5  # Of about 140.
        ok[ok] = [seen(f) for f in t[ok]]
        t, uv = t[ok], uv[ok]
        used, inv = np.unique(t, return_inverse=True)
        print("EXPORT", name, "triangles", len(t), "from", P[used].min(0).round(3), "to", P[used].max(0).round(3))
        assert len(t) <= most, len(t)
        return plain(name, P[used], inv.reshape(-1, 3), uv, {k: v[used] for k, v in cols.items()}, False)
    return plain, write


# ---------------------------------------------------------------- the seat
p = Prop("CarvedSwing", 91, stands=False)
# The seams wander, but stay clear of every tenth of a metre, so the flat boards reach all the points where he is tested.
seams = [lambda x: np.full_like(x, -.738, float), lambda x: -.150 + .008 * x + .007 * np.sin(2.4 * x),
         lambda x: .350 - .008 * x + .007 * np.sin(1.9 * x + 2.), lambda x: np.full_like(x, .738, float)]
under = lambda x: .015 - .045 * np.cos(np.clip(x / 1.7, -1, 1) * np.pi / 2)  # The plank's bow is all underneath.
ends = [(-1.700, 1.665), (-1.645, 1.700), (-1.690, 1.645)]
band = [(.500, 1.010), (.470, .975), (.515, 1.035)]
for i, tone in enumerate((.62, .98, .74)):
    lo, hi = ends[i]
    x = np.array([lo, lo + .035, -1.56, -.62, -.05, *band[i], 1.54, hi - .035, hi])
    if i == 0:
        x = np.sort(np.r_[x, -.67, -.57])
    n = len(x)
    in_band = np.isin(x, band[i])
    rings, U = [], []
    for k, at in enumerate(x):
        a, b = seams[i](at), seams[i + 1](at)
        z = under(at)
        # From its +y side over the top to -y and back underneath: (y, z, how light).
        inner = [(0, .165, .02), (.015, .222, .30), (.028, TOP, .95)]  # The seam: a dark, narrow, closed groove.
        outer = [(0, .190, 1.), (.006, .220, 1.), (.032, TOP, 1.)]
        left = [(b - d, h, w) for d, h, w in (inner if i < 2 else outer)]
        right = [(a + d, h, w) for d, h, w in (inner if i > 0 else outer)][::-1]
        low = [(a, z + .10, .3), (a, z, .5)] if i > 0 else [(a + .004, z + .045, .85), (a + .040, z, .6)]
        low += [(b, z, .5), (b, z + .10, .3)] if i < 2 else [(b - .040, z, .6), (b - .004, z + .045, .85)]
        sway = .010 + .010 * np.sin(2.3 * at + i) + .045 * np.exp(-((at + .62) / .035) ** 2) * (i == 0)  # Below the landing the sides are crooked, with one bite.
        if i == 0:
            low[0] = (low[0][0] + sway, low[0][1] + sway, low[0][2])
            low[1] = (low[1][0] + sway, *low[1][1:])
        elif i == 2:
            low[1] = (low[1][0] - sway, *low[1][1:])
            low[-1] = (low[-1][0] - sway, *low[-1][1:])
        ring = left + [(b - .10, TOP, 1.), (a + .10, TOP, 1.)] + right + low
        q = np.array([(at, y, h) for y, h, _ in ring])
        s = -1 if k == 0 else 1
        if in_band[k]:
            q[:, 0] += .011 * np.sin(np.arange(12) * 2.3 + i * 2 + k)  # Painted by hand.
        if k in (0, n - 1):  # Sawn by hand: the end leans in towards its foot, and its rim is worn.
            q[:, 0] -= s * (TOP - q[:, 2]) * (.10 + .07 * np.sin(5 * q[:, 1] + i * 2 + k))
            q[:, 2] -= np.where(q[:, 2] > .239, .020, 0) - np.where(q[:, 2] < .1, .012, 0)
        light = np.array([w for *_, w in ring])
        if k < 3 or k > n - 4:  # Where a longer board stands out past its neighbour.
            light[np.arange(12) > 7] = np.maximum(light[np.arange(12) > 7], .62)
        rings.append((q, light))
    P = np.concatenate([q for q, _ in rings])
    shade = np.concatenate([w for _, w in rings])
    m = 12
    Q = p.tube_quads(n, m)
    face, bay = np.arange(len(Q)) % m, np.arange(len(Q)) // m  # faces 7 and 8: the -y side, 10 and 11: the +y side, 9: below.
    keep = ~((np.isin(face, (7, 8)) & (i > 0) | np.isin(face, (10, 11)) & (i < 2)) & (bay > 1) & (bay < n - 3))
    # The top lies in one calm stretch of the picture, each side in a strip with more grain.
    top = seams[i + 1](P[:, 0]) - P[:, 1]
    uv = atlas("wall" + "250"[i], "1+1", P[:, 0] + 1.80, .022 + np.clip(top, 0, .575))[Q]
    side = np.isin(face, (0, 6, 7, 8, 10, 11))
    uv[side] = atlas("trim" + "012"[i], "1+1", P[:, 0] + 1.90, .06 + (TOP - P[:, 2]) * 1.2)[Q[side]]
    k0 = int(np.where(in_band)[0][0])
    painted = (bay == k0) & (face != 9)
    for mask, code in ((keep & ~painted, WOOD), (keep & painted, PAINT_A)):
        p.add(P, Q[mask], tone, code - .25, uv[mask], "seat", shade)
    for k, sign in ((0, -1), (n - 1, 1)):
        q = rings[k][0]
        middle = q.mean(0) + (sign * .006, 0, 0)
        V = np.r_[q, middle[None]]
        j = np.arange(m)
        f = np.stack([j, np.roll(j, -1), np.full(m, m), np.full(m, m)], 1)
        f = f if sign > 0 else f[:, [1, 0, 2, 3]]
        euv = atlas("plank" + str(i), "0+1" if sign > 0 else "0-1", V[:, 1] - V[:, 1].min() + .01, .012 + (V[:, 2] - V[:, 2].min()) * .5)
        p.add(V, f, tone, WOOD + .25, euv[f], "ends", np.r_[np.maximum(rings[k][1], .62), .9])

knee = 2.44
for sx in (-1, 1):
    for sy in (-1, 1):
        foot, top = np.array([sx * HANG, sy * FEET, TOP]), np.array([sx * HANG + .012 * sy, sy * .062, knee])
        way = unit(top - foot)
        twisted(p, line(foot - way * .23, top + way * .10, .112, (.012 * sx * sy, -.010 * sy, 0)), .073, .66, phase=sx + sy, label="legs")
        p.turned((foot[0], foot[1], TOP), Z, [(.128, .003), (.050, .004)], 9, IRON, (0,), .30, "plate")
        low = foot - way * (TOP - .035) / way[2]
        knot(p, low, -Z, [(.080, -.022), (.142, .016), (.146, .066), (.098, .112), (.010, .126)], phase=sx * 2 + sy, label="stopper")
    # The two legs come together under a fat binding.
    mid = np.array([sx * HANG, 0, 0])
    t = np.linspace(0, tau * 1.12, 15)
    wrap = [mid + (.118 * np.cos(q), .168 * np.sin(q), 2.330 + .035 * q / tau) for q in t + sx]
    wrap[0], wrap[-1] = (mid * (1, 1, 0) + (w - mid) * (.4, .4, 1) for w in (wrap[0], wrap[-1]))  # Its ends are tucked in.
    twisted(p, wrap, .072, .56, label="binding", taper=True)
    knot(p, (sx * HANG, 0, 0), Z, [(.030, 2.400), (.178, 2.440), (.196, 2.530), (.150, 2.630), (.068, 2.700)], lobes=4, phase=sx, label="join")
    tail(p, [mid + (0, -.10 * sx, 2.52), mid + (.05 * sx, -.215 * sx, 2.50), mid + (.08 * sx, -.265 * sx, 2.38), mid + (.075 * sx, -.262 * sx, 2.20)], .058)
    # Up to the beam. It ends inside the lashing, a little into the wood, at every slant of the swing.
    twisted(p, line((sx * HANG, 0, 2.60), (sx * HANG, 0, PIVOT - .185), .128, (.022 * sx, .012, 0)), .092, .80, fat=True, phase=.4 * sx, label="rope")
    knot(p, (sx * HANG, 0, PIVOT), -Z, [(.092, .335), (.160, .380), (.166, .445), (.122, .515), (.070, .556)], phase=sx, label="hitch")



def room(p):
    """Rope and iron need no picture, but a little room in the empty corner keeps their light sound."""
    for uv in p.U:
        if np.all(uv == .97):
            uv[:] = [[.96, .96], [.99, .96], [.99, .99], [.96, .99]]


room(p)
plain, write = export_as("PlankSwing", 3700)
try:
    kit.mesh = write
    p.finish(reach=.30, darkest=.32)
finally:
    kit.mesh = plain

# ---------------------------------------------------------------- the beam
p = Prop("CarvedSwingBeam", 92, stands=False)
corner = np.array([(-.62, 1), (.60, 1), (1, .62), (1, -.60), (.62, -1), (-.60, -1), (-1, -.62), (-1, .60)])  # (y, z), going round.


def section(x):
    """The timber at x: thick at one end, crooked all along, worn round where the ropes lie."""
    x = float(x)
    size = .222 - .008 * x
    worn = np.exp(-((abs(x) - HANG) / .20) ** 4)
    hewn = np.array([np.sin(3.1 * x + k * 2.1) + .7 * np.sin(6.7 * x + k * 4.4) for k in range(8)])[:, None]
    q = corner * size * (1 + .050 * hewn * (1 - worn)) * (1 - .04 * worn)
    a = .10 * np.sin(1.1 * x)  # A slow twist.
    q = q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    bow = np.cos(np.pi * x / (2 * HANG))  # Crooked, but its middle passes through both places it is hung from.
    return np.c_[np.full(8, x), q[:, 0] - .055 * bow, q[:, 1] - .022 * bow]


xs = np.array([-2.2, -2.155, -1.80, -1.55, -1.14, -.70, -.28, .20, .66, 1.14, 1.55, 1.80, 2.155, 2.2])
rings = np.array([section(x) for x in xs])
for k, s in ((0, -1), (-1, 1)):  # Rough-hewn ends.
    m = rings[k].mean(0)
    rings[k] = m + (rings[k] - m) * .90
    rings[k][:, 0] = s * (2.2 - np.array([.0, .03, .055, .02, .0, .035, .05, .01])[::s])
    rings[k + s * -1 if k == 0 else -2][:, 0] -= s * np.array([.0, .05, .07, .02, .0, .04, .06, .02])[::s]
P = rings.reshape(-1, 3)
Q = p.tube_quads(len(xs), 8)[:, ::-1]
face = np.arange(len(Q)) % 8
for f in range(8):  # Each big side and the chamfer after it share one stretch of the picture.
    q = Q[face == f]
    side = f // 2
    h = np.linalg.norm(rings[:, (f + 1) % 8] - rings[:, f], axis=1)
    v = np.zeros(len(P))
    base = .03 if f % 2 == 0 else .33
    v[np.arange(len(xs)) * 8 + f], v[np.arange(len(xs)) * 8 + (f + 1) % 8] = base, base + h
    p.add(P, q, (.30, .10, .38, .20)[side], WOOD - .25, atlas("trim" + "0120"[side], "1+1", (P[:, 0] + 2.2) * .94, v)[q], "timber", .9 if f % 2 else 1.)
for k, s in ((0, -1), (len(xs) - 1, 1)):
    V = np.r_[rings[k], rings[k].mean(0)[None] - (s * .012, 0, 0)]
    j = np.arange(8)
    f = np.stack([j, np.roll(j, -1), np.full(8, 8), np.full(8, 8)], 1)
    f = f if s > 0 else f[:, [1, 0, 2, 3]]
    f = f[:, [1, 0, 2, 3]]
    p.add(V, f, .45, WOOD + .25, atlas("post0", "0+1", V[:, 1] + .23, V[:, 2] + .23)[f], "sawn", np.r_[np.full(8, .95), .55])

for s in (-1, 1):
    # A forged band, with a bolt through from front to back.
    x0, wide, thick = 1.94 * s, .095, .034
    here = section(x0)
    c = here.mean(0)
    out = np.array([unit(v) for v in here - c])
    profile = [(-wide, -.012, .5), (-wide, thick * .62, .9), (-wide * .72, thick, .55), (wide * .72, thick, .55), (wide, thick * .62, .9), (wide, -.012, .5)]
    G = np.array([[section(x0 + a + .010 * np.sin(j * 2.4))[j] + out[j] * o * 1.12 for a, o, _ in profile] for j in range(8)])
    i = np.arange(48).reshape(8, 6)
    n = np.roll(i, -1, 0)
    q = np.stack([i[:, :-1], i[:, 1:], n[:, 1:], n[:, :-1]], -1).reshape(-1, 4)
    a, b, d = G.reshape(-1, 3)[q[2, [0, 1, 3]]]
    if np.cross(b - a, d - a) @ out[0] < 0:
        q = q[:, ::-1]
    p.add(G.reshape(-1, 3), q, np.tile([t for *_, t in profile], 8), IRON, label="band")
    for sy in (-1, 1):
        at = (x0, c[1] + sy * (abs(here[:, 1] - c[1]).max() + thick - .004), c[2] + .01 * sy)
        p.turned(at, sy * Y, [(.052, -.01), (.050, .018), (.030, .032), (.001, .034)], 6, IRON, (1,), .42, "bolt")

    # The lashing: turns that hug the worn timber, with both ends tucked under.
    r, turns = .084, 2.15
    t = np.linspace(0, turns, 34)
    C = []
    for q in t:
        x = s * HANG + (q / turns - .5) * .20
        ring = section(s * HANG)[:, 1:]
        ring = ring + np.array([unit(v) for v in ring]) * r * .96
        ring = np.r_[ring, ring[:1]]
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]
        a = ((q + .30) % 1) * far[-1]
        C.append((x, np.interp(a, far, ring[:, 0]), np.interp(a, far, ring[:, 1])))
    for k in (0, -1):  # Tucked under, so nobody looks into the end.
        C[k] = (C[k][0], C[k][1] * .62, C[k][2] * .62)
    twisted(p, C, r, .66, label="lashing", taper=True)

p.solids.append([(x, y, z) for x in (-2.2, 2.2) for y in (-.25, .25) for z in (-.25, .25)])
room(p)
plain, write = export_as("SwingBeam", 1300)
try:
    kit.mesh = write
    p.finish(reach=.30, darkest=.32)
finally:
    kit.mesh = plain

common = dict(fixed_wear=True, weathered=.19, rust="873e20", iron="1f3043", iron_edge="849cb2", rough_iron=.29, rusty=.43,
              rope_low="452816", rope_high="c89d64", damp=0.)
look("CarvedSwing", wood="8a4a24", grey_wood="ba8246", silver="c28a50", under="85431f", paint_a="27807c", paint_c="b34a2c",
     half_long=1.70, nails_at="v-1.35,1.35,99", worn=.95, salt=.21, depth=.62, **common)
look("CarvedSwingBeam", wood="673a24", grey_wood="8f5a38", silver="a87048", under="5a2e1c", paint_c="b34a2c",
     half_long=2.20, nails_at="v-1.94,1.94,99", worn=.6, salt=.12, depth=1.1, **common)
