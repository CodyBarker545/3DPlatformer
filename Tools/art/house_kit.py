"""Parts that snap onto a village house: board walls, trim, windows, doors, roofs, chimneys, porches, stairs, lean-tos, stilts, stone bases.

Used by village_houses.py, inside Blender. A house stands in map axes of its own: x and y level, z up from the shore (height 0), its middle at 0, 0.
Its four sides are S, E, N, W before it is turned. On a side, u runs to the right as you look at it, o is how far out from the wall.
Everything he can stand on or bump into beyond the plain house goes into a hidden solid shape of the same file.
"""
import functools
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from house_wood import K, light, mesh  # noqa: E402

WALL, TRIM, ROOF, WOOD, GLASS, BRICK, STONE, DARK, DOOR = range(9)
UPV = np.array([0, 0, 1.])
FRONT, FOOT, HEAD, TIP, BUTT = "1+1", "2+1", "2-1", "0+1", "0-1"
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


class Face:
    """One side: n points out, a to the right, h = how far the wall stands from the middle, c = its own middle along a."""

    def __init__(s, n, h, c=0.):
        s.n = np.array([*n, 0.])
        s.a = np.array([-n[1], n[0], 0.])
        s.h, s.c = h, c

    def at(s, u, z, o=0.):
        return s.n * (s.h + o) + s.a * (s.c + u) + UPV * z


class Under(Face):
    """The underside of something: n points down."""

    def __init__(s, z, x=0., y=0.):
        s.n, s.a, s.z, s.x, s.y = np.array([0, 0, -1.]), np.array([1., 0, 0]), z, x, y

    def at(s, u, z, o=0.):
        return np.array([s.x + u, s.y - z, s.z - o])


def shape_roof(name, points):
    """The same bends used in the Blender silhouette study, in local metres."""
    x, y, z = points.T
    if name == "Red":
        # The attic leans towards the harbour. Pin the deck and both eaves.
        attic = np.clip((z - 16.3) / 3.22, 0., 1.)
        points[:, 0] += .43 * attic
        points[:, 2] += .055 * attic * np.clip((-y - 1.) / 2.8, 0., 1.)
    elif name == "Store":
        # A slight dip in the long ridge, fading out before the walkable rear slope.
        span = np.clip(1. - (x / 7.) ** 2, 0., 1.)
        front = np.clip((-y - .45) / 1.5, 0., 1.)
        points[:, 2] -= .075 * span * front * np.clip((z - 8.4) / .8, 0., 1.)
    return points


def finer(P, P0, Q, uv, cuts):
    """Every quad cut across the piece at these places along it, in metres from its middle. Neighbours are cut alike, so no crack opens between them."""
    out = []
    for q, u in zip(Q, uv):
        x = P[q][:, 0]
        way = 0 if abs(x[1] - x[0]) + abs(x[2] - x[3]) > abs(x[3] - x[0]) + abs(x[2] - x[1]) else 1  # Which pair of its edges runs along.
        a, b, c, d = np.roll(np.arange(4), -way)
        from_, to = (x[a] + x[d]) / 2, (x[b] + x[c]) / 2
        t = sorted((k - from_) / (to - from_) for k in cuts if min(abs(k - from_), abs(k - to)) > .05 and (k - from_) * (k - to) < 0) if abs(to - from_) > .1 else []
        t = np.array([0, *t, 1])[:, None]
        rows = [np.c_[v[a] * (1 - t) + v[b] * t, v[d] * (1 - t) + v[c] * t] for v in (P[q], P0[q], u)]
        for i in range(len(t) - 1):
            out.append([np.stack([r[i, :m], r[i + 1, :m], r[i + 1, m:], r[i, m:]]) for r, m in zip(rows, (3, 3, 2))])
    p, p0, uv = (np.array([o[i] for o in out]) for i in range(3))
    both = np.concatenate([p, p0], 2).reshape(-1, 6)
    _, first, inv = np.unique(np.round(both, 6), axis=0, return_index=True, return_inverse=True)
    return both[first, :3], both[first, 3:], inv.reshape(-1, 4), uv


def closed(P, P0, Q, uv):
    """Two flat ends for a piece that has only a front and two edges."""
    turned = -1 if P[:, 0] @ P0[:, 0] < 0 else 1  # A mirrored one runs the other way.
    P_, P0_, Q_, U_, n = [P], [P0], [Q], [uv], len(P)
    for sg in (-1, 1):
        x = P0[:, 0] * sg
        rim = np.nonzero(x > x.max() - 1e-6)[0]
        rim = rim[np.unique(np.round(P0[rim, 1:], 6), axis=0, return_index=True)[1]]
        # From the back, over the edge, to the middle of the front.
        lo, hi = (v[np.argsort(P0[v, 1] - abs(P0[v, 2]))] for v in (rim[P0[rim, 2] * k > 1e-6] for k in (-1, 1)))
        for i in range(min(len(lo), len(hi)) - 1):
            q = np.array([lo[i], lo[i + 1], hi[i + 1], hi[i]])
            if np.cross(P[q[2]] - P[q[0]], P[q[3]] - P[q[1]])[0] * sg * turned < 0:
                q = q[::-1]
            P_.append(P[q])
            P0_.append(P0[q])
            Q_.append(np.arange(4)[None] + n)
            U_.append((uv.reshape(-1, 2).mean(0) + P0[q][:, [2, 1]] * .03)[None])
            n += 4
    return tuple(np.concatenate(v) for v in (P_, P0_, Q_, U_))


OPEN = .0015  # Less of a face than this, in square metres, that sees the day: nobody misses it.


