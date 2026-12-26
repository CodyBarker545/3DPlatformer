"""The mooring post: a fat, twisted old log, waisted where ropes have rubbed it, a split running down from its sawn top, a beaten iron band knocked askew, and four turns of thick rope with the end lying on the deck.
CarvedPostBare is the same post without the rope. Both share one look. About 1 m across, its landing 1.42 m up; it goes on 1 m under the deck.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedPost.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import DARK, IRON, K, PAINT_A, PX, ROPE, SIZE, SPOT, WOOD, Z, Prop, look, smooth, unit  # noqa: E402

TOP, FOOT, THICK = 1.42, -1.0, .10   # Where he lands, how deep it goes, and how thick the outer slabs are.
SPLIT = math.radians(-100)           # The big split, toward the front.
rad = math.radians


def fat(z):
    """How thick the log is at that height: worn thin where the ropes run, its head beaten out."""
    z = np.asarray(z, float)
    return .455 - .050 * np.exp(-((z - .62) / .34) ** 2) + .020 * smooth(1.0, 1.35, z) + .025 * smooth(.25, -.05, z)


def lumps(a, z):
    """No log is round."""
    return .016 * np.sin(2 * a + 1.3 + z * .8) + .009 * np.sin(3 * a - z * 2.1) + .006 * np.sin(5 * a + z * 4)


def twist(a, z):
    """The grain winds round it a little."""
    return .16 * (z - .7) + .035 * np.sin(z * 4.2 + 2 * a)


def band(p, C, O, wide, thick, face):
    """Beaten iron along a path: its face and its edges are pieces of their own, so its corners stay crisp. wide = its two edges at each point. face = how far in or out the face is beaten, for each point and each of five places across."""
    T = np.gradient(C, axis=0)
    W = np.cross(T / np.linalg.norm(T, axis=1, keepdims=True), O)
    lo, hi = wide
    e = .013
    n = len(C)
    q = np.linspace(0, 1, 5)
    G = np.stack([C + W * (lo + e + (hi - lo - 2 * e) * k)[:, None] + O * (thick + face[:, j])[:, None] for j, k in enumerate(q)], 1)
    edge = lambda w, o: (C + W * w[:, None] + O * np.broadcast_to(o, n)[:, None])
    strips = [(np.stack([edge(lo, -.03), edge(lo, thick - e + face[:, 0])], 1), (.15, .7)), (np.stack([edge(lo, thick - e + face[:, 0]), G[:, 0]], 1), (1., .9)), (G, (.62, .25, .15, .25, .62)),
              (np.stack([G[:, -1], edge(hi, thick - e + face[:, -1])], 1), (.9, 1.)), (np.stack([edge(hi, thick - e + face[:, -1]), edge(hi, -.03)], 1), (.7, .15))]
    for S, tone in strips:
        i = np.arange(n * S.shape[1]).reshape(n, -1)
        p.add(S.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), np.tile(tone, n), IRON, label="iron")


def bolt(p, at, out, r, turn):
    """A forged head: seven uneven corners, a flat beaten crown."""
    out = unit(out)
    a = unit(np.cross(out, Z))
    b = np.cross(out, a)
    t = turn + np.arange(7) * math.tau / 7
    k = 1 + .12 * np.sin(t * 2 + turn * 5)
    rings = [np.asarray(at) + out * h + (a * np.cos(t)[:, None] + b * np.sin(t)[:, None]) * (r * f * k)[:, None] for f, h in ((1.1, -.02), (1.0, r * .45), (.72, r * .72), (.05, r * .74))]
    for i, tone in enumerate(((.2, .8), (1., .75), (.6, .3))):
        p.add(np.concatenate(rings[i:i + 2]), p.tube_quads(2, 7), np.repeat(tone, 7), IRON, label="bolt")


def carved(name, along, across):
    """As the kit's piece(), but cut across its width too, because here a wide piece is rolled round a log."""
    t = K[name]
    P, N, Q, kinds, U = t.grid((across, along), 1)
    kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
    uv = np.zeros((len(Q), 4, 2))
    for k in dict.fromkeys(kinds):
        m = kinds == k
        x, y, lo, turn = SPOT[name, k]
        u = U[Q[m]] - lo
        uv[m] = (np.array([x, y]) + (u[..., ::-1] if turn else u) * PX) / SIZE
    return t.bend(P - N * .004) / (t.L, t.T, t.W), Q, uv


