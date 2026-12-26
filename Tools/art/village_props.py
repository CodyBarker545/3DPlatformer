"""Things that stand about the village, made from the same carved wood as its houses (house_kit.py): barrel, drying table, pole, fence, washing line.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_props.py -- [NAME ...]

Writes Game/Assets/Props/VillageHouses/NAME.glb, with a simple solid shape inside. The door colour of their paint is iron or cloth.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from house_kit import DOOR, TRIM, UPV, WALL, WOOD, House, unit  # noqa: E402
from village_houses import OUT  # noqa: E402

MADE = {}


def prop(size, seed):
    def wrap(make):
        def run():
            h = House(make.__name__, size, seed, 99., lambda x, y: 0.)
            h.crooked, h.backs = lambda P, much: P, True
            make(h)
            h.finish(OUT)
        MADE[make.__name__] = run
        return run
    return wrap


def ring(h, middle, axis, radius, count, wide, thick, code, start=0.):
    """A hoop or a wheel's rim of short pieces."""
    axis = unit(np.array(axis, float))
    a = unit(np.cross(axis, UPV if abs(axis[2]) < .9 else (1., 0, 0)))
    b = np.cross(axis, a)
    for i in range(count):
        t = start + math.tau * i / count
        out, along = a * math.cos(t) + b * math.sin(t), -a * math.sin(t) + b * math.cos(t)
        h.put("bar", np.array(middle) + out * (radius - .045 * thick), along, out, code, math.tau * radius / count + .015, wide / .11, thick, tone=.5)


@prop((1.05, 1.05), 31)
def Barrel(h):
    n, high = 11, 1.4
    for i in range(n):
        t = math.tau * (i + h.r.uniform(-.08, .08)) / n
        out = np.array([math.cos(t), math.sin(t), 0])
        h.put(f"plank{i % 3}", out * .415 + UPV * high / 2, UPV, out, WOOD, high, .262 / .58, .55, tone=.35 + .5 * h.r.uniform())
    h.backs = False
    for z, r in ((.14, .455), (.44, .505), (.96, .505), (1.26, .455)):
        ring(h, (0, 0, z), (0, 0, 1), r + .018, 14, .105, .5, DOOR, h.r.uniform())
    h.backs = True
    for i in range(3):
        x = (i - 1) * .25
        h.put(f"plank{i}", (x, 0, high - .10), (0, 1, 0), UPV, WOOD, .80 if i == 1 else .62, .245 / .58, .5, tone=.7)
    h.crooked = lambda P, much: P * np.array([1, 1, 0]) * (1 + .13 * np.sin(np.clip(P[:, 2:] / high, 0, 1) * math.pi) - .03) + P * np.array([0, 0, 1])
    h.solid([(.47 * k * math.cos(math.tau * i / 10), .47 * k * math.sin(math.tau * i / 10), z) for i in range(10) for z, k in ((0, .95), (high / 2, 1.08), (high, .95))])


@prop((5.2, 4.6), 34)
def Flake(h):
    """A drying table for fish, 1.6 high: thin sticks over poles. He stands on it."""
    for x in (-2.3, 0, 2.3):
        for y in (-2.0, 2.0):
            h.put(f"post{h.r.integers(3)}", (x, y, .66), (h.r.uniform(-.05, .05), h.r.uniform(-.05, .05), 1), (0, -1 if y < 0 else 1, 0), WOOD, 1.5, .5, .5)
        h.put("post1", (x, 0, 1.36), (0, 1, 0), UPV, WOOD, 4.7, .42, .42)
    n = 16
    for i in range(n):
        h.put(f"frame{h.r.integers(4)}", (0, -2.2 + 4.4 * i / (n - 1), 1.53), (1, h.r.uniform(-.012, .012), 0), UPV, WOOD, 5.2 + h.r.uniform(-.2, .1), .62, .9)
    for k in (-1, 1):
        h.put("frame2", (0, k * 2.02, .72), (2.2, 0, .9 * k), (0, k, 0), WOOD, 2.5, .5, .7)
    h.solid_box((0, 0, 1.45), (5.2, 4.6, .3))


@prop((.5, .5), 35)
def Pole(h):
    """A telephone pole, 11 m, its foot 0.6 m in the land."""
    for i, (z, w) in enumerate(((1.7, .95), (5.3, .84), (8.8, .74))):
        for t in (0,):
            h.put(f"post{i}", (0, 0, z), (.004 * (i - 1), .006, 1), (0, -1, 0), WOOD, 4.7 if i == 0 else 3.8 if i == 1 else 4.4, w, w)
    for z, long in ((10.35, 2.2), (9.55, 1.6)):
        h.put("frame0", (0, -.26, z), (1, 0, .02), (0, -1, 0), WOOD, long, .75, .9)
        for x in (-.42, .42):
            h.put("brick0", (x * long, -.26, z + .19), (0, 0, 1), (0, -1, 0), DOOR, .22, .55, .6)
    h.solid_box((0, 0, 5.2), (.4, .4, 11.6))


@prop((3, .3), 36)
def Fence(h):
    """Three metres of crooked pickets along x."""
    for x in (-1.45,):
        h.put("post0", (x, 0, .5), (.03, 0, 1), (0, -1, 0), WOOD, 1.45, .42, .42)
    for z in (.32, .82):
        h.put("frame1", (0, .05, z), (1, 0, h.r.uniform(-.02, .02)), (0, -1, 0), WOOD, 3.02, .6, .7)
    for i in range(8):
        h.put(f"frame{i % 4}", (-1.18 + .355 * i, -.05, .60 + h.r.uniform(-.05, .05)), (h.r.uniform(-.07, .07), 0, 1), (0, -1, 0), TRIM, 1.15 + h.r.uniform(-.1, .1), .85, .7)
    h.solid_box((0, 0, .6), (3, .22, 1.2))


@prop((5, .3), 37)
def Washing(h):
    """Two posts and a line of washing between them, along x."""
    top = lambda x: 2.35 - .28 * (1 - (x / 2.4) ** 2)
    for k in (-1, 1):
        h.put("post1", (k * 2.5, 0, 1.0), (k * .05, 0, 1), (0, -1, 0), WOOD, 3.0, .36, .36)
        h.solid_box((k * 2.5, 0, 1.2), (.2, .2, 2.5))
    for i in range(6):
        a, b = np.array([-2.42 + .807 * i, 0, 0]), np.array([-2.42 + .807 * (i + 1), 0, 0])
        a[2], b[2] = top(a[0]), top(b[0])
        for out in ((0, -1, 0), UPV):
            h.put("bar", (a + b) / 2, b - a, out, WOOD, np.linalg.norm(b - a) + .01, .32, .32, tone=0.)
    for x0, wide, long, code in ((-2.0, .85, 1.15, WALL), (-.95, .7, .8, TRIM), (-.05, 1.0, 1.3, DOOR), (1.15, .8, .95, TRIM)):
        n = 4
        for i in range(n):  # Cloth in a light wind: soft folds, more toward its foot.
            at = lambda u, v: (x0 + wide * u, .16 * v * math.sin(u * 4.4 + x0) - .10 * v, top(x0 + wide * u) - .02 - long * v)
            for v0, v1 in ((0, .5), (.5, 1)):
                q = [at(i / n, v1), at((i + 1) / n, v1), at((i + 1) / n, v0), at(i / n, v0)]
                for s in (q, q[::-1]):
                    h.flat(s, code, shade=.95 if i % 2 else .85)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or MADE:
        MADE[name]()
