"""Models the whole land of the village: turf and lanes, thick lips, layered red sandstone, loose stones, spruces. Lip and rock by Codex.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_ground_mesh.py            everything (about 3 minutes)
    ... village_ground_mesh.py -- maps        only the two pictures from above
    ... village_ground_mesh.py -- rock        only the sandstone mesh
    ... village_ground_mesh.py -- coast       sandstone and overhanging turf

Run it again after the land in Tools/build_village.py changed, then let Godot import. It reads the outlines from there (village_ground.py).
Writes to Game/Assets/Props/VillageArt/:
  VillageLand.glb    what he runs on       vertex colour: R soft shade
  VillageLips.glb    the rounded edges     vertex colour: R soft shade, G how much it catches the light, B 1 for turf hanging over, 0 for bare ground
  VillageRock.glb    the upright faces     vertex colour: R soft shade, G tone, B worn light
  VillageShade.glb   plain walls just behind the rock, which cast its shadow. Never seen
  VillageStones.glb  loose stones          vertex colour: R soft shade, G the stone's own tone
  VillageTrees.glb   spruces on the hills  vertex colour: R soft shade, G tone, B 1 for the trunk
  Village_Mask.png   from above: R trodden earth, G soft shade, B drier (1 is hay), A 0 earth, 0.5 flat rock, 1 sand
  Village_Grow.png   from above: R grass, G flowers, B and A the height
Each file holds one piece per 24 m square, so that Godot draws only what is in view. Normals are worked out before cutting, so no seam shows.
"""
from pathlib import Path
import json
import math
import struct
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART.parent)]
import village_ground as g                           # noqa: E402
from ground_textures import OUT, TILE, field, smooth  # noqa: E402

CELL = 24.0