def build(name, roped):
    p = Prop(name, 23)

    def slab(piece, a0, a1, high, tone, flip, slope=0.):
        """A quarter or so of the outside, from one split to the next."""
        middle, long, turn, wide = (FOOT + high) / 2, high - FOOT, (a0 + a1) / 2, a1 - a0
        P, Q, uv = carved(piece, .40, .17)
        if flip:
            P, Q, uv = P * (-1, 1, 1), Q[:, ::-1], uv[:, ::-1]
        o, a, z = P[:, 1] * THICK, turn + P[:, 2] * wide, P[:, 0] * long + middle
        z = z + slope * P[:, 2] * smooth(high - .25, high, z)   # Snapped off at a slant.
        r = fat(z) + lumps(a, z) - THICK / 2 + o
        a = a + twist(a, z)
        p.add(np.stack([r * np.cos(a), r * np.sin(a), z], 1), Q, tone, WOOD, uv, "wood")   # Halfway between the kit's two marks: standing wood.

    # ---- The log: five slabs with seams between them. The first seam gapes, the others only show as old cracks. A bit of the rim has broken off.
    shares, tones, highs = (1.25, .85, 1.15, .80, 1.05), (.84, .62, .92, .40, .76), (1.400, 1.392, 1.402, 1.396, 1.285)
    a = SPLIT
    for i, (s, tone, high) in enumerate(zip(shares, tones, highs)):
        w = math.tau * s / sum(shares)
        gap0, gap1 = (.045 if i == 0 else -.045), (.045 if i == 4 else -.045)
        slab(f"plank{i % 3}", a + gap0, a + w - gap1, high, tone, i % 2 == 1, .10 if i == 4 else 0.)
        a += w
    around = np.linspace(0, math.tau, 20, endpoint=False)
    p.turned((0, 0, 0), Z, [(float(fat(z)) - .085, z) for z in (-.95, 0, .6, 1.1, 1.30)], 14, DARK, label="inside")

    # ---- Its sawn top: a few fat rings of growth, dished by weather, off the middle.
    def ring(k, z, extra=0.):
        r = (fat(1.38) + lumps(around, 1.38) + extra) * k
        c = np.array([.05, .03]) * (1 - k)
        t = around + twist(around, 1.38)
        return np.c_[r * np.cos(t) + c[0], r * np.sin(t) + c[1], np.full(20, z) + .004 * np.sin(3 * t + k * 9)]
    steps = [(.86, 1.18), (.865, 1.385), (.83, 1.416), (.66, 1.420), (.64, 1.413), (.47, 1.414), (.45, 1.407), (.27, 1.409), (.25, 1.402), (.02, 1.405)]
    for i, tone in enumerate((.22, .95, .85, .25, .70, .2, .90, .25, .60)):
        (k0, z0), (k1, z1) = steps[i], steps[i + 1]
        p.add(np.concatenate([ring(k0, z0), ring(k1, z1)]), p.tube_quads(2, 20), tone, WOOD, label="top")
    for at, long, wide in ((SPLIT + twist(SPLIT, 1.4), .42, .050), (SPLIT + 2.2, .30, .028), (SPLIT + 4.1, .26, .026)):  # Cracks from the middle to the rim.
        d, s = np.array([math.cos(at), math.sin(at), 0]), np.array([-math.sin(at), math.cos(at), 0])
        q = np.linspace(0, 1, 5)
        line = np.array([.03, .02, 1.4235]) + d * (.02 + long * q)[:, None] * .93 + s * (.012 * np.sin(q * 7 + at))[:, None]
        half = s * (wide * (.12 + .88 * q ** 1.4) / 2)[:, None]
        line[-1, 2] -= .012
        p.sheet(np.stack([line - half, line + half], 1), DARK, label="cloth")

    # ---- The iron band: beaten by hand, dented, bitten at its edges, slipped down on one side. Its ends lap and are bolted.
    LOW, BEGIN = rad(-35), rad(-150)

    def at(t, more=0.):
        h = 1.075 - .048 * np.cos(t - LOW)
        r = fat(h) + np.maximum(lumps(t, h), -.004) + .010 + more
        return np.c_[r * np.cos(t), r * np.sin(t), h]
    t = BEGIN + np.linspace(0, math.tau + .42, 46)
    s = t - BEGIN
    rnd = np.random.default_rng(4)
    C = at(t, .038 * smooth(math.tau - .16, math.tau - .02, s))
    O = np.c_[np.cos(t), np.sin(t), np.zeros(len(t))]
    bite = lambda where, wide, deep: deep * np.clip(1 - (np.abs(s - where) / wide) ** 2, 0, 1)
    lo = -.088 + .006 * np.sin(s * 5) + rnd.uniform(-.004, .004, len(t)) + bite(1.05, .17, .030) + bite(3.9, .24, .022)
    hi = .088 + .006 * np.sin(s * 4 + 2) + rnd.uniform(-.004, .004, len(t)) - bite(2.2, .20, .028) - bite(5.3, .15, .034)
    face = rnd.uniform(-.005, .003, (len(t), 5))
    for where, across, wide, deep in ((.75, 1, .20, .016), (1.75, 3, .26, .018), (3.0, 2, .30, .020), (4.55, 1, .22, .016), (5.6, 3, .20, .014)):  # Dents.
        face -= deep * np.exp(-((s - where) / wide) ** 2)[:, None] * np.exp(-((np.arange(5) - across) / 1.3) ** 2)[None]
    C[-1] = C[-2] + (C[-2] - C[-3]) * .12 - O[-1] * .04   # The free end closes against the band under it.
    band(p, C, O, (lo, hi), .036, face)
    for k, (b, up) in enumerate(((BEGIN + math.tau + .20, .0), (BEGIN + 1.45, .012), (BEGIN + 3.45, -.01))):
        q = at(np.array([b]), .075 if k == 0 else .030)[0]
        bolt(p, q + Z * up, (math.cos(b), math.sin(b), .05), (.052, .046, .050)[k], b * 3)

    if roped:
        # ---- The rope: four turns, pulled uneven, then off over the deck in a lazy bend.
        thick, T0, TURNS = .150, rad(70), 4.12
        g = np.linspace(0, math.tau * TURNS, 60)
        n = g / math.tau
        h = .845 - .152 * n + .024 * np.sin(g + .5) + .010 * np.sin(g * 2.3)
        r = fat(h) + lumps(g + T0, h) + .062 + .010 * np.sin(g * 1.7)
        coil = np.c_[r * np.cos(T0 - g), r * np.sin(T0 - g), h]
        coil[0, :2] *= 1.10
        first = coil[0] + unit(coil[0] - coil[1]) * .13 + np.array([math.cos(T0), math.sin(T0), 0]) * .09 + Z * .02
        tail = [(.60, .41, .150), (.80, .53, .085), (1.02, .42, .075), (1.13, .12, .078), (1.14, -.20, .076), (1.26, -.48, .075), (1.48, -.63, .076), (1.70, -.59, .078)]
        p.rope([tuple(first)] + list(map(tuple, coil)) + tail, thick, pitch=.40, sides=5, step=.076)
        # Both its ends are bound with twine, so that they do not come undone.
        for end, way in ((first, unit(first - coil[0])), (np.array(tail[-1]), unit(np.array(tail[-1]) - np.array(tail[-2])))):
            p.turned(end - way * .035, way, [(.070, -.055), (.084, -.045), (.084, -.030), (.078, -.022), (.086, -.012), (.086, .004), (.079, .012), (.085, .022), (.083, .036), (.066, .044)], 9, PAINT_A, tone=.55, label="twine")
            p.turned(end, way, [(.066, -.01), (.088, .040), (.070, .058), (.030, .046), (.002, .050)], 9, ROPE, edge=(1, 2), tone=.35, label="twine")

    def crook(P):
        """It leans, and bends back near its top, so the landing stays over the solid shape."""
        x, y, z = P.T
        on = 1 - smooth(.68, 1.0, np.hypot(x, y)) if roped else 1.   # The rope's end stays where it lies.
        k = np.clip(z / TOP, -.7, 1)
        return np.stack([x + on * (.050 * k + .030 * np.sin(k * math.pi)), y - on * .022 * np.sin(k * math.pi), z], 1)

    p.solid_box((0, 0, TOP / 2), (.84, .84, TOP))   # As the older post's.
    p.finish(crook)


build("CarvedPost", True)
build("CarvedPostBare", False)
look("CarvedPost", weathered=1.0, silver="938d80", under="7a5133", rust="5a3020", moss="6b6e50", grime="33291f", half_long=.71, nails_at="v0.97, 1.02, 99", paint_a="23917f", wood="694f39", grey_wood="8f8472", rope_low="5a412c", rope_high="b0936a",
     iron="3b3436", iron_edge="9a948f", rusty=.4, rough_iron=1.0, worn=.0, salt=.45, damp=.6, damp_height=.30, corner_shade="6b5560", depth=1.6)
