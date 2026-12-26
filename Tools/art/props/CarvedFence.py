"""Three metres of old picket fence along x: peeling paint, no two pickets alike, one snapped, one replaced by a bare board, one hanging, mended with pot rope.
Its solid is the older Fence's: 3 m long, 1.2 m high.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedFence.py -- [folder for a test]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import PAINT_B, WOOD, X, Y, Z, Prop, look, smooth  # noqa: E402

p = Prop("CarvedFence", 41)


def picket(name, x, low, high, wide, code, tone, lean=0., snapped=0., thick=.062):
    """snapped: how much lower its broken end is at one side."""
    n = len(p.P)
    p.wood(name, (x, -.055, (low + high) / 2), (lean, 0, 1), -Y, (high - low, thick, wide), code, tone, cut=.22, both=True, upright=True)
    for P in p.P[n:]:
        off, z = P[:, 0] - x - lean * (P[:, 2] - (low + high) / 2), P[:, 2]
        if snapped:
            P[:, 2] += snapped * off / wide * smooth(high - .30, high, z)
        else:  # Cut to a blunt point.
            P[:, 0] -= off * .52 * smooth(high - .17, high - .01, z)


# x, foot, top, width, paint, tone, lean
for i, (x, low, high, wide, code, tone, lean) in enumerate((
        (-1.17, .05, 1.16, .20, PAINT_B, .55, .03), (-.83, .02, 1.22, .24, PAINT_B, .75, -.05), (-.47, .06, 1.10, .18, PAINT_B, .40, .02),
        (.24, .01, 1.19, .19, WOOD, .16, -.04), (.58, .07, 1.14, .25, PAINT_B, .80, .05), (.93, -.02, 1.05, .20, PAINT_B, .50, .17), (1.29, .04, 1.20, .22, PAINT_B, .65, -.03))):
    picket(f"frame{i % 4}", x, low, high, wide, code, tone, lean)
picket("frame3", -.11, .03, .70, .23, PAINT_B, .60, -.02, snapped=.20)
p.wood("post1", (-1.45, .02, .47), (.05, 0, 1), -Y, (1.55, .17, .19), tone=.35, both=True, upright=True)
for z, tilt, name, tone in ((.33, .012, "frame1", .45), (.83, -.022, "frame2", .70)):
    p.wood(name, (0, .035, z), (1, 0, tilt), -Y, (3.04, .085, .15), tone=tone, cut=.30, both=True)
for x, lean in ((-1.17, .03), (-.83, -.05), (-.47, .02), (.24, -.04), (.58, .05), (1.29, -.03)):
    for z in (.33, .83):
        p.nail((x + lean * (z - .6) + .02, -.088, z - .02 * x), -Y, .022, 6)
p.nail((-.11, -.088, .33), -Y, .022, 6)
# The hanging one is tied on.
a = np.linspace(0, 2 * np.pi * 1.9, 20)
p.rope([(.97 + .135 * np.cos(t) * .95, -.015 + .105 * np.sin(t), .80 + .05 * (t / 6.3 - 1) + .03 * np.cos(t)) for t in a] + [(1.06, -.13, .74), (1.05, -.14, .62)], .042, sides=4, step=.035)


def crook(P):
    x, y, z = P.T
    return np.stack([x + .02 * np.sin(3 * z + x), y + .035 * np.sin(1.9 * x + .4) * np.clip(z, 0, 1.2) / 1.2, z + .025 * np.sin(2.3 * x + 1) * np.clip(z * 2, 0, 1)], 1)


p.solid_box((0, 0, .6), (3, .22, 1.2))
p.finish(crook, reach=.35)
look("CarvedFence", weathered=1.0, silver="8f897c", under="735a44", rust="6a4028", moss="6b6e50", grime="33291f", half_long=.60, nails_at="v0.33, 0.83, 99", paint_b="8f8a7b", wood="694f39", grey_wood="8f8472",
     rope_low="125248", rope_high="2f9382", iron_edge="6d6a68", worn=.72, salt=.4, damp=.55, damp_height=.30, corner_shade="6b5560", depth=1.5)