def delaunay(V, E):
    """Triangles through all points and lines, turned to face up."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    P, _, F, *_ = delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-4)
    P, F = np.array([tuple(p) for p in P]), np.array([list(f) for f in F])
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
    area = (b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]
    F[area < 0] = F[area < 0][:, ::-1]
    return P, F[np.abs(area) > 1e-7]


def quads(rows, cols):
    i = np.arange(rows * cols).reshape(rows, cols)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


class Part:
    """Triangles with everything a corner carries."""

    def __init__(s, F, P, UV, C, N=None):
        a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]
        n = np.cross(b - a, c - a)
        keep = np.linalg.norm(n, axis=1) > 1e-8
        s.F, n = F[keep], n[keep]
        s.P, s.UV, s.C = P, UV, np.clip(C, 0, 1)
        if N is None:
            N = np.zeros_like(P)
            for k in range(3):
                for i in range(3):
                    N[:, i] += np.bincount(s.F[:, k], n[:, i], len(P))
        s.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def write(name, material, parts, cell=CELL):
    """One GLB with a mesh per square. Written by hand: the exporter of Blender takes minutes and four times the room for colours."""
    off = np.cumsum([0] + [len(p.P) for p in parts])
    F = np.concatenate([p.F + o for p, o in zip(parts, off)])
    P, UV, C, N = (np.concatenate([getattr(p, k) for p in parts]) for k in ("P", "UV", "C", "N"))
    where = np.floor(P[F].mean(1)[:, :2] / cell).astype(int)
    data, views, access, meshes, nodes = bytearray(), [], [], [], []

    def add(a, kind, count, target, **more):
        while len(data) % 4:
            data.append(0)
        views.append(dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes, target=target))
        access.append(dict(bufferView=len(views) - 1, componentType={"f4": 5126, "u4": 5125, "u1": 5121}[a.dtype.str[1:]], count=count, type=kind, **more))
        data.extend(a.tobytes())
        return len(access) - 1

    for i, j in sorted(set(map(tuple, where))):
        f = F[(where == (i, j)).all(1)]
        used, f = np.unique(f, return_inverse=True)
        mid = np.array([(i + 0.5) * cell, (j + 0.5) * cell, 0])
        turn = lambda a: np.ascontiguousarray(a[:, [0, 2, 1]] * (1, 1, -1)).astype("<f4")   # To y up, z south.
        p = turn(P[used] - mid)
        c = np.concatenate([np.round(C[used] * 255), np.full((len(used), 1), 255)], 1).astype("u1")
        n = len(used)
        at = dict(POSITION=add(p, "VEC3", n, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=add(turn(N[used]), "VEC3", n, 34962),
                  TEXCOORD_0=add(UV[used].astype("<f4"), "VEC2", n, 34962), COLOR_0=add(c, "VEC4", n, 34962, normalized=True))
        idx = add(f.reshape(-1).astype("<u4"), "SCALAR", f.size, 34963)
        label = f"{material}_{i + 10}_{j + 10}"
        meshes.append(dict(name=label, primitives=[dict(attributes=at, indices=idx, material=0)]))
        nodes.append(dict(name=label, mesh=len(meshes) - 1, translation=[float(mid[0]), 0.0, float(-mid[1])]))
    while len(data) % 4:
        data.append(0)
    head = json.dumps(dict(asset=dict(version="2.0", generator="village_ground_mesh.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
                           materials=[dict(name=material)], accessors=access, bufferViews=views, buffers=[dict(byteLength=len(data))]), separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    (OUT / f"{name}.glb").write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(data)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(data), b"BIN\0") + data)
    print(f"LAND wrote {name}: {len(F)} triangles, {len(nodes)} pieces, {(28 + len(head) + len(data)) / 1e6:.1f} MB")


# ---------------------------------------------------------------- turf and lanes


def land(all_walls, near):
    """Level ground needs few corners: the outlines, a line just inside each lip, and a loose grid."""
    V, E = [], []

    def add(q, closed=False):
        n = len(V)
        V.extend(map(tuple, q))
        E.extend((n + i, n + i + 1) for i in range(len(q) - 1))

    inner = []
    for w in all_walls:
        every = max(1, round(0.21 / (w.u[1] - w.u[0] + 1e-9)))
        idx = np.unique(np.r_[np.arange(0, len(w.p), every), len(w.p) - 1])
        add(w.p[idx])
        inner.append(w.p[idx][::2] - w.out[idx][::2] * 0.27 * w.scale)
    inner = np.concatenate(inner)
    _, far = near(inner)
    V.extend(map(tuple, inner[far > 0.2]))
    for s in g.SOLIDS:                                            # Where a slope meets level ground there is no wall, but a fold.
        for ring in [s.outline]:
            for a, b in zip(ring, np.roll(ring, -1, 0)):
                t = np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 0.5)))[:, None]
                q = a + (b - a) * t
                i, far = near(q)
                run = q[far > 0.35]
                if len(run) > 1 and np.linalg.norm(np.diff(run, axis=0), axis=1).max() < 0.8:
                    add(run)
    folds = []                                                    # Closer corners round each fold, so that the light can bend softly over it.
    for s in g.SOLIDS:
        fall = np.array(s.plane[:2])
        if not fall.any():
            continue
        for a, b in zip(s.outline, np.roll(s.outline, -1, 0)):
            if abs((b - a) @ fall) < 0.05 * np.linalg.norm(b - a) * np.linalg.norm(fall):
                way = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
                for t in np.linspace(-0.1, 1.1, 14):
                    folds += [a + (b - a) * t + way * o for o in (-2.0, -1.5, -1.1, -0.75, -0.4, 0.4, 0.75, 1.1, 1.5, 2.0)]
    folds = np.array(folds)
    _, far = near(folds)
    V.extend(map(tuple, folds[far > 0.35]))
    X, Y = np.meshgrid(np.arange(-73, 96, 3.0), np.arange(-69, 70, 3.0))
    grid = np.stack([X.ravel(), Y.ravel()], 1)
    _, far = near(grid)
    V.extend(map(tuple, grid[far > 0.8]))
    P, F = delaunay(V, E)
    r = g.region(P[F].mean(1), near)
    F, r = F[r >= 0], r[r >= 0]
    n = len(P)
    key, back = np.unique(F + (r * n)[:, None], return_inverse=True)
    F = back.reshape(-1, 3)
    P, R = P[key % n], key // n
    z = np.zeros(len(P))
    for i, s in enumerate(g.SOLIDS):
        z[R == i] = s.top(P[R == i])
    i, far = near(P)
    lip = (far < 0.06) & (R == near.hi[i])
    z += np.where(lip, -0.028, 0.008)                             # At an edge it ducks under the lip.
    # Two neighbours at slightly different heights leave a slit. A small upright strip closes it; higher steps have rock there.
    place = key % n
    side = {(place[a], place[b]): (a, b) for f in F for a, b in zip(f, np.roll(f, -1))}
    strips = []
    for (a, b), (i, j) in side.items():
        if (b, a) in side:
            l, m = side[(b, a)]
            up = (z[i] - z[m], z[j] - z[l])
            if max(up) > 0.002 and max(up) < 0.35:
                strips += [(i, m, l), (i, l, j)]
    print("LAND strips", len(strips))
    F = np.concatenate([F, np.array(strips)])
    N = np.zeros((len(P), 3))
    ways = np.array([(-s.plane[0], -s.plane[1], 1) for s in g.SOLIDS] + [(0, 0, 0)], float)
    flat = P * 1
    for r, turns in ((0, 1), (0.6, 6), (1.2, 10)):                # The light sees the mean of the ground round each corner. The ground itself keeps its fold.
        for k in range(turns):
            who, high = g.highest(flat + (r * math.cos(k * math.tau / turns), r * math.sin(k * math.tau / turns)))
            N += np.where((np.abs(high - z) < 0.75)[:, None], ways[who], 0)
    N[~N.any(1)] = (0, 0, 1)
    return Part(F, np.c_[P, z], P * (1, -1) / TILE, np.tile([1.0, 0, 0], (len(P), 1)), N)


def ring(a, u, closed, over=1.2):
    """Along a closed wall the last stretch turns into the first place again, or its two ends would not meet."""
    if not closed:
        return a
    t = smooth(u[-1] - min(over, u[-1] / 4), u[-1], u)
    return a * (1 - t) + a[..., :1] * t


def lip(w):
    """Two round shoulders of turf over a tucked-in seam of peat, with short folded blades. On bare ground a worn, rounded edge."""
    every = 1 if w.fine < .08 else 2
    if every > 1:                                                 # Fewer pieces along the edges he sees less closely.
        import copy
        i = np.unique(np.r_[np.arange(0, len(w.p), every), len(w.p) - 1])
        full, w = w, copy.copy(w)
        for name in ("p", "out", "u", "top", "foot", "full", "turf", "hi", "lo", "hi_flat"):
            setattr(w, name, getattr(full, name)[i])
        w.plane = lambda q: full.plane(q, full.slopes[i])
    u, k = w.u, w.scale
    seed = w.seed * 7
    # Where the land runs out to a point the lip narrows with it.
    held = np.cumprod([g.highest(w.p - w.out * o)[1] > w.top - .35 for o in np.arange(.05, .5, .05)], 0).mean(0)
    wide = np.ones(max(3, int(.3 / (u[1] - u[0] + 1e-9)) | 1))
    thin = np.clip(np.convolve(np.pad(held, len(wide) // 2, "edge"), wide / len(wide), "valid"), .1, 1)
    strength = w.full * np.maximum(thin, .35)
    wave = field(401 + seed, 64, 3)(u / 1.15 / k, .4)
    fringe = field(411 + seed, 256, 3)(u / .26 / k, .5)
    wave, fringe = ring(wave, u, w.closed), ring(fringe, u, w.closed)
    # Scalloped sod with patches of longer folded leaves below the rim.
    drape = smooth(-.10, .72, field(925 + seed, 256, 3)(u / 1.68, .35))
    drape = ring(drape, u, w.closed) * w.turf * (k == 1)
    drop = (.44 + .12 * wave + .06 * fringe + drape * (.25 + .10 * fringe)) * strength + .016
    push = (.136 + .021 * wave + .013 * fringe) * strength + .005
    # Where the lane cuts a needle of turf, taper the shoulder back onto
    # supported ground instead of rolling the two sides through each other.
    point = smooth(.48, .12, thin)
    push *= 1 - point
    drop *= 1 - .91 * point
    rows = [(-.24, 0, 1, 0), (-.12, 0, 1, .18), (0, 0, 1, .56), (.56, .045, 1, .93), (.93, .16, 1, 1), (1, .37, .98, .84), (.97, .63, .89, .64), (.79, .80, .76, .32),
            (.53, .86, .64, .06), (.46, .94, .51, 0), (.18, 1, .48, 0), (-1.35, .97, .36, 0)]
    P, UV, C = [], [], []
    rim_most = np.minimum(strength, 1)
    ground = lambda q: np.where(w.hi_flat, w.top, w.plane(q))
    for x, y, ao, rim in rows:
        off = x * k * thin * (1 - point) if not y else x * push
        xy = w.p + w.out * off[:, None]
        z = w.top + g.LIFT - drop * y
        if not y:
            z = np.minimum(z, ground(w.p + w.out * min(x, -.04)) + g.LIFT)
        P.append(np.c_[xy, z])
        UV.append((xy + w.out * (drop * y)[:, None]) * (1, -1) / TILE)
        C.append(np.c_[np.ones_like(u) * ao, rim * rim_most, w.turf * rim_most * min(1, y * 5)])
    out = [Part(quads(len(P), len(u)), np.concatenate(P), np.concatenate(UV), np.concatenate(C))]
    if k > 1 or not w.turf.any():
        return out
    # Short blades on the outside shoulder. Even their tips sit below the walking plane, so the edge stays clear.
    rng = np.random.default_rng(seed + 100)
    F, P, UV, C, index = [], [], [], [], 0
    for i in range(2, len(u) - 2):
        if strength[i] < .6 or not w.turf[i] or rng.random() > (.13 + .25 * drape[i]) * every:
            continue
        # Don't carry a leaf across a corner or a break in the height of a bank.
        if np.min(w.out[i-2:i+3] @ w.out[i]) < .91 or np.ptp(w.top[i-2:i+3]) > .18:
            continue
        normal = w.out[i]
        along = np.array([-normal[1], normal[0]])
        for j in (-1, 0, 1):
            width, length = rng.uniform(.050, .105), drop[i] * rng.uniform(.28, .52 + .18 * drape[i])
            for n, (off, down, wide) in enumerate([(.7, .07, 1), (1.16, .32, .88), (1.24, .34, .16)]):
                t = n * .5
                mid = w.p[i] + normal * push[i] * off + along * (.094 * j + t * (.16 + j * .10))
                xy = mid + np.array([-1, 1])[:, None] * along * width * wide
                P.append(np.c_[xy, np.full(2, w.top[i] - down * drop[i] - t * t * length)])
                UV.append(xy * (1, -1) / TILE)
                C.append(np.tile([.95 - .1 * t, .56 + .33 * t, 1.], (2, 1)))
            for a in (index, index + 2):
                F += [[a, a + 2, a + 3], [a, a + 3, a + 1]]
            index += 6
    if F:
        out.append(Part(np.array(F), np.concatenate(P), np.concatenate(UV), np.concatenate(C)))
    return out


def apron(w):
    """A dark strip of ground under the rock's foot, so that no gap shows where the rock lies back."""
    on = w.lo >= 0
    if not on.any():
        return []
    i = np.unique(np.r_[np.arange(0, len(w.p), 3), len(w.p) - 1])
    rows = [np.c_[w.p[i] + w.out[i] * o, np.where(on[i], w.foot[i], g.SEA) + 0.007] for o in (-0.42 * w.scale, 0.05)]
    P = np.concatenate(rows)
    F = quads(2, len(i))
    F = F[np.ptp(P[F][:, :, 2], axis=1) < 0.25]                   # Not up the side where a slope starts beside it.
    hidden = np.tile(on[i] & (g.highest(rows[0][:, :2])[1] > rows[0][:, 2] + 0.1), 2)   # Only where rock stands over it, and not on the sea's floor.
    F = F[hidden[F].all(1)]
    return [Part(F, P, P[:, :2] * (1, -1) / TILE, np.tile([0.5, 0, 0], (len(P), 1)))]


