"""The salt tub: a tall, leaning vat of fat uneven staves in pale, wet sea-blue paint, wider at its top, with a thick rolled lip that water runs down from. Two rusty hoops hang askew,
one stave was replaced and painted a stronger blue, a hole is mended with an orange board, and salt fills it to the lip and has spilled over.
True size: 6 x 4 m, its landing 8.50 m up, so it stands in the level at scale 1. The older Tub is one metre each way and was stretched there.
It must look pale and wet, because the tongue slips off it. For the same reason it brings no solid shape: the level's own box is in the group tongue_slick, and a second body would let the tongue hold.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedTub.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import CLOTH, DARK, IRON, PAINT_A, PAINT_B, PAINT_C, RUBBER, Z, Prop, look, smooth, unit  # noqa: E402

HIGH, THICK, LIP = 8.50, .17, .56    # Where he lands, how thick a stave is, how high the lip is.
p = Prop("CarvedTub", 37)
rnd = np.random.default_rng(12)

# ---- Its outline: an oval with full corners, because the solid shape is a box. t runs once round it, evenly, from the right side over the back.
_a = np.linspace(0, math.tau, 721)
_c, _s = np.cos(_a), np.sin(_a)
_o = np.stack([np.sign(_c) * np.abs(_c) ** .70, np.sign(_s) * np.abs(_s) ** .70], 1)
_far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_o * (2.8, 1.8), axis=0), axis=1))]
_far /= _far[-1]
ROUND = 16.6


def rim(t, hx, hy, out=0.):
    """Points on the outline, half as wide as hx and hy, moved out by so many metres."""
    t = np.asarray(t, float)
    f = lambda q: np.stack([np.interp(q % 1, _far, _o[:, k]) for k in (0, 1)], -1) * np.stack(np.broadcast_arrays(hx, hy), -1)
    d = f(t + .012) - f(t - .012)
    n = np.stack([d[..., 1], -d[..., 0]], -1) / np.linalg.norm(d, axis=-1, keepdims=True)
    return f(t) + n * np.asarray(out, float)[..., None], n


def half(z):
    """How wide the staves stand at that height: narrow at the foot, no belly. That is what tells it from the barrel."""
    k = np.clip(np.asarray(z, float) / HIGH, 0, 1)
    return 2.50 + .34 * k ** .85, 1.58 + .25 * k ** .85


def body(t, z, out=0.):
    z = np.broadcast_to(np.asarray(z, float), np.shape(t))
    q, n = rim(t, *half(z), out)
    return np.concatenate([q, z[..., None]], -1), np.concatenate([n, np.zeros_like(z)[..., None]], -1)


def strips(G, tone, code, label, shade=1., turn=False):
    G = np.asarray(G, float)
    n, m = G.shape[:2]
    i = np.arange(n * m).reshape(n, m)
    Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    p.add(G.reshape(-1, 3), Q[:, ::-1] if turn else Q, np.broadcast_to(tone, (n, m)).ravel(), code, label=label, shade=np.broadcast_to(shade, (n, m)).ravel())


# ---- Staves: share of the round, foot, tone, slant, how far it stands out, paint.
STAVES = ((1.25, .00, .70, .010, .02, PAINT_A), (.80, .08, .30, -.012, -.03, PAINT_A), (1.10, .02, .90, .006, .03, PAINT_A), (1.35, .00, .50, -.010, -.01, PAINT_A), (.75, .07, .75, .014, .04, PAINT_A),
          (1.15, .03, .35, .0, -.02, PAINT_A), (.95, .00, .85, -.012, .03, PAINT_A), (1.30, .06, .55, .010, .0, PAINT_A), (.80, .00, .25, .012, -.03, PAINT_A), (1.20, .09, .80, -.008, .03, PAINT_A),
          (1.00, .00, .60, .012, .055, PAINT_B), (.90, .05, .40, -.010, -.02, PAINT_A), (1.30, .00, .95, .006, .02, PAINT_A), (.80, .06, .50, -.014, -.03, PAINT_A), (1.15, .00, .75, .010, .03, PAINT_A))
SNAPPED = 11
whole, t0 = sum(s[0] for s in STAVES), .03
for i, (share, low, tone, skew, out, code) in enumerate(STAVES):
    wide, mid = share / whole, t0 + share / whole / 2
    high = HIGH - .30
    p.wood(f"roof{i % 4}", (0, 0, 0), Z, (1, 0, 0), (high - low, THICK, wide * ROUND * .965), code, tone, cut=1.5, turn_over=i % 3 == 1, upright=True)
    P = p.P[-1]
    o, w, z = P[:, 0].copy(), P[:, 1] / ROUND, P[:, 2] + (high + low) / 2
    o = o + out - .055 * (2 * w / wide) ** 2 - THICK / 2
    if i == SNAPPED:                 # Its foot has snapped off at a slant, and stands out a little.
        k = smooth(2.2, .1, z)
        q = w / wide
        z = z + k * (.85 + .75 * q + .10 * np.sin(q * 17))
        o = o + .05 * k
    p.P[-1] = body(mid + w + skew * (z / HIGH - .5), z, o)[0]
    t0 += wide
zs, ts = np.array([.0, 4., HIGH - .3]), np.linspace(0, 1, 29)
strips(np.stack([body(ts, z, np.full(29, -THICK * .95))[0] for z in zs]), .5, DARK, "inside", shade=.3)

# ---- The lip: five thick timbers bent round it, each at its own height by a finger, their ends not quite meeting.
JOINTS = np.array([.055, .265, .43, .63, .86, 1.055])
for i, (a, b) in enumerate(zip(JOINTS, JOINTS[1:])):
    up, tilt, fatter = (.0, -.012, .004, -.008, .002)[i], (.008, .012, -.008, .010, -.008)[i], (.40, .37, .42, .38, .41)[i]

    def path(u, a=a, b=b, up=up, tilt=tilt, fatter=fatter):
        q, n = rim(a + .001 + (b - a - .002) * np.asarray(u), 2.990, 1.922, np.full(np.shape(u), -fatter / 2))
        return np.c_[q, HIGH + .008 - LIP / 2 + up + tilt * (2 * np.asarray(u) - 1)], np.c_[n, np.zeros(len(n))]
    p.wood(f"post{i % 3}", None, None, None, ((b - a) * ROUND * 1.03, fatter, LIP), PAINT_A, (.95, .70, .85, .6, .9)[i], cut=.95, path=path)
    p.C[-1][:, 1] = (PAINT_A + .25) / 16

# ---- Two hoops, dented, bitten at the edges, slipped to one side. Their ends lap and are bolted.
for z0, wide, tilt, low_at, start, seed in ((1.55, .40, .16, .80, .70, 1), (5.75, .36, .20, .20, .84, 2)):
    r = np.random.default_rng(seed)
    n = 34
    s = np.linspace(0, 1.045, n)
    h = z0 - tilt * np.cos((start + s - low_at) * math.tau) + .025 * np.sin(s * 19)
    lift = .055 + .055 * smooth(.985, 1.0, s)
    lo = -wide / 2 + .014 * np.sin(s * 31) + r.uniform(-.014, .014, n)
    hi = wide / 2 + .014 * np.sin(s * 27 + 2) + r.uniform(-.014, .014, n)
    for k in r.uniform(.05, .95, 3):
        lo += .075 * np.clip(1 - ((s - k) / .018) ** 2, 0, 1)
        hi -= .070 * np.clip(1 - ((s - (k + .37) % 1) / .018) ** 2, 0, 1)
    dent = r.uniform(-.012, .008, (n, 3))
    for k in r.uniform(0, 1, 7):
        dent -= .045 * np.exp(-((s - k) / .012) ** 2)[:, None] * np.array([.5, 1, .6])[None]
    e = .035
    at = lambda w, o: body(start + s, h + w, np.broadcast_to(o, n))[0]
    lift[-1] -= .03
    for G, tone in (((at(lo, -.06), at(lo, lift - e)), (.15, .7)), ((at(lo, lift - e), at(lo + e, lift + dent[:, 0])), (1., .9)), ((at(lo + e, lift + dent[:, 0]), at((lo + hi) / 2, lift + dent[:, 1]), at(hi - e, lift + dent[:, 2])), (.6, .2, .6)),
                    ((at(hi - e, lift + dent[:, 2]), at(hi, lift - e)), (.9, 1.)), ((at(hi, lift - e), at(hi, -.06)), (.7, .15))):
        strips(np.stack(G, 1), np.array(tone)[None], IRON, "iron", turn=True)
    for k, more in ((1.022, .10), (.33, .045), (.60, .045)):      # Forged heads: seven uneven corners.
        q, out = body(np.array([start + k]), z0 - tilt * math.cos((start + k - low_at) * math.tau) + .025 * math.sin(k * 19), np.array([more]))
        out = unit(out[0])
        a, b = np.cross(out, Z), Z
        th = k * 9 + np.arange(7) * math.tau / 7
        f = 1 + .12 * np.sin(th * 2 + k * 5)
        rings = [q[0] + out * up + (a * np.cos(th)[:, None] + b * np.sin(th)[:, None]) * (.105 * g * f)[:, None] for g, up in ((1.1, -.04), (1., .045), (.72, .075), (.05, .08))]
        for j, tone in enumerate(((.2, .8), (1., .75), (.6, .3))):
            p.add(np.concatenate(rings[j:j + 2]), p.tube_quads(2, 7), np.repeat(tone, 7), IRON, label="bolt")

# ---- The mended hole: an orange board over a seam, a little crooked, with a dark gap showing beside it.
MEND, MEND_Z = .655, 3.55
p.wood("frame1", (0, 0, 0), Z, (1, 0, 0), (1.35, .13, .60), PAINT_C, .7, cut=.5, upright=True)
P = p.P[-1]
o, w, z = P[:, 0].copy(), P[:, 1], P[:, 2]
c, s = math.cos(.13), math.sin(.13)
w, z = w * c - z * s, w * s + z * c
p.P[-1] = body(MEND + w / ROUND, z + MEND_Z, o + .085)[0]
for w, z in ((-.22, .55), (.10, .60), (-.12, -.58), (.20, -.52)):
    q, out = body(np.array([MEND + w / ROUND]), z + MEND_Z, np.array([.150]))
    p.nail(q[0], out[0], .055, 6)

# ---- Salt, trodden level with the lip. It sinks a finger toward the middle and is heaped against the timbers.
rings, around = np.array([1.0, .93, .80, .55, .28, .02]), np.linspace(0, 1, 27)
G, tones = [], []
for i, k in enumerate(rings):
    q, _ = rim(around, 2.78 * k, 1.72 * k)
    lump = .010 * np.sin(q[:, 0] * 3.1 + 1) * np.cos(q[:, 1] * 3.7) + .006 * np.sin(q[:, 0] * 7 + q[:, 1] * 5)
    z = HIGH + (-.018, -.006, -.004, -.008, -.010, -.008)[i] + lump
    z[-1] = z[0]
    G.append(np.c_[q, z])
    tones.append(.55 + 22 * lump)
strips(np.stack(G), np.stack(tones), CLOTH, "cloth")


def tongue(t, start, long, wide, fat, code, lab, drift=0., drop=0., lipped=True, n=6):
    """Something that has run over the lip and down: salt, thick; or water, thin with a drop at its end."""
    over = [(-.52, HIGH - .02), (-.30, HIGH + .004), (-.10, HIGH - .02), (-.015, HIGH - .14), (-.010, HIGH - .34), (-.04, HIGH - .54)] if lipped else [(.0, HIGH - .16), (.012, HIGH - .34), (-.04, HIGH - .54)]
    line = []
    for o, z in over:
        q, nn = rim(np.array([t]), 2.990, 1.922, np.array([o]))
        line.append((q[0][0], q[0][1], z))
    for z in HIGH - .72 - (long - .72) * (1 - (1 - np.linspace(0, 1, n)) ** 1.9):
        line.append(tuple(body(np.array([t + drift * (HIGH - z) / ROUND]), z, np.array([.02]))[0][0]))
    C = np.array(line)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    side = np.array([-rim(np.array([t]), 2.9, 1.9)[1][0][1], rim(np.array([t]), 2.9, 1.9)[1][0][0], 0])
    out = np.cross(T, side)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    k = far / far[-1]
    w = wide * ((1 - .62 * smooth(.1, 1., k)) * (1 + .16 * np.sin(far * 4.1 + t * 40)))
    if drop:
        w = wide * (.62 + .25 * np.cos(far * 3 + t * 30)) + drop * np.exp(-((k - .90) / .07) ** 2)
    w = w * np.sqrt(np.clip(1 - np.clip((k - .90) / .101, 0, 1) ** 2, 0, 1))
    u = np.linspace(-1, 1, 6 if not drop else 4)
    f = fat * (1 + (.8 * np.exp(-((k - .90) / .07) ** 2) if drop else 0)) * np.sqrt(np.clip(1.02 - k ** 6, 0, 1))
    high = np.sqrt(np.clip(1 - u ** 2, 0, 1))
    X_ = C[:, None] + side[None, None] * (w[:, None] / 2 * u[None])[..., None] + out[:, None] * (f[:, None] * high[None] - .03)[..., None]
    if lipped:
        X_[..., 2] = np.minimum(X_[..., 2], HIGH + .022)
    strips(X_, .45 + .5 * high[None], code, lab, turn=True)


for t, long, wide in ((.705, 2.5, 1.35), (.235, 1.9, 1.10), (.93, 1.5, .80)):
    tongue(t, 0, long, wide, .135, CLOTH, "cloth", drift=.05)
for t, long, wide, drop in ((.565, 4.6, .26, .16), (.615, 1.7, .14, .10), (.80, 2.6, .17, .12), (.045, 4.2, .24, .15), (.13, 2.1, .16, .12), (.33, 5.0, .28, .16), (.44, 2.2, .16, .11)):
    tongue(t, 0, long, wide, .05, RUBBER, "cloth", drop=drop, lipped=False, n=8)

# ---- Where it landed: heaps at the foot, lumpy.
for t, wide, high in ((.71, 1.10, .72), (.235, .90, .56)):
    q, n = body(np.array([t]), 0., np.array([-.06]))
    side = np.array([-n[0][1], n[0][0], 0])
    th = np.linspace(math.pi, 0, 9)
    G = [[q[0] + side * wide * math.cos(a) * k * (1 + .10 * math.sin(a * 5 + t * 9)) + n[0] * .42 * abs(math.sin(a)) * k + Z * high * (.5 + .5 * math.cos(math.pi * k)) * (1 + .22 * k * math.sin(a * 4 + k * 5)) for a in th] for k in (.02, .25, .5, .75, 1.)]
    strips(G, np.array([.95, .85, .75, .65, .5])[:, None], CLOTH, "cloth", turn=True)


def crook(P):
    """The top stays over the solid shape, dead level. Below, it leans, bows and is wrung a little."""
    x, y, z = P.T
    k = np.clip((HIGH - .6 - z) / (HIGH - .6), 0, 1)
    a = .085 * k
    x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    return np.stack([x + .11 * np.sin(k * math.pi) - .12 * k, y + .05 * np.sin(k * math.pi) * np.cos(k * 2), z], 1)


p.finish(crook, reach=.80, darkest=.42)
look("CarvedTub", weathered=.6, silver="938d80", under="7a5133", rust="6a3a22", moss="5f7466", grime="2c2a33", half_long=4.25, nails_at="v1.55, 5.75, 99", wood="6b5140", grey_wood="8b8a80",
     paint_a="5a899f", paint_b="2c6f9e", paint_c="b85f2c", cloth="a4afb2", rubber="a9cdd6", iron="3b3436", iron_edge="9a948f", rusty=.5, rough_iron=1.0, worn=.72, salt=.45, damp=.34, damp_height=11.0, corner_shade="7f93c4", depth=1.6)
