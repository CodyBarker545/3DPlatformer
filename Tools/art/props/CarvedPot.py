"""The lobster pot, after the developer's photos of 26 December: bleached laths with daylight between, round bows, teal net, a float inside, nothing square.
2.2 x 1.4 m, its landing 0.95 m up.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedPot.py -- [folder for a test]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import PAINT_A, PAINT_B, PAINT_C, WOOD, X, Y, Z, Prop, even, look  # noqa: E402

TOP, FLOOR = .95, .20          # Where he lands, and the top of the floor.
WIDE, FULL = .64, 2.35         # Half the width of the bows, and how full their shoulders are (2 = a half circle).
NET, TWINE, FLOAT = PAINT_A, PAINT_A, PAINT_C
p = Prop("CarvedPot", 5)

# The bow's outer line in (y, z), from one foot over the top to the other.
a = np.linspace(0, np.pi, 160)
c, s = np.cos(a), np.sin(a)
LINE = even(np.stack([WIDE * np.sign(c) * np.abs(c) ** (2 / FULL), FLOOR - .08 + (TOP - FLOOR + .08) * s ** (2 / FULL)], 1), .02)
LONG = np.linalg.norm(np.diff(LINE, axis=0), axis=1).sum()
slope = np.gradient(LINE, axis=0)
OUT = np.stack([slope[:, 1], -slope[:, 0]], 1) / np.linalg.norm(slope, axis=1, keepdims=True)


def on(u, inside=0.):
    """A place on the bow's line, u from 0 to 1: (y, z) and which way is out."""
    t = np.linspace(0, 1, len(LINE))
    at, out = (np.stack([np.interp(u, t, k[:, i]) for i in (0, 1)], -1) for k in (LINE, OUT))
    return at - out * inside, out


def bow(x, thick, wide, name, tone):
    def path(u):
        at, out = on(u, .055 + thick / 2)  # Inside the laths, as on a real one.
        return np.c_[np.full(len(at), x), at], np.c_[np.zeros(len(at)), out]
    p.wood(name, None, None, None, (LONG * .93, thick, wide), path=path, cut=.12, tone=tone)
    at, out = on(np.linspace(0, 1, 23), .055 + thick - .01)
    p.sheet(np.stack([np.c_[np.full(23, x + k), at] for k in (.46 * wide, -.46 * wide)]), WOOD, tone, shade=.8)


# ---- The foot: three skids across, four floor boards with gaps, and a sill under each net. No two ends line up.
for x, turn in ((-.80, .05), (.04, -.04), (.82, .03)):
    p.wood("post1", (x, 0, .06), (turn, 1, 0), Z, (1.36, .12, .17), tone=.25)
for i, (y, w, long, at, skew) in enumerate(((-.555, .25, 2.16, .01, .012), (-.19, .24, 2.02, -.05, -.02), (.17, .26, 2.08, .04, .015), (.55, .25, 2.18, -.01, -.012))):
    p.wood(f"plank{i % 3}", (at, y, FLOOR - .045), (1, skew, 0), Z, (long, .08, w), tone=(.8, .5, .65, .9)[i], both=True)
for x, k, tilt in ((-.985, -1, .03), (.985, 1, -.035)):
    p.wood("plank1", (x, 0, FLOOR + .045), (0, 1, tilt), (k, 0, 0), (1.30, .07, .15), tone=.85, both=True)

# ---- Three bows of bent spruce: darker, still in their bark.
for x, w, n in ((-.90, .125, "frame0"), (.05, .115, "frame3"), (.90, .125, "frame2")):
    bow(x, .085, w, n, .0)

# ---- The laths, nailed on by hand: uneven widths, gaps, lengths and slants. One has snapped off short.
#        place  width  long   middle slant  tone
LATHS = ((.060, .125, 2.08, .02, .016, .70), (.150, .115, 1.96, -.05, -.030, .95), (.238, .130, 2.12, .03, .024, .55), (.325, .120, 2.02, -.02, -.026, 1.), (.412, .125, 2.14, .02, .022, .80),
         (.500, .135, 2.00, -.03, -.020, .60), (.590, .120, 2.10, .04, .028, .95), (.678, .125, 1.22, -.42, .050, .75), (.765, .120, 2.06, .00, -.026, 1.), (.852, .130, 1.98, .04, .024, .60), (.942, .120, 2.10, -.02, -.014, .85))
