"""The survey of the village's land: where ground, steps, slopes, lanes and houses are, read from Tools/build_village.py by itself.

Used by village_ground_mesh.py, which is the one to run, in Blender. Nothing here is typed in twice: the level builder's own pieces are
listened to while it lays them out, so a new step, slope, boulder or lane arrives here by running the mesh script again.
Places are map places as there: x east, y north, height up, which is also Blender's own way round.

  solids()    every piece of land: an outline, a flat or sloping top
  walls()     every line where the ground drops, as one smooth line with its top and foot, the open air on its right
  maps()      two pictures of the whole land from above, one for the turf shader and one for the scatter
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import build_village as village                 # noqa: E402
from ground_textures import OUT, field, smooth  # noqa: E402

LIFT = 0.012                    # The turf lies this far over the solid ground.
SEA = -3.0                      # Rock faces by the water go down to here.
WEST, NORTH = -74.0, 72.0       # The maps' north-west corner, and their size in metres. The same numbers are in Turf.gdshader and VillageGrowth.cs.
SIZE, PX = (172.0, 142.0), 12
END_NORTH, END_EAST = 69.9, 95.9  # The level's two straight ends, behind the hills. Nobody sees them.


def inside(P, poly):
    P, poly = np.atleast_2d(P), np.asarray(poly, float)
    hit = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(poly, np.roll(poly, -1, 0)):
        if ay != by:
            hit ^= ((ay > P[:, 1]) != (by > P[:, 1])) & (P[:, 0] < (bx - ax) * (P[:, 1] - ay) / (by - ay) + ax)
    return hit


# ---------------------------------------------------------------- what the builder lays out


class Solid:
    """One piece of land. plane = (a, b, c) for the height a x + b y + c, kept between low and high."""

    def __init__(s, name, outline, low, high, plane=None, cuts=()):
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(outline, outline[1:] + outline[:1]))
        s.name, s.outline, s.low, s.high = name, np.array(outline if area > 0 else outline[::-1], float), low, high
        s.plane, s.cuts = plane or (0, 0, high), [np.array(c, float) for c in cuts]

    def top(s, P):
        return np.clip(P[:, 0] * s.plane[0] + P[:, 1] * s.plane[1] + s.plane[2], s.low, s.high)

    def holds(s, P):
        on = inside(P, s.outline)
        for c in s.cuts:
            on &= ~inside(P, c)
        return on


def listen():
    """Runs the level builder's layout, writes nothing, and notes what goes where."""
    got = dict(solids=[], lanes=[], bare=[], houses=[], trees=[], beach=None, hay=None)
    was = {k: getattr(village, k) for k in ("prism", "wedge", "lane", "house", "deck", "tree", "rest", "mark", "model")}
    square = lambda x, y, size, turn, more=0.0: [village.toward(x, y, turn, u * (size[0] / 2 + more), v * (size[1] / 2 + more)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    disc = lambda x, y, r: [(x + r * math.cos(k * 0.5236), y + r * math.sin(k * 0.5236)) for k in range(12)]

    def prism(path, points, low, high, color, cuts=(), collide=True):
        if path == "Land/Beach":
            got["beach"] = list(points)
        elif path == "Lanes/Hayfield":
            got["hay"] = list(points)
        elif path.startswith(("Land/", "Rocks/", "Island/")) and collide:
            got["solids"].append(Solid(path.split("/")[1], list(points), low, high, None, [c for c, _ in cuts]))
        elif path == "Wharf/Deck":
            got["bare"].append(list(points))
        return was["prism"](path, points, low, high, color, cuts, collide)

    def wedge(path, a, b, wide, base, color="Lane"):
        shape = village.strip(a[:2], b[:2], wide)
        if path.startswith("Lanes/"):
            d = np.array([b[0] - a[0], b[1] - a[1]], float)
            fall = (b[2] - a[2]) * d / (d @ d)
            got["solids"].append(Solid(path.split("/")[1], shape, min(a[2], b[2]), max(a[2], b[2]), (*fall, a[2] - fall @ np.array(a[:2]))))
            got["lanes"].append([a[:2], b[:2]])
        else:
            got["bare"].append(shape)
        return was["wedge"](path, a, b, wide, base, color)

    def lane(name, *points):
        got["lanes"].append(list(points))
        return was["lane"](name, *points)

    def house(name, x, y, size, turn, *more, **rest):
        got["houses"].append(square(x, y, size, turn))
        return was["house"](name, x, y, size, turn, *more, **rest)

    def deck(path, x, y, size, top, turn=0.0, *more, **rest):
        got["bare"].append(square(x, y, size, turn))
        return was["deck"](path, x, y, size, top, turn, *more, **rest)

    def tree(i, x, y, base, rng):
        got["trees"].append((x, y, base))
        return was["tree"](i, x, y, base, rng)

    def rest(name, x, y, way, high=None):
        got["bare"].append(disc(x, y, 1.5))
        return was["rest"](name, x, y, way, high)

    def mark(number, name, x, y, text, high=None):
        got["bare"].append(disc(x, y, 2.2))
        return was["mark"](number, name, x, y, text, high)

    def model(name, scene, x, y, turn, high=None):
        got["bare"].append(disc(x, y, 3.6))
        return was["model"](name, scene, x, y, turn, high)

    new = dict(prism=prism, wedge=wedge, lane=lane, house=house, deck=deck, tree=tree, rest=rest, mark=mark, model=model)
    for k, f in new.items():
        setattr(village, k, f)
    try:
        village.group("Checkpoints", "Stations", "Motes", "Beacons", "Heals")
        village.land()
        village.village()
        village.wharf()
        village.island()
        village.places()
    finally:
        for k, f in was.items():
            setattr(village, k, f)
        village.nodes.clear()
    got["bare"].append(disc(-58, 0, 5.2))        # The ruin.
    got["bare"].append(disc(*village.TOWER, 11.0))
    return got


LAID = listen()
SOLIDS = LAID["solids"]
NAMES = [s.name for s in SOLIDS]


def highest(P):
    """Which solid he would stand on at each place, -1 for the sea, and how high it is."""
    P = np.atleast_2d(np.asarray(P, float))
    who, high = np.full(len(P), -1), np.full(len(P), SEA)
    for i, s in enumerate(SOLIDS):
        on = s.holds(P)
        z = s.top(P)
        better = on & (z > high + 1e-6)
        who[better], high[better] = i, z[better]
    return who, high


# ---------------------------------------------------------------- walls


class Wall:
    """One line where the ground drops. Every array has one entry per place along it: p, out (away from the rock), u (metres along), top, foot,
    full (0 no lip, 1 a whole one), hi and lo (the solid above and below). fine = the size of its rock's mesh, scale = how much bigger its rock is."""


def spin(a, reach, closed):
    """A soft running average along a line. An open line keeps its ends."""
    k = np.ones(2 * reach + 1) / (2 * reach + 1)
    pad = ((reach, reach),) + ((0, 0),) * (a.ndim - 1)
    q = np.pad(a, pad, mode="wrap") if closed else np.pad(a, pad, mode="reflect", reflect_type="odd")
    return np.stack([np.convolve(q[:, i], k, "valid") for i in range(a.shape[1])], 1)


def look(name):
    """(size of the rock's mesh, scale of the rock, how round the corners are, most lip) for the walls under one solid."""
    if name.startswith("Hill"):
        return 0.50, 2.4, 1.0, 1.9
    if name == "Cliff":
        return 0.29, 1.7, 0.5, 1.4
    if name.startswith("Sunker"):
        return 0.17, 1.0, 0.5, 0.4
    if name == "Shore":
        return 0.15, 1.0, 0.30, 0.45
    if name in ("Step4", "ToWharf", "ToPoint", "ToBeach"):
        return 0.074, 1.0, 0.30, 1.0
    if name in ("Step9", "ToVillage", "ToFields", "Top") or name.startswith("Boulder"):
        return 0.10, 1.0, 0.30, 1.0
    return 0.12, 1.0, 0.30, 1.0


def walls(delaunay):
    """Cuts the land along all outlines at once, then keeps the lines where the two sides differ in height."""
    V, E = [], []
    for s in SOLIDS:
        for ring in [s.outline, *s.cuts]:
            n = len(V)
            V += [tuple(p) for p in ring]
            E += [(n + i, n + (i + 1) % len(ring)) for i in range(len(ring))]
    V, F = delaunay(V, E)
    who, _ = highest(V[F].mean(1))
    side = {(int(a), int(b)): int(w) for f, w in zip(F, who) for a, b in zip(f, np.roll(f, -1))}
    top_of = lambda w, P: SOLIDS[w].top(np.atleast_2d(P)) if w >= 0 else np.full(len(np.atleast_2d(P)), SEA)
    found = {}
    for (a, b), w in side.items():
        o = side.get((b, a), -1)
        if w < 0 or w == o or (V[[a, b], 1] > END_NORTH).all() or (V[[a, b], 0] > END_EAST).all():
            continue
        tops, feet = top_of(w, V[[a, b]]), top_of(o, V[[a, b]])
        if (tops - feet).max() > 0.05 and (tops - feet).min() > -0.05:
            found.setdefault(a, []).append((a, b, w, o, tops, feet))
    left = [e for es in found.values() for e in es]
    free = {id(e) for e in left}
    ends = {}
    for e in left:
        ends.setdefault(e[1], []).append(e)

    def follow(e, onward):
        near, k, m = (found.get(e[1], []), 1, 0) if onward else (ends.get(e[0], []), 0, 1)
        fit = [f for f in near if id(f) in free and abs(f[4][m] - e[4][k]) < 0.05]
        same = [f for f in fit if f[2] == e[2]]
        return (same or fit or [None])[0]

    out = []
    for e in left:
        if id(e) not in free:
            continue
        chain = [e]
        free.remove(id(e))
        while (f := follow(chain[-1], True)) is not None:
            chain.append(f)
            free.remove(id(f))
        closed = chain[-1][1] == chain[0][0]
        while not closed and (f := follow(chain[0], False)) is not None:
            chain.insert(0, f)
            free.remove(id(f))
        out.append(line(chain, V, closed, len(out)))
    return out


def line(chain, V, closed, seed):
    w = Wall()
    long = [np.linalg.norm(V[b] - V[a]) for a, b, *_ in chain]
    main = max({c[2] for c in chain}, key=lambda i: sum(l for l, c in zip(long, chain) if c[2] == i))
    w.name, w.seed, w.closed = SOLIDS[main].name, seed, closed
    w.fine, w.scale, round_, most = look(w.name)
    step = 0.07 if w.scale == 1 else 0.14
    p, top, foot, hi, lo = [], [], [], [], []
    for (a, b, h, o, tops, feet), l in zip(chain, long):
        n = max(1, int(l / step))
        t = np.arange(n + (b == chain[-1][1] and not closed)) / n
        p.append(V[a] + (V[b] - V[a]) * t[:, None])
        top.append(tops[0] + (tops[1] - tops[0]) * t)
        foot.append(feet[0] + (feet[1] - feet[0]) * t)
        hi.append(np.full(len(t), h))
        lo.append(np.full(len(t), o))
    p, w.top, w.foot, w.hi, w.lo = map(np.concatenate, (p, top, foot, hi, lo))
    reach = min(int(round_ / step), (len(p) - 1) // 2)
    sharp = p
    for _ in range(3):
        p = spin(p, reach, closed)
    # Outside corners turn round. At inside corners the rock would come out over the solid shape, and the camera would go into it.
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    out = np.stack([d[:, 1], -d[:, 0]], 1)
    p = p - out * np.maximum(((p - sharp) * out).sum(1) - 0.03, 0)[:, None]
    if closed:                                                    # The first place comes again at the end, so that the mesh closes.
        p, w.top, w.foot, w.hi, w.lo = (np.concatenate([a, a[:1]]) for a in (p, w.top, w.foot, w.hi, w.lo))
        q = np.r_[p[-2:-1], p, p[1:2]]
        d = q[2:] - q[:-2]
    else:
        d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    w.p, w.out = p, np.stack([d[:, 1], -d[:, 0]], 1)
    w.u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    drop = w.top - w.foot
    w.full = smooth(0.05, 0.9, drop) * most * np.clip(0.45 + 0.55 * drop / 2.2, 0, 1)
    w.turf = np.array([0.0 if NAMES[h] == "Shore" or NAMES[h].startswith("Sunker") else 1.0 for h in w.hi])
    return w


class Near:
    """The nearest place on any wall, for a few points at a time."""

    def __init__(s, all_walls):
        s.p, s.out, s.hi, s.lo, s.top = (np.concatenate([getattr(w, k) for w in all_walls]) for k in ("p", "out", "hi", "lo", "top"))

    def __call__(s, P):
        P = np.atleast_2d(P)
        at, far = np.zeros(len(P), int), np.zeros(len(P))
        for i in range(0, len(P), 500):
            q = P[i:i + 500]
            d = (q[:, None, 0] - s.p[None, :, 0]) ** 2 + (q[:, None, 1] - s.p[None, :, 1]) ** 2
            at[i:i + 500] = d.argmin(1)
            far[i:i + 500] = np.sqrt(d.min(1))
        return at, far


def region(P, near):
    """Like highest(), but true to the rounded corners of the walls."""
    who, _ = highest(P)
    i, far = near(P)
    out = ((P - near.p[i]) * near.out[i]).sum(1) > 0
    close = far < 0.6
    flip = close & out & (who == near.hi[i])
    who[flip] = near.lo[i][flip]
    flip = close & ~out & (who == near.lo[i])
    who[flip] = near.hi[i][flip]
    return who


# ---------------------------------------------------------------- lanes


def paths():
    """The builder's lanes and slopes, joined end to end, with soft bends."""
    pieces = [[tuple(p) for p in q] for q in LAID["lanes"]] + [[village.START, (72.4, 4.2)], [(-53, -6), (-51, -14), (-45.5, -25), (-42.6, -31.8)]]
    same = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]) < 0.3
    joined = True
    while joined:
        joined = False
        for a in pieces:
            for b in pieces:
                if a is not b and same(a[-1], b[0]):
                    a += b[1:]
                    pieces.remove(b)
                    joined = True
                    break
            if joined:
                break
    out = []
    for q in pieces:
        q = np.array(q, float)
        for _ in range(3):                                        # Cut each corner, by 1.6 m at most.
            new = [q[0]]
            for a, b in zip(q, q[1:]):
                l = np.linalg.norm(b - a)
                t = min(0.25, 1.6 / max(l, 1e-6))
                new += [a + (b - a) * t, a + (b - a) * (1 - t)]
            q = np.array(new + [q[-1]])
        out.append(q)
    return out


# ---------------------------------------------------------------- the maps


class Sheet:
    """A picture of the whole land, 12 pixels to a metre. Row 0 is the north end."""

    def __init__(s):
        s.w, s.h = int(SIZE[0] * PX), int(SIZE[1] * PX)
        s.x = WEST + (np.arange(s.w) + 0.5) / PX
        s.y = NORTH - (np.arange(s.h) + 0.5) / PX

    def window(s, low, high):
        i0, i1 = int(max(0, (low[0] - WEST) * PX)), int(min(s.w, (high[0] - WEST) * PX + 1))
        j0, j1 = int(max(0, (NORTH - high[1]) * PX)), int(min(s.h, (NORTH - low[1]) * PX + 1))
        return slice(j0, j1), slice(i0, i1)

    def points(s, where):
        X, Y = np.meshgrid(s.x[where[1]], s.y[where[0]])
        return np.stack([X.ravel(), Y.ravel()], 1), X.shape

    def poly(s, poly, reach=0.0):
        """Window, inside or not, and the distance to its edge."""
        poly = np.asarray(poly, float)
        where = s.window(poly.min(0) - reach, poly.max(0) + reach)
        P, shape = s.points(where)
        return where, inside(P, poly).reshape(shape), far_from(P, np.r_[poly, poly[:1]]).reshape(shape)

    def stamp(s, into, q, reach):
        """Distance to a line, near it only. into starts at 9."""
        for a, b in zip(q, q[1:]):
            where = s.window(np.minimum(a, b) - reach, np.maximum(a, b) + reach)
            P, shape = s.points(where)
            if P.size:
                into[where] = np.minimum(into[where], far_from(P, np.array([a, b])).reshape(shape))


def far_from(P, q):
    best = np.full(len(P), 1e9)
    for a, b in zip(q, q[1:]):
        ab = b - a
        t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
        best = np.minimum(best, np.hypot(*(P - a - t[:, None] * ab).T))
    return best


class Maps:
    def __init__(s, all_walls):
        sh = s.sheet = Sheet()
        full = (slice(0, sh.h), slice(0, sh.w))
        who, high = np.full((sh.h, sh.w), -1), np.full((sh.h, sh.w), SEA)
        for i, one in enumerate(SOLIDS):
            where = sh.window(one.outline.min(0), one.outline.max(0))
            P, shape = sh.points(where)
            on, z = one.holds(P).reshape(shape), one.top(P).reshape(shape)
            better = on & (z > high[where] + 1e-6)
            who[where] = np.where(better, i, who[where])
            high[where] = np.where(better, z, high[where])
        # The walls: how far away, whether below or above, and the ground on the right side of the rounded line.
        s.edge, s.foot = np.full(who.shape, 9.0), np.full(who.shape, 9.0)
        for w in all_walls:
            for k in range(0, len(w.p), 2):
                where = sh.window(w.p[k] - 2.2, w.p[k] + 2.2)
                X, Y = sh.x[where[1]][None] - w.p[k][0], sh.y[where[0]][:, None] - w.p[k][1]
                d, below = np.hypot(X, Y), X * w.out[k][0] + Y * w.out[k][1] > 0
                near = d < np.minimum(s.edge[where], s.foot[where]) + 0.03
                fix = near & (d < 0.6)
                a, b = w.hi[k], w.lo[k]
                for old, new, on in ((a, b, fix & below), (b, a, fix & ~below)):
                    on = on & (who[where] == old)
                    if on.any():
                        who[where] = np.where(on, new, who[where])
                        P, shape = sh.points(where)
                        high[where] = np.where(on, SOLIDS[new].top(P).reshape(shape) if new >= 0 else SEA, high[where])
                if w.top[k] - w.foot[k] < 0.3:
                    continue
                s.edge[where] = np.where(~below, np.minimum(s.edge[where], d), s.edge[where])
                if w.top[k] - w.foot[k] > 0.35 and w.lo[k] >= 0:
                    s.foot[where] = np.where(below, np.minimum(s.foot[where], d), s.foot[where])
        s.who, s.high = who, high
        s.lane = np.full(who.shape, 9.0)
        for q in paths():
            sh.stamp(s.lane, q, 2.6)
        s.house, s.within = np.full(who.shape, 9.0), np.zeros(who.shape, bool)
        for q in LAID["houses"]:
            where, on, d = sh.poly(q, 2.0)
            s.house[where] = np.minimum(s.house[where], np.where(on, 0, d))
            s.within[where] |= on
        s.bare = s.within.copy()
        for q in LAID["bare"]:
            where, on, d = sh.poly(q, 0.3)
            s.bare[where] |= on | (d < 0.12)
        X, Y = np.meshgrid(sh.x, sh.y)
        f = lambda seed, n, size: field(seed, n, n)(X / size, Y / size)
        s.rough = f(71, 211, 1.1) * 0.24 + f(72, 499, 0.45) * 0.10
        s.patchy = smooth(0.05, 0.55, f(91, 131, 1.7))
        broad = f(83, 41, 9.0) * 0.6 + f(84, 67, 4.1) * 0.4
        name_is = lambda *names: np.isin(who, [i for i, n in enumerate(NAMES) if n.startswith(names)])
        low, islet, sunk = name_is("Shore"), name_is("Top"), name_is("Sunker")
        # Earth: the lanes, and the shore away from the foot of the steps. A lane never cuts through a lip.
        earth = smooth(0.32, -0.32, s.lane - 1.35 + s.rough) * smooth(0.25, 0.75, s.edge + s.rough * 0.3)
        where, on, d = sh.poly(LAID["beach"], 2.0)
        sand = np.zeros(who.shape)
        sand[where] = smooth(-0.7, 0.7, np.where(on, d, -d) + 2.6 * s.rough[where])
        slope = np.isin(who, [i for i, one in enumerate(SOLIDS) if one.plane[:2] != (0, 0)])
        sand *= np.where(low, 1, slope * smooth(1.3, 0.2, high + 1.5 * s.rough))   # Blown a little way up the slope.
        reach = 1.9 - 1.1 * sand
        shore = smooth(-0.35, 0.35, s.foot - reach + 2.2 * s.rough)
        west = smooth(-0.15, 0.25, broad + 0.05 - 0.09 * (Y - 8))   # North of the point the shore is a green strip.
        s.earth = np.where(low, np.maximum(shore * west, earth), earth)
        s.earth = np.where(sunk, 1.0, np.where(slope, np.maximum(s.earth, sand), s.earth))
        # What the bare ground is: 0 earth, 0.5 flat red rock, 1 sand.
        point = smooth(-34, -40, X + 5 * broad) * smooth(4, -2, Y + 5 * broad)
        slab = np.maximum(point * smooth(-0.5, -0.1, broad + 0.2) * smooth(0.6, 1.5, s.lane), smooth(1.4, 0.7, s.edge + 1.2 * s.rough) * (1 - sand))
        s.kind = np.where(low, np.maximum(sand, 0.5 * slab), sand)
        s.kind = np.where(sunk | (name_is("Shore") & (Y < -40) & (X < -10)), 0.5, s.kind)   # The rock round the lighthouse.
        # The edges hang out over the water, so the pictures go on a little past the land.
        empty = who < 0
        for _ in range(10):
            for grid in (s.earth, s.kind):
                q = np.pad(np.where(empty, -1, grid), 1, constant_values=-1)
                grid[empty] = np.maximum.reduce([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]])[empty]
            q = np.pad(~empty, 1)
            empty &= ~(q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
        s.earth, s.kind = np.maximum(s.earth, 0), np.maximum(s.kind, 0)
        shade = 1 - 0.55 * smooth(0.75, 0.0, s.house)
        shade = np.minimum(shade, 1 - 0.55 * smooth(1.0, 0.0, s.foot))
        s.shade = shade
        s.dry = np.clip(0.45 + 0.22 * f(81, 97, 2.6) + 0.10 * f(82, 251, 1.0) + 0.30 * broad + 0.25 * s.earth, 0, 0.82)
        where, on, d = sh.poly(LAID["hay"], 1.0)
        hay = smooth(-0.5, 0.5, np.where(on, d, -d) + 1.6 * s.rough[where])
        s.hay = np.zeros(who.shape)
        s.hay[where] = hay
        hay = hay * (0.95 + 0.05 * np.clip(1.6 * broad[where] + 1.2 * s.rough[where], -1, 1))
        s.dry[where] = np.maximum(s.dry[where], hay)
        s.broad, s.islet = broad, islet

    def at(s, grid, P):
        P = np.atleast_2d(P)
        i = np.clip(((P[:, 0] - WEST) * PX).astype(int), 0, s.sheet.w - 1)
        j = np.clip(((NORTH - P[:, 1]) * PX).astype(int), 0, s.sheet.h - 1)
        return grid[j, i]

    def dark(s, stones):
        """Soft dark round loose stones."""
        for x, y, size, *_ in stones:
            where = s.sheet.window((x - 1.7 * size, y - 1.7 * size), (x + 1.7 * size, y + 1.7 * size))
            d = np.hypot(s.sheet.x[where[1]][None] - x, s.sheet.y[where[0]][:, None] - y)
            s.shade[where] *= 1 - (0.4 if size > 0.13 else 0.22) * smooth(1.6 * size, 0.8 * size, d)

    def write(s, stones):
        s.dark(stones)
        picture("Village_Mask", s.earth, s.shade, s.dry, s.kind)
        near = np.full(s.who.shape, 9.0)
        for x, y, size, *_ in stones:
            if size > 0.13:
                where = s.sheet.window((x - 1, y - 1), (x + 1, y + 1))
                near[where] = np.minimum(near[where], np.hypot(s.sheet.x[where[1]][None] - x, s.sheet.y[where[0]][:, None] - y) - size)
        # What grows where. Thick against walls, stones and the steps' feet; thin where he runs; nothing near an edge or on a lane.
        lush = smooth(-0.2, 0.7, s.broad)
        grass = (0.05 + (0.10 + 0.14 * lush) * s.patchy + 0.8 * smooth(1.0, 0.15, s.house) + 0.9 * smooth(0.8, 0.1, s.foot) + 0.8 * smooth(0.5, 0.05, near)
                 + 0.25 * smooth(0.05, 0.3, s.earth) * smooth(0.6, 0.35, s.earth))
        up = s.who >= 0
        high = np.isin(s.who, [i for i, n in enumerate(NAMES) if n.startswith(("Hill", "Cliff", "Boulder"))])
        clear = smooth(0.50, 0.30, s.earth) * smooth(0.55, 0.80, s.edge) * ~s.bare * up * (1 - 0.95 * s.hay)
        X, Y = np.meshgrid(s.sheet.x, s.sheet.y)
        clear = clear * (X < END_EAST - 1) * (Y < END_NORTH - 1)
        q = np.pad(clear, 2)                                      # A plant may stand a pixel beside the place that was looked up.
        clear = np.minimum.reduce([q[2 + j:q.shape[0] - 2 + j, 2 + i:q.shape[1] - 2 + i] for i in (-2, 0, 2) for j in (-2, 0, 2)])
        flowers = (0.9 * smooth(1.8, 0.5, s.house) + 0.8 * smooth(1.2, 0.3, s.foot) + 0.30 * s.patchy * lush) * smooth(0.30, 0.10, s.earth) * smooth(0.9, 1.3, s.edge) * ~high
        tall = np.clip((s.high + 4) / 40, 0, 1) * 65535
        two = lambda a: a[::2, ::2]
        whole = np.floor(tall / 256)
        picture("Village_Grow", two(np.clip(grass, 0, 1) * clear), two(np.clip(flowers, 0, 1) * clear), two(whole / 255), two((np.floor(tall) - whole * 256) / 255))


def picture(name, *channels):
    a = (np.clip(np.stack(channels, -1), 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    rows = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    (OUT / f"{name}.png").write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows, 9)) + part(b"IEND", b""))
    print("LAND wrote", name, w, h)
