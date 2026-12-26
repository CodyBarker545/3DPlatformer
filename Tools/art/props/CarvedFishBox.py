"""The big fish box: a long, low, sagging box of very wide boards whose corners lock into each other, teal paint gone from the places crews grab and kick, a thick rope handle at each end and two beaten iron straps over the lid.
In front a board has snapped and a cod tail and a redfish tail hang out over the ice; behind, that board was replaced with a fresh one that never quite fitted. Somebody once painted a fish on it.
3.7 x 2.3 m, its landing 1.35 m up and flat.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedFishBox.py -- [folder for a test]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import CLOTH_B, CLOTH_C, DARK, IRON, K, PAINT_A, PAINT_B, PAINT_C, PX, RUBBER, SIZE, SPOT, WOOD, X, Y, Z, Prop, curve, frames, look, smooth, unit  # noqa: E402

TOP = 1.346                      # The lid's wood. The iron lies two centimetres higher, so the solid top is between them.
LONG, DEEP = 1.66, 1.075         # From the middle to the outside of the boards, at an end and in front.
BOARD, SEAM, FOOT = .15, .665, .085   # How thick the boards are, how high the seam between the two rows is, and how high the skids lift it.
STRAPS = (-1.13, 1.10)
p = Prop("CarvedFishBox", 61)
rnd = np.random.default_rng(8)


def carved(name, along, across):
    """As the kit's piece(), but cut across its width too, so that a broken end can be ragged."""
    t = K[name]
    P, N, Q, kinds, U = t.grid((across, along), 1)
    kinds = np.array([f"{a}{b:+d}" for a, b in kinds])
    uv = np.zeros((len(Q), 4, 2))
    for k in dict.fromkeys(kinds):
        m = kinds == k
        x, y, lo, turn = SPOT[name, k]
        u = U[Q[m]] - lo
        uv[m] = (np.array([x, y]) + (u[..., ::-1] if turn else u) * PX) / SIZE
    return t.bend(P - N * .004) / (t.L, t.T, t.W), Q, uv


