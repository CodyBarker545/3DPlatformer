"""The pulley swing hook: an old ship's block. Two fat egg-shaped cheeks of planks in thick chipped pink, a fat wheel between them, an iron strap over the top, a big hook, a stub of rope.
It hangs from its shackle at 0.78 and the tongue sticks at 0, 0, 0, as on Pulley.glb. About 1.0 x 0.9 m, from -1.9 to 0.82.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedPulley.py -- FOLDER      needs HookPaint.gdshader in FOLDER
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from house_wood import K, PX, SIZE, SPOT  # noqa: E402
from prop_kit import DARK, IRON, PAINT_A, PAINT_B, PAINT_C, WOOD, X, Y, Z, Prop, curve, smooth  # noqa: E402

FOLDER = sys.argv[sys.argv.index("--") + 1]     # Not in the game yet, so it always needs one.
MID, HIGH, WIDE = -.37, .645, .545               # The block's middle, half its height, half its width.
GAP, THICK, FULL = .165, .165, 2.1             # From the middle to a cheek, how thick a cheek is, how full its shoulders are.
TWIST = math.radians(4)                         # It hangs a little turned, so you see the cheek and the wheel at once.
p = Prop("CarvedPulley", 7, stands=False)


def tall(x):
    """Half the height of a cheek there: an egg, cut off flat at its sides."""
    return HIGH * (1 - np.clip(np.abs(x) / WIDE, 0, .955) ** FULL) ** (1 / FULL)


def dome(x, z):
    """How far a cheek falls back from its middle."""
    return .055 * (x / WIDE) ** 2 + .075 * ((z - MID) / HIGH) ** 2


def plank(n, across, along):
    """A carved plank as prop_kit's piece(), but also cut across, so its ends can follow a round outline."""
    t = K[f"plank{n}"]
    P, N, Q, kinds, U = t.grid((across, along), 1)
    uv = np.zeros((len(Q), 4, 2))
    kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
    for k in dict.fromkeys(kinds):
        m = kinds == k
        x, y, lo, turn = SPOT[f"plank{n}", k]
        u = U[Q[m]] - lo
        uv[m] = (np.array([x, y]) + (u[..., ::-1] if turn else u) * PX) / SIZE
    return t.bend(P - N * .004), Q, uv, kinds == "1+1"


# ---- Two cheeks of three planks. One has lost its lower corner.
#        side  from   to    wood  up    down  how worn at the ends, at the outer side
PLANKS = ((-1, -.542, -.195, 0, .97, 1.03, .34, .26), (-1, -.165, .140, 1, 1.03, .98, .30, .0), (-1, .172, .545, 2, 1.00, .76, .40, .26),
          (1, -.545, -.150, 2, 1.02, .97, .34, .26), (1, -.118, .170, 0, 1.00, 1.02, .30, .0), (1, .202, .542, 1, .82, 1.02, .40, .26))
for k, a, b, n, up, down, ends, side in PLANKS:
    P, Q, uv, front = plank(n, .17, .50)
    if n % 2:
        P, Q, uv = P * (-1, 1, 1), Q[:, ::-1], uv[:, ::-1]
    s = np.clip(P[:, 0] / (3.4 / 2), -1.02, 1.02)
    x = (a + b) / 2 - k * P[:, 2] / .58 * (b - a)
    z = MID + s * tall(x) * np.where(s > 0, up, down)
    out = np.clip(P[:, 1] / .14 + .5, -.05, 1.1)
    y = k * (GAP + out * (THICK - dome(x, z)))
    worn = .10 + ends * .9 * smooth(.72, 1.0, np.abs(s)) + side * smooth(.30, .47, np.abs(x)) + (.35 * smooth(.55, .95, -s) if down < .8 else 0) + (.30 * smooth(.6, .95, s) if up < .9 else 0)
    worn = worn * (.35 + .65 * out) + .30 * smooth(.30, .15, np.hypot(z - MID, x)) + .10 * smooth(.14, .07, np.abs(x))
    p.add(np.stack([x, y, z], 1), Q, worn, PAINT_A, uv, "cheeks")
    p.add(np.stack([x, np.full(len(x), k * (GAP + .012)), z], 1), Q[front][:, ::-1], .35, WOOD, uv[front][:, ::-1], "inside", shade=.85)   # Its inner side, seen past the wheel.
for k in (-1, 1):                               # The dark in the gaps between planks.
    e = np.array([-.46, -.35, -.18, 0, .18, .20, .35, .46])
    up, down = np.where(e > .19, 1. if k < 0 else .82, 1.) * .93, np.where(e > .19, .76 if k < 0 else 1., 1.) * .93
    p.sheet(np.stack([np.c_[e, np.full(8, k * (GAP + .05)), MID + tall(e) * up], np.c_[e, np.full(8, k * (GAP + .05)), MID - tall(e) * down]]), DARK, .3, both=True)