class House:
    def __init__(s, name, size, seed, eave, ground=None, base=0.):
        """size = (along x, along y). ground(x, y) in the house's own axes: what lies under the land is left out."""
        s.name, s.size, s.eave, s.base = name, size, eave, base
        s.r = np.random.default_rng(seed)
        s.P, s.Q, s.U, s.C, s.n, s.T = [], [], [], [], 0, []
        s.solids, s.metal = [], Metal(s)
        s.backs = False  # True for things seen from behind too, such as a fence.
        s.ground = ground or (lambda x, y: base)
        w, d = size[0] / 2, size[1] / 2
        s.S, s.E, s.N, s.W = Face((0, -1), d), Face((1, 0), w), Face((0, 1), d), Face((-1, 0), w)
        s.wide = {s.S: size[0], s.N: size[0], s.E: size[1], s.W: size[1]}
        s.sides = (s.S, s.E, s.N, s.W)
        s.roof_at = lambda x, y: np.full(np.shape(x), float(eave))
        s.phase = s.r.uniform(0, 6.28, 6)
        s.sway, s.flare = (0., 0.), 0.  # Metres: how far the walls bow halfway up, along x and y, and how far they spread at the foot.
        s.stiff = []  # What does not bend with them: stairs, porches and lean-tos, as he stands on their own solid shapes.

    # ---- one piece
    def put(s, piece, at, along, out, code, long=None, wide=1., thick=1., keep=None, tone=None, shade=1., mirror=None, tuck=None, fine=None, ends=None, blunt=None):
        """long = its length in metres. The piece's far edge (FOOT) lies to along x out.
        tuck = the edge that always lies under its neighbour, "z" or "x": left out.
        fine = places along it, in metres from its middle, where it is cut across the grain, so that it can bend over a hip or a ridge.
        blunt = (at its start, at its far end): that end lies under other wood and needs no rounding.
        ends = close its two ends. Trim and roof boards have none of their own: seen end on, they are hollow."""
        if s.backs and not piece.startswith("post"):  # Pieces are carved on one side only: a second one, back to back.
            s.backs = False
            s.put(piece, at, along, -np.asarray(out, float), code, long, wide, thick, (FRONT,), tone, shade, mirror, fine=fine)
            s.backs = True
        t = K[piece]
        P, Q, uv, N, P0, kinds = light(piece)
        k = np.array([1 if long is None else long / t.L, thick, wide])
        mirror = bool(s.r.integers(2)) if mirror is None else mirror
        along, out = unit(along), unit(out)
        B = np.stack([along, out, np.cross(along, out)], 1)
        use = N[Q].mean(1)[:, 1] > -.3
        if keep:
            use &= np.isin(kinds, keep)
        if tuck:
            k_ = "xyz".index(tuck)
            use &= P0[Q][:, :, k_].mean(1) > -(t.L, t.T, t.W)[k_] / 2 + t.r
        P = P * k
        square = np.zeros((len(P0), 3), bool)  # Where its rounding is left out and it runs on straight: nobody sees that end or that back.
        if keep and TIP not in keep and BUTT not in keep and piece.startswith("frame"):
            blunt = (True, True)
        if blunt:
            square[:, 0] = (P0[:, 0] < 0) * blunt[mirror] | (P0[:, 0] > 0) * blunt[not mirror]
        if piece[:4] in ("wall", "fram", "trim", "shin", "roof") and not s.backs:
            square[:, 1] = P0[:, 1] < 0
        for ax in (0, 1):
            inner = (t.L, t.T)[ax] / 2 - t.r
            use &= ~(square[Q][:, :, ax].all(1) & (abs(P0[Q][:, :, ax]).mean(1) > inner + 1e-4))
            on = square[:, ax] & (abs(abs(P0[:, ax]) - inner) < 1e-4)
            P[:, ax] += on * np.sign(P0[:, ax]) * t.r * k[ax] * .95
        Q, uv = Q[use], uv[use]
        if mirror:  # Along the grain, or across it for a piece whose two ends differ.
            P[:, 2 if keep and TIP in keep and BUTT not in keep else 0] *= -1
            Q, uv = Q[:, ::-1], uv[:, ::-1]
        used, inv = np.unique(Q, return_inverse=True)
        P, P0, Q = P[used], P0[used], inv.reshape(Q.shape)
        if fine is not None:
            P, P0, Q, uv = finer(P, P0, Q, uv, fine)
        if (keep is None and piece[:4] in ("trim", "roof")) if ends is None else ends:
            P, P0, Q, uv = closed(P, P0, Q, uv)
        tone = s.r.uniform() if tone is None else tone
        q = P0 / np.array([t.L, t.T, t.W]) * 2
        sh = shade(q) if callable(shade) else np.full(len(P), float(shade))
        s.P.append(P @ B.T + np.asarray(at, float))
        s.Q.append(Q + s.n)
        s.U.append(uv)
        s.T += [piece[:4]] * len(Q)
        s.C.append(np.stack([np.full(len(P), tone), np.full(len(P), (code + .5) / 10), sh], 1))
        s.n += len(P)

    def flat(s, pts, code, tone=.5, shade=1., uv=.97):
        """A plain four-sided face with no carving: glass, and the dark behind gaps."""
        s.P.append(np.array(pts, float))
        s.Q.append(np.arange(4)[None] + s.n)
        s.U.append(np.broadcast_to(np.asarray(uv, float), (1, 4, 2)).copy())
        s.T.append('flat')
        s.C.append(np.stack([np.full(4, tone), np.full(4, (code + .5) / 10), np.broadcast_to(shade, 4)], 1))
        s.n += 4

    def solid_box(s, middle, size, turn=0.):
        """turn in degrees to the left."""
        c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        v = [(x * size[0] / 2, y * size[1] / 2, z * size[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        s.solid([(middle[0] + c * x - k * y, middle[1] + k * x + c * y, middle[2] + z) for x, y, z in v])

    def solid(s, points):
        """The rounded-up shape of these points."""
        s.solids.append([tuple(map(float, p)) for p in points])

    def under(s, pts):
        """What shows in the joints between roof boards: the course below, in the roof's own colour. pts as in flat."""
        _, _, uv, _, _, kinds = light("roof1")
        s.flat(pts, ROOF, .3, .55, uv[kinds == FRONT].reshape(-1, 2).mean(0) + np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .012)

    def cut_under(s, start, f, planes, clear=.09, top=None, drop=False):
        """Everything put since then is cut off along the underside of a roof: what stands out above a plane slides along the side f until it lies under it.
        drop = straight down instead, for upright things.
        planes = [(a point, the way out)]. top = the height of a peak where two of them meet."""
        for p in s.P[start:]:
            if top is not None:
                p[:, 2] = np.minimum(p[:, 2], top - clear / min(n[2] for _, n in planes) - .005)
            for at, n in planes:
                over = (p - at) @ n + clear
                way = UPV if drop else f.a
                p -= np.outer(np.where(over > 0, over, 0) / (way @ n), way)

    def buried(s, p, slack=.2):
        return s.ground(p[0], p[1]) > p[2] + slack

    # ---- walls and trim
    def boards(s, f, u0, u1, z0, z1, row=.5, code=WALL, o=-.02, trim_at=None, bare=0., planes=None, top=None):
        """Lapped boards. trim_at(z) = (from, to) where they run shorter, such as under a slope.
        planes, top = that slope, as in cut_under: the boards then run up to it and are cut along it, not in steps."""
        start = len(s.P)
        if trim_at is None:
            s.flat([f.at(u0, z0, -.2), f.at(u1, z0, -.2), f.at(u1, z1, -.2), f.at(u0, z1, -.2)], DARK, shade=.6)
        n = max(1, round((z1 - z0) / row))
        step = (z1 - z0) / n
        lap = lambda q: .45 + .55 * smooth(-1., -.5, q[:, 2])
        tilt = math.radians(8)
        out = f.n * math.cos(tilt) + UPV * math.sin(tilt)
        last = None
        for i in range(n):
            z = z0 + i * step
            a, b = (u0, u1) if trim_at is None else trim_at(z + step * .5)
            wide = trim_at(z - .02) if planes else (a, b)
            if b - a < .25:
                if planes and wide[1] - wide[0] > .12:  # The last corner of a gable.
                    s.put("wall0", f.at(sum(wide) / 2, z + step / 2, o - .062 - step / 2 * math.sin(tilt)), f.a, out, code, wide[1] - wide[0], (step + .12) / .62, keep=(FRONT, FOOT), tone=.5, shade=lap, mirror=False, tuck="z")
                continue
            m = max(1, round((b - a) / 3.5))
            cuts = np.linspace(a, b, m + 1)
            if m > 1:
                cuts[1:-1] += s.r.uniform(-.55, .55, m - 1) + (.7 if i % 2 else -.7) * (.6 if m == 2 else .4)
            cuts[0], cuts[-1] = wide
            for x, y in zip(cuts, cuts[1:]):
                if all(s.buried(f.at(k, z + step, .1), 0) for k in (x, (x + y) / 2, y)):
                    continue
                pick = int(s.r.integers(8))
                pick = (pick + 1) % 8 if pick == last else pick
                last = pick
                roll = math.radians(s.r.uniform(-.35, .35))
                along = f.a * math.cos(roll) + UPV * math.sin(roll)
                W = .62 * (step + .12) / .62
                p = f.at((x + y) / 2, z + W / 2, o - .062 - W / 2 * math.sin(tilt))
                s.put(f"wall{pick}", p, along, out - along * (out @ along), WOOD if s.r.uniform() < bare else code, y - x + .03, W / .62, blunt=(x == cuts[0], y == cuts[-1]), keep=(FRONT, FOOT), shade=lap, tuck="z")
        if planes:
            s.cut_under(start, f, planes, top=top)

    def run(s, f, u0, u1, z, o, piece="trim", code=TRIM, wide=1., most=4.4, out=None, tone=None, shade=1., thick=1.):
        """A level board along a side, in as many lengths as it takes."""
        n = max(1, math.ceil((u1 - u0) / most))
        cuts = np.linspace(u0, u1, n + 1)
        many = sum(k.startswith(piece) for k in K)
        for x, y in zip(cuts, cuts[1:]):
            s.put(f"{piece}{s.r.integers(many)}", f.at((x + y) / 2, z, o), f.a, f.n if out is None else out, code, y - x + .02, wide, thick, tone=tone, shade=shade)

    def upright(s, f, u, z0, z1, o, piece="trim", code=TRIM, wide=1., lean=0., most=5.6, shade=1.):
        n = max(1, math.ceil((z1 - z0) / most))
        cuts = np.linspace(z0, z1, n + 1)
        many = sum(k.startswith(piece) for k in K)
        for x, y in zip(cuts, cuts[1:]):
            m = (x + y) / 2
            fine = [(y - x) * (i / 4 - .5) for i in (1, 2, 3)] if any(s.sway) else None
            if s.buried(f.at(u, y), 0):
                continue
            k = math.radians(lean)
            s.put(f"{piece}{s.r.integers(many)}", f.at(u + math.sin(k) * (m - (z0 + z1) / 2), m, o), UPV * math.cos(k) + f.a * math.sin(k), f.n, code, y - x + .05, wide, shade=shade, keep=(FRONT, FOOT, HEAD), fine=fine)

    def corners(s, z0, z1, wide=1.):
        for f in s.sides:
            for k in (-1, 1):
                s.upright(f, k * (s.wide[f] / 2 - .17 * wide + .02), z0, z1, -.05, wide=wide, lean=s.r.uniform(-.5, .5))

    def eaves(s, sides=None, wide=1., code=TRIM):
        """The board round the roof's edge. Its top is the edge his hands take, so it stays level."""
        for f in sides or s.sides:
            w = s.wide[f] / 2 + .03
            # Its top stays 10 cm under the roof boards, behind the cap: no white in their joints.
            s.run(f, -w, w, s.eave - .264 * wide - .015, -.01, wide=.8 * wide, code=code, thick=1.45)
            # A projecting cap and a recessed coloured course catch different light.
            # Explicit tone and mirror preserve the seed for the rest of the house.
            for side in (-1, 1):
                centre = side * w / 2
                s.put("frame2", f.at(centre, s.eave - .105, .085), f.a, f.n,
                      ROOF, w + .16, .72, 1.45, tone=.52, mirror=side < 0)
                s.put("frame1", f.at(centre, s.eave - .44 * wide, .025), f.a, f.n,
                      DOOR, w + .04, .53, 1.18, tone=.48, mirror=side > 0)
                s.put("frame0", f.at(side * (w - .10), s.eave - .54 * wide, .066),  # Wide enough to meet its neighbour round the corner.
                      UPV, f.n, TRIM, .61 * wide, 1.48, 1.28, tone=.58, mirror=False)

    # ---- openings
    def window(s, f, u, z, w=1.15, h=1.35, lit=True, tilt=None, wide=1, shutters=False, bars=True):
        """z = its middle. wide = how many panes stand side by side."""
        if s.buried(f.at(u, z - h / 2)):
            return
        k = math.radians(s.r.uniform(-3, 3) if tilt is None else tilt)
        a, up = f.a * math.cos(k) + UPV * math.sin(k), UPV * math.cos(k) - f.a * math.sin(k)
        c, n = f.at(u, z), f.n
        total = w * wide + .16 * (wide - 1)
        spot = lambda x, y, o: c + a * x + up * y + n * o
        for i in range(wide):
            x = -total / 2 + w / 2 + i * (w + .16)
            lamp = lit if isinstance(lit, bool) else lit[i]
            s.flat([spot(x - w / 2 - .04, -h / 2 - .04, .004), spot(x + w / 2 + .04, -h / 2 - .04, .004), spot(x + w / 2 + .04, h / 2 + .04, .004), spot(x - w / 2 - .04, h / 2 + .04, .004)], GLASS, 1. if lamp else 0., (1, 1, .55, .55))
            if bars:
                s.put("bar", spot(x, .04, .012), a, n, TRIM, w + .1)
                s.put("bar", spot(x, 0, .022), up, n, TRIM, h + .1)
            if i:
                s.put("frame1", spot(x - w / 2 - .08, 0, .012), up, n, TRIM, h + .1, .75, keep=(FRONT, FOOT, HEAD))
        s.put("frame0", spot(-total / 2 - .11, 0, .02), up, n, TRIM, h + .16, keep=(FRONT, FOOT, HEAD), fine=(-h / 4, h / 4))
        s.put("frame1", spot(total / 2 + .11, 0, .02), up, n, TRIM, h + .16, keep=(FRONT, FOOT, HEAD), fine=(-h / 4, h / 4))
        lean = math.radians(s.r.uniform(-1.6, 1.6))
        s.put("frame2" if total < 2 else "trim1", spot(0, h / 2 + .15, .065), a * math.cos(lean) + up * math.sin(lean), n, TRIM, total + .74, 1.22 if total < 2 else .74, thick=1.44)
        s.put("frame3" if total < 2 else "trim2", spot(0, -h / 2 - .13, .082), a, unit(n + up * .3), TRIM, total + .7, 1.08 if total < 2 else .68, thick=1.5)
        # A painted drip edge and paired supports give the opening a deep reveal.
        s.put("bar", spot(0, h / 2 + .32, .11), a, n, DOOR, total + .83,
              1.25, 1.6, tone=.55, mirror=False)
        for side in (-1, 1):
            s.put("frame0", spot(side * (total / 2 + .06), -h / 2 - .36, .033),
                  up, n, DOOR, .29, .84, 1.12, tone=.42, mirror=False, keep=(FRONT, FOOT, HEAD, BUTT))
        if shutters:
            for side in (-1, 1):
                sag = math.radians(s.r.uniform(-4, 4))
                s.put(f"plank{s.r.integers(3)}", spot(side * (total / 2 + .53), -.02, .012), up * math.cos(sag) + a * math.sin(sag), n, DOOR, h + .2, .98)
                for height in (-.32, .32):
                    s.put("bar", spot(side * (total / 2 + .53), height * h, .095),
                          a, n, WOOD, .55, 1.2, 1., tone=.35, mirror=False)

    def door(s, f, u, z, w=1.45, h=2.6, code=DOOR, double=False, steps=True):
        """z = its sill."""
        if s.buried(f.at(u, z)):
            return
        c, n, a = f.at(u, z), f.n, f.a
        n_planks = 4 if double else 3
        for i in range(n_planks):
            s.put(f"plank{i % 3}", c + a * ((i + .5) / n_planks - .5) * w + UPV * h / 2 - n * .035, UPV, n, code, h, w / n_planks / .58, tone=.35 + .1 * (i % 2))
        for i, y in enumerate((.45, h - .5)):
            s.put("frame0", c + UPV * y + n * .02, a, n, code, w * .96, .8, .6, tone=.2)
        s.put("frame1", c - a * (w / 2 + .12) + UPV * h / 2 + n * .02, UPV + a * .012, n, TRIM, h + .06, 1.1)
        s.put("frame2", c + a * (w / 2 + .12) + UPV * h / 2 + n * .02, UPV - a * .01, n, TRIM, h + .06, 1.1)
        s.put("trim0", c + UPV * (h + .15) + n * .04, a + UPV * s.r.uniform(-.03, .03), n, TRIM, w + .85, .72)
        if steps:
            s.steps(f, u, z, w + .5)

    def steps(s, f, u, z, w, rise=.32, run=.42):
        """Plank steps from a sill down to the land."""
        low = s.ground(*f.at(u, 0, 1.2)[:2])
        n = max(1, round((z - low) / rise))
        rise = (z - low) / n
        for i in range(n):
            y = z - rise * i - .02
            s.put(f"plank{i % 3}", f.at(u, y - .07, run * (i + .5)), f.a, UPV, WOOD, w * s.r.uniform(.96, 1.03), run * 1.12 / .58)
        for k in (-1, 1):
            a, b = f.at(u + k * (w / 2 - .12), z - .2, .02), f.at(u + k * (w / 2 - .12), low - .1, run * n)
            s.put("plank0", (a + b) / 2, b - a, f.a * k, WOOD, np.linalg.norm(b - a), .6, shade=.8)
        s.solid([f.at(u + k * w / 2, y, o) for k in (-1, 1) for y, o in ((z - .02, -.1), (z - .02, run), (low, -.1), (low, run * (n + .3)))])

    # ---- under the house
    def sill(s, z, code=WOOD):
        """The heavy beam the walls stand on."""
        for f in s.sides:
            w = s.wide[f] / 2 + .08
            s.run(f, -w, w, z, -.17, "post", code, .92, 3.9)

    def stilts(s, z, spacing=3., dark=True, brace=True, code=WOOD):
        """Posts from the land up to z. dark = boarded up behind them, for a house that is solid to the ground."""
        for f in s.sides:
            w = s.wide[f] / 2 - .3
            n = max(1, round(2 * w / spacing))
            for i in range(n if dark else n):  # Each side its left corner, so none stands double.
                u = -w + 2 * w * i / n
                p = f.at(u, 0, -.3)
                low = s.ground(p[0], p[1]) - .35
                if low > z - .3:
                    continue
                lean = s.r.uniform(-.05, .05) * (1 if z - low < 2 else .7)
                s.put(f"post{s.r.integers(3)}", f.at(u, (z + low) / 2, -.28), UPV + f.a * lean + f.n * s.r.uniform(-.02, .02), f.n, code, z - low, shade=lambda q: .5 + .5 * smooth(1, .2, q[:, 0]))
                if not dark:
                    s.solid_box(f.at(u, (z + low) / 2, -.28), (.5, .5, z - low))
                if brace and z - low > 1.6:
                    for k in (-1, 1):
                        if abs(u + k * .5) < w:
                            a, b = f.at(u, z - 1.15, -.28), f.at(u + k * .95, z - .1, -.28)
                            s.put("frame0", (a + b) / 2, b - a, f.n, code, np.linalg.norm(b - a), .9)
            if dark:
                s.flat([f.at(-w, s.base - 1, -.5), f.at(w, s.base - 1, -.5), f.at(w, z, -.5), f.at(-w, z, -.5)], DARK, shade=(.2, .2, .8, .8))

    def stones(s, z0, z1, sides=None):
        """A dry stone foot."""
        rows = max(1, round((z1 - z0) / .52))
        for f in sides or s.sides:
            w = s.wide[f] / 2 + .04
            s.flat([f.at(-w, z0, -.3), f.at(w, z0, -.3), f.at(w, z1, -.3), f.at(-w, z1, -.3)], DARK)
            for i in range(rows):
                n = round(2 * w / 1.05)
                cuts = np.linspace(-w, w, n + 1)
                cuts[1:-1] += s.r.uniform(-.2, .2, n - 1) + (.25 if i % 2 else -.25)
                h = (z1 - z0) / rows
                for x, y in zip(cuts, cuts[1:]):
                    p = f.at((x + y) / 2, z0 + h * (i + .5), -.17 + s.r.uniform(-.05, .03))
                    if not s.buried(p + UPV * .3, 0):
                        s.put(f"stone{s.r.integers(5)}", p, f.a + UPV * s.r.uniform(-.05, .05), f.n + UPV * s.r.uniform(-.1, .1), STONE, y - x + .02, (h + .06) / .62, keep=(FRONT,))

    # ---- roofs
    def low_roof(s, rise, style="shingle", sag=0., code=ROOF, big=1.2, solid=False):
        """The roof he runs on: level edges all round, a low ridge along the longer side. Every piece is laid on the same surface he stands on.
        sag = how much lower the ridge is in its middle. solid = make its own solid top (else the greybox underneath does it)."""
        X, Y = s.size[0] / 2, s.size[1] / 2
        flip = Y > X
        long, half = (Y, X) if flip else (X, Y)
        ridge = max(.01, long - half)

        def height(x, y):
            u, v = (np.abs(y), np.abs(x)) if flip else (np.abs(x), np.abs(y))
            up = np.minimum((half - v) / half, (long - u) / (long - ridge))
            return s.eave + (rise - sag * np.clip(1 - (u / ridge) ** 2, 0, 1)) * np.clip(up, 0, 1)
        s.roof_at = height
        f = [Face((0, -1), 0), Face((0, 1), 0)] if not flip else [Face((1, 0), 0), Face((-1, 0), 0)]

        def lay(start, tuck=0.):
            """What was put since then, drawn flat at height 0, now follows the roof."""
            for i in range(start, len(s.P)):
                p = s.P[i]
                p[:, 0], p[:, 1] = np.clip(p[:, 0], -X - .04, X + .04), np.clip(p[:, 1], -Y - .04, Y + .04)
                p[:, 2] += height(p[:, 0], p[:, 1]) - tuck
        def bends(at, along, L, W):
            """Where to cut a piece that lies over a hip, a ridge or a sag: where the fold enters it, crosses its middle and leaves it."""
            along = np.asarray(along)[:2]
            u = np.linspace(-.5, .5, 41) * L
            cuts = []
            for v in (-W / 2, 0, W / 2):
                p = np.asarray(at)[:2] + np.outer(u, along) + np.array([-along[1], along[0]]) * v
                z = height(np.clip(p[:, 0], -X, X), np.clip(p[:, 1], -Y, Y))
                turn = abs(np.diff(z, 2))
                if turn.max() > .0008:
                    cuts.append(u[1:-1][turn.argmax()])
                if sag and abs(z - np.linspace(z[0], z[-1], 41)).max() > .02:
                    cuts += [-L / 4, 0, L / 4]
            cuts = sorted(cuts)
            return [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > .08] or None
        start = len(s.P)
        if rise == 0 or style == "plank":  # Broad boards side by side, along the shorter way.
            span = 2 * long
            n = round(span / .9)
            for i in range(n):
                u = -long + span * (i + .5) / n
                for g in f if rise else f[:1]:
                    w = 2 * half if rise == 0 else half
                    mid = g.at(u, -.062 + s.r.uniform(-.012, .008), -w / 2 + half if rise else 0)
                    m = max(1, math.ceil(w / (2.6 if rise else 4.6)))
                    for j in range(m):
                        at = mid + g.n * w * ((j + .5) / m - .5) * -1
                        s.put(f"roof{s.r.integers(4)}", at, g.n, UPV, code, w / m - .01, span / n / .925, fine=bends(at, g.n, w / m, span / n), shade=lambda q: .62 + .38 * smooth(1.05, .8, abs(q[:, 2])))
        else:
            tail = .036 if style == "shingle" else .03
            want = .74 * big if style == "shingle" else .72
            n = max(2, round(half / want))
            deep = half / n
            for g in f:
                for i in range(n):  # From the eave up, each lying over the one below.
                    o = half - deep * (i + .5)
                    if style == "shingle":
                        m = round(2 * long / (.78 * big))
                        cuts = np.linspace(-long, long, m + 1)
                        cuts[1:-1] += (.22 if i % 2 else -.22) * big + s.r.uniform(-.08, .08, m - 1)
                        for x, y in zip(cuts, cuts[1:]):
                            L = deep + .22
                            down = g.n + UPV * (tail + .02) / deep
                            s.put(f"shingle{s.r.integers(8)}", g.at((x + y) / 2, -.055, o - .10 + s.r.uniform(-.03, .01)), down, unit(UPV - g.n * (tail + .02) / deep), code, L, (y - x - .02) / .80, keep=(FRONT, TIP), tuck="x", fine=bends(g.at((x + y) / 2, 0, o - .10), g.n, L, y - x),
                                  shade=lambda q: .5 + .5 * smooth(-.95, -.5, q[:, 0]))
                    else:
                        m = max(1, round(2 * long / 4.0))
                        cuts = np.linspace(-long, long, m + 1)
                        if m > 1:
                            cuts[1:-1] += (.6 if i % 2 else -.6) + s.r.uniform(-.3, .3, m - 1)
                        for x, y in zip(cuts, cuts[1:]):
                            s.put(f"roof{s.r.integers(4)}", g.at((x + y) / 2, -.055, o - .06), g.a, unit(UPV - g.n * .055), code, y - x - .01, (deep + .14) / .92, keep=(FRONT, FOOT), tuck="z", fine=bends(g.at((x + y) / 2, 0, o - .06), g.a, y - x, deep), shade=lambda q: .5 + .5 * smooth(-1., -.6, q[:, 2]))
        if style == "shingle":  # The head of a shingle dips. It stays above the course below, or a dark corner opens beside the hips.
            for p in s.P[start:]:
                p[:, 2] = np.maximum(p[:, 2], -.046)
        lay(start)
        if rise:  # A thin cap over the ridge and down the four corners.
            at = lambda u, v: np.array([v, u] if flip else [u, v], float)
            lines = [(at(-ridge, 0), at(ridge, 0))] + [(at(a * long, b * half), at(a * ridge, 0)) for a in (-1, 1) for b in (-1, 1)]
            for p, q in lines:
                d = np.linalg.norm(q - p)
                if d < .3:
                    continue
                m = max(1, math.ceil(d / 2.2))
                for i in range(m):
                    a, b = p + (q - p) * i / m, p + (q - p) * (i + 1) / m
                    a3, b3 = np.array([*a, float(height(*a))]), np.array([*b, float(height(*b))])
                    al = unit(b3 - a3)
                    side = unit(np.cross(al, UPV))
                    s.put(f"frame{s.r.integers(4)}", (a3 + b3) / 2 - UPV * .04, al, np.cross(side, al), code, np.linalg.norm(b3 - a3) + .03, 1.35, tone=.1)
        # The course below, right under the joints, with a fold wherever the roof has one.
        at = lambda u, v: (v, u) if flip else (u, v)
        cols, rows = np.linspace(-1, 1, 9 if sag else 2), np.linspace(0, 1, 4 if sag else 2)
        drop = lambda x, y: (x, y, float(height(x, y)) - .055)

        def face_up(q):
            n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))
            s.under(q if n[2] > 0 else q[::-1])
        if rise == 0:
            face_up([drop(-X, -Y), drop(X, -Y), drop(X, Y), drop(-X, Y)])
        else:
            for side in (-1, 1):
                spot = lambda t, k: drop(*at(t * (long + (ridge - long) * k), side * half * (1 - k)))
                for t0, t1 in zip(cols, cols[1:]):
                    for k0, k1 in zip(rows, rows[1:]):
                        face_up([spot(t0, k0), spot(t1, k0), spot(t1, k1), spot(t0, k1)])
                face_up([drop(*at(side * long, v)) for v in (-half, 0, half)] + [drop(*at(side * ridge, 0))])
        if solid:
            s.top = [height, X, Y, solid]

    def gable(s, face, left, ridge, right, base):
        """Close a pitched roof with horizontal clapboard cut to each rake.
        Each point is (distance along this wall, height above the shore).
        """
        x0, low = left
        x1, high = right
        x, peak = ridge

        def span(z):
            a = np.clip((z - low) / (peak - low), 0., 1.)
            b = np.clip((z - high) / (peak - high), 0., 1.)
            return x0 + a * (x - x0), x1 + b * (x - x1)

        # Back the joints and bury the sawn ends inside the sloping fascia.
        s.flat([face.at(x0, base, -.12), face.at(x1, base, -.12),
                face.at(x1, high, -.12), face.at(x0, low, -.12)], DARK)
        s.flat([face.at(x0, low, -.12), face.at(x1, high, -.12),
                face.at(x + .01, peak, -.12), face.at(x - .01, peak, -.12)], DARK)
        s.boards(face, x0, x1, base, peak - .2, .37, trim_at=span)

    def slope_roof(s, corners, code=ROOF, solid=True, thick=.3, edge=True, bare=False):
        """A plain slope of boards. corners: low left, low right, high right, high left, as you look up it."""
        a, b, c, d = (np.array(p, float) for p in corners)
        up, across = unit(d - a), unit(b - a)
        n = unit(np.cross(across, up))
        long, wide = np.linalg.norm(d - a), np.linalg.norm(b - a)
        m = max(1, round(wide / .85))
        k = max(1, math.ceil(long / 4.4))
        for i in range(m):
            for j in range(k):
                s.put(f"{'plank' if bare else 'roof'}{s.r.integers(3)}", a + across * wide * (i + .5) / m + up * long * (j + .5) / k - n * (.065 + s.r.uniform(-.01, .01)), -up, n, code, long / k + (.02 if j else 0), wide / m / (.59 if bare else .925),
                      shade=lambda q: .65 + .35 * smooth(1.05, .8, abs(q[:, 2])))
        if edge:
            for p, q, o in ((a, b, -up), (b, c, across), (d, a, -across)):
                kk = max(1, math.ceil(np.linalg.norm(q - p) / 4.4))
                for j in range(kk):
                    x, y = p + (q - p) * j / kk, p + (q - p) * (j + 1) / kk
                    s.put(f"trim{s.r.integers(3)}", (x + y) / 2 - n * .16 + o * .02, y - x, o, TRIM, np.linalg.norm(y - x) + .02, .68)
                    t = s.P[-1]  # A bowed one stays under the boards.
                    t -= np.outer(np.maximum(0, (t - a) @ n + .012), n)
        s.under([p - n * .05 for p in (a, b, c, d)])
        s.flat([p - n * .16 for p in (d, c, b, a)], DARK, shade=.7)
        if solid:
            s.solid([p + n * q for p in (a, b, c, d) for q in (0, -thick)])

    # ---- things that stand on or against it
    def chimney(s, x, y, z0, z1, w=.95, turn=0., lean=0., solid=True, code=BRICK, cap=True):
        """Big crooked bricks. z1 = its top."""
        n = max(2, round((z1 - z0) / .33))
        h = (z1 - z0) / n
        for i in range(n):
            last = cap and i == n - 1
            k = w / 2 + (.09 if last else 0)
            c = np.array([x, y, z0 + h * (i + .5)]) + np.array([math.cos(lean), math.sin(lean), 0]) * .0
            t = math.radians(turn + s.r.uniform(-2.5, 2.5))
            for j in range(4):
                q = t + j * math.pi / 2
                f = Face((math.cos(q), math.sin(q)), k)
                s.put(f"brick{s.r.integers(5)}", c + f.n * (k - .09) + f.a * (.06 if i % 2 else -.06), f.a, f.n, code, 2 * k - (.0 if i % 2 else .02), (h - .015) / .24, keep=(FRONT, FOOT, HEAD, TIP, BUTT) if last else (FRONT, TIP, BUTT))
        k = w / 2 - .055
        s.flat([(x - k, y - k, z1 - .1), (x + k, y - k, z1 - .1), (x + k, y + k, z1 - .1), (x - k, y + k, z1 - .1)], DARK, shade=.2)
        for j in range(4):
            f = Face((math.cos(j * math.pi / 2), math.sin(j * math.pi / 2)), k)
            s.flat([f.at(-k, z0) + (x, y, 0), f.at(k, z0) + (x, y, 0), f.at(k, z1 - .1) + (x, y, 0), f.at(-k, z1 - .1) + (x, y, 0)], code, tone=.1, shade=.75)
        if solid:
            s.solid_box((x, y, (z0 - .5 + z1) / 2), (w, w, z1 - z0 + .5), turn)

    def deck(s, x, y, size, z, legs=(), rim=.42, solid=False, code=WOOD):
        """A plank floor on posts, z = its top. legs = places of its posts."""
        n = max(2, round(size[0] / .62))
        for i in range(n):
            s.put(f"plank{s.r.integers(3)}", (x - size[0] / 2 + size[0] * (i + .5) / n, y, z - .068 + s.r.uniform(-.01, .006)), (0, 1, 0), UPV, code, size[1] - .02 + s.r.uniform(-.03, .03), size[0] / n / .59, shade=lambda q: .6 + .4 * smooth(1.05, .8, abs(q[:, 2])))
        for f in (Face((0, -1), size[1] / 2), Face((0, 1), size[1] / 2), Face((1, 0), size[0] / 2), Face((-1, 0), size[0] / 2)):
            w = (size[0] if f.n[1] else size[1]) / 2 - .04
            for p, q in ((-w, w),):
                s.put(f"plank{s.r.integers(3)}", f.at(0, z - .14 - rim / 2, -.10) + (x, y, 0), f.a, f.n, code, q - p, rim / .58, shade=.8)
        s.flat([(x - size[0] / 2 + .1, y + size[1] / 2 - .1, z - .2), (x + size[0] / 2 - .1, y + size[1] / 2 - .1, z - .2), (x + size[0] / 2 - .1, y - size[1] / 2 + .1, z - .2), (x - size[0] / 2 + .1, y - size[1] / 2 + .1, z - .2)], DARK, shade=.5)
        for px, py in legs:
            low = s.ground(px, py) - .4
            s.put(f"post{s.r.integers(3)}", (px, py, (z - .2 + low) / 2), UPV + np.array([s.r.uniform(-.03, .03), s.r.uniform(-.03, .03), 0]), (0, -1, 0), code, z - .2 - low, .95, .95)
            if solid:
                s.solid_box((px, py, (z - .2 + low) / 2), (.46, .46, z - .2 - low))
        if solid:
            s.solid_box((x, y, z - .3), (size[0], size[1], .6))

    def porch(s, f, u, w, d, z, top, drop=.55, stairs=True, rail=False, code=ROOF):
        """A floor at z before a side, and a small roof over it whose front edge is at top."""
        c = f.at(u, 0, d / 2)
        size = (w, d) if f.n[1] else (d, w)
        legs = [f.at(u + k * (w / 2 - .25), 0, d - .25)[:2] for k in (-1, 1)]
        s.deck(c[0], c[1], size, z, legs, solid=True)
        for k in (-1, 1):
            p = f.at(u + k * (w / 2 - .25), (z + top) / 2, d - .25)
            s.put(f"post{s.r.integers(3)}", p, UPV + f.a * s.r.uniform(-.03, .03), f.n, TRIM, top - z, .62, .62)
            s.solid_box(p, (.3, .3, top - z))
            if rail:
                a, b = f.at(u + k * (w / 2 - .1), z + .95, .05), f.at(u + k * (w / 2 - .1), z + .95, d - .3)
                s.put("frame0", (a + b) / 2, b - a, UPV, TRIM, d - .3, .9)
                s.solid([q + UPV * h + f.a * t for q in (a, b) for h in (0, -.95) for t in (-.08, .08)])
        s.slope_roof([f.at(u - w / 2 - .2, top, d + .25), f.at(u + w / 2 + .2, top, d + .25), f.at(u + w / 2 + .2, top + drop, 0), f.at(u - w / 2 - .2, top + drop, 0)], code)
        if stairs:
            keep = f.h
            f.h = keep + d
            s.steps(f, u, z, min(w - .6, 1.9))
            f.h = keep

    def leanto(s, f, u, w, d, low, high, code=WALL, roof=ROOF, row=.5, window=True):
        """A little shed against a side. low and high = its roof's outer and inner height."""
        base = min(s.ground(*f.at(u + k * w / 2, 0, d)[:2]) for k in (-1, 1))
        front = Face(f.n[:2], f.h + d, f.c + u)
        s.boards(front, -w / 2, w / 2, base - .1, low - .2, row, code)
        slope = [(f.at(u, high, 0), unit(f.n * (high - low) + UPV * (d + .18)))]
        for k in (-1, 1):
            g = Face(f.a[:2] * k, w / 2)  # Its middle lies at u along the side.
            shift = f.at(u, 0, d / 2)
            g.h += shift[:2] @ g.n[:2]
            g.c = shift[:2] @ g.a[:2]
            way = f.n[:2] @ g.a[:2]  # +1: outward is to the right.
            reach = lambda z: d if z < low - .2 else d * (1 - (z - low + .2) / max(high - low, .01))
            s.boards(g, -d / 2, d / 2, base - .1, high - .3, row, code, trim_at=lambda z: (-d / 2, -d / 2 + reach(z)) if way > 0 else (d / 2 - reach(z), d / 2), planes=slope)
            s.upright(front, k * (w / 2 - .14), base - .1, low - .1, -.05, wide=.8)
            s.upright(g, way * (d / 2 - .14), base - .1, low - .1, -.05, wide=.8)
        if window:
            s.window(front, 0, (base + low) / 2 + .25, .9, .9)
        s.slope_roof([f.at(u - w / 2 - .15, low, d + .18), f.at(u + w / 2 + .15, low, d + .18), f.at(u + w / 2 + .15, high, 0), f.at(u - w / 2 - .15, high, 0)], roof)
        s.solid([f.at(u + k * w / 2, z, o) for k in (-1, 1) for z, o in ((base - .5, 0), (base - .5, d), (low - .1, d), (high - .1, 0))])

    def hoist(s, f, u, z, reach=1.5, drop=2.6):
        """A beam over a loft door, with a hanging rope and a block."""
        s.put("post0", f.at(u, z, reach / 2 - .2), f.n, UPV, WOOD, reach + .6, .62, .62)
        s.put("bar", f.at(u, z - drop / 2, reach - .15), UPV, f.n, WOOD, drop, .8, tone=1.)
        s.put("bar", f.at(u, z - drop / 2, reach - .15), UPV, -f.n, WOOD, drop, .8, tone=1.)
        s.put("bar", f.at(u, z - drop / 2, reach - .15), UPV, f.a, WOOD, drop, .8, tone=1.)
        s.put("bar", f.at(u, z - drop / 2, reach - .15), UPV, -f.a, WOOD, drop, .8, tone=1.)
        s.chimney(*f.at(u, 0, reach - .15)[:2], z - drop - .3, z - drop + .1, .34, solid=False, code=WOOD, cap=False)

    def beam(s, a, b, wide=.55, code=WOOD):
        """A post between any two points."""
        a, b = np.array(a, float), np.array(b, float)
        side = np.cross(b - a, UPV) if abs(unit(b - a)[2]) < .95 else np.array([0, -1., 0])
        s.put(f"post{s.r.integers(3)}", (a + b) / 2, b - a, np.cross(unit(side), unit(b - a)) if abs(unit(b - a)[2]) < .95 else side, code, np.linalg.norm(b - a), wide, wide)

    # ---- put together
    def crooked(s, P, much, stiff=False):
        """Leans and swells of a few centimetres. Nothing within a metre of the roof's edge moves: that is where he lands and grabs."""
        x, y, z = P.T
        if any(s.sway) or s.flare:  # One strong bend. The top metre stays where it is, and so does what he stands on.
            t = np.clip((z - s.base) / (s.eave - .55 - s.base), 0, 1)
            loose = np.ones(len(P))
            if stiff:
                at = np.r_[0, np.cumsum([len(p) for p in s.P])]
                for i, j in s.stiff:
                    loose[at[i]:at[j]] = 0
            bow, out = loose * np.sin(math.pi * t) ** 2, loose * s.flare * (1 - t) ** 2
            x = x + s.sway[0] * bow + out * np.clip(x / (s.size[0] / 2), -1, 1)
            y = y + s.sway[1] * bow + out * np.clip(y / (s.size[1] / 2), -1, 1)
        p, k = s.phase, much * (1 - smooth(s.eave - 1.4, s.eave - .4, z))
        return np.stack([x + k * np.sin(z * .62 + p[0]), y + k * np.sin(z * .55 + p[1]), z + .6 * k * (np.sin(x * .55 + p[2]) + np.sin(y * .6 + p[3]))], 1)

    def finish(s, folder, much=.06):
        P, Q, U, C = (np.concatenate(v) for v in (s.P, s.Q, s.U, s.C))
        P = shape_roof(s.name, s.crooked(P, much, True))
        a, b, c, d = (P[Q[:, i]] for i in range(4))
        normal = np.cross(c - a, d - b)
        N = np.zeros_like(P)
        for i in range(4):
            np.add.at(N, Q[:, i], normal)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        tree = BVHTree.FromPolygons(P.tolist(), Q.tolist())
        # Soft dark corners: how much sky each point sees within two metres.
        rays = np.random.default_rng(1).normal(size=(28, 3))
        rays /= np.linalg.norm(rays, axis=1, keepdims=True)
        glass = np.abs(C[:, 1] - (GLASS + .5) / 10) < .01
        for i in np.nonzero(~glass)[0]:
            open_, n, o = 0., Vector(N[i]), Vector(P[i] + N[i] * .05)
            for r in rays:
                r = r if r @ N[i] > 0 else -r
                hit = tree.ray_cast(o, Vector(unit(r + N[i] * .35)), 2.2)
                open_ += 1 if hit[0] is None else (hit[3] / 2.2) ** .7
            C[i, 2] *= .30 + .70 * min(1, open_ / len(rays) * 1.12)
        # What no eye can reach goes: under laps, behind frames, inside corners.

        drawn = len(Q)
        if s.metal.P:  # Plates cover boards and boards cover plates.
            Pm, Qm = s.crooked(np.concatenate(s.metal.P), much), np.array(s.metal.Q)
            P_, Q_ = np.concatenate([P, Pm]), np.concatenate([Q, Qm + len(P)])
        else:
            P_, Q_ = P, Q
        a, b, c, d = (P_[Q_[:, i]] for i in range(4))
        normal = np.cross(c - a, d - b)
        face = normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
        tree = BVHTree.FromPolygons(P_.tolist(), Q_.tolist())
        keep = np.linalg.norm(normal, axis=1) > 2e-6

        def free(o, way, far):
            """Whether this way lies open: a face seen from behind is not drawn, so it does not stand in the way."""
            for _ in range(12):
                hit, _, i, _ = tree.ray_cast(o, way, far)
                if hit is None:
                    return True, -1
                if face[i] @ way < 0:
                    return False, i
                o = hit + way * 1e-3
            return False, -1
        # First what is seen from far off, in many directions.
        seen = np.zeros(len(Q_), bool)
        lo, hi = P_.min(0), P_.max(0)
        size = np.linalg.norm(hi - lo)
        for i in range(36):  # Evenly round a ball.
            z, t = 1 - (2 * i + 1) / 36, i * 2.399963
            way = -np.array([math.cos(t) * math.sqrt(1 - z * z), math.sin(t) * math.sqrt(1 - z * z), z])
            a = unit(np.cross(way, (.3, .5, .8)))
            b = np.cross(way, a)
            u, v = (P_ - (lo + hi) / 2) @ a, (P_ - (lo + hi) / 2) @ b
            for x in np.arange(u.min(), u.max(), .10):
                for y in np.arange(v.min(), v.max(), .10):
                    hit = free(Vector((lo + hi) / 2 + a * x + b * y - way * size), Vector(way), size * 2)[1]
                    if hit >= 0:
                        seen[hit] = True
        # Then the rest, from where they are: a grid of spots 12 cm apart. Five spots were too few for a board two metres long:
        # with all five under a cap or a neighbour it went, though half of it lay in the open.
        rays = [Vector(r) for r in rays]
        for i in np.nonzero(keep & ~seen)[0]:
            p, up = P_[Q_[i]], Vector(face[i])
            n, m = (int(np.clip(np.ceil(np.linalg.norm(k) / .12), 2, 24)) for k in ((p[1] - p[0] + p[2] - p[3]) / 2, (p[3] - p[0] + p[2] - p[1]) / 2))
            spots = (Vector((p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[3] * (1 - u) + p[2] * u) * v + face[i] * .004)
                     for u in np.linspace(.03, .97, n) for v in np.linspace(.03, .97, m))
            open_ = np.mean([free(o, r if r @ up > 0 else -r, 8.)[0] for o in spots for r in rays])
            keep[i] = open_ > .3 or open_ * np.linalg.norm(normal[i]) / 2 > OPEN  # Square metres of it that see the day.
        s.metal.drawn, keep = keep[drawn:], keep[:drawn]
        used, inv = np.unique(Q[keep], return_inverse=True)
        P, C, Q, U = P[used], C[used], inv.reshape(-1, 4), U[keep]
        # Each quad is split along its shorter way across; one that lies over a fold in the roof along the higher one, so that it goes over the hip and not under it.
        a, b, c, d = (P[Q[:, i]] for i in range(4))
        other = np.linalg.norm(b - d, axis=1) < np.linalg.norm(a - c, axis=1)
        lift = (b + d - a - c)[:, 2] / 2
        up = np.cross(c - a, d - b)
        folded = (abs(lift) > .003) & (up[:, 2] > .8 * np.linalg.norm(up, axis=1)) & (abs(C[Q[:, 0], 1] - (ROOF + .5) / 10) < .01)
        other = np.where(folded, lift > 0, other)
        Q[other], U[other] = np.roll(Q[other], -1, 1), np.roll(U[other], -1, 1)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = mesh(s.name, P, Q, U, {"Color": C})
        o.data.materials.append(bpy.data.materials.new("HouseWood"))
        out = [o]
        if hasattr(s, "copied"):
            import house_copies
            out.append(house_copies.join(s))
            s.solids += [pts.tolist() for _, pts, faces in s.copied[1] if faces is None]
        if s.solids or hasattr(s, "top"):
            out.append(s.solid_mesh())
        m = s.metal.mesh(lambda q: s.crooked(q, much))
        if m:
            out.append(m)
        tris = sum(len(p.vertices) - 2 for q in out if "col" not in q.name for p in q.data.polygons)
        bpy.ops.object.select_all(action="DESELECT")
        for q in out:
            q.select_set(True)
        bpy.context.view_layer.objects.active = o
        q = o.modifiers.new("t", "TRIANGULATE")
        q.quad_method = "FIXED"
        q.keep_custom_normals = True
        bpy.ops.export_scene.gltf(filepath=os.path.join(folder, s.name + ".glb"), export_format="GLB", use_selection=True, export_apply=True, export_animations=False, export_vertex_color="ACTIVE")
        lo, hi = P.min(0).round(2), P.max(0).round(2)
        kinds = np.array(s.T)[keep]
        print("  ", {k: int((kinds == k).sum()) * 2 for k in dict.fromkeys(kinds)})
        print("HOUSE", s.name, "triangles", tris, "solids", len(s.solids), "from", lo, "to", hi, flush=True)

    def solid_mesh(s):
        import bmesh
        whole = bmesh.new()
        for pts in s.solids:
            if np.ptp(np.array(pts), axis=0).min() < .03:
                continue
            b = bmesh.new()
            vs = [b.verts.new(p) for p in shape_roof(s.name, np.array(pts, float))]
            hull = bmesh.ops.convex_hull(b, input=vs)
            bmesh.ops.delete(b, geom=list({g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            tmp = bpy.data.meshes.new("t")
            b.to_mesh(tmp)
            whole.from_mesh(tmp)
            b.free()
        for _, pts, faces in getattr(s, "copied", (0, ()))[1]:
            if faces:
                vs = [whole.verts.new(p) for p in pts]
                for f in faces:
                    whole.faces.new([vs[i] for i in f])
        if hasattr(s, "top"):  # The whole house under its own roof, down to a height.
            height, X, Y, low = s.top
            n = 12
            g = [[whole.verts.new((x, y, float(height(x, y)))) for y in np.linspace(-Y, Y, n + 1)] for x in np.linspace(-X, X, n + 1)]
            for i in range(n):
                for j in range(n):
                    whole.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            rim = [g[i][0] for i in range(n)] + [g[n][j] for j in range(n)] + [g[i][n] for i in range(n, 0, -1)] + [g[0][j] for j in range(n, 0, -1)]
            under = [whole.verts.new((v.co.x, v.co.y, low)) for v in rim]
            for i in range(len(rim)):
                j = (i + 1) % len(rim)
                whole.faces.new((rim[i], under[i], under[j], rim[j]))
            whole.faces.new(under[::-1])
        me = bpy.data.meshes.new("Solid-colonly")
        whole.to_mesh(me)
        o = bpy.data.objects.new("Solid-colonly", me)
        bpy.context.scene.collection.objects.link(o)
        return o


def stands(make):
    """A part with a solid shape of its own: it does not bend with the walls."""
    @functools.wraps(make)
    def made(s, *a, **k):
        start = len(s.P)
        make(s, *a, **k)
        s.stiff.append((start, len(s.P)))
    return made


for name in ("steps", "deck", "porch", "leanto"):
    setattr(House, name, stands(getattr(House, name)))


class Metal:
    """Pale company plates with a few bolts, over the walls of a house. They get a mesh and a material of their own."""

    def __init__(s, house):
        s.h, s.P, s.Q, s.U, s.C, s.n, s.drawn = house, [], [], [], [], 0, None

    def quad_rings(s, rings, uvs, cols, cap=True):
        m = len(rings[0])
        for r, u, c in zip(rings, uvs, cols):
            s.P.append(np.array(r, float))
            s.U.append(np.array(u, float))
            s.C.append(np.tile(np.array(c, float), (m, 1)))
        for i in range(len(rings) - 1):
            for j in range(m):
                k = (j + 1) % m
                s.Q.append([s.n + i * m + j, s.n + i * m + k, s.n + (i + 1) * m + k, s.n + (i + 1) * m + j])
        if cap:
            q = s.n + (len(rings) - 1) * m
            for j in range(m // 2 - 1):
                s.Q.append([q + j, q + j + 1, q + m - 2 - j, q + m - 1 - j])
        s.n += m * len(rings)

    def plate(s, f, u0, u1, z0, z1, o=0., bolts=True, gap=.03):
        tone = s.h.r.uniform()
        r = .13

        def ring(inset, out):
            pts, a, b, c, d = [], u0 + gap + inset, u1 - gap - inset, z0 + gap + inset, z1 - gap - inset
            q = max(.02, r - inset)
            for x, z, t0 in ((b - q, c + q, -90), (b - q, d - q, 0), (a + q, d - q, 90), (a + q, c + q, 180)):
                pts += [(x + q * math.cos(math.radians(t0 + t)), z + q * math.sin(math.radians(t0 + t))) for t in (0, 90)]
            return [f.at(x, z, out) for x, z in pts], pts
        got = [ring(i, o + k) for i, k in ((0, -.16), (0, -.045), (.02, -.012), (.06, 0))]
        s.quad_rings([g[0] for g in got], [g[1] for g in got], [(tone, 1, .3), (tone, 1, .45), (tone, 1, .8), (tone, 1, 1)])
        if bolts:
            for x in (u0 + .24, u1 - .24):
                for z in (z0 + .24, z1 - .24):
                    s.bolt(f, x, z, o)

    def bolt(s, f, x, z, o, r=.075):
        rings, uv = [], []
        for k, h in ((1, -.01), (.78, .05)):
            p = [(x + r * k * math.cos(t), z + r * k * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
            rings.append([f.at(a, b, o + h) for a, b in p])
            uv.append(p)
        s.quad_rings(rings, uv, [(.5, 0, .6), (.5, 0, 1)])

    def clad(s, f, u0, u1, z0, z1, row=2.4, wide=2.4, o=0., bolts=True):
        n = max(1, round((z1 - z0) / row))
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            m = max(1, round((u1 - u0) / wide))
            cuts = np.linspace(u0, u1, m + 1)
            if m > 1 and i % 2:
                cuts = np.r_[u0, (cuts[:-1] + cuts[1:]) / 2, u1]
            for x, y in zip(cuts, cuts[1:]):
                s.plate(f, x, y, a, b, o, bolts)

    def porthole(s, f, u, z, r=.55):
        t = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        rings, uv = [], []
        for k, o in ((1.28, -.02), (1.26, .07), (1.12, .10), (1.0, .08), (.98, .0)):
            p = [(u + r * k * math.cos(q), z + r * k * math.sin(q)) for q in t]
            rings.append([f.at(a, b, o) for a, b in p])
            uv.append(p)
        s.quad_rings(rings, uv, [(.5, .35, .7)] * 5, cap=False)
        for j in range(0, 8):  # Glass in slices, on the house's own mesh.
            a, b = t[2 * j % 16], t[(2 * j + 1) % 16]
            c = t[(2 * j + 2) % 16]
            s.h.flat([f.at(u, z, .02)] + [f.at(u + r * math.cos(q), z + r * math.sin(q), .02) for q in (a, b, c)], GLASS, 1., (1, .55, .55, .55))

    def mesh(s, bend):
        if not s.P:
            return None
        P, Q, U, C = np.concatenate(s.P), np.array(s.Q), np.concatenate(s.U), np.concatenate(s.C)
        if s.drawn is not None:
            Q = Q[s.drawn]
        o = mesh(s.h.name + "Metal", bend(P), Q, U[Q], {"Color": C}, weld=False)
        o.data.materials.append(bpy.data.materials.new("HouseMetal"))
        return o