def board(n, a, b, out, wide, thick=BOARD, code=WOOD, tone=.5, cut=.7, across=9, flip=False, ragged=None):
    """From a to b, the middles of its ends. wide = its width at a and at b. out = the side you see, and a and b lie on that face.
    ragged(s) = how much of the end at b is missing, for s from -1 to 1 across it."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), unit(out)
    way = unit(b - a)
    side = np.cross(way, out)
    P, Q, uv = carved(f"plank{n}", cut, across)
    if flip:
        P, Q, uv = P * (-1, 1, 1), Q[:, ::-1], uv[:, ::-1]
    u, h, s = P[:, 0] + .5, P[:, 1] - .5, P[:, 2]
    far = u * np.linalg.norm(b - a)
    if ragged is not None:
        far = far - ragged(s * 2) * smooth(.55, 1., u)
    W = a + way * far[:, None] + out * (h * thick)[:, None] + side * (s * (wide[0] + (wide[1] - wide[0]) * u))[:, None]
    p.add(W, Q, tone, code + (.25 if abs(way[0]) < .7 else -.25), uv, "wood")
    return p.P[-1]


def band(C, O, wide, thick, face):
    """Beaten iron along a path, as on the mooring post: its face and its edges are pieces of their own, so its corners stay crisp."""
    T = np.gradient(C, axis=0)
    W = np.cross(T / np.linalg.norm(T, axis=1, keepdims=True), O)
    lo, hi = wide
    e = .015
    n = len(C)
    q = np.linspace(0, 1, face.shape[1])
    G = np.stack([C + W * (lo + e + (hi - lo - 2 * e) * k)[:, None] + O * (thick + face[:, j])[:, None] for j, k in enumerate(q)], 1)
    edge = lambda w, o: C + W * w[:, None] + O * np.broadcast_to(o, n)[:, None]
    strips = [(np.stack([edge(lo, -.03), edge(lo, thick - e + face[:, 0])], 1), (.15, .7)), (np.stack([edge(lo, thick - e + face[:, 0]), G[:, 0]], 1), (1., .9)), (G, (.6, .15, .25, .6)),
              (np.stack([G[:, -1], edge(hi, thick - e + face[:, -1])], 1), (.9, 1.)), (np.stack([edge(hi, thick - e + face[:, -1]), edge(hi, -.03)], 1), (.7, .15))]
    for S, tone in strips:
        i = np.arange(n * S.shape[1]).reshape(n, -1)
        p.add(S.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), np.tile(tone, n), IRON, label="iron")


def bolt(at, out, r, turn):
    """A forged head: seven uneven corners, a flat beaten crown."""
    out = unit(out)
    a = unit(np.cross(out, Z if abs(out[2]) < .9 else X))
    b = np.cross(out, a)
    t = turn + np.arange(7) * math.tau / 7
    k = 1 + .12 * np.sin(t * 2 + turn * 5)
    high = .72 if abs(out[2]) < .9 else .30     # Beaten nearly flat where he walks.
    rings = [np.asarray(at) + out * h + (a * np.cos(t)[:, None] + b * np.sin(t)[:, None]) * (r * f * k)[:, None] for f, h in ((1.1, -.02), (1.0, r * high * .6), (.05, r * high * 1.1))]
    for i, tone in enumerate(((.2, .8), (.9, .30))):
        p.add(np.concatenate(rings[i:i + 2]), p.tube_quads(2, 7), np.repeat(tone, 7), IRON, label="bolt")


# ---- Two skids under it.
for x, lean in ((-1.12, .06), (1.05, -.09)):
    p.wood("frame1", (x, 0, .075), (lean, 1, 0), X, (2.16, .24, .15), tone=.15, both=True)

# ---- Four walls of two rows. Below, the long boards run through at the corners; above, the short ones do.
low, high = FOOT, TOP - .13
lo_mid, lo_wide, hi_mid, hi_wide = (low + SEAM) / 2, SEAM - low - .03, (SEAM + high) / 2, high - SEAM + .01
F, B, E = -DEEP, DEEP, LONG
board(0, (-E - .02, F, lo_mid + .01), (E + .03, F, lo_mid - .015), -Y, (lo_wide, lo_wide + .02), code=PAINT_A, tone=.55, cut=.8)
BOARD_1 = (-E + BOARD - .07, .16 + E - BOARD + .07)      # Where the board with the mark begins, and how long it is.
break_l = lambda s: .02 + .13 * np.abs(np.sin(s * 2.6 + .5)) + .07 * (s + 1)
break_r = lambda s: .02 + .12 * np.abs(np.sin(s * 2.9 + 1.9)) + .06 * (1 - s)
board(1, (-E + BOARD - .07, F + .01, hi_mid), (.16, F + .01, hi_mid + .012), -Y, (hi_wide, hi_wide - .01), code=PAINT_A, tone=.8, cut=.8, across=.13, ragged=break_l)
board(2, (E - BOARD + .07, F + .015, hi_mid - .01), (.76, F + .015, hi_mid - .025), -Y, (hi_wide, hi_wide - .03), code=PAINT_A, tone=.35, cut=.8, across=.13, ragged=break_r)
board(2, (E + .02, B, lo_mid), (-E - .03, B, lo_mid + .01), Y, (lo_wide + .02, lo_wide - .02), code=PAINT_A, tone=.4, cut=.8)
board(0, (E - BOARD + .07, B - .01, hi_mid), (.70, B - .01, hi_mid - .01), Y, (hi_wide, hi_wide), code=PAINT_A, tone=.7, cut=.8)
board(1, (.86, B + .045, hi_mid - .035), (-E + .06, B + .035, hi_mid + .035), Y, (hi_wide - .06, hi_wide - .10), thick=.12, code=PAINT_B, tone=.75, cut=.8)   # The new one, nailed on over the stump.
for k in (-1, 1):
    a, b = (F + BOARD - .02) * k, (B - BOARD + .02) * k
    board((k + 3) // 2, (k * (E - .02), a, lo_mid), (k * (E - .02), b, lo_mid + .03 * k), k * X, (lo_wide, lo_wide - .05), code=PAINT_A if k > 0 else WOOD, tone=.42 - .1 * k, cut=.8)
    board((1 - k) // 2, (k * (E + .015), (F - .03) * k, hi_mid + .015), (k * (E + .015), (B + .03) * k, hi_mid - .015), k * X, (hi_wide, hi_wide - .04), code=PAINT_A, tone=.5 - .2 * k, cut=.8)

# ---- The dark inside, behind every gap. In front it lies further back, for the fish.
c = [(-1.50, -.42), (1.50, -.42), (1.50, .88), (-1.50, .88)]
p.sheet([[(x, y, z) for x, y in c + c[:1]] for z in (.12, high + .02)], DARK, label="cloth")
p.sheet([[(x, y, high - .005) for x in (-1.62, 1.62)] for y in (F + .12, B - .12)], DARK, label="cloth")     # Under the lid's seams, so that nobody sees through the box.
p.sheet([[(x, y, SEAM - .06) for x in (-.1, 1.0)] for y in (F + .10, -.42)], DARK, label="cloth")

# ---- The lid: four very wide boards, dead flat where he lands, each with ends of its own.
edges = (-1.150, -.585, .02, .545, 1.150)
for i, (code, tone, e0, e1) in enumerate(((WOOD, .62, .0, .035), (PAINT_A, .75, .05, .0), (WOOD, .86, .015, .05), (WOOD, .45, .03, .01))):
    y0, y1 = edges[i], edges[i + 1]
    y, w, skew = (y0 + y1) / 2, y1 - y0 - .012, .012 * (-1) ** i
    P = board((i + 1) % 3, (-1.865 + e0, y - skew, TOP), (1.888 - e1, y + skew, TOP), Z, (w, w), thick=.15, code=code, tone=tone, cut=.36 if i in (0, 3) else .9, flip=i % 2 == 1)
    if i in (0, 3):                 # Its outer edge is chewed, and not as thick everywhere.
        outer = smooth(.44, .5, (P[:, 1] - y) / w * (1 if i else -1))
        P[:, 1] -= (1 if i else -1) * outer * .080 * np.clip(np.sin(P[:, 0] * 2.7 + i) + .7 * np.sin(P[:, 0] * 6.1 + 2 * i), 0, 1)
        P[:, 2] -= smooth(TOP - .06, TOP - .14, P[:, 2]) * .045 * np.sin(P[:, 0] * 2.1 + i)
    p.sheet([[(x, yy, TOP - .15) for x in (-1.70, 0, 1.70)] for yy in (y1 - .02, y0 + .02)], WOOD, .2, shade=.7)

# ---- Two straps, one at each end, up the front, over the lid and down behind. The right one has lost a bolt and sprung loose.
for k, x in enumerate(STRAPS):
    f, l = F + .005, -1.147
    side = [(f, .30 + .05 * k), (f, .50), (f, .74), (f, .98), (f, 1.10), (l - .004, 1.205), (l - .004, 1.27), (l + .002, 1.318), (l + .030, TOP - .006), (l + .075, TOP)]
    outs = [(-1, 0)] * 4 + [(-1, -.35), (-1, -.2), (-1, 0), (-1, .35), (-.4, 1), (0, 1)]
    if k == 1:
        side[:3] = [(f - .125, .37), (f - .100, .47), (f - .035, .66)]
        outs[:3] = [(-1, .5), (-1, .1), (-1, -.25)]
    back = [(-a, b) for a, b in side] if k == 0 else [(-f, .50), (-f, .60), (-f, .80)] + [(-a, b) for a, b in side[3:]]
    back_out = [(-a, b) for a, b in outs] if k == 0 else [(1, 0)] * 3 + [(-a, b) for a, b in outs[3:]]
    if k == 0:                      # Behind, the left strap goes over the new board.
        back[1:4] = [(-f, .50), (-f + .012, .70), (-f + .050, .98)]
        back[4] = (-f + .060, 1.12)
    tops = np.linspace(l + .30, -l - .30, 5)
    path = side + [(y, TOP) for y in tops] + back[::-1]
    out = outs + [(0, 1)] * 5 + back_out[::-1]
    slant = np.linspace(-.05, .05, len(path)) * (1 if k else -1)
    C = np.array([(x + s, a, b) for s, (a, b) in zip(slant, path)])
    O = np.array([unit((0, a, b)) for a, b in out])
    n = len(C)
    q = np.arange(n) * 1.
    lo = -.098 + .008 * np.sin(q * 1.3 + k) + rnd.uniform(-.006, .006, n)
    hi = .098 + .008 * np.sin(q * 1.1 + 2 + k) + rnd.uniform(-.006, .006, n)
    lo[[0, -1]] += .030
    hi[[0, -1]] -= .022
    lo[4 + k] += .030                # Bites out of its edge.
    hi[2 + 2 * k] -= .030
    hi[n - 6] -= .028
    face = rnd.uniform(-.008, .002, (n, 4))
    on = np.abs(O[:, 2]) > .9
    band(C, O, (lo, hi), .021 + .013 * ~on, face)
    for j, (y, z) in enumerate(((f, .44), (f, .90), (-f, .60), (-f + (.045 if k == 0 else 0), .95))):
        if k == 1 and j == 0:
            p.turned((x - .045, f + .001, .47), -Y, [(.036, 0), (.030, .003), (.002, .004)], 7, DARK, label="cloth")    # The hole the bolt fell out of.
            continue
        bolt((x + (slant[1] if y < 0 else slant[-2]) * .9, y + (.030 if y > 0 else -.030), z), Y if y > 0 else -Y, .056, j * 1.7 + k)
    for j, y in enumerate((-.86, .28, .86)):
        bolt((x + y * .045 * (1 if k else -1), y, TOP + .014), Z, .052, j * 1.3 + k)

# ---- A rope handle at each end, under the lid's edge.
for k in (-1, 1):
    e = E + .015
    path = [(k * (e - .10), -.42, .99), (k * (e + .04), -.425, .985), (k * (e + .105), -.40, .87), (k * (e + .11), -.27, .66 - .03 * k), (k * (e + .115), -.02, .565), (k * (e + .11), .25, .64 + .03 * k), (k * (e + .105), .40, .85), (k * (e + .04), .43, .965), (k * (e - .10), .425, .97)]
    p.rope(path, .135, pitch=.38, sides=5, step=.095)
    for y, z in ((-.42, .985), (.425, .968)):
        p.turned((k * (e + .002), y, z), k * X, [(.105, 0), (.10, .004), (.002, .005)], 9, DARK, label="cloth")


# ---- Fish: a cod and a redfish hang out over the lower board, on a few lumps of ice.
def tail(path, fat, way, across, wide, long, lift, tone, code=RUBBER):
    """A body along a path, flat toward its tail, then a forked fan. way and across = the two directions of the fan."""
    C = curve(path, .10)
    n = len(C)
    way, across = unit(way), unit(across)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.broadcast_to(across, (n, 3)) - T * (T @ across)[:, None]
    A /= np.linalg.norm(A, axis=1, keepdims=True)
    N = np.cross(T, A)
    th = np.linspace(0, math.tau, 8, endpoint=False)
    r = fat + (.058 - fat) * np.linspace(0, 1, n) ** 1.3
    t = np.linspace(.80, .42, n)
    P = C[:, None] + A[:, None] * (r[:, None] * np.cos(th))[..., None] + N[:, None] * (r[:, None] * t[:, None] * np.sin(th))[..., None]
    p.add(P.reshape(-1, 3), p.tube_quads(n, 8), tone, code, label="cloth")
    out = np.cross(way, across)
    u, v = np.linspace(-1, 1, 9), np.linspace(0, 1, 4)
    for s in (1, -1):
        G = np.array([[C[-1] - way * .03 + way * (.10 + long * (.52 + .48 * abs(a) ** 1.5)) * b + across * a * (.052 + (wide - .052) * b ** .75) + out * (s * (.024 * (1 - b) + .008) + lift * b * b + .020 * b * math.cos(a * 9.4)) for a in u] for b in v])
        i = np.arange(36).reshape(4, 9)
        Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        ray = np.tile(.5 + .5 * np.cos(u * 9.4), 4)
        p.add(G.reshape(-1, 3), Q if s < 0 else Q[:, ::-1], tone, code, label="cloth", shade=(.62 + .38 * ray) * np.repeat((1, .97, .92, .50), 9))


tail([(.36, -.50, .90), (.36, -.90, .95), (.32, -1.08, .90), (.26, -1.150, .76)], .185, (-.34, -.02, -1), (1, 0, -.34), .27, .31, .0, .9)
tail([(.66, -.55, .88), (.60, -.93, .88), (.63, -1.08, .845), (.69, -1.145, .75)], .125, (.42, -.02, -1), (1, 0, .42), .20, .24, .0, .85, CLOTH_B)
for x, y, z, r in ((.10, -.94, .70, .115), (.30, -.99, .665, .085), (.50, -.95, .70, .10), (.82, -.96, .70, .125), (.10, -.72, .80, .14), (.47, -.72, .84, .14), (.84, -.72, .83, .15)):
    way = unit((rnd.uniform(-.45, .45), rnd.uniform(-.55, .0), 1))     # A broken lump: five plain faces, each by itself, so that it has sharp edges.
    side = unit(np.cross(way, (math.cos(x * 40), math.sin(x * 40), 0)))
    c = np.array([(a, b, d) for d in (-.8, .8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float) * rnd.uniform(.72, 1., (8, 3)) * r
    c = c * np.where(c[:, 2:] > 0, (.8, .8, 1), 1) @ np.stack([side, np.cross(way, side), way]) + (x, y, z)
    for f_ in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        p.add(c[list(f_)], [(0, 1, 2, 3)], rnd.uniform(.55, 1), CLOTH_C, label="cloth")

# ---- The mark somebody painted: a plain round fish, looking left.
at, w = np.array([-.50, F + .008, hi_mid - .005]), .41
rise = np.array((.012, .060, .105, .138, .158, .158, .128, .088, .050, .032, .080, .130))
fall = np.array((.012, .055, .098, .130, .152, .150, .122, .082, .045, .032, .075, .145))
xs = np.array((-1, -.95, -.83, -.66, -.42, -.16, .14, .38, .56, .68, .84, 1.0)) * w
mark = lambda x, z, out=.006: at + np.array([x, -out, z + x * .05])
G = np.array([[mark(x + (-.055 if i == 11 and j == 1 else 0), v) for i, (x, r, f_) in enumerate(zip(xs, rise, fall)) for v in [(r, (r - f_) / 2, -f_)[j]]] for j in range(3)][::-1])
p.sheet(G, PAINT_C, .8, label="cloth")
t = K["plank1"]                     # It lies on the board's own carving, so it is worn where the board is.
x_, y_, lo_, turn_ = SPOT["plank1", "1+1"]
U = np.stack([(G[..., 0] - BOARD_1[0]) / BOARD_1[1] * t.L, (.5 - (G[..., 2] - hi_mid) / hi_wide) * t.W], -1) - lo_
U = (np.array([x_, y_]) + (U[..., ::-1] if turn_ else U) * PX) / SIZE
i = np.arange(U.shape[0] * U.shape[1]).reshape(U.shape[:2])
p.U[-1] = U.reshape(-1, 2)[np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)]
p.turned(mark(-.72 * w, .035, .008), -Y, [(.026, 0), (.024, .003), (.001, .004)], 8, DARK, label="cloth")
for q in (((-.60, .085), (-.55, .03), (-.555, -.03), (-.61, -.08)),):   # Its gill.
    line = np.array([mark(a * w, b, .009) for a, b in q])
    p.sheet([line - X * .011, line + X * .011][::-1], DARK, label="cloth")

# ---- Nails: a few, big, where the boards meet, and two rows in the new board.
for x, z in ((-1.55, .24), (1.56, .22), (1.43, 1.05), (1.45, .80)):
    p.nail((x, F - .002, z), -Y, .036, 5)
for x, z in ((.72, 1.05), (.70, .80), (-1.50, 1.08), (-1.47, .86), (-.35, .84)):
    p.nail((x, B + .042, z), Y, .042, 5)
for k in (-1, 1):
    for y in (-.95, .94):
        p.nail((k * (E + .014), y, 1.03), k * X, .036, 5)


def crook(q):
    """Narrow at its foot, leaning to the right, twisted a little, its long boards sagging. The lid stays where the solid shape is."""
    x, y, z = q.T
    k = 1 - smooth(0, 1, z / 1.17) * .5 - .5 * np.clip(z / 1.17, 0, 1)
    sag = np.sin(np.clip(z / 1.17, 0, 1) * math.pi)
    return np.c_[.05 + x * (1 - .050 * k) - .085 * k + .030 * y * k, y * (1 - .055 * k) + .012 * x * k, np.maximum(0, z - .062 * sag * (1 - (x / 1.7) ** 2) + .034 * x / 1.7 * sag)]


p.solid_box((.05, 0, .675), (3.7, 2.3, 1.35))   # As the older box's.
p.finish(crook, reach=.34, darkest=.26)
look("CarvedFishBox", weathered=1., silver="937f60", under="875a37", wood="79563d", grey_wood="957c5c", grime="35291e", moss="606441", rust="743922", half_long=1.86, nails_at="v-1.08,1.15,99", nails_lean="v0,0,0",
     paint_a="34736a", paint_b="986f40", paint_c="b3a078", cloth_b="c4622f", cloth_c="b4c9c6", rubber="8b9490", rope_low="5a412c", rope_high="b8935f", iron="3b3436", iron_edge="9a948f", rusty=.4, rough_iron=1., worn=.87, salt=.40, damp=.55, damp_height=.30, corner_shade="6b5560", depth=1.6)