# ---------------------------------------------------------------- sandstone


def sandstone(w):
    """One outcrop along the whole wall: tilted beds of uneven thickness with broken shelves, long worn remnants and a few cracks across.
    All of it is worked out in the rock's own metres, which are bigger on the far hills."""
    k, seed = w.scale, w.seed * 5
    n = max(3, int(w.u[-1] / w.fine) + 1)
    at = np.linspace(0, w.u[-1], n)
    pick = lambda a: np.stack([np.interp(at, w.u, a[:, i]) for i in range(a.shape[1])], 1) if a.ndim == 2 else np.interp(at, w.u, a)
    p, out, top, foot, full = map(pick, (w.p, w.out, w.top, w.foot, w.full))
    foot = np.where(foot > g.SEA + 0.01, foot - 0.3, foot)
    drop = np.maximum(top - .07 - foot, 0)
    count = max(4, int(drop.max() / w.fine) + 1)
    v = np.linspace(0, 1, count)[:, None]
    z = foot + drop * v
    under, over = (top - z) / k, (z - foot - 0.3) / k             # Below the edge, over the ground.
    u = np.broadcast_to(at / k, z.shape)
    y = z / k
    fine = w.fine / k
    noise = lambda s, a, b: field(s + seed, 192, 128)(u / a, y / b)
    faults = noise(27, 1.25, 1.06)
    bedding = y - .30 * u + .12 * np.sin(.79 * u + .33 * y) + .067 * noise(3, 1.1, .7) + .03 * noise(4, .24, .25)
    strata = field(19, 64, 64)(u / 1.9, bedding / .32)
    h = -.065 + .076 * faults + .044 * strata + .033 * noise(56, .4, .38) + .025 * np.tanh(4 * noise(937, .86, .51))
    ao, tone, wear = np.ones(z.shape), .50 + .16 * strata + .12 * faults, np.zeros(z.shape)
    rng = np.random.default_rng(900 + seed)

    def columns(a, b):
        """Only the part of the wall between two places along it."""
        i, j = np.searchsorted(at / k, (a, b))
        return (slice(None), slice(max(0, i - 1), j + 1))

    # The beds: a tight undercut below each break, and a shelf that slopes back above it.
    plane, i = bedding.min() - 1, 0
    reach = (y.max() - y.min() + 1.6) / .30
    while plane < bedding.max() + 1:
        plane += rng.choice([.37, .5, .8, 1.0, 1.3], p=[.1, .15, .3, .25, .2]) * rng.uniform(.85, 1.15)
        i += 1
        middle = ((y.max() + y.min()) / 2 - plane) / .30
        on = columns(middle - reach / 2 - 2.5, middle + reach / 2 + 2.5)
        t = bedding[on] - plane
        if not t.size or t.min() > 1 or t.max() < -1:
            continue
        s = .18 + .82 * smooth(-.61, .18, field(66 + i + seed, 192, 128)(u[on] / 2.7, y[on] / 1.1))
        blunt = max(1, fine / .07)
        h[on] += s * (smooth(-.115 * blunt, .095, t) - smooth(.09, .76, t)) * .158
        h[on] -= s * .115 * np.exp(-((t + .08) / (.066 * blunt)) ** 2)
        chip = smooth(-.25, .38, field(136 + i + seed, 192, 128)(u[on] / 1.45, y[on] / 1.3)) * np.exp(-((t - .29 + .038 * faults[on]) / (.047 * blunt)) ** 2)
        h[on] -= .048 * chip
        ao[on] *= (1 - .32 * chip) * (1 - s * .65 * np.exp(-((t + .079) / .101) ** 2))
        wear[on] += s * np.exp(-((t - .098) / .096) ** 2) * .52
        tone[on] += .11 * np.tanh(t / .05) * np.exp(-abs(t) * 3)
    low, high = np.interp(at, at, foot) / k, top / k
    # Long wedge-shaped remnants of harder beds: a worn top, a dark broken toe.
    x = rng.uniform(1, 3)
    while x < at[-1] / k:
        i = min(np.searchsorted(at / k, x), n - 1)
        if high[i] - low[i] > 1.6:
            run, thick, level = rng.uniform(2.0, 2.9), rng.uniform(.32, .60), rng.uniform(low[i] + .6, high[i] - .9) - .30 * x
            on = columns(x - run * 1.3, x + run * 1.3)
            q = (u[on] - x) / run
            base = bedding[on] - level + .12 * q + .034 * field(81 + seed, 192, 128)(u[on] / .47, y[on] / .28)
            end = smooth(1, .84, abs(q + .19 * base))
            upper = base - thick * (1 - .44 * q)
            face = end * smooth(-.065, .035, base) * smooth(.065, -.025, upper)
            h[on] += .128 * face - .068 * end * np.exp(-((base + .06) / .068) ** 2)
            ao[on] *= 1 - .52 * end * np.exp(-((base + .06) / .093) ** 2)
            wear[on] += .54 * end * np.exp(-(upper / .085) ** 2)
            tone[on] += .09 * face
        x += rng.uniform(2.2, 4.6)
    # Cracks across the beds.
    x = rng.uniform(1, 3)
    while x < at[-1] / k:
        i = min(np.searchsorted(at / k, x), n - 1)
        rake, mid, span = rng.choice([-1, 1]) * rng.uniform(.25, .58), rng.uniform(low[i], high[i]), rng.uniform(1.3, 2.2)
        on = columns(x - 3, x + 3)
        d = u[on] - x + rake * (y[on] - mid) + .14 * field(5 + seed, 192, 128)(u[on] / .9, y[on] / .68) + .041 * field(30 + seed, 192, 128)(u[on] / .29, y[on] / .21)
        fade = smooth(span, .16, abs(y[on] - mid))
        split = fade * np.exp(-(d / (max(.048, fine * .8) + .052 * fade)) ** 2)
        h[on] -= .19 * split + .065 * fade * smooth(.09, -.14, d)
        ao[on] *= 1 - .79 * split
        wear[on] += .24 * fade * np.exp(-((d - .16) / .085) ** 2)
        x += rng.uniform(2.6, 5.2)
    h, ao, tone, wear = (ring(a, at / k, w.closed) for a in (h, ao, tone, wear))
    # Jointed outcrops. Wind and waves cut softer beds back, leaving broad,
    # pitched faces. The two nearest warped cells give a bevel on each side
    # of a fracture. Work in cliff metres, not texture or world axes.
    if k <= 1.5:
        along = (u + .38 * noise(418, 4, 2) + .21 * y) / 3.48
        rise = (y - .22 * u + .27 * noise(419, 4.6, 2.9) + .065 * faults) / 1.37
        lookup = np.random.default_rng(117 + seed).uniform(-1, 1, (128, 128, 4))
        ix, iy = np.floor(along).astype(int), np.floor(rise).astype(int)
        first = np.full_like(y, 100.)
        second = first.copy()
        key = np.zeros_like(y, int)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                a, b = ix + dx, iy + dy
                cell = (a % 128) * 128 + b % 128
                jitter = lookup.reshape(-1, 4)[cell]
                du = along - a - .5 - .39 * jitter[:,:,0]
                dv = rise - b - .5 - .32 * jitter[:,:,1]
                distance = du * du + dv * dv + .23 * abs(dv)
                key = np.where(distance < first, cell, key)
                second = np.minimum(second, np.maximum(first, distance))
                first = np.minimum(first, distance)
        face = lookup.reshape(-1, 4)[key]
        edge = second - first
        joint = 1 - smooth(.015, .26, edge)
        shoulder = smooth(.10, .37, edge) * (1 - smooth(.37, .8, edge))
        # Keep a few sweeping bands of the original sediment between outcrops.
        mass = smooth(-.88, .14, noise(421, 5.2, 3.8)) * .83 + .17
        height = .035 + .125 * face[:,:,2] + .075 * faults - .32 * joint
        # Fade the chiselled joints across two mesh samples to avoid a
        # staircase of dark triangles at glancing angles.
        mass *= .68 + .32 * smooth(-.55, .15, noise(424, 3.9, 2.7))
        h = h * (1 - .80 * mass) + height * mass
        ao = ao * (1 - .74 * mass) + mass * (.74 - .53 * joint)
        tone = tone * (1 - mass) + mass * (.47 + .35 * face[:,:,3] + .10 * faults)
        wear = wear * (1 - .7 * mass) + mass * (.21 * shoulder + .22 * np.maximum(face[:,:,2],0))
        def bevel(a):
            padded = np.pad(a, 1, mode="edge")
            return (.44 * a + .14 * (padded[1:-1, :-2] + padded[1:-1, 2:] +
                                      padded[:-2, 1:-1] + padded[2:, 1:-1]))
        h, ao, tone, wear = (ring(bevel(a), at / k, w.closed) for a in (h, ao, tone, wear))
    # Deep cracks lie back. Near the top and the foot the rock keeps to the line he collides with.
    fit = smooth(.18, .65, under) * smooth(.02, .4, over)
    h = .009 + np.clip(h, -.26, .142) * fit - .012 * (1 - fit)
    h = np.minimum(np.where(h > 0, h * .72, h) * k, .13)          # Outward a little only: the camera slides along the plain wall underneath.
    # The far hills and the cliff: buttresses, broken bays and overhangs metres across, so that they are not a stack of even layers.
    # Only from 2.5 m over the ground, out of his reach, and not at the edge above, which is the line he stands on.
    if k > 1.5:
        up, down = (z - foot - .3), (top - z)
        free = smooth(2.2, 4.2, up) * smooth(.5, 2.0, down)
        big = .62 * field(301 + seed, 96, 64)(at / 17, z / 13) + .38 * field(302 + seed, 128, 64)(at / 6.5, z / 9)
        big = ring(np.tanh(2.6 * big), at / k, w.closed) if w.closed else np.tanh(2.6 * big)
        shelf = smooth(.15, .75, field(303 + seed, 96, 64)(at / 11, z / 3.1))
        more = .62 * big + .34 * shelf
        h = h + free * (more if w.name.startswith("Hill") else np.minimum(more - .30, 0) * .6)  # He walks right under the cliff: bays there, no bulges.
        ao = ao * (1 - .38 * free * smooth(.1, -.9, big))
        wear = wear + .22 * free * smooth(.35, .95, big)
    ao *= (1 - .60 * smooth(.85, .33, under) * np.minimum(full, 1)) * (1 - .41 * smooth(.55, 0, over))
    q = p + h[:, :, None] * out
    P = np.dstack((q, z)).reshape(-1, 3)
    F = quads(count, n)[:, ::-1]
    F = F[drop[F % n].max(1) > 0.07]
    if w.lo.max() < 0:                                            # Nothing is seen far under water.
        F = F[P[F][:, :, 2].max(1) > -2.6]
    if not len(F):
        return []
    parts = [Part(F, P, np.stack((u / 4.8, -bedding / 2.4), -1).reshape(-1, 2), np.stack((ao, tone, wear), -1).reshape(-1, 3))]

    # Low fragments wedged into level banks, clear of paths and slopes.
    if w.name.startswith("Step"):
        chips = np.random.default_rng(642 + seed)
        for at_m in np.arange(2., w.u[-1] - 2., 5.8):
            i = np.searchsorted(w.u, at_m + chips.uniform(-1.35, 1.35))
            if w.lo[i] < 0 or w.top[i] - w.foot[i] < 2.0:
                continue
            normal = w.out[i]
            tangent = np.array([-normal[1], normal[0]])
            site = w.p[i] + normal * .24
            check = site + np.array([-.95, 0, .95])[:,None] * tangent
            if np.max(abs(g.highest(check)[1] - w.foot[i])) > .02:
                continue
            if any(near_lane(site, line) for line in g.LAID["lanes"]):
                continue
            for offset, radius in ((0, .63), (-.53, .34), (.54, .28), (.84, .15)):
                pos = site + offset * tangent + normal * chips.uniform(-.08, .14)
                chip = stone(*pos, w.foot[i], radius, int(chips.integers(100000)), max_level=2)
                chip.C[:, 1] = .16 + chip.C[:, 1] * .48
                parts.append(chip)
    if w.name == "Shore":
        # Tide-cut reefs at the waterline. Embed them in the sea wall and
        # slope the crowns away so they don't read as another jump route.
        sea = np.random.default_rng(seed + 322)
        for station in np.arange(3, w.u[-1] - 2, 7.8):
            i = np.searchsorted(w.u, station + sea.uniform(-1.6, 1.6))
            if w.foot[i] > -2 or w.top[i] < -.2:
                continue
            across = w.out[i]
            along_shore = np.array([-across[1], across[0]])
            for side, radius, reach in ((0, 1.45, .14), (-1.15, .86, .35), (1.3, .7, .1), (.88, .48, .94)):
                pos = w.p[i] + side * along_shore + reach * across
                reef = stone(0, 0, 0, radius, int(sea.integers(100000)))
                local = reef.P.copy()
                local[:,2] *= sea.uniform(1.1, 1.45)
                local[:,2] -= .28 * local[:,1]
                reef.P[:,:2] = pos + local[:,0:1] * along_shore + local[:,1:2] * across
                reef.P[:,2] = -1.69 + local[:,2]
                reef.C[:,0] = .52 + .48 * smooth(-1.68, -.98, reef.P[:,2])
                reef.C[:,2] = .35 * smooth(-1.25, -.85, reef.P[:,2])
                parts.append(Part(reef.F[:,::-1], reef.P, reef.UV, reef.C))
    return parts


