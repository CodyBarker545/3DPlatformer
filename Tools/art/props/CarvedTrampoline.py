"""The net trampoline: eight short fat logs in a crooked ring, each leaning on the next, bound at the corners with thick rope, and a fat teal net slung across that sags in the middle.
A pale ring of rope in the middle of the net says where to jump. 4.6 m across, solid 0.86 m up.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedTrampoline.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import CLOTH_B, CLOTH_C, CLOTH_D, K, PAINT_A, PAINT_B, PAINT_C, PX, ROPE, RUBBER, SIZE, SPOT, WOOD, Z, Prop, curve, even, frames, look, smooth, unit  # noqa: E402

p = Prop("CarvedTrampoline", 31)
rnd = np.random.default_rng(12)
rad = math.radians
OUT, HIGH, EIGHTH = 1.985, .765, math.tau / 8     # The logs' middle lines: how far out and how high.
ring = lambda a, r, z=0.: np.array([r * math.cos(a), r * math.sin(a), z])


# ---- Round wood
def log(a, b, fat, code, tone, sides=10, cuts=3, bow=(0, 0, 0), upright=False, seed=0, ends=(True, True), flare=0.):
    """A round log from a to b with real carved grain along it: the four sides of a carved post, rolled up."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    r_ = np.random.default_rng(seed)
    t = np.linspace(0, 1, cuts + 1)
    C = a + (b - a) * t[:, None] + np.outer(np.sin(t * math.pi), bow)
    T, A, B = frames(C)
    th = np.linspace(0, math.tau, sides, endpoint=False) + r_.uniform(0, 1)
    phase = r_.uniform(0, 6, 3)
    r = fat * (1 + .055 * np.sin(2 * th[None] + phase[0] + t[:, None] * 1.5) + .035 * np.sin(3 * th[None] + phase[1]) + .05 * np.sin(t[:, None] * 5 + phase[2]) + flare * (1 - t[:, None]) ** 2)
    P = C[:, None] + r[..., None] * (A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None])
    name = f"post{seed % 3}"
    k = K[name]
    long = np.linalg.norm(b - a)
    start = r_.uniform(.15, max(.16, k.L - long - .15))
    uv, Q = [], []
    for i in range(cuts):
        for j in range(sides):
            face = ("1+1", "2+1", "1-1", "2-1")[(j // 2) % 4]
            x, y, _, turn = SPOT[name, face]
            s = (np.array([j % 2, j % 2, j % 2 + 1, j % 2 + 1]) / 2 * .72 + .14) * .46
            u = np.stack([start + long * t[[i, i + 1, i + 1, i]], s], 1)
            uv.append((np.array([x, y]) + (u[:, ::-1] if turn else u) * PX) / SIZE)
            j1 = (j + 1) % sides
            Q.append((i * sides + j, (i + 1) * sides + j, (i + 1) * sides + j1, i * sides + j1))
    kind = code + (0 if upright else .25 if abs(unit(b - a)[0]) < .7 else -.25)
    Q = np.array(Q)[:, ::-1]
    p.add(P.reshape(-1, 3), Q, tone, kind, np.array(uv)[:, ::-1], "wood")
    for end, way, on in ((0, -T[0], ends[0]), (-1, T[-1], ends[1])):   # Sawn ends: a rubbed rim, then pale wood with a darker heart.
        if not on:
            continue
        rim, mid = P[end], C[end]
        slant = (rim - mid) @ unit(np.cross(way, Z) + .4 * Z) * .22
        lip = mid + (rim - mid) * .86 + way * (.035 + slant)[:, None]
        rows = np.concatenate([rim, lip])
        q = p.tube_quads(2, sides)
        p.add(rows, q if end else q[:, ::-1], .92, WOOD, label="cloth")
        core = np.concatenate([lip, mid + (lip - mid) * .02])
        p.add(core, q if end else q[:, ::-1], np.repeat((.95, .30), sides), WOOD, label="cloth")


def line(C, r, code=ROPE, sides=6, shade=1., turn=1.4, label="rope", tone=None, low=.75):
    """A rope of three strands (two, if sides is 4) that wind along it. tone given: a plain cord instead."""
    C = np.asarray(C, float)
    _, A, B = frames(C)
    n = len(C)
    k = np.arange(sides)[None]
    th = k * math.tau / sides + np.arange(n)[:, None] * (turn if tone is None else 0) + (0 if tone is None else math.pi / 2)
    crest = (k % 2) * np.ones((n, 1)) if tone is None else np.ones((n, sides))
    R = r * (low + (1 - low) * crest)
    P = C[:, None] + (R * np.cos(th))[..., None] * A[:, None] + (R * np.sin(th))[..., None] * B[:, None]
    p.add(P.reshape(-1, 3), p.tube_quads(n, sides), (-.25 + 1.25 * crest).ravel() if tone is None else tone, code, label=label, shade=np.repeat(np.broadcast_to(shade, n), sides) * (1 if code == ROPE or tone is not None else (.66 + .34 * crest).ravel()))


# ---- Eight logs. Each one's left end lies on its neighbour's right end, so the ring climbs and drops all the way round.
corner = [(k + .5) * EIGHTH for k in range(8)]
wood = [(WOOD, .62), (PAINT_A, .55), (WOOD, .86), (PAINT_B, .70), (WOOD, .48), (PAINT_A, .75), (WOOD, .74), (PAINT_C, .55)]
fats = (.178, .165, .185, .170, .176, .182, .168, .180)
logs = []
for k in range(8):
    m = k * EIGHTH
    side = np.array([-math.sin(m), math.cos(m), 0])
    mid = ring(m, OUT, HIGH) + side * rnd.uniform(-.02, .02)
    half0, half1 = OUT * math.tan(EIGHTH / 2) + .01, OUT * math.tan(EIGHTH / 2) + rnd.uniform(.15, .27)   # The low end stops inside the log that lies on it.
    tilt = .055
    a, b = mid - side * half0 - Z * tilt, mid + side * half1 + Z * tilt
    log(a, b, fats[k], *wood[k], bow=ring(m, rnd.uniform(-.01, .03), -.01), seed=40 + k, ends=(False, True))
    logs.append((a, b))

# ---- Four stubby legs, kicked out at the foot.
for i, k in enumerate((0, 2, 4, 6)):
    c = corner[k]
    log(ring(c + (-.05, .04, -.03, .05)[i], 2.10, 0), ring(c, 1.98, .74), .175, WOOD, (.30, .42, .25, .38)[i], sides=9, cuts=2, upright=True, seed=60 + i, ends=(False, False), flare=.12)

# ---- The net.
SAG, EDGE = .700, .905


def border(a):
    """Where the net's edge is: pulled out where it is tied, slack between."""
    a = np.asarray(a, float)
    return 1.735 - .060 * np.cos(8 * a) + .050 * np.cos(16 * a)


def net(x, y):
    """The net as it hangs, from a flat place: a little dragged about, and lowest just off the middle."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    t = np.clip(np.hypot(x, y) / border(np.arctan2(y, x)), 0, 1)
    in_ = 1 - t ** 4
    xx = x + in_ * (.030 * np.sin(y * 2.0 + 1))
    yy = y + in_ * (.030 * np.sin(x * 1.9 + 2))
    return np.stack([xx, yy, SAG + (EDGE - SAG) * t ** 1.8 + in_ * .008 * np.sin(x * 3 + y * 2)], -1)


STEP, TURN = .245, rad(38)
c, s = math.cos(TURN), math.sin(TURN)
rows = (np.arange(-7, 7) + .5) * STEP
for way in (0, 1):
    for i, q in enumerate(rows):
        u = np.linspace(-1.9, 1.9, 381)
        x, y = (u * c - q * s, u * s + q * c) if way == 0 else (q * c - u * s, q * s + u * c)
        on = np.hypot(x, y) < border(np.arctan2(y, x))
        if on.sum() < 25:
            continue
        x, y = x[on], y[on]
        C = net(x, y)
        C[:, 2] += (.012 if (i + way) % 2 else -.004)
        C = even(C, .46)
        line(C, .034, CLOTH_B, 3, .68 + .32 * smooth(SAG, EDGE, C[:, 2]), tone=.15 + .8 * rnd.random(), label="net")
for q in rows:                                      # A flat knot where two cords cross.
    for w in rows:
        x, y = q * c - w * s, q * s + w * c
        if math.hypot(x, y) > border(math.atan2(y, x)) - .10:
            continue
        o = net(x, y)
        a = TURN + np.arange(4) * math.tau / 4
        way = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        p.add(o + way * .064 + Z * .041, [(0, 1, 2, 3)], .80, CLOTH_B, label="cloth", shade=.68 + .32 * smooth(SAG, EDGE, o[2]))

a = np.linspace(0, math.tau, 45)
line(np.c_[border(a) * np.cos(a), border(a) * np.sin(a), EDGE + .010 * np.sin(5 * a)], .052, CLOTH_C, 4, label="edge")
a = np.linspace(0, math.tau, 22)
r = .60 + .02 * np.sin(3 * a)
line(net(r * np.cos(a) + .02, r * np.sin(a) - .02) + Z * .022, .058, CLOTH_D, 4, label="mark")


# ---- Rope over the logs.
def lash(at, wide, high, r, turns, lean=0., from_=0., step=.150, inner=None):
    """Turns round a log: at = its middle there, wide and high = half the size of what is bound. inner: pulled in to the net's edge."""
    n = unit((at[0], at[1], 0))
    t = np.cross(Z, n)
    g = np.linspace(from_, from_ + turns * math.tau, 200)
    co, si = np.cos(g), np.sin(g)
    w = np.where(co < 0, inner, wide) if inner else wide
    q = (g - from_) / (turns * math.tau) - .5
    co, si = np.sign(co) * np.abs(co) ** .85, np.sign(si) * np.abs(si) ** .85    # A little square: it lies on the wood.
    return even(np.asarray(at) + n * (co * w)[:, None] + Z * (si * high)[:, None] + t * (q * (r * 2.05 * turns) + lean * si)[:, None], step)


for k in range(8):
    # At a corner: one fat turn round both logs and the net's edge.
    c0 = corner[k]
    at = (logs[k][1] + logs[(k + 1) % 8][0]) / 2
    at = ring(c0, OUT / math.cos(EIGHTH / 2) - .015, HIGH)
    line(lash(at, .225, .247, .054, 1.12, lean=.05 * (-1) ** k, from_=-2.2, inner=.37, step=.136), .080, label="lash")
    # Over the middle of a log: one turn that holds the net's edge.
    m = k * EIGHTH + rad((3, -4, 2, 5, -3, 4, -2, -5)[k])
    at = ring(m, OUT, HIGH + .01)
    line(lash(at, fats[k] + .040, fats[k] + .045, .044, 1, lean=.04, from_=-1.6, inner=.37), .064, label="tie")

# ---- Knots: one short turn binds the two together, and its end hangs down. Net floats are strung on two of them.
for k, drop, floats in ((1, .30, 1), (3, .28, 0), (5, .28, 2), (7, .26, 0)):
    n = ring(corner[k], 1)
    t = np.cross(Z, n)
    at = ring(corner[k], OUT / math.cos(EIGHTH / 2) + .005, HIGH)
    up = rad(24)
    o = unit(n * math.cos(up) + Z * math.sin(up))
    q = at + n * .235 * math.cos(up) + Z * .262 * math.sin(up)
    g = np.linspace(-.3, math.tau + .5, 7)
    turn = q + t * (.105 * np.cos(g))[:, None] + o * (.020 + .070 * np.sin(g))[:, None] + np.cross(o, t) * (.035 * (g / math.tau - .5))[:, None]
    line(turn, .058, label="knot")
    side = (-1) ** (k // 2)
    a = q + o * .085 + t * .03 * side
    tail = curve([a, a + n * .03 + t * .07 * side - Z * .05, a + t * .10 * side - Z * drop * .55, a + t * .07 * side - Z * drop - n * .02], .12)
    line(tail, .054, ROPE, 4, label="tail")
    end = tail[-1]
    if not floats:
        p.turned(end, tail[-2] - end, [(.002, -.03), (.050, -.02), (.055, .035), (.030, .05)], 6, CLOTH_C, tone=.6, label="tail")
    for i in range(floats):
        way = unit(-Z + t * (.25 * side, -.35 * side)[i])
        c = end + (Z * .02 if i == 0 else -Z * .21 + t * .07 * side + n * .01)
        p.turned(c, way, [(.020, -.015), (.105, .030), (.122, .100), (.085, .195), (.002, .225)], 8, RUBBER, tone=.5, label="float")


def crook(q):
    """To the older one's size, feet on the ground."""
    x, y, z = q.T
    return np.c_[(x - (x.min() + x.max()) / 2) * 4.60 / np.ptp(x), (y - (y.min() + y.max()) / 2) * 4.57 / np.ptp(y), np.maximum(z, 0)]


p.solids.append([(2.12 * math.cos(math.tau * i / 20), 2.12 * math.sin(math.tau * i / 20), z) for i in range(20) for z in (0, .86)])
p.finish(crook, reach=.40, darkest=.26)
look("CarvedTrampoline", fixed_wear=True, weathered=1., silver="a08a66", under="8a5a35", wood="7d573a", grey_wood="a08560", grime="35291e", moss="606441", rust="743922", half_long=99., nails_at="v99,99,99",
     paint_a="a9702f", paint_b="3a5f74", paint_c="9c4632", cloth_b="31ab9b", cloth_c="1d7d72", cloth_d="d9c8a4", rubber="d2662a", rope_low="3f2716", rope_high="d0a462", iron="3b3436", iron_edge="9a948f",
     worn=.70, salt=.40, damp=.55, damp_height=.28, corner_shade="6b5560", depth=1.5)
