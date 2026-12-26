"""The land across the bay and the rocks offshore, only to look at. Nothing there is solid and nothing is within his reach.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_far.py

Map places as in Tools/build_village.py: x east, y north. Writes Game/Assets/Props/VillageArt/VillageFar.glb, worn with VillageFar.tres.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ground_textures import field, smooth                        # noqa: E402
from village_ground_mesh import Part, ball, quads, spruce, write  # noqa: E402

# (x, y, half length, half width, turn in degrees, height, metres to a piece, seed): long low capes, each fainter than the one before.
CAPES = [(-262, -20, 150, 46, 74, 21, 6, 1), (-215, -330, 170, 48, 24, 27, 9, 2), (120, -400, 190, 45, -12, 24, 10, 3)]
# (x, y, size): single rocks and small stacks. The nearest is 40 m from anywhere he can stand.
ROCKS = [(-106, -42, 5.5), (-113, -50, 3.2), (-104, -34, 2.2), (-98, -98, 4.2), (-106, -104, 2.4), (-62, -128, 6.5), (-52, -134, 3.0), (34, -112, 5.0), (43, -118, 2.6), (72, -124, 7.5), (84, -120, 3.5),
         (-190, -150, 9), (-204, -160, 6), (-196, -138, 4)]


def cape(x, y, long, wide, turn, high, cell, seed):
    """A height map with steep broken sides, shelves and a rolling top."""
    n, m = int(2.5 * long / cell), int(2.9 * wide / cell)
    u, v = np.meshgrid(np.linspace(-1.25, 1.25, n) * long, np.linspace(-1.45, 1.45, m) * wide)
    f = lambda k, size: field(k + seed * 7, 128, 128)(u / size, v / size)
    edge = 1 - np.hypot(u / long, v / wide * (1 + .25 * u / long)) + .13 * f(1, 60) + .06 * f(2, 22)  # Over 0 is land.
    top = high * (.62 + .38 * smooth(-.9, .5, u / long)) * (1 + .22 * f(3, 75))
    t = smooth(0, .17 + .05 * f(4, 40), edge)
    t = .55 * t + .45 * (np.floor(t * 3) + smooth(.15, .6, t * 3 % 1)) / 3                               # Shelves in the cliff.
    z = -5 + (top + 5) * np.clip(t, 0, 1) + .8 * f(5, 14) * t
    a = math.radians(turn)
    P = np.stack((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z), -1).reshape(-1, 3)
    F = quads(m, n)
    F = F[P[F][:, :, 2].max(1) > -3.5]
    e = P[F]
    if np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])[:, 2].mean() < 0:
        F = F[:, ::-1]
    C = np.zeros((len(P), 3))
    C[:, 0] = np.clip(.75 + .25 * smooth(-3, 12, P[:, 2]), 0, 1)
    out = [Part(F, P, P[:, :2] / 8, C)]
    # Spruces in clumps with open ground between, never a row.
    rng, flat = np.random.default_rng(40 + seed), P[(edge.reshape(-1) > .3)]
    for _ in range(9):
        cx, cy, _z = flat[rng.integers(len(flat))]
        near = flat[np.hypot(flat[:, 0] - cx, flat[:, 1] - cy) < rng.uniform(12, 26)]
        for p in near[rng.permutation(len(near))[:rng.integers(3, 9)]]:
            tree = spruce(0, 0, 0, int(rng.integers(1, 9999)))
            tree.P = tree.P * rng.uniform(.8, 1.5) + p + (*rng.uniform(-2, 2, 2), -.4)
            tree.C = np.c_[tree.C[:, 0], np.ones(len(tree.P)), np.zeros(len(tree.P))]
            out.append(tree)
    if seed == 1:  # Three white houses, so that somebody lives over there.
        for i in range(3):
            p = flat[np.argmin(np.hypot(flat[:, 0] + 232 - 9 * i, flat[:, 1] + 30 - 17 * i))]
            q, h = 3.2, 5.0
            B = np.array([(sx * q * 1.3, sy * q, h0) for h0 in (-1.5, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(-q * 1.3, 0, h + 2.6), (q * 1.3, 0, h + 2.6)]) + p
            T = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (4, 5, 9), (4, 9, 8), (6, 7, 8), (6, 8, 9), (5, 6, 9), (7, 4, 8)]
            each = B[np.array(T).reshape(-1)]
            colour = np.tile([1., 0, 1], (len(each), 1))
            colour[24:36] = (.45, 0, 0)
            out.append(Part(np.arange(len(each)).reshape(-1, 3), each, each[:, :2], colour))
    return out


def rock(x, y, size, seed):
    P, F = ball(3)
    rng = np.random.default_rng(seed)
    for _ in range(16):
        n = rng.normal(size=3) * (1, 1, .7)
        n /= np.linalg.norm(n)
        over = P @ n - rng.uniform(.55, .85)
        P = P - n * (.5 * (over + np.sqrt(over ** 2 + .002)))[:, None]
    P = P * (rng.uniform(1, 1.5), rng.uniform(.7, 1), rng.uniform(.8, 1.25)) * size
    P[:, 2] += .22 * P[:, 0]
    P = P + (x, y, -1.5 - .25 * size)
    C = np.zeros((len(P), 3))
    C[:, 0] = .7 + .3 * smooth(-2, size * .7, P[:, 2])
    return Part(F, P, P[:, :2] / 8, C)


if __name__ == "__main__":
    write("VillageFar", "Far", [p for c in CAPES for p in cape(*c)] + [rock(*r, 70 + i) for i, r in enumerate(ROCKS)], 160)