def near_lane(site, line):
    points = np.array(line)[:, :2]
    span = np.diff(points, axis=0)
    along = np.sum((site - points[:-1]) * span, axis=1) / np.maximum((span * span).sum(axis=1), 1e-6)
    closest = points[:-1] + span * np.clip(along, 0, 1)[:,None]
    return np.any(np.linalg.norm(site - closest, axis=1) < 2.7)


def shade(w):
    """A plain wall behind the rock, half a metre to a piece."""
    i = np.unique(np.r_[np.arange(0, len(w.p), max(1, round(.5 / (w.u[1] - w.u[0] + 1e-9)))), len(w.p) - 1])
    q = w.p[i] - w.out[i] * min(.30 * w.scale, .5)
    P = np.concatenate([np.c_[q, w.foot[i] - .3], np.c_[q, np.maximum(w.top[i] - .04, w.foot[i] - .3)]])
    return [Part(quads(2, len(i))[:, ::-1], P, P[:, :2], np.zeros((len(P), 3)))]


# ---------------------------------------------------------------- loose stones and spruces


def ball(level):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1)
    P, F = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return P, F


BALLS = {}


def stone(x, y, z, size, seed, max_level=3):
    """A chip from the beds: a ball with flat faces knocked off, wider than high, set into the ground."""
    level = min(max_level, 3 if size > 0.24 else 2 if size > 0.13 else 1)
    if level not in BALLS:
        BALLS[level] = ball(level)
    P, F = BALLS[level]
    rng = np.random.default_rng(seed)
    for _ in range(9 if level > 1 else 4):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        over = P @ n - rng.uniform(0.62, 0.86)
        P = P - n * (0.5 * (over + np.sqrt(over ** 2 + 0.05 ** 2)))[:, None]
    P = P * (1.19, rng.uniform(0.7, 0.95), 0.47 if size > 0.13 else 0.35)
    P[:, 2] += 0.10 * P[:, 0]
    a = rng.uniform(0, 6.28)
    P = P @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    P = P * size + (x, y, z + size * 0.13)
    uv = np.stack([P[:, 0] + 0.3 * P[:, 2], -P[:, 1] + 0.3 * P[:, 2]], 1) / TILE
    return Part(F, P, uv, np.stack([0.6 + 0.4 * smooth(z - 0.02, z + 0.45 * size, P[:, 2]), np.full(len(P), rng.uniform()), np.zeros(len(P))], 1))


