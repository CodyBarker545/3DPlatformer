"""The houses of the village, each with a shape of its own, put together from the parts in house_kit.py.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_houses.py -- [NAME ...]     all of them, or only these

Writes Game/Assets/Props/VillageHouses/NAME.glb. Sizes, places, turns and roof heights of the houses on the rooftop route are those of the
greybox (Tools/build_village.py): he stands on the greybox, or on a solid shape of the same size, and sees these.
To add one: write a function here, put it in build_dressing.py with its paint. See "Houses and props in the village" in Docs/Art/Props.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from house_kit import BRICK, DARK, DOOR, FOOT, FRONT, GLASS, ROOF, STONE, TRIM, UPV, WALL, WOOD, Face, House, Under, unit  # noqa: E402,F401

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "Game/Assets/Props/VillageHouses")
MADE = {}


def land(x, y, turn):
    """The height of the land round a house, in its own axes."""
    import build_village as village
    return lambda u, v: village.ground(*village.toward(x, y, turn, u, v))


def house(x, y, turn, size, eave, base, seed):
    def wrap(make):
        def run():
            h = House(make.__name__, size, seed, eave, land(x, y, turn), base)
            make(h)
            h.finish(OUT)
        MADE[make.__name__] = run
        return run
    return wrap


# ---------------------------------------------------------------- the rooftop route, from the beach to the end of the chain


@house(21, -6.5, -10, (14, 7.5), 9.4, 0, 11)
def Store(h):
    """The big old store: rough wide boards, a stone foot, loft doors with a hoist, two landings up its west end, and a roof that sags."""
    h.stones(-.3, 1.0)
    h.sill(1.15)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 1.3, 9.05, .60, bare=.13)
    h.corners(1.3, 9.1, 1.15)
    h.low_roof(.8, "board", sag=.38, solid=-1.)
    h.eaves()
    h.door(h.S, -3.6, 1.3, 2.6, 2.9, double=True)
    h.door(h.S, -3.6, 5.2, 2.1, 2.3, double=True, steps=False)
    h.hoist(h.S, -3.6, 8.45)
    h.window(h.S, 1.2, 2.9, 1.1, 1.2)
    h.window(h.S, 4.4, 2.9, 1.1, 1.2, lit=False)
    h.window(h.S, 2.8, 6.6, 1.15, 1.2, wide=2)
    for u, z in ((-4.4, 6.4), (0, 6.4), (4.4, 6.4), (-2.2, 2.9)):
        h.window(h.N, u, z)
    h.window(h.E, 0, 6.5, wide=2, h=1.2)
    h.leanto(h.E, .3, 4.6, 2.5, 2.2, 3.0, row=.55)
    h.door(h.W, 1.95, 3.2, 1.3, 2.3, steps=False)
    h.door(h.W, -1.95, 6.4, 1.3, 2.3, steps=False)
    for y, z in ((-1.95, 3.2), (1.95, 6.4)):
        h.deck(-8.6, y, (3.2, 3.4), z, [(-9.9, y)], rim=.5)
        for k in (-1.2, 1.2):
            h.beam((-9.6, y + k, z - .6), (-7.1, y + k, z - 2.3), .5)
    h.chimney(5.4, 1.5, 9.2, 11.1)
    # One long roof over the loading doors. The inland half keeps the running line.
    section = [(-3.75, 9.4), (-2.22, 11.82), (-.45, 10.14)]
    h.gable(h.E, *section, base=9.1)
    h.gable(h.W, *((-y, z) for y, z in reversed(section)), base=9.1)
    for edge, end, start in [((-3.95, 9.08), 7.2, -7.2), ((-.45, 10.14), -7.2, 7.2)]:
        h.slope_roof([(start, *edge), (end, *edge), (end, *section[1]), (start, *section[1])])
    h.run(Face((0, -1), 2.22), -7.26, 7.26, 11.81, 0, "frame", ROOF, 1.25, out=UPV)
    # Close the junction where the old hipped roof falls away towards both ends.
    h.boards(Face((0, 1), -.45), -7, 7, 9.24, 10.10, .35)
    h.solid([(x, y, z) for x in (-7, 7) for y, z in [*section, (-.45, 9.3)]])


@house(13.5, 2.2, 0, (3.5, 3.5), 9.6, 0, 12)
def Shed1(h):
    """A net loft, tall and thin, on a stone foot, with one loft door over another."""
    h.sway, h.flare = (.20, -.06), .12
    h.stones(-.3, 1.5)
    h.sill(1.65)
    for f in h.sides:
        h.boards(f, -1.68, 1.68, 1.8, 9.3, .46)
    h.corners(1.8, 9.3, .82)
    h.low_roof(.3, "plank")
    h.eaves(wide=.9)
    h.door(h.S, 0, 1.8, 1.3, 2.3)
    h.door(h.S, 0, 5.6, 1.2, 1.8, steps=False)
    h.hoist(h.S, 0, 8.3, 1.2, 1.9)
    h.window(h.W, .1, 7.0, .95, 1.2, tilt=5)
    h.window(h.W, -.2, 3.2, .95, 1.2, tilt=-4)
    h.window(h.E, 0, 5.8, .95, 1.2, tilt=-5, lit=False)
    h.window(h.N, 0, 7.2, .95, 1.2, tilt=4)


@house(9.5, 13.6, 6, (11, 7.6), 9.6, 4, 13)
def Orange(h):
    """A long cottage backed into the bank: a porch on the lane, a chimney up its east end, shingles."""
    h.sway, h.flare = (-.16, 0), .09
    h.stilts(4.5)
    h.sill(4.42)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 4.55, 9.3, .46)
    h.corners(4.55, 9.3)
    h.low_roof(.8, "shingle", big=1.25)
    h.eaves()
    h.door(h.S, -2.4, 4.55, steps=False)
    h.porch(h.S, -2.4, 3.4, 1.45, 4.5, 7.55, .45)
    h.window(h.S, 2.6, 6.75, 1.1, 1.5, wide=2, shutters=True)
    h.window(h.S, -4.6, 6.75, .95, 1.4, lit=False)
    h.window(h.W, .9, 6.7, shutters=True)
    h.window(h.E, 1.9, 7.0)
    h.window(h.E, -2.3, 7.0)
    h.chimney(5.5 + .42, .2, 3.6, 10.25, 1.05)


@house(-2.5, 12.6, -12, (7.7, 7.6), 7.6, 4, 14)
def Blue(h):
    """The low one: a door in the middle, shutters, and a wood store leaning on its west side."""
    h.sway, h.flare = (-.13, 0), .10
    h.stones(3.7, 4.6)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 4.65, 7.3, .42)
    h.corners(4.6, 7.3, .95)
    h.low_roof(.6, "shingle", big=1.1)
    h.eaves(wide=.9)
    h.door(h.S, 0, 4.62, 1.35, 2.15)
    h.window(h.S, -2.45, 5.95, 1.0, 1.1, shutters=True)
    h.window(h.S, 2.45, 5.95, 1.0, 1.1, shutters=True)
    h.window(h.E, 1.0, 5.95, 1.0, 1.1, wide=2)
    h.leanto(h.W, 1.2, 3.4, 1.4, 5.5, 6.2, row=.42, window=False)


@house(-10.5, 13, 0, (2.75, 2.75), 4.75, 4, 15)
def StoneFoot(h):
    """What the narrow orange house stands on, so that its roof comes to the height of the route."""
    h.stones(3.7, 4.55)
    h.sill(4.6)


@house(-25, 18, -62, (8.8, 12), 13, 4, 16)
def TealLong(h):
    """The long one, whose roof comes down to the grass as a ramp."""
    h.sway, h.flare = (0, .17), .12
    h.stones(3.8, 9.1)
    h.sill(9.2)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 9.3, 12.7, .5)
    h.corners(9.2, 12.7)
    h.low_roof(.8, "plank")
    h.eaves((h.S, h.E, h.N))
    for a, b in ((-6.03, -2.5), (2.5, 6.03)):
        h.run(h.W, a, b, 13 - .235, -.05)
    # The ramp, 5 m wide, with boarded sides.
    foot, top = -12.4, -4.35
    up = lambda x: 9 + 4 * (x - foot) / (top - foot)
    h.slope_roof([(foot, 2.5, 9), (foot, -2.5, 9), (top, -2.5, 13), (top, 2.5, 13)], solid=False)
    start = len(h.P)
    slope = [((foot, 0, 9), unit((-4, 0, top - foot)))]
    for y, f in ((-2.5, Face((0, -1), 2.5)), (2.5, Face((0, 1), 2.5))):
        way = f.a[0]
        h.boards(f, -12, 12, 8.9, 12.6, .5, o=-.06, planes=slope,
                 trim_at=lambda z, w=way: tuple(sorted((w * (foot + (z + .1 - 9) / 4 * (top - foot)), w * -4.3))))
    h.stiff.append((start, len(h.P)))
    h.door(h.S, .6, 9.3, 1.4, 2.4)
    h.window(h.S, -2.6, 11.0, 1.05, 1.25)
    h.window(h.E, -3.4, 11.0, 1.1, 1.3, wide=2)
    h.window(h.E, .4, 11.0, 1.05, 1.3, lit=False)
    h.window(h.E, 3.6, 11.0, 1.1, 1.3, wide=2)
    h.window(h.N, 1.5, 11.0)
    h.window(h.N, -1.7, 11.0)
    h.window(h.W, -4.3, 11.0)
    h.window(h.W, 4.3, 11.0)
    h.chimney(-2.3, 4.3, 12.9, 15.0, 1.0)


@house(-31, 4.5, 12, (7.7, 7.6), 16.3, 4, 17)
def Red(h):
    """A seaward gable over the upstairs rooms, with the chain starting on the back deck."""
    h.stilts(7.2, 3.4, dark=False)
    h.beam((0, 0, 3.7), (0, 0, 7.1), 1.)
    h.solid_box((0, 0, 5.4), (.5, .5, 3.4))
    h.sill(7.2)
    h.run(Face((0, -1), 0, 0), -3.6, 3.6, 7.0, 0, "post", WOOD, .7)
    h.flat([(-3.7, 3.7, 7.1), (3.7, 3.7, 7.1), (3.7, -3.7, 7.1), (-3.7, -3.7, 7.1)], WOOD, shade=.6)
    for y in (-2.4, -1.2, 1.2, 2.4):  # Joists under its floor.
        h.run(Face((0, -1), y, 0), -3.6, 3.6, 7.02, 0, "frame", WOOD, 1., out=(0, 0, -1), thick=1.6)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 7.4, 16.0, .54)
    h.corners(7.4, 16.0)
    h.low_roof(0, "plank", solid=6.85)
    h.eaves((h.W, h.N, h.E))
    for f in (h.S, h.N):
        for u in (-2.2, 0, 2.2) if f is h.N else (-2.3, 2.3):
            h.window(f, u, 13.9, 1.0, 1.3, lit=u < 1, shutters=f is h.S and u < 0)
        h.window(f, 0 if f is h.S else 1.4, 9.8, 1.1, 1.45, wide=2, shutters=f is h.S)
    for u, z, lit in ((-1.7, 13.9, True), (1.7, 13.9, False), (0, 9.8, True)):
        h.window(h.E, u, z, 1.05, 1.4, lit, shutters=z < 10)
    for u, z, lit in ((0, 13.9, True), (-1.8, 9.8, False), (1.8, 9.8, True)):
        h.window(h.W, u, z, 1.05, 1.4, lit, shutters=z > 12)
    # Continue the front wall to the ridge. The roof ends before the east launch.
    half = h.size[0] / 2
    front, rear = -h.size[1] / 2, -.92
    peak = 19.52
    h.gable(h.S, (-half, h.eave), (0, peak), (half, h.eave), 15.93)
    h.gable(Face((0, 1), rear), (-half, h.eave), (0, peak), (half, h.eave), 16.17)
    h.window(h.S, 0, 17.23, 1.02, 1.08, tilt=0, shutters=True)
    for side in (-1, 1):
        start, end = front - .27, rear + .15
        if side > 0:
            start, end = end, start
        edge = side * (half + .23)
        low = h.eave - .23 * (peak - h.eave) / half
        h.slope_roof([(edge, start, low), (edge, end, low), (0, end, peak), (0, start, peak)])
    h.put("frame1", (0, (front + rear) / 2 - .06, peak - .015), (0, 1, 0), UPV,
          ROOF, rear - front + .56, 1.45, tone=.34, mirror=False)
    h.solid([(x, y, z) for y in (front, rear)
             for x, z in [(-half, h.eave), (half, h.eave), (0, peak)]])
    h.chimney(-2.65, -2.6, 16.9, 19.18, .89)


@house(25, 1.6, -16, (11.5, 8.2), 18, 0, 18)
def Yellow(h):
    """The far one. The company has clad its upper floors in its own pale metal: that is where the tongue slips."""
    h.sway, h.flare = (.17, 0), .12
    wet = 9.4
    h.stones(-.3, 1.1)
    h.sill(1.25)
    for f in h.sides:
        w = h.wide[f] / 2 - .1
        h.boards(f, -w, w, 1.4, wet - .2, .52)
        h.run(f, -w - .15, w + .15, wet - .16, -.03, wide=.7)
        w += .07
        h.metal.clad(f, -w, w, wet, 17.30, 2.65, 3.3)
        h.metal.clad(f, -w - .02, w + .02, 17.30, 17.97, 1, 3.8, o=.03, bolts=False)
    h.corners(1.4, wet - .2)
    h.low_roof(.6, "shingle", big=1.25)
    h.door(h.S, -1.5, 1.4, 1.6, 2.6)
    for u in (1.6, 4.1):
        h.window(h.S, u, 3.2, lit=u < 2)
    for u in (-3.8, 0, 3.8):
        h.window(h.S, u, 7.0, wide=2 if u == 0 else 1, shutters=u == 0)
        h.window(h.N, u, 7.2, lit=u > -1)
    h.window(h.W, 0, 6.6, wide=2)
    h.window(h.W, 2.6, 3.2)
    h.window(h.E, -1.8, 7.0)
    h.window(h.E, 1.8, 7.0, lit=False)
    for f, spots in ((h.S, (-3.2, 0, 3.2)), (h.N, (-3.2, 0, 3.2)), (h.E, (-1.6, 1.6)), (h.W, (-2.6, 2.6))):
        for u in spots:
            h.metal.porthole(f, u, 13.3)
    # The porch roof toward the last hook.
    x0, x1, y = -10.2, -5.75, 3.5
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    for f, w in ((Face((-1, 0), -x0), y), (Face((0, -1), y, mid), half), (Face((0, 1), y, -mid), half)):
        h.metal.clad(f, -w, w, 17.36, 17.945, 1, 3.6, bolts=False)
    h.metal.clad(Under(17.36, mid, 0), -half, half, -y, y, 3.4, 2.3, bolts=False)
    for i in range(5):
        for k in (-1, 1):
            h.put(f"roof{h.r.integers(4)}", (x0 + 4.5 * (i + .5) / 5, k * y / 2, 17.955 - .066 + h.r.uniform(-.01, .005)), (0, 1, 0), UPV, ROOF, y - .01, .98, keep=None, shade=.95)
    for k in (-3.1, 3.1):
        h.beam((-9.6, k, 17.3), (-5.75, k, 14.3), .62, WALL)


if __name__ == "__main__":
    import time
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or MADE:
        t0 = time.time()
        MADE[name]()
        print(f"  {time.time() - t0:.0f}s")
