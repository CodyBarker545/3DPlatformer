"""What bake_depth.py has to know about each raw Meshy model of the village. One entry per model: its size in metres, and what is changed on the way.

    size    (along x, along y, up), its front toward -y
    tris    of the game model. far = triangles of a second, light one for a distance, such as a tree's
    solid   False when he stands on the grey house underneath. Otherwise a number: triangles of the solid shape
    lamp    colour of the lit window panes in the picture. panes = boxes (low, high) in metres where unlit panes get a lamp; pane(colour) tells them from frames and boards
    grooves metres: cuts the dark lines of a flat picture into the boards
    shape   a function that moves the points, in metres, base at 0. tint = a function on the picture: tint(colour, place, normal)
"""
import numpy as np

WARM = "ffd27a"
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def blur(a, s):
    """Soft over s dots each way. Blender's Python has no scipy."""
    r = int(3 * s + 1)
    k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2)
    k = (k / k.sum()).astype(np.float32)
    for axis in (0, 1):
        wide = np.pad(a, [(r, r) if i == axis else (0, 0) for i in (0, 1)], mode="edge")
        a = sum(w * np.take(wide, np.arange(i, i + a.shape[axis]), axis) for i, w in enumerate(k))
    return a


inside = lambda p, low, high: np.all((p > np.array(low)) & (p < np.array(high)), -1)


def level_roof(goal, start, most, pipe):
    """Lifts the roof so that its top lies on goal(x, y). The walls stretch from the height start up. pipe = (x, y, radius): not roof, only carried along."""
    def shape(p):
        n, lo, hi = 40, p[:, :2].min(0), p[:, :2].max(0)
        q = np.clip(((p[:, :2] - lo) / (hi - lo) * n).astype(int), 0, n - 1)
        roof = (p[:, 2] < most) & (np.hypot(p[:, 0] - pipe[0], p[:, 1] - pipe[1]) > pipe[2])
        top = np.full((n, n), -1.)
        np.maximum.at(top, (q[roof, 0], q[roof, 1]), p[roof, 2])
        good = top > start + (most - start) * .3
        have, i = np.argwhere(good), np.indices((n, n)).reshape(2, -1).T  # Holes take the nearest height.
        top = top[tuple(have[((i[:, None] - have[None]) ** 2).sum(-1).argmin(1)].T)].reshape(n, n)
        top = blur(top, 1.2)
        f = np.clip((p[:, :2] - lo) / (hi - lo) * n - .5, 0, n - 1.001)
        i, f = f.astype(int), f % 1
        at = sum(top[i[:, 0] + a, i[:, 1] + b] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) for a in (0, 1) for b in (0, 1))
        p[:, 2] += (goal(p[:, 0], p[:, 1]) - at) * step(start, start + (most - start) * .75, p[:, 2])
        return p
    return shape


def orange_roof(x, y):
    """The grey Shed2: level edges, 30 cm higher in the middle, minus the foot it stands on."""
    return 5.35 + .3 * np.clip(np.minimum((1.6 - np.abs(x)) / 1.6, (1.6 - np.abs(y)) / 1.6), 0, 1)


def dark_door(c, p, n):
    """Behind the open half of the stage's door it is dark."""
    k = (inside(p, (-.06, -2.6, 2.36), (1.0, -1.7, 4.8)) & (n[..., 1] < -.5))[..., None]
    return np.where(k, np.array([.045, .035, .035]) * (1 + .5 * step(2.8, 2.4, p[..., 2])[..., None]), c)


def calm_red(c, p, n):
    red = step(.12, .25, c[..., 0] - np.maximum(c[..., 1], c[..., 2]))[..., None] * (step(.75, .6, c[..., 0]))[..., None] * step(.10, .02, c[..., 1] - c[..., 2])[..., None]
    light = (c @ np.array([.5, .3, .2]))[..., None]
    return c * (1 - red) + red * np.array([.37, .165, .15]) * (.6 + 1.6 * light)


def dull_roof(c, p, n):
    """The mustard roof is a wide plain surface in the sun: browner and darker than the walls."""
    k = (step(.35, .55, n[..., 2]) * step(3.0, 3.4, p[..., 2]) * step(.12, .3, c[..., 0] - c[..., 2]))[..., None]
    return c * (1 - k) + k * c * np.array([.68, .66, .95])


MODELS = {
    "HouseTall": dict(size=(7.5, 8.0, 8.7), tris=14000, solid=1500, lamp="f0c060"),
    "HouseWhite": dict(size=(6.2, 7.4, 7.6), tris=14000, solid=1200, lamp="f8d468"),
    "HouseOrange": dict(size=(3.25, 3.84, 6.5), tris=13000, solid=False, shape=level_roof(orange_roof, 3.2, 5.3, (-.5, .8, .45)),
                        panes=[((-1.2, -1.75, .5), (0, -.8, 1.7)), ((-1.2, -1.75, 2.9), (0, -.8, 4.3)), ((.1, -1.75, .3), (1.1, -.8, 1.7)), ((.1, -1.75, 2.9), (1.2, -.8, 4.3)),
                               ((1.0, 0, .6), (1.7, 1.1, 1.7)), ((-1.7, 0, .6), (-1.0, 1.1, 1.7))],
                        pane=lambda c: (c.mean(-1) < .47) & (c.max(-1) - c.min(-1) < c.max(-1) * .5)),
    "HousePorch": dict(size=(7.0, 8.75, 6.1), tris=14000, solid=1500, grooves=.035, pane=lambda c: (c.mean(-1) < .645) & (c[..., 2] < c[..., 1] - .035) & (c.max(-1) - c.min(-1) < c.max(-1) * .36),
                       panes=[((-2.6, -3.4, 1.2), (-1.0, -1.6, 2.8)), ((1.0, -3.4, 1.2), (2.6, -1.6, 2.8)), ((-.7, -3.4, 3.7), (.7, -1.6, 5.1)),
                              ((-3.6, -2.4, 1.2), (-2.4, 2.4, 2.8)), ((2.4, -2.4, 1.2), (3.6, 2.4, 2.8))]),
    "HouseHalves": dict(size=(13.0, 6.6, 7.0), tris=14500, solid=1500, lamp="f6d47a", grooves=.03, tint=dull_roof),
    "StageRed": dict(size=(5.95, 8.0, 6.2), tris=14500, solid=2500, tint=dark_door),
    "ShedTeal": dict(size=(5.2, 5.35, 6.2), tris=14500, solid=1500),
    "Church": dict(size=(9.6, 12.7, 13.85), tris=14500, solid=1800, lamp="f8c850", grooves=.035, tint=calm_red),
    "SpruceOld": dict(size=(5.1, 4.1, 9.4), tris=6000, far=700, solid=1100),
}