def places_for_stones(all_walls, maps):
    """At the walls' feet in twos and threes, and pebbles along the lanes' sides and on the shore. Never on a lane or by a slope's foot."""
    rng = np.random.default_rng(23)
    out = []
    ok = lambda q, lane: maps.at(maps.lane, q)[0] > lane and not maps.at(maps.bare, q)[0] and maps.at(maps.house, q)[0] > 0.3
    for w in all_walls:
        if w.scale > 1.5 or w.name.startswith("Sunker"):
            continue
        at = rng.uniform(1, 5)
        while at < w.u[-1]:
            i = np.searchsorted(w.u, at)
            for size, more in ((rng.uniform(.24, .40), 0), (rng.uniform(.14, .22), rng.uniform(.35, .6)), (rng.uniform(.13, .17), rng.uniform(-.5, -.3)))[:rng.integers(1, 4)]:
                j = np.clip(np.searchsorted(w.u, at + more), 0, len(w.u) - 1)
                q = w.p[j] + w.out[j] * rng.uniform(.20, .34)
                if w.lo[j] >= 0 and w.top[j] - w.foot[j] > 1.2 and ok(q, 2.6) and maps.at(maps.edge, q)[0] > 1.0:
                    out.append((*q, size))
            at += rng.uniform(2.5, 7.5)
    small = 0
    for _ in range(60000):
        if small >= 700:
            break
        q = np.array([rng.uniform(-72, 95), rng.uniform(-66, 60)])
        if maps.at(maps.who, q)[0] < 0 or maps.at(maps.high, q)[0] > 19 or maps.at(maps.edge, q)[0] < 0.6 or not ok(q, 0.7):
            continue
        earth = maps.at(maps.earth, q)[0]
        if 0.25 < earth < 0.8 or (earth >= 0.8 and rng.random() < 0.35):
            out.append((*q, rng.uniform(0.05, 0.095)))
            small += 1
    return [(x, y, s, float(maps.at(maps.high, (x, y))[0])) for x, y, s in out]