# ---- The blocks that hold the cheeks apart: bare wood.
p.wood("frame2", (.01, 0, MID + HIGH - .075), X, Z, (.46, .17, 2 * GAP + .05), tone=.75, both=True)
p.wood("frame3", (-.01, 0, MID - HIGH + .065), X, -Z, (.44, .17, 2 * GAP + .05), tone=.4, both=True)

# ---- The wheel: two fat pink rims, a deep groove, worn a little out of round.
HUB = (0, 0, MID - .015)


def wheel(rings, code, tone, label):
    p.turned(HUB, Y, rings, 20, code, tone=tone, label=label)
    q = p.P[-1] - HUB
    an = np.arctan2(q[:, 2], q[:, 0])
    p.P[-1] = np.array(HUB) + q * np.c_[1 + .022 * np.sin(2 * an + .6), np.ones(len(q)), 1 + .022 * np.sin(2 * an + .6)]


for k in (-1, 1):
    rim = [(.10, k * .172), (.38, k * .168), (.455, k * .158), (.492, k * .122), (.482, k * .080), (.400, k * .050)]
    wheel(rim if k < 0 else rim[::-1], PAINT_C, .13, "wheel")
wheel([(.405, -.050), (.365, 0), (.405, .050)], IRON, .35, "wheel")

# ---- Iron: one strap from pin to pin over the top, a short one under the foot, the pin's two heads.


def face(z, k, lift=.0):
    return k * (GAP + THICK - dome(0, z) + lift)


def band(points, wide, thick):
    C = curve(points, .12)
    T = np.gradient(C, axis=0)
    O = np.stack([np.zeros(len(C)), T[:, 2], -T[:, 1]], 1)
    O /= np.linalg.norm(O, axis=1, keepdims=True)
    if (O * (C - (0, 0, MID))).sum() < 0:
        O = -O
    W, r = np.cross(T, O), thick * .55         # As prop_kit's strap(), but dark in the middle, so only its edges shine.
    W /= np.linalg.norm(W, axis=1, keepdims=True)
    ring = [(-wide / 2, -.01, .1), (-wide / 2, thick - r, .9), (-wide / 2 + r, thick, 1), (-wide / 2 + r + .014, thick - .003, .12), (wide / 2 - r - .014, thick - .003, .12), (wide / 2 - r, thick, 1), (wide / 2, thick - r, .9), (wide / 2, -.01, .1)]
    P = np.concatenate([(C + W * w + O * o)[:, None] for w, o, _ in ring], 1)
    i = np.arange(len(C) * 8).reshape(-1, 8)
    p.add(P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), np.tile([.10 + .92 * (k > .5) for _, _, k in ring], len(C)), PAINT_B, label="iron")
    W = np.cross(T, O) * wide * .46 / np.linalg.norm(T, axis=1, keepdims=True)
    p.sheet(np.stack([C + W, C - W]), IRON, .1, both=True)


top, foot = MID + HIGH, MID - HIGH
band([(0, face(z, -1), z) for z in (MID + .02, MID + .22, MID + .46, top - .06)] + [(0, -face(top, 1), top + .008), (0, -.15, top + .034), (0, .15, top + .034), (0, face(top, 1), top + .008)] + [(0, face(z, 1), z) for z in (top - .06, MID + .46, MID + .22, MID + .02)], .135, .036)
band([(0, face(z, 1), z) for z in (foot + .27, foot + .06)] + [(0, face(foot, 1), foot - .008), (0, .15, foot - .034), (0, -.15, foot - .034), (0, -face(foot, 1), foot - .008)] + [(0, face(z, -1), z) for z in (foot + .06, foot + .27)], .135, .036)
for k in (-1, 1):
    at = (0, face(MID, k), MID)
    p.turned(at, (0, k, 0), [(.150, -.03), (.152, .020), (.138, .040), (.120, .040), (.078, .034), (.072, .066), (.054, .080), (.034, .080), (.002, .082)], 14, IRON, (1, 2, 5, 6), .10, "iron")
    p.nail((0, face(foot + .20, k, .032), foot + .20), (0, k, 0), .034, 7)
    p.nail((0, face(top - .16, k, .032), top - .16), (0, k, .25), .034, 7)