for i, (u, wide, long, mid, skew, tone) in enumerate(LATHS):
    at, out = on(u, .026)
    side = np.array([-out[1], out[0]])
    p.wood(f"plank{(0, 2, 1)[i % 3]}", (mid, *at), (1, *(skew * side)), (0, *out), (long, .055, wide), tone=tone, both=True)
    for x in (-.90, .05, .90):
        if abs(x - mid) < long / 2 - .05 and (i + round(x)) % 3 == 0:
            p.nail((x, *(at + side * skew * (x - mid) + out * .016)), (0, *out), .021, 6)


# ---- Net: big loose diamonds, thick twine. Tied to the bow and the sill.
def roof(y):
    """How high the inside of the bow is there."""
    k = np.clip(np.abs(y) / (WIDE - .10), 0, 1)
    return FLOOR + (TOP - .13 - FLOOR) * (1 - k ** FULL) ** (1 / FULL)


for x, k0 in ((-.93, -1), (.93, 1)):
    for k in (-1, 1):
        for c in np.arange(-1.0, 1.1, .20) + .04 * k:
            t = np.linspace(-1.2, 1.2, 240)
            line = np.stack([t, FLOOR + .40 + (t - c) * k * 1.25], 1)
            line = line[(np.abs(line[:, 0]) < WIDE - .10) & (line[:, 1] > FLOOR + .06)]
            line = line[line[:, 1] < roof(line[:, 0]) + .02] if len(line) else line
            if len(line) > 1 and np.linalg.norm(line[-1] - line[0]) > .12:
                q = np.linspace(0, 1, 5)[:, None]
                cut = line[0] * (1 - q) + line[-1] * q
                sag = np.sin(q[:, 0] * np.pi)
                p.cord(np.c_[x + k0 * (.035 * sag + .007 * k), cut[:, 0], cut[:, 1] - .012 * sag], .028, step=.13, code=NET, tone=.6)

# ---- A float inside, seen through the laths and the net.
p.turned((.44, -.12, FLOOR + .155), (.5, .75, .28), [(.01, -.22), (.075, -.21), (.145, -.13), (.165, 0), (.150, .12), (.07, .20), (.055, .27), (.005, .28)], 14, FLOAT, tone=.6, label="float")
p.turned((.44, -.12, FLOOR + .155), (.5, .75, .28), [(.167, -.045), (.174, -.035), (.174, .035), (.167, .045)], 14, PAINT_B, tone=.9, label="float")


# ---- The hauling rope: turns round a foot of the bow, hangs along the front, and ends in a loose loop on the sill.
def wrap(side, turns):
    t = np.linspace(0, turns * 2 * np.pi, int(turns * 12) + 1)
    return [(.90 + .115 * np.sin(k), side * (.545 + .10 * np.cos(k)), .47 - .085 * k / (2 * np.pi)) for k in t]


p.rope(wrap(1, 1.3) + [(1.05, .36, .33), (1.065, .16, .20), (1.065, -.06, .15), (1.065, -.26, .22), (1.04, -.42, .36), (.985, -.50, .46)], .066, pitch=.30, sides=4, step=.042)


def crook(P):
    """Years of being stood on: the hood slumps to one side, one end leans out, the other in, and its back sags. The middle of the top stays level."""
    x, y, z = P.T
    h = np.clip((z - FLOOR) / (TOP - FLOOR), 0, 1.1)
    end = x / .9
    low = np.clip(np.abs(y) / WIDE, 0, 1) ** 2
    return np.stack([x + h * (.075 + .075 * end) + .02 * h * np.sin(y * 3),
                     y + h * (.105 * end - .045) + .02 * np.sin(x * 2.2) * h,
                     z + h * (.022 * end * (1 - low) - .06 * (1 - end ** 2) * low + .075 * y * end) + .012 * np.sin(x * 2.4 + 1) * (z < .3) * np.clip(z / .2, 0, 1)], 1)


p.solid_box((0, 0, TOP / 2), (2.2, 1.4, TOP))  # He lands on this: flat, and as wide as the floor.
p.finish(crook)
# The rows of nails lean as the bows do in crook().
look("CarvedPot", weathered=1.0, silver="938d80", under="735a44", rust="6a4028", moss="6b6e50", grime="33291f", half_long=1.05, nails_at="v-0.90, 0.05, 0.90", nails_lean="v-0.020, 0.10, 0.111", paint_a="23917f", paint_b="d9d2c0", paint_c="d2662a", wood="694f39", grey_wood="8f8472", rope_low="125248", rope_high="2f9382",
     iron_edge="6d6a68", worn=.0, salt=.45, damp=.5, damp_height=.25, corner_shade="6b5560", depth=1.5)