def spruce(x, y, z, seed):
    """Three or four thick, crooked skirts on a short trunk."""
    rng = np.random.default_rng(seed)
    high, wide = rng.uniform(6, 10), rng.uniform(.23, .29)
    lean, way = rng.uniform(.02, .10), rng.uniform(0, 6.28)
    bend = lambda t: np.array([math.cos(way), math.sin(way)]) * lean * high * max(t, 0) ** 1.6
    tiers, n = (4 if high > 7.5 else 3), 12
    F, P, C, index = [], [], [], 0

    def skirt(r, t, shade, tone, wood, wobble=0.0, own=None):
        nonlocal index
        a = np.arange(n) * 2 * math.pi / n
        rr = r * (1 + wobble * own) if own is not None else np.full(n, r)
        dip = -0.05 * high * wobble * own if own is not None else 0
        P.append(np.c_[bend(t) + np.stack([np.cos(a), np.sin(a)], 1) * rr[:, None], t * high + dip * np.ones(n)])
        C.append(np.tile([shade, tone, wood], (n, 1)))
        index += n
        return index - n

    def join(a, b):
        for i in range(n):
            j = (i + 1) % n
            F.extend([[a + i, a + j, b + j], [a + i, b + j, b + i]])

    join(skirt(.045 * high * .7, -.03, .5, .5, 1), skirt(.04 * high * .7, .16, .35, .5, 1))
    for k in range(tiers):
        base, tip = .10 + .72 * k / tiers, min(1.0, .10 + .72 * k / tiers + .46 - .03 * k)
        r = wide * high * (1 - .72 * k / tiers)
        own, tone = rng.uniform(-1, 1, n) * (1 if n % 2 else 1), rng.uniform(.2, .9)
        a = skirt(r * .35, base + .05, .25, tone, 0)
        b = skirt(r * .93, base - .005, .45, tone, 0, .13, own)
        c = skirt(r, base + .035, .95, tone, 0, .13, own)
        d = skirt(r * .55, base + (tip - base) * .5, .85, tone, 0, .06, own)
        e = skirt(.012 * high, tip, 1.0, tone, 0)
        for one, two in ((a, b), (b, c), (c, d), (d, e)):
            join(one, two)
    P, C = np.concatenate(P) + (x, y, z), np.concatenate(C)
    return Part(np.array(F), P, P[:, :2] / 2, C)


