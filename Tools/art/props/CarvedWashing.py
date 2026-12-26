"""A line of washing between two crooked posts, along x: a patchwork quilt, long johns, a gansey, socks and a dish towel, all blown the same way.
Only the posts are solid, as on the older Washing.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedWashing.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import CLOTH, CLOTH_B, CLOTH_C, CLOTH_D, WOOD, X, Y, Z, Prop, look, smooth  # noqa: E402

p = Prop("CarvedWashing", 43)
line = lambda x: 2.33 - .30 * (1 - (np.asarray(x, float) / 2.45) ** 2)


def hang(x, d, side=0., folds=9., deep=.055, pinned=(0., 1.), u=0.):
    """The place of a point d metres below the line at x. The wind lifts everything the same way, more toward the foot."""
    f = np.sin(folds * x + 2.2 * d) + .45 * np.sin(folds * 1.9 * x - 1.3 * d + 1)
    y = -.05 * d - .20 * d ** 2 + deep * f * smooth(-.05, .7, d) + side
    return np.stack([x + .05 * d * np.sin(2.1 * x), y, line(x) - d + .10 * d ** 2 + .02 * np.sin(5 * x) * d], -1), f


def cloth(x0, wide, long, code, edge=lambda v: (0 * v, 0 * v + 1), start=0., puff=.045, n=9, m=9, sway=0., hem=True, sag=.045, pegs=2):
    """edge(v) = where it begins and ends across at that height, 0 to 1. puff: how far its two layers stand apart in the middle. sway: its foot pushed sideways."""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
    a, b = edge(v)
    x = x0 + wide * (a + (b - a) * u) + sway * v ** 1.3
    d = start + long * v + sag * np.abs(np.sin(np.pi * u * (pegs - 1))) * (1 - v) ** 2 * (start == 0)
    for s in (-1, 1):
        P, f = hang(x, d, s * (.006 + puff * np.sin(np.pi * u) ** .6 * smooth(-.1, .35, v)))
        tone = .56 - .22 * s * f * smooth(0, .5, v) - (.22 * ((v > .93) | (u < .02) | (u > .98)) if hem else 0)
        p.sheet(P[:, ::-1] if s > 0 else P, code, tone=0., label="cloth")
        p.C[-1][:, 0] = np.clip((tone[:, ::-1] if s > 0 else tone).ravel(), .05, 1)


def peg(x):
    z = float(line(x))
    p.wood("bar", (x, -.022, z - .02), (.12 * math.sin(40 * x), 0, 1), -Y, (.17, .05, .045), tone=.9, cut=.2, both=True, upright=True)


# ---- Posts, a short arm on each, and the line.
for k in (-1, 1):
    p.wood("post1", (k * 2.5, 0, 1.02), (k * .07, 0, 1), -Y, (3.0, .16, .19), tone=.62 - .2 * k, both=True, upright=True)
    p.wood("frame2", (k * 2.545, -.02, 2.20), (.10 * k, 1, .10 * k), X * k, (.62, .08, .13), tone=.7, both=True)
    a = np.linspace(0, math.tau * 1.7, 14)
    p.rope([(k * 2.56 + .12 * math.cos(t), .115 * math.sin(t), 2.31 + .018 * t) for t in a], .035, sides=4, step=.035)
p.solids.append([(2.5 + x, y, z) for x in (-.1, .1) for y in (-.1, .1) for z in (-.05, 2.45)])
p.solids.append([(-2.5 + x, y, z) for x in (-.1, .1) for y in (-.1, .1) for z in (-.05, 2.45)])
p.cord([(x, 0, float(line(x))) for x in np.linspace(-2.46, 2.46, 13)], .034, sides=5, step=.2)

# ---- The quilt: twelve patches, each a cloth of its own, drawn as one hanging sheet.
x0, wide, long = -2.17, 1.34, 1.22
codes = [[CLOTH_C, CLOTH, CLOTH_B, CLOTH_D], [CLOTH, CLOTH_D, CLOTH_C, CLOTH], [CLOTH_B, CLOTH_C, CLOTH, CLOTH_B]]
for r in range(3):
    for c in range(4):
        u, v = np.meshgrid(np.linspace(c / 4, (c + 1) / 4, 5), np.linspace(r / 3, (r + 1) / 3, 5))
        x, d = x0 + wide * u, long * v + .045 * np.abs(np.sin(2 * np.pi * u)) * (1 - v) ** 2
        pad = .024 * (np.sin(np.pi * (u * 4 - c)) * np.sin(np.pi * (v * 3 - r))) ** .5   # Each patch is stuffed.
        for s in (-1, 1):
            P, f = hang(x, d, s * (.008 + pad), folds=6.5, deep=.06)
            tone = np.clip(.60 - .16 * s * f * smooth(0, .5, v) - .30 * (pad < .004), .05, 1)
            p.sheet(P[:, ::-1] if s > 0 else P, codes[r][c], tone=0., label="cloth")
            p.C[-1][:, 0] = (tone[:, ::-1] if s > 0 else tone).ravel()
for x in (x0 + .05, x0 + wide / 2, x0 + wide - .05):
    peg(x)

# ---- Long johns: a waist and two legs, one kicked out by the wind.
cloth(-.68, .62, .46, CLOTH_B, lambda v: (.02 * v, 1 - .02 * v), hem=False)
cloth(-.68, .62, .92, CLOTH_B, lambda v: (.02 + .07 * v, .50 - .10 * v), start=.44, n=7, sway=-.05, puff=.05)
cloth(-.68, .62, .86, CLOTH_B, lambda v: (.50 + .10 * v, .98 - .07 * v), start=.44, n=7, sway=.11, puff=.05)
for x in (-.64, -.10):
    peg(x)

# ---- A knitted gansey, hung by its shoulders, sleeves down and out.
cloth(.22, .72, .92, CLOTH_C, lambda v: (.10 - .05 * smooth(.6, 1, v), .90 + .05 * smooth(.6, 1, v)), puff=.075, sag=.09)
cloth(.13, .24, .80, CLOTH_C, lambda v: (.05 + .1 * v, 1 - .25 * v), n=6, sway=-.13, puff=.05, sag=0)
cloth(.79, .24, .84, CLOTH_C, lambda v: (.25 * v, .95 - .1 * v), n=6, sway=.15, puff=.05, sag=0)
cloth(.225, .72, .10, CLOTH, lambda v: (.05 + 0 * v, .95 + 0 * v), start=.91, puff=.080, m=4, hem=False)   # A pale band knitted at its foot.
for x in (.30, .86):
    peg(x)

# ---- Socks, and a towel.
foot = lambda v: (0 * v, .50 + .50 * smooth(.62, .80, v))
for x, code, long in ((1.25, CLOTH_D, .52), (1.52, CLOTH_D, .47)):
    cloth(x, .22, long, code, foot, n=6, m=9, puff=.04, sag=0)
    peg(x + .06)
cloth(1.82, .40, .62, CLOTH, n=7, m=8, puff=.01)
cloth(1.815, .41, .07, CLOTH_B, start=.44, n=7, m=3, puff=.022, hem=False)
for x in (1.86, 2.18):
    peg(x)

p.finish(lambda P: np.stack([P[:, 0], P[:, 1] + .03 * np.sin(P[:, 2] * 1.7), P[:, 2]], 1), reach=.30, darkest=.55)
look("CarvedWashing", weathered=1.0, silver="8f897c", under="735a44", rust="6a4028", moss="6b6e50", grime="33291f", half_long=1.25, wood="694f39", grey_wood="8f8472", rope_low="6b5a42", rope_high="a89570",
     cloth="b8ab8e", cloth_b="96453a", cloth_c="47727e", cloth_d="b0823c", iron_edge="6d6a68", worn=.5, salt=.4, damp=.55, damp_height=.30, corner_shade="6b5560", depth=1.5)