def bar(points, thick, outs, code, tone, step=.075, label="iron"):
    """A forged bar that lies in the level of its hook. thick(t) = (half its width, half its depth); outs = which way the ridge on its back looks. Its corners are cut and rubbed."""
    C = curve(points, step)
    t = np.linspace(0, 1, len(C))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.cross(T, Y)
    if (A[len(A) // 2] @ outs) < 0:
        A = -A
    ring = ((1, -.45, 1), (1, .45, 1), (.45, 1, .55), (-.55, 1, .5), (-1, .4, .9), (-1, -.4, .9), (-.55, -1, .5), (.45, -1, .55))
    w, d = thick(t)
    P = np.concatenate([(C + A * (w * a)[:, None] + Y * (d * b)[:, None])[:, None] for a, b, _ in ring], 1)
    Q = p.tube_quads(len(C), len(ring))
    if np.cross(A[0], Y) @ T[0] < 0:
        Q = Q[:, ::-1]
    p.add(P.reshape(-1, 3), Q, tone(t[:, None], np.array([k for _, _, k in ring])[None], np.array([a for a, _, _ in ring])[None]).ravel(), code, label=label)


bar([(-.150, 0, .29), (-.166, 0, .47), (-.155, 0, .63), (-.085, 0, .745), (0, 0, .772), (.085, 0, .745), (.155, 0, .63), (.166, 0, .47), (.150, 0, .29)], lambda t: (np.full(len(t), .050), np.full(len(t), .055)), Z, IRON,
    lambda t, k, a: k * (.25 + .6 * smooth(.25, .5, t) * smooth(.75, .5, t)) + .1, .07)
for k in (-1, 1):   # Where it goes into the strap.
    p.turned((k * .152, 0, .345), Z, [(.092, -.06), (.096, .0), (.078, .025), (.055, .025)], 10, IRON, (1, 2), .1, "iron")

# ---- The hook, on a swivel under the block. Paint left on its fat back, rubbed to bright iron inside and at the tip.
p.turned((0, 0, foot - .20), Z, [(.060, -.045), (.112, -.03), (.124, -.005), (.124, .05), (.100, .08), (.096, .12), (.120, .15), (.120, .20)], 12, IRON, (1, 2, 6), .10, "iron")
bar([(0, 0, foot - .16), (.005, 0, -1.37), (.10, 0, -1.455), (.255, 0, -1.545), (.315, 0, -1.665), (.225, 0, -1.775), (.03, 0, -1.803), (-.165, 0, -1.760), (-.285, 0, -1.640), (-.345, 0, -1.500), (-.440, 0, -1.415)],
    lambda t: (np.interp(t, [0, .16, .45, .62, .82, .93, 1], [.055, .066, .095, .100, .078, .050, .006]), np.interp(t, [0, .16, .45, .62, .82, .93, 1], [.055, .066, .088, .092, .070, .044, .006])), -Z, PAINT_B,
    lambda t, k, a: np.clip(.30 - .22 * a + .62 * smooth(.70, .86, t) + .5 * smooth(.20, .08, t) + .10 * k + .35 * (k > .8) * (a < 0), 0, 1))

# ---- A stub of rope, over the wheel and out. Its cut end hangs.
an = np.linspace(-.9, math.pi * .93, 15)
R = .425
line = [(R * math.cos(a), 0, HUB[2] + R * math.sin(a)) for a in an]
p.rope(line + [(-.468, -.02, -.52), (-.496, -.04, -.74), (-.474, -.05, -.94), (-.492, -.05, -1.08)], .092, sides=5, step=.052)
for i, (a, b) in enumerate(((-.05, -.03), (.055, .01), (.00, .055), (.01, -.05))):
    p.cord([(-.489, -.05, -1.05), (-.489 + a * .5, -.05 + b * .5, -1.12), (-.49 + a * 1.3, -.05 + b * 1.3, -1.195 + .02 * i)], .030, 4, .07, tone=.85)


def crook(P):
    """It hangs turned and askew: the block tips on its shackle, the egg is lopsided, and the hook swings back under it. The shackle stays put."""
    x, y, z = P.T
    low = np.clip((.55 - z) / 1.65, 0, 1.3)
    x = x * (1 - .07 * smooth(-1.25, -1.05, z)) * (1 + .05 * (z - MID) * (np.abs(z - MID) < 1)) + .008 * np.sin(low * math.pi * .72) - .02 * smooth(-1.2, -1.9, z)
    z = z + .05 * x * smooth(.5, .1, z) * smooth(-1.5, -1.0, z)
    y = y + .025 * np.sin(z * 2.6 + .4) * smooth(.6, .2, z)
    c, s = math.cos(TWIST), math.sin(TWIST)
    return np.stack([x * c - y * s, x * s + y * c, z], 1)


p.finish(crook)
colour = lambda h: "Color(" + ", ".join(f"{int(h[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4)) + ", 1)"
NUMBERS = dict(pink=colour("f2288a"), pink_deep=colour("a81560"), pink_sun=colour("ff5fae"), glow=.30, depth=1.7, chips=.0)
with open(os.path.join(FOLDER, "CarvedPulley.tres"), "w", encoding="utf-8", newline="\n") as f:
    f.write(f'[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="{os.path.abspath(FOLDER).replace(os.sep, "/")}/HookPaint.gdshader" id="1"]\n'
            '[ext_resource type="Texture2D" path="res://Assets/Props/VillageHouses/HouseWood_Normal.png" id="2"]\n[ext_resource type="Texture2D" path="res://Assets/Props/VillageHouses/HouseWood_Surface.png" id="3"]\n\n'
            '[resource]\nshader = ExtResource("1")\nshader_parameter/normal_map = ExtResource("2")\nshader_parameter/surface = ExtResource("3")\n' + "".join(f"shader_parameter/{k} = {v}\n" for k, v in NUMBERS.items()))