# ---------------------------------------------------------------- the rock's own textures


def normal_map():
    """Fine flaking beds and grains, by Codex. Not remade in a usual run: `-- textures`."""
    import bpy
    y, x = np.mgrid[:512, :1024]

    def band(i, a, b):
        return field(i, a, b)(x * a / 1024, y * b / 512)
    relief = .007 * band(62, 8, 17) + .004 * band(63, 16, 46) + .002 * band(64, 54, 63) + .00065 * band(8, 179, 115)
    flakes = band(24, 9, 28) + .24 * band(27, 25, 42)
    grains = band(81, 6, 38) + .28 * band(511, 16, 75)
    relief += .0065 * np.tanh(4 * flakes) + .004 * np.tanh(3 * grains)
    relief += .002 * band(77, 78, 96)
    patina = np.stack((.5 + .31 * flakes + .16 * band(91, 3, 7), .5 + .32 * grains + .14 * band(26, 15, 17), .5 + .24 * band(987, 20, 26) + .16 * band(333, 96, 86)), axis=-1)
    dx, dy = [(np.roll(relief, 1, i) - np.roll(relief, -1, i)) * 1024 / 9.6 for i in (1, 0)]
    n = np.stack((dx, -dy, np.ones_like(dx)), -1)
    for name, rgb in (("Minerals", np.clip(patina, 0, 1)), ("Bedding_Normal", .5 + n / np.linalg.norm(n, axis=2, keepdims=True) * .5)):
        tex = bpy.data.images.new(name, 1024, 512, alpha=False)
        tex.colorspace_settings.name = "Non-Color"
        tex.pixels.foreach_set(np.dstack((rgb[::-1], np.ones(rgb.shape[:2]))).astype("f").ravel())
        tex.filepath_raw, tex.file_format = str(OUT / (name + ".png")), "PNG"
        tex.save()


