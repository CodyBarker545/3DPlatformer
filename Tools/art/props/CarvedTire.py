"""The bouncing tire: a fat, squashed old truck tire with big tread blocks, and a patched canvas stretched over it like a drum.
Rope runs round the canvas and is laced down through holes in the rubber, between the blocks. 2.84 m across, solid 0.80 m up.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedTire.py -- [folder for a test]

The rubber is the kit's paint A, worn through to paler rubber and salt, with cuts from the carved stones among the shared pictures.
The kit's own RUBBER is smooth and shiny, for floats; its rough iron looks like granite here.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import CLOTH, CLOTH_B, CLOTH_C, CLOTH_D, DARK, IRON, K, PAINT_A, PX, ROPE, SIZE, SPOT, Z, Prop, curve, even, frames, look, smooth, unit  # noqa: E402

BLUE, ORANGE, CREAM, SAIL, TREAD = CLOTH_B, CLOTH_C, CLOTH, CLOTH_D, PAINT_A
p = Prop("CarvedTire", 47)
rnd = np.random.default_rng(6)
TOP, HEM = .80, 1.155          # Where he lands, and how far out the canvas reaches.
BLOCKS = 15
PITCH = math.tau / BLOCKS

# ---- The rubber: its outline from under the canvas, over the shoulder, down to the ground. It sits on its own fat foot.
LINE = curve([(.96, .60), (1.06, .690), (1.20, .712), (1.305, .645), (1.340, .51), (1.325, .34), (1.345, .19), (1.33, .07), (1.22, .0)], .02)
SPAN = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]
SLOPE = np.gradient(LINE, axis=0)
OUTS = np.stack([-SLOPE[:, 1], SLOPE[:, 0]], 1) / np.linalg.norm(SLOPE, axis=1, keepdims=True)


def skin(a, t, up=0.):
    """A place on the rubber: a round it, t from 0 (under the canvas) to 1 (the ground), up = how far off it."""
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    q = np.clip(t, 0, 1) * SPAN[-1]
    r, z = (np.interp(q, SPAN, LINE[:, k]) for k in (0, 1))
    nr, nz = (np.interp(q, SPAN, OUTS[:, k]) for k in (0, 1))
    r = r + nr * up
    return np.stack([r * np.cos(a), r * np.sin(a), z + nz * up], -1)


n, rows = 45, np.array([0, .20, .34, .46, .60, .80, 1.])
a = np.linspace(0, math.tau, n, endpoint=False)
G = skin(a[None], rows[:, None], .010 * np.sin(5 * a[None] + rows[:, None] * 9))
p.add(G.reshape(-1, 3), p.tube_quads(len(rows), n)[:, ::-1], .22 + .10 * rnd.random(len(rows) * n), TREAD, label="rubber")


# Cuts and rubbed edges come from the carved stones among the houses' pictures: chips, but no grain.
SCARS = [("stone0", "1+1"), ("stone1", "1+1"), ("stone3", "1+1"), ("stone0", "2+1"), ("stone1", "2-1"), ("stone2", "2-1")]


def block(a0, t0, t1, wide, slant, high, torn=None):
    """A tread block that follows the rubber from t0 to t1. torn: which corner has been ripped off."""
    long = 4
    t = np.array([-1, -.66, .66, 1])
    side = np.r_[t, t[::-1]]                                 # Up one long side, down the other.
    flank = np.r_[-np.ones(long), np.ones(long)]
    w = wide * (1 + .10 * rnd.uniform(-1, 1, 8)) * np.where(np.abs(side) > .9, .74, 1.)      # Corners cut off, as wear does
    if torn is not None:
        w[torn] *= .50
        side = side.copy()
        side[torn] *= .80
    P, C, S, U = [], [], [], []
    stone, face = SCARS[rnd.integers(len(SCARS))]
    x, y = SPOT[stone, face][:2]
    size = (K[stone].L, K[stone].W if face[0] == "1" else K[stone].T)
    flip = rnd.choice((-1, 1), 2)
    for k, h, tone, sh in ((1.04, -.03, .05, .45), (1.0, high * .62, .35, .62), (.90, high * .93, 1., 1.), (.70, high, .35, .60)):
        jag = 1 + rnd.uniform(-.045, .045, 8)
        kk = k * jag
        tt = (t0 + t1) / 2 + (t1 - t0) / 2 * side * (1 - (1.04 - k) * .55)
        aa = a0 + slant * side + flank * w * kk / 1.33
        P.append(skin(aa, tt, h + rnd.uniform(-.006, .006, 8) * (h > 0)))
        C.append(np.clip(tone + rnd.uniform(-.14, .06, 8), 0, 1))
        U.append((np.array([x, y]) + (np.clip(np.stack([side * flip[0], flank * w / w.max() * flip[1]], 1) * (kk / .95)[:, None], -1, 1) * .485 + .5) * size * PX) / SIZE)
        S.append(np.clip(sh + rnd.uniform(-.16, .16, 8), 0, 1))
    Q = [q[::-1] for q in p.tube_quads(4, 8).tolist()]
    top = 24
    Q += [[top + i, top + 7 - i, top + 6 - i, top + i + 1] for i in range(long - 1)]
    P = np.concatenate(P)
    Q = np.array(Q)
    # All faces must look away from the rubber.
    f = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]])
    mid = P[-8:].mean(0) - skin(a0, (t0 + t1) / 2, -.2)
    if (f[-3:] @ mid).sum() < 0:
        Q[-3:] = Q[-3:, ::-1]
    c = P[8:16].mean(0)
    s = slice(8, 16)
    if ((P[Q[s]].mean(1) - c) * f[s]).sum() < 0:
        Q[:-3] = Q[:-3, ::-1]
    p.add(P, Q, np.full(len(P), rnd.uniform(.3, .7)), TREAD, np.concatenate(U)[Q], label="block", shade=np.concatenate(S))


spot = (np.arange(BLOCKS) + .5) * PITCH + rnd.uniform(-.022, .022, BLOCKS)
for i, a0 in enumerate(spot):
    block(a0, rnd.uniform(.255, .275), rnd.uniform(.63, .70), rnd.uniform(.140, .190), rnd.uniform(.040, .095), rnd.uniform(.070, .085), {3: 3, 10: 5}.get(i))
    block(a0 + PITCH / 2, rnd.uniform(.49, .55), .97, rnd.uniform(.140, .190), -rnd.uniform(.040, .095), rnd.uniform(.065, .080), {6: 0, 12: 4}.get(i))

# ---- The canvas: pulled out at each lace, slack between, with folds that run in from the edge.
PUCKER = BLOCKS                                               # One fold for each loop of rope.


def canvas(x, y):
    """How high the canvas lies there: level in the middle, soft waves toward its edge."""
    r, th = np.hypot(x, y), np.arctan2(y, x)
    edge = smooth(.80, 1.13, r)
    return TOP + .004 - .010 * (1 - smooth(0, .8, r)) - .052 * smooth(.95, 1.18, r) ** 1.5 + edge * .016 * np.cos(PUCKER * th)


def hem(th):
    return HEM + .024 * np.cos(PUCKER * th) + .012 * np.sin(3 * th + 1)


n = 75
hand = np.random.default_rng(3)
a = np.linspace(0, math.tau, n, endpoint=False)
grid, tone, dark = [], [], []
for k in (.03, .30, .55, .73, .85, .94, 1.):
    r = hem(a) * k
    x, y = r * np.cos(a), r * np.sin(a)
    grid.append(np.stack([x, y, canvas(x, y)], 1))
    fold = .5 + .5 * np.cos(PUCKER * a)
    s = smooth(.60, 1., k)
    stain = np.sin(2 * a + k * 5) + np.sin(5 * a - k * 7 + 2) * .7      # Sun and salt in one place, dirt in the next.
    tone.append(.52 + .40 * (fold - .5) * s + (.25 * stain + hand.uniform(-.10, .10, n)) * (k > .1))
    dark.append(1 - .55 * s * (1 - fold) ** 1.5)
grid.append(grid[-1] * (1.015, 1.015, 1) - Z * .075)          # Its edge turns down.
tone.append(tone[-1] * .5)
dark.append(dark[-1] * .7)
p.add(np.concatenate(grid), p.tube_quads(len(grid), n)[:, ::-1], np.concatenate(tone), SAIL, label="canvas", shade=np.concatenate(dark))


# ---- Patches, and stitches as thick as a finger.
def stitch(at, way, long=.125, wide=.046, high=.023, code=CREAM):
    way = unit((*way, 0))
    s = np.cross(Z, way)
    c = np.array([*at, 0])
    P = [c + way * long / 2 * u + s * wide / 2 * v for u, v in ((-1, -.7), (1, -.7), (1, .7), (-1, .7))] + [c - way * long * .36, c + way * long * .36]
    P = np.array(P)
    P[:, 2] = canvas(P[:, 0], P[:, 1]) + (.004, .004, .004, .004, high, high)
    p.add(P, [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5)], (.35, .35, .35, .35, 1, 1), code, label="cloth")


def patch(cx, cy, w, d, turn, code, stripes=None, gap=.20, seed=0):
    """A crooked four-sided patch. stripes: the colour of every second strip."""
    r_ = np.random.default_rng(seed)
    c, s = math.cos(turn), math.sin(turn)
    cor = np.array([(-w, -d), (w, -d), (w, d), (-w, d)]) / 2 * (1 + r_.uniform(-.11, .11, (4, 2)))
    m, q = 7, 5
    u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, q))
    puff = .022 * np.sin(u * math.pi) * (v * 2 - 1) + .022 * np.sin(v * math.pi) * 0
    P = (cor[0] * ((1 - u) * (1 - v))[..., None] + cor[1] * (u * (1 - v))[..., None] + cor[2] * (u * v)[..., None] + cor[3] * ((1 - u) * v)[..., None])
    P[..., 1] += puff
    P = np.stack([cx + P[..., 0] * c - P[..., 1] * s, cy + P[..., 0] * s + P[..., 1] * c], -1)
    P *= np.minimum(1, .985 / np.linalg.norm(P, axis=-1))[..., None]        # It stays on the level part.
    rim = (u == 0) | (u == 1) | (v == 0) | (v == 1)
    H = canvas(P[..., 0], P[..., 1]) + np.where(rim, .008, .019)
    W = np.concatenate([P, H[..., None]], -1)
    tone = np.where(rim, .42, .85) + r_.uniform(-.1, .1, u.shape)
    i = np.arange(m * q).reshape(q, m)
    for k in range(m - 1):
        Q = np.stack([i[:-1, k], i[:-1, k + 1], i[1:, k + 1], i[1:, k]], -1)
        used, inv = np.unique(Q, return_inverse=True)
        p.add(W.reshape(-1, 3)[used], inv.reshape(-1, 4), tone.ravel()[used], stripes if stripes is not None and k % 2 else code, label="cloth")
    ring = np.concatenate([W[0, :, :2], W[1:, -1, :2], W[-1, -2::-1, :2], W[-2:0:-1, 0, :2]])
    ring = np.concatenate([ring, ring[:1]])
    count = round(np.linalg.norm(np.diff(ring, axis=0), axis=1).sum() / gap)
    line = even(ring, np.linalg.norm(np.diff(ring, axis=0), axis=1).sum() / count)[:-1]
    for j, o in enumerate(line):
        away = o - (cx, cy)
        nxt = line[(j + 1) % len(line)] - line[j - 1]
        nrm = np.array([nxt[1], -nxt[0]]) / np.linalg.norm(nxt)
        nrm = nrm if nrm @ away > 0 else -nrm
        stitch(o, nrm + r_.uniform(-.25, .25, 2))


patch(-.30, -.36, 1.04, .84, .22, BLUE, seed=2)
patch(.42, .46, .80, .84, -.30, BLUE, stripes=CREAM, seed=5)
patch(.60, -.38, .52, .50, .62, ORANGE, seed=8)

# ---- A long rip, sewn up.
C = even(curve([(-.88, .26), (-.66, .42), (-.46, .40), (-.26, .58), (-.16, .82)], .05), .13)
D = np.gradient(C[:, :2], axis=0)
D = np.stack([-D[:, 1], D[:, 0]], 1) / np.linalg.norm(D, axis=1, keepdims=True) * (.030 * np.sin(np.linspace(.15, math.pi - .1, len(C))))[:, None]
p.sheet([[(*o, canvas(*o) + .003) for o in C[:, :2] + k * D] for k in (1, -1)], DARK, label="cloth", both=True)
for i, o in enumerate(C[:, :2]):
    d = C[min(i + 1, len(C) - 1), :2] - C[max(i - 1, 0), :2]
    stitch(o, (-d[1] + rnd.uniform(-.03, .03), d[0]), .19, .05, .024, ORANGE)


# ---- Rope.
def line(C, r, sides=6, turn=1.4, low=.75, label="rope", shade=1.):
    """A rope whose strands wind along it."""
    C = np.asarray(C, float)
    _, A, B = frames(C)
    n = len(C)
    k = np.arange(sides)[None]
    th = k * math.tau / sides + np.arange(n)[:, None] * turn
    crest = (k % 2) * np.ones((n, 1))
    R = r * (low + (1 - low) * crest)
    P = C[:, None] + (R * np.cos(th))[..., None] * A[:, None] + (R * np.sin(th))[..., None] * B[:, None]
    p.add(P.reshape(-1, 3), p.tube_quads(n, sides), (-.05 + 1.05 * crest).ravel(), ROPE, label=label, shade=shade)


a = np.linspace(0, math.tau, 72)
r = hem(a) + .050
line(np.c_[r * np.cos(a), r * np.sin(a), .733 + .010 * np.cos(PUCKER * a) + .006 * np.sin(4 * a)], .061, label="edge")

for i in range(BLOCKS):
    a0 = i * PITCH + rnd.uniform(-.02, .02)
    hole = skin(a0, .345, .0)
    off = skin(a0, .345, .05)
    b = a0 + rnd.uniform(-.05, .05)
    rim = hem(b) + .050
    q = lambda d, z, m=b: np.array([(rim + d) * math.cos(m), (rim + d) * math.sin(m), z])
    pts = [q(-.115, .745), q(-.080, .782), q(.0, .789), q(.085, .745, (a0 + b) / 2), off, hole]
    line(curve(pts, .062), .040, 6, 1.2, label="lace")
    n_ = unit(hole - skin(a0, .345, -.1))
    p.turned(hole, n_, [(.082, .002), (.064, .024), (.030, .008)], 7, IRON, (1,), .0, "hole")


def crook(q):
    """Squashed: not quite round, leaning to one side, and lower where it was driven flat. Where he lands stays level."""
    x, y, z = q.T
    a, r = np.arctan2(y, x), np.hypot(x, y)
    low = 1 - smooth(.10, .78, z)
    out = smooth(.9, 1.3, r)
    k = 1 + out * (.010 * np.cos(2 * a + .6) + .009 * np.cos(3 * a - 1) + low * (.030 * np.cos(a - 2.2) + .012))
    x, y = x * k, y * k
    z = z - out * (z / .8) * (.020 + .034 * np.cos(a - 1.1) + .010 * np.sin(3 * a))
    return np.c_[(x - (x.min() + x.max()) / 2) * 2.84 / np.ptp(x), (y - (y.min() + y.max()) / 2) * 2.84 / np.ptp(y), np.maximum(z, 0)]


p.solids.append([(1.36 * math.cos(math.tau * i / 20), 1.36 * math.sin(math.tau * i / 20), z) for i in range(20) for z in (0, .80)])
p.finish(crook, reach=.40, darkest=.24)
look("CarvedTire", fixed_wear=True, paint_a="3a5256", wood="6d8380", grey_wood="9fb0a6", worn=.80, salt=.7, depth=1.5, iron="4a4f50", iron_edge="93a89f",
     cloth="e3d3aa", cloth_b="2f6f9f", cloth_c="d8682c", cloth_d="cfb284", rope_low="4a2c17", rope_high="d3a15c", damp=.55, damp_height=.16, corner_shade="5f5668")
