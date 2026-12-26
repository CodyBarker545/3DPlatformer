"""The wharf barrel: fat in the middle, uneven staves that have slipped and snapped at the rim, rusty hoops knocked askew, and pot rope tied on where one hoop is gone.
CarvedBarrelHoops is the same barrel with its fourth hoop still on, so that not every barrel wears the rope. Both share one look.
1.16 m across its hoops, its landing 1.40 m up. Same solid shape as the older Barrel.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedBarrel.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import DARK, IRON, ROPE, WOOD, X, Y, Z, Prop, look, smooth, unit  # noqa: E402

HIGH, LID, THICK = 1.40, 1.365, .085   # Where he lands, the top of the lid just under the rim, and how thick a stave is.
END, BELLY = .450, .092                # How wide it is at both ends, and how much fatter in the middle.
def build(name_, roped):
    p = Prop(name_, 11)


    def fat(z):
        """How far out the staves are at that height. The belly has sunk a little below the middle."""
        k = np.clip(np.asarray(z, float) / HIGH, 0, 1) ** .93
        return END + BELLY * np.sin(np.pi * k) ** 1.1


    def upright():
        """Marks the last piece as standing wood, halfway between the kit's two marks (along x, across it). CarvedProp.gdshader has to know this third one, or the cracks run round the barrel."""
        p.C[-1][:, 1] = (WOOD + .5) / 16


    def stave(name, turn, wide, low, high, tone, skew=0., out=0., slope=0., flip=False):
        """turn, wide: where its middle is and how much of the round it takes, in radians. skew: how far its top is turned. slope: a broken end, metres higher at one side than the other."""
        middle, long, R = (low + high) / 2, high - low, END + BELLY
        for back in (False, True):
            p.wood(name, (0, 0, 0), Z, X, (long, THICK, wide * R), tone=tone, cut=.21, turn_over=flip)
            P = p.P[-1]
            o, w, z = P[:, 0].copy(), P[:, 1] / R, P[:, 2] + middle
            if slope:
                z += slope * (w / wide) * smooth(high - .30, high, z)
            if back:
                o = -o
                Q = p.Q[-1][:, ::-1]
                keep = z[Q - Q.min()].min(1) > HIGH - .30 if len(Q) else []
                p.Q[-1], p.U[-1], p.T[-len(keep):] = Q[keep], p.U[-1][:, ::-1][keep], ["wood"] * int(keep.sum())
            r = fat(z) - THICK / 2 + o + out * smooth(.5, 1.4, z) - .010 * (2 * w / wide) ** 2   # Each one a little rounded across.
            t = turn + w + skew * (z / HIGH - .5)
            p.P[-1] = np.stack([r * np.cos(t), r * np.sin(t), z], 1)
            upright()


    # ---- Staves. Share of the round, foot, top, tone, slant, how far its top leans out. The third has snapped and split.
    STAVES = ((.85, .00, 1.375, .40, .03, .010), (1.30, .02, 1.402, .85, -.04, .000), (1.15, .00, None, .62, .02, .0), (.80, .01, 1.325, .30, .04, .020), (1.35, .00, 1.404, .95, -.03, .0),
              (.85, .03, 1.375, .45, .03, .012), (1.20, .00, 1.402, .75, -.04, .0), (1.05, .02, 1.265, .32, .05, .030), (.75, .00, 1.395, 1., .0, .0), (1.30, .01, 1.400, .62, .03, .0))
    whole, t = sum(s[0] for s in STAVES), math.radians(-199)
    for i, (share, low, high, tone, skew, out) in enumerate(STAVES):
        wide = math.tau * share / whole
        mid, name = t + wide / 2, f"plank{(0, 2, 1)[i % 3]}"
        if high is None:
            stave("frame0", mid - wide * .23, wide * .50, low, 1.33, tone - .25, skew, .020, -.05)
            stave("frame2", mid + wide * .25, wide * .44, low, 1.05, tone + .2, skew, .035, -.13, True)
        else:
            stave(name, mid, wide * .965, low, high, tone, skew, out, flip=i % 2 == 1)
        t += wide

    # ---- The dark inside, seen between the staves, and the lid: four boards cut to a round.
    p.turned((0, 0, 0), Z, [(fat(z) - THICK * .75, z) for z in (.03, .35, .7, 1.05, 1.27)] + [(.01, 1.28)], 14, DARK, label="inside")
    for i, (y, w, down) in enumerate(((-.305, .20, .012), (-.095, .215, .0), (.12, .21, .016), (.32, .185, .004))):
        p.wood(f"plank{i % 3}", (0, y, LID - down - .035), X, Z, (.86, .07, w), tone=(.76, .96, .6, .84)[i], turn_over=i == 2)
        P = p.P[-1]
        P[:, 0] *= np.sqrt(np.maximum(.41 ** 2 - P[:, 1] ** 2, .06 ** 2)) / .43   # Shorter toward the sides. Never cut off: points that fall together crash Blender.


    def band(C, O, wide, thick):
        """Flat beaten iron with crisp edges. The kit's strap() is one smooth skin, which looked like a leather tube at this size: here the face and the two edges are pieces of their own."""
        T = np.gradient(C, axis=0)
        W = np.cross(T / np.linalg.norm(T, axis=1, keepdims=True), O)
        e = .010
        for ring in (((-wide / 2, -.012, .1), (-wide / 2, thick - e, .75)), ((-wide / 2, thick - e, .9), (-wide / 2 + e, thick, .8)), ((-wide / 2 + e, thick, .45), (0, thick + .002, .15), (wide / 2 - e, thick, .45)),
                     ((wide / 2 - e, thick, .8), (wide / 2, thick - e, .9)), ((wide / 2, thick - e, .75), (wide / 2, -.012, .1))):
            G = np.stack([C + W * w + O * o for w, o, _ in ring], 1)
            i = np.arange(len(C) * len(ring)).reshape(len(C), -1)
            p.add(G.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), np.tile([k for *_, k in ring], len(C)), IRON, label="iron")


    # ---- Hoops, each knocked askew, their ends riveted over each other.
    def hoop(z, wide, tilt, low_at, start, thick=.030, down=0.):
        """low_at: the side where it hangs lowest. down: how much further it has dropped there."""
        def at(a, more=0.):
            dip = np.cos(a - low_at)
            h = z - tilt * dip - down * np.clip(dip, 0, 1) ** 3
            r = fat(h) + .004 + more + .004 * np.sin(3 * a + z * 9)
            return np.c_[r * np.cos(a), r * np.sin(a), h]
        a = start + np.linspace(0, math.tau + .30, 27)
        over = smooth(math.tau - .12, math.tau - .02, a - start) * thick * .85
        C = at(a, over)
        O = np.c_[np.cos(a), np.sin(a), np.zeros(len(a))]
        C = np.concatenate([C, C[-1:] - O[-1:] * .05 + (C[-1:] - C[-2:-1]) * .06])   # The free end closes against the hoop below it.
        band(C, np.concatenate([O, O[-1:]]), wide, thick)
        for k in (.09, .22):
            b = start + math.tau + k
            p.nail(at(np.array([b]), thick * 1.8)[0], (math.cos(b), math.sin(b), 0), .024, 7)


    hoop(1.190, .105, .042, math.radians(-60), math.radians(-150))
    hoop(.930, .115, .036, math.radians(170), math.radians(40))
    hoop(.205, .115, .044, math.radians(-150), math.radians(-85), down=.03)

    if roped:
        # ---- Pot rope, twice round where the fourth hoop was, tied in front, one end hanging.
        T0, TURNS = math.radians(-122), 2
        a = np.linspace(0, math.tau * TURNS, 40)
        z = .475 + .030 * np.cos(a + .6) + .058 * (a / math.tau - TURNS / 2)
        r = fat(z) + .014
        round_ = np.c_[r * np.cos(T0 + a), r * np.sin(T0 + a), z]
        c, s = math.cos(T0), math.sin(T0)
        face = lambda side, up, off: ((fat(up) + off) * math.cos(T0 + side / .55), (fat(up) + off) * math.sin(T0 + side / .55), up)
        p.rope(list(map(tuple, round_)), .060, pitch=.27, sides=3, step=.045)
        p.rope([tuple(round_[-2]), tuple(round_[-1]), face(.07, .50, .085), face(.03, .42, .10), face(-.03, .33, .06), face(-.035, .22, .06), face(.0, .10, .05)], .060, pitch=.27, sides=4, step=.042)
        knot = [face(.055 * math.sin(k), .485 + .092 * math.cos(k), .075 - .035 * abs(math.cos(k))) for k in np.linspace(.3, math.tau + .1, 11)]
        p.rope(knot, .060, pitch=.27, sides=4, step=.042)
    else:
        hoop(.475, .110, .038, math.radians(60), math.radians(130))

    # ---- The bung, a plug in the belly.
    b = math.radians(-148)
    out = np.array([math.cos(b), math.sin(b), .0])
    p.turned(out * (fat(.72) - .02) + Z * .72, out, [(.055, 0), (.050, .036), (.049, .037), (.002, .034)], 9, DARK, label="bung")


    def crook(P):
        """Its belly has sagged to one side and it is wrung a little. Top and foot stay over the solid shape, and the lid stays level."""
        x, y, z = P.T
        k = np.clip(z / HIGH, 0, 1)
        sag, a = np.sin(np.pi * k), .10 * (k - .5)
        x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
        return np.stack([x - .026 * sag + .040 * (k - .5), y + .012 * sag, z], 1)


    p.solids.append([(.47 * k * math.cos(math.tau * i / 10), .47 * k * math.sin(math.tau * i / 10), z) for i in range(10) for z, k in ((0, .95), (HIGH / 2, 1.08), (HIGH, .95))])  # As the older barrel's.
    p.finish(crook)


build("CarvedBarrel", True)
build("CarvedBarrelHoops", False)
look("CarvedBarrel", weathered=1.0, silver="938d80", under="7a5133", rust="6a3a22", moss="6b6e50", grime="33291f", half_long=.70, nails_at="v0.20, 0.94, 1.205", wood="694f39", grey_wood="8f8472", rope_low="125248", rope_high="2f9382",
     iron="33343a", iron_edge="8f8a86", rusty=.55, worn=.0, salt=.45, damp=.6, damp_height=.28, corner_shade="6b5560", depth=1.5)