def tucked(w):
    """The same wall, its open ends run on by a metre into the rock they meet, so that no gap shows in the corner."""
    import copy
    w = copy.copy(w)
    if w.closed:
        return w
    step = w.u[1] - w.u[0] + 1e-9
    n = int(1.0 / step)
    for front in (True, False):
        i, j = (0, 1) if front else (-1, -2)
        if w.top[i] - w.foot[i] < 0.12:
            continue
        way = np.array([-w.out[i][1], w.out[i][0]]) * (-1 if front else 1)
        k = np.arange(n, 0, -1) if front else np.arange(1, n + 1)
        glue = lambda a, b: np.concatenate([b, a] if front else [a, b])
        if g.highest(w.p[i] + way * 0.6)[1][0] < w.top[i] - 0.05:  # No rock there: the wall simply ends, at a point of land.
            continue
        side = w.p[i] + way * 0.6 + w.out[i] * 0.4                # It bends into that rock. Straight on, he could look between the two faces.
        bend = 0.55 if g.highest(side)[1][0] >= w.top[i] - 0.05 else 0
        more = w.p[i] + way * (k * step)[:, None] + w.out[i] * (bend * k * step)[:, None]
        new = {"p": more, "u": w.u[i] + k * step * (-1 if front else 1)}
        s = w.slopes[i]
        rise = (more - w.p[i]) @ s[:2]
        new["top"] = w.top[i] + rise - 0.01
        for name in ("out", "foot", "full", "turf", "hi", "lo", "hi_flat", "slopes"):
            a = getattr(w, name)
            new[name] = np.repeat(a[i:i + 1] if front else a[-1:], n, 0)
        new["full"] = new["full"] * smooth(0.3, 0.05, k * step)   # The lip ends there. Only rock goes on.
        for name, b in new.items():
            setattr(w, name, glue(getattr(w, name), b))
        w.u = w.u - w.u[0]
    w.plane = lambda q, s=w.slopes: q[:, 0] * s[:, 0] + q[:, 1] * s[:, 1] + s[:, 2]
    return w


def main():
    began = time.time()
    if "textures" in sys.argv:
        return normal_map()
    all_walls = g.walls(delaunay)
    for w in all_walls:
        w.hi_flat = np.array([g.SOLIDS[h].low == g.SOLIDS[h].high or g.SOLIDS[h].plane[:2] == (0, 0) for h in w.hi])
        w.slopes = np.array([g.SOLIDS[h].plane for h in w.hi], float)
        w.plane = lambda q, s=w.slopes: q[:, 0] * s[:, 0] + q[:, 1] * s[:, 1] + s[:, 2]
        print(f"LAND wall {w.seed} {w.name}: {w.u[-1]:.0f} m, {w.foot.min():.1f} to {w.top.max():.1f}{', closed' if w.closed else ''}")
    if "coast" in sys.argv:
        write("VillageLips", "Ground", [a for w in all_walls for a in lip(tucked(w))])
    if "rock" in sys.argv or "coast" in sys.argv:
        write("VillageRock", "Rock", [a for w in all_walls for a in sandstone(tucked(w))])
        print(f"LAND rock done after {time.time() - began:.0f} s")
        return
    near = g.Near(all_walls)
    maps = g.Maps(all_walls)
    stones = places_for_stones(all_walls, maps)
    maps.write(stones)
    print(f"LAND maps after {time.time() - began:.0f} s")
    if "maps" in sys.argv:
        return
    long = [tucked(w) for w in all_walls]
    write("VillageLand", "Ground", [land(all_walls, near)] + [a for w in all_walls for a in apron(w)])
    write("VillageLips", "Ground", [a for w in long for a in lip(w)])
    write("VillageShade", "Shade", [a for w in all_walls for a in shade(w)], 48)
    write("VillageStones", "Stone", [stone(x, y, z, size, 100 + i) for i, (x, y, size, z) in enumerate(stones)])
    write("VillageTrees", "Spruce", [spruce(x, y, z, 300 + i) for i, (x, y, z) in enumerate(g.LAID["trees"])], 200)
    write("VillageRock", "Rock", [a for w in long for a in sandstone(w)])
    print(f"LAND done after {time.time() - began:.0f} s")


if __name__ == "__main__":
    main()
