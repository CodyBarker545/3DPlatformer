"""The village ground's shared, repeating textures: carved turf, worn dirt and red sandstone. No pictures go in, nothing is brushed on.

    python Tools/art/ground_textures.py            writes Game/Assets/Props/VillageArt/Ground*.png and Rock*.png (about a minute)
    python Tools/art/ground_textures.py shore      only the beach and the flat rock, GroundSand.png and GroundSlab.png (seconds)

Every surface is a height field in metres. Its slopes become the normal map, its hollows the soft shade, its crests the worn light.
rock_height() is also what village_ground.py pushes the real wall mesh in and out with, so shape and light always fit.
All of it repeats without a seam: the ground every TILE metres, the rock every ROCK metres along a wall.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Game/Assets/Props/VillageArt"
TILE, GROUND_PX = 5.0, 1024
ROCK, ROCK_PX = (12.0, 6.0), (2048, 1024)  # Along the wall and up it.


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def field(seed, nx, ny):
    """Soft random surface, about -1 to 1, one bump per unit, repeating every nx by ny units."""
    r = np.random.default_rng(seed).uniform(-1, 1, (nx, ny))

    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        g = lambda a, b: r[a % nx, b % ny]
        return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
    return f


def blur(h, metres, px):
    from scipy import ndimage as nd  # Here, because Blender's own Python has no scipy and borrows only the rock.
    return nd.gaussian_filter(h, metres * px, mode="wrap")


def normal(h, px, strength=1.0):
    """Tangent-space normal map for Godot (green up). Rows run along v."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * px / 2 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * px / 2 * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)  # The picture's v runs down.
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def shade(h, px, sizes, gain):
    """Soft dark in hollows: how far a point lies under its surroundings, at a few sizes."""
    low = sum(np.clip(blur(h, s, px) - h, 0, None) / s for s in sizes) / len(sizes)
    return np.clip(1 - gain * low, 0, 1)


def save(name, *channels):
    from PIL import Image
    a = np.stack(channels, -1) if len(channels) > 1 else channels[0]
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / f"{name}.png", optimize=True)
    print("wrote", name, a.shape)


# ---------------------------------------------------------------- turf


def turf(seed=3):
    """Thick, soft leaves lying in fans, over and under each other. The big swells keep it from looking like a carpet."""
    n, px = GROUND_PX, GROUND_PX / TILE
    rng = np.random.default_rng(seed)
    h = np.full((n, n), 0.004)
    tone = np.zeros((n, n))
    flow = field(seed + 1, 3, 3)
    for k in range(1500):
        cx, cy = rng.uniform(0, TILE, 2)
        way = 2.6 * flow(cx / TILE * 3, cy / TILE * 3) + rng.normal(0, 0.5)
        own, base = rng.uniform(0, 1), rng.uniform(-0.012, 0.012)
        count = rng.integers(4, 7)
        for b in range(count):
            a = way + (b - (count - 1) / 2) * 0.40 + rng.normal(0, 0.08)
            long, wide = rng.uniform(0.26, 0.40), rng.uniform(0.085, 0.120)
            curl = rng.uniform(-0.5, 0.5)
            r = int((long + 0.03) * px)
            i0, j0 = int(cy * px), int(cx * px)
            jj, ii = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1))
            x, y = jj / px, ii / px
            t = (x * np.cos(a) + y * np.sin(a)) / long
            s = (-x * np.sin(a) + y * np.cos(a)) - curl * long * 0.35 * t * t
            half = wide / 2 * np.clip(1.15 * np.sqrt(np.clip(t, 0, 1)) * (1 - np.clip(t, 0, 1) ** 2.2) * 1.5, 0, 1)
            q = s / np.maximum(half, 1e-4)
            on = (t > 0) & (t < 1) & (np.abs(q) < 1)
            if not on.any():
                continue
            z = base + 0.022 * np.sqrt(np.clip(1 - q * q, 0, 1)) + 0.022 * np.sin(np.pi * np.clip(t, 0, 1) * 0.72) - 0.003 * np.exp(-(q / 0.22) ** 2)
            I, J = (i0 + ii[on]) % n, (j0 + jj[on]) % n
            z = z[on]
            up = z > h[I, J]
            h[I[up], J[up]] = z[up]
            tone[I[up], J[up]] = 0.35 * own + 0.65 * t[on][up]
    h = blur(h, 0.011, px)
    u = (np.arange(n) + 0.5) / n
    X, Y = np.meshgrid(u, u)
    swell = 0.030 * field(seed + 2, 7, 7)(X * 7, Y * 7) + 0.014 * field(seed + 3, 15, 15)(X * 15, Y * 15)
    return h + swell, blur(tone, 0.004, px)


# ---------------------------------------------------------------- dirt


def dirt(seed=8):
    """Trodden earth: broad soft dents, a few flat stones pressed in, crumbs."""
    n, px = GROUND_PX, GROUND_PX / TILE
    u = (np.arange(n) + 0.5) / n
    X, Y = np.meshgrid(u, u)
    f = lambda s, k, amp: amp * field(seed + s, k, k)(X * k, Y * k)
    h = f(1, 6, 0.022) + f(2, 13, 0.014) + f(3, 29, 0.006) + f(4, 61, 0.0022)
    stone = np.zeros((n, n))
    rng = np.random.default_rng(seed)
    for k in range(190):
        big = k < 26
        r0 = rng.uniform(0.055, 0.10) if big else rng.uniform(0.012, 0.03)
        cx, cy, a, flat = rng.uniform(0, TILE), rng.uniform(0, TILE), rng.uniform(0, np.pi), rng.uniform(0.6, 0.95)
        r = int(r0 * 1.7 * px) + 2
        jj, ii = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1))
        x, y = jj / px, ii / px
        p, q = (x * np.cos(a) + y * np.sin(a)) / r0, (-x * np.sin(a) + y * np.cos(a)) / (r0 * flat)
        ang = np.arctan2(q, p)
        d = np.hypot(p, q) / (1 + 0.10 * np.sin(3 * ang + k) + 0.06 * np.sin(5 * ang + 2 * k))
        dome = (0.020 if big else 0.30 * r0) * np.clip(1 - np.clip(d, 0, 1) ** 4, 0, 1)
        ditch = -0.003 * np.exp(-((d - 1.12) / 0.13) ** 2) * (1 if big else 0.4)
        I, J = (int(cy * px) + ii) % n, (int(cx * px) + jj) % n
        inside = smooth(1.05, 0.93, d)
        h[I, J] = h[I, J] * (1 - 0.7 * inside) + dome + ditch
        stone[I, J] = np.maximum(stone[I, J], inside * (1.0 if big else 0.75))
    return blur(h, 0.006, px), blur(stone, 0.006, px)


# ---------------------------------------------------------------- the shore: R G slope, B soft shade, A the stone's own tone


def sand(seed=41):
    """Fine sand in soft waves, with drifts of round pebbles. A: 0 sand, 0.35 to 1 a pebble."""
    n, px = GROUND_PX, GROUND_PX / TILE
    rng = np.random.default_rng(seed)
    X, Y = np.meshgrid(*[(np.arange(n) + 0.5) / n] * 2)
    h = 0.020 * field(seed, 5, 5)(X * 5, Y * 5) + 0.010 * field(seed + 1, 11, 11)(X * 11, Y * 11) + 0.0016 * field(seed + 2, 90, 90)(X * 90, Y * 90)
    tone, drift = np.zeros((n, n)), field(seed + 3, 4, 4)
    made = 0
    while made < 620:
        cx, cy = rng.uniform(0, TILE, 2)
        if rng.random() > smooth(-0.25, 0.6, drift(cx / TILE * 4, cy / TILE * 4)) + 0.06:
            continue
        r0 = rng.uniform(0.055, 0.095) if made < 60 else rng.uniform(0.018, 0.05)
        a, flat, own = rng.uniform(0, np.pi), rng.uniform(0.62, 0.95), rng.uniform(0.35, 1.0)
        made += 1
        r = int(r0 * 1.4 * px) + 2
        jj, ii = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1))
        x, y = jj / px, ii / px
        d = np.hypot((x * np.cos(a) + y * np.sin(a)) / r0, (-x * np.sin(a) + y * np.cos(a)) / (r0 * flat))
        I, J = (int(cy * px) + ii) % n, (int(cx * px) + jj) % n
        on = smooth(1.04, 0.92, d)
        h[I, J] += on * 0.42 * r0 * np.sqrt(np.clip(1 - d * d, 0, 1)) - 0.003 * np.exp(-((d - 1.1) / 0.14) ** 2)
        tone[I, J] = np.where(on > 0.5, own, tone[I, J])
    return blur(h, 0.005, px), blur(tone, 0.005, px)


def slab(seed=52):
    """Flat red rock worn by the sea: broad plates, a little tilted, with rounded cracks between. A: each plate's tone."""
    n, px = GROUND_PX, GROUND_PX / TILE
    rng = np.random.default_rng(seed)
    X, Y = np.meshgrid(*[(np.arange(n) + 0.5) / n * TILE] * 2)
    f = lambda s, k: field(seed + s, k, k)(X / TILE * k, Y / TILE * k)
    x, y = X + 0.20 * f(1, 6) + 0.05 * f(2, 17), Y + 0.20 * f(3, 6) + 0.05 * f(4, 17)
    at = []
    while len(at) < 13:
        p = rng.uniform(0, TILE, 2)
        if all(np.hypot(*((p - q + TILE / 2) % TILE - TILE / 2)) > 0.95 for q in at):
            at.append(p)
    one, two, who = np.full((n, n), 9.0), np.full((n, n), 9.0), np.zeros((n, n), int)
    for i, (a, b) in enumerate(at):
        d = np.hypot((x - a + TILE / 2) % TILE - TILE / 2, (y - b + TILE / 2) % TILE - TILE / 2)
        new = d < one
        two = np.where(new, one, np.minimum(two, d))
        one, who = np.where(new, d, one), np.where(new, i, who)
    gap = smooth(0.16, 0.0, two - one)
    own = rng.uniform(0, 1, len(at))[who]
    high = 0.03 * own + 0.018 * f(5, 9) + 0.006 * f(6, 31) + 0.002 * f(7, 85) - 0.045 * gap
    bed = np.cos((0.8 * X + 0.6 * Y * 0 + 0.35 * f(8, 5)) * 2 * np.pi / TILE * 7)       # Worn edges of the beds, all one way.
    return blur(high + 0.006 * np.clip(bed, 0, 1) ** 6, 0.012, px), blur(np.clip(0.2 + 0.6 * own + 0.2 * f(9, 13), 0, 1), 0.015, px)


def shore():
    px = GROUND_PX / TILE
    for name, (h, tone), gain in (("GroundSand", sand(), 1.0), ("GroundSlab", slab(), 0.9)):
        way = normal(h, px, 0.9)
        save(name, way[..., 0], way[..., 1], shade(h, px, (0.02, 0.05, 0.10), gain), tone)


# ---------------------------------------------------------------- red sandstone


class Rock:
    """Big worn blocks, wider than tall, wedged together with deep cracks between them. Metres: u along the wall, v up it. Repeats in both."""
    WIDE = 2.0  # How much wider than tall the blocks are.
    ROUND, DEEP = 0.15, 0.14

    def __init__(s, seed=29):
        rng = np.random.default_rng(seed)
        U, V = ROCK
        s.warp1, s.warp2, s.fine, s.mid = field(seed, 10, 5), field(seed + 1, 10, 5), field(seed + 2, 60, 30), field(seed + 3, 24, 14)
        # Seeds of the blocks: big ones kept apart, then a few small ones wedged in where they are farthest from any.
        far = lambda p, q: np.min(np.hypot(((p[0] - q[:, 0] + U / 2) % U - U / 2) / s.WIDE, (p[1] - q[:, 1] + V / 2) % V - V / 2)) if len(q) else 9
        at = np.zeros((0, 2))
        for apart, most in ((1.25, 18), (0.60, 32)):
            tries = 0
            while len(at) < most and tries < 4000:
                tries += 1
                p = rng.uniform((0, 0), (U, V))
                if far(p, at) > apart:
                    at = np.vstack([at, p])
        s.at, n = at, len(at)
        s.push, s.tone = rng.uniform(-0.22, 0.0, n), rng.uniform(0, 1, n)
        s.tilt = rng.normal(0, 0.10, (n, 2)) + (0, 0.05)          # Tops lean out a little, to catch the light.
        s.cut = rng.uniform(0, 2 * np.pi, (n, 2))                   # Two flat faces knocked off each block.
        s.cut_at = rng.uniform(0.02, 0.40, (n, 2))
        weak = rng.uniform(0, 1, (n, n))
        s.crack = np.where(np.maximum(weak, weak.T) < 0.74, 0.30, 1.0)  # Some cracks have hardly opened: those blocks read as one bigger one.
        shift = np.array([(i * U, j * V) for i in (-1, 0, 1) for j in (-1, 0, 1)])
        s.all = (at[None] + shift[:, None]).reshape(-1, 2)
        s.of = np.tile(np.arange(n), 9)

    def parts(s, u, v):
        U, V = ROCK
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        shape = u.shape
        x = (u + 0.13 * s.warp1(u / U * 10, v / V * 5) + 0.02 * s.mid(u / U * 24, v / V * 14)).ravel() % U
        y = (v + 0.11 * s.warp2(u / U * 10, v / V * 5) + 0.02 * s.mid(u / U * 24 + 9, v / V * 14 + 5)).ravel() % V
        h, tone, gap = np.zeros(x.size), np.zeros(x.size), np.zeros(x.size)
        P = s.all / (s.WIDE, 1)
        for i in range(0, x.size, 60000):
            on = slice(i, i + 60000)
            px, py = x[on] / s.WIDE, y[on]
            py = py + 0.10 * np.sin(2 * np.pi * x[on] / U)  # The beds roll a little along the wall.
            d2 = (px[:, None] - P[None, :, 0]) ** 2 + (py[:, None] - P[None, :, 1]) ** 2
            a = d2.argmin(1)
            to = P[None] - P[a][:, None]
            long = np.maximum(np.hypot(to[..., 0], to[..., 1]), 1e-6)
            edge = (d2 - d2[np.arange(len(a)), a][:, None]) / (2 * long)  # Distance to the crack with each neighbour.
            edge[np.arange(len(a)), a] = 9
            near = np.clip(1 - edge / s.ROUND, 0, 1) * s.crack[s.of[a]][:, s.of]
            corner = np.sqrt((near ** 2).sum(1))
            round_ = 1 - np.sqrt(np.clip(1 - np.clip(corner, 0, 1) ** 2, 0, 1))  # A quarter circle: worn, rounded edges.
            k = s.of[a]
            qx, qy = px - P[a][:, 0], py - P[a][:, 1]
            z = s.push[k] + s.tilt[k, 0] * qx * 1.6 + s.tilt[k, 1] * qy * 1.6
            for c in (0, 1):
                over = qx * np.cos(s.cut[k, c]) + qy * np.sin(s.cut[k, c]) - s.cut_at[k, c]
                z = z - 0.55 * 0.5 * (over + np.sqrt(over ** 2 + 0.03 ** 2))
            h[on], tone[on], gap[on] = z - s.DEEP * round_, s.tone[k], round_
        return h.reshape(shape), tone.reshape(shape), gap.reshape(shape)

    def height(s, u, v):
        U, V = ROCK
        h, tone, gap = s.parts(u, v)
        # Bedding: a few shallow level grooves, broken up, as sandstone has. Then soft lumps.
        bed = np.cos((v + 0.12 * s.warp2(u / U * 10, v / V * 5) + 0.02 * s.mid(u / U * 24, v / V * 14)) * 2 * np.pi * 2) * 0.5 + 0.5
        h = h - 0.055 * bed ** 8 * smooth(-0.5, 0.3, s.warp1(u / U * 10 + 5, v / V * 5 + 3)) * (1 - gap)
        return h + 0.016 * s.mid(u / U * 24, v / V * 14) + 0.005 * s.fine(u / U * 60, v / V * 30)


def rock_height(u, v):
    return Rock().height(u, v)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shore()
    if "shore" in sys.argv:
        return
    px = GROUND_PX / TILE
    h, tone = turf()
    small = h - blur(h, 0.12, px)
    save("GroundTurf_Normal", normal(h, px, 0.75))
    leaf = np.clip(0.5 + small / 0.05, 0, 1)
    e, stone = dirt()
    save("GroundDirt_Normal", normal(e, px, 1.0))
    save("Ground_Surface", shade(h, px, (0.012, 0.03, 0.07), 1.1), np.clip(0.55 * leaf + 0.45 * tone, 0, 1), shade(e, px, (0.02, 0.05, 0.10), 1.3), stone)
    # Rows of a picture run down, so the rock's v is flipped here and in the mesh's UV.
    w, t = ROCK_PX
    U, V = np.meshgrid((np.arange(w) + 0.5) / w * ROCK[0], (np.arange(t) + 0.5) / t * ROCK[1])
    r = Rock()
    k = w / ROCK[0]
    face = blur(r.height(U, V), 0.009, k)
    _, tone, gap = r.parts(U, V)
    crest = np.clip((face - blur(face, 0.05, k)) / 0.022, 0, 1)
    save("Rock_Normal", normal(face, k, 1.0))
    save("Rock_Surface", shade(face, k, (0.03, 0.07, 0.16), 1.15), crest, blur(tone, 0.012, k), np.clip(gap, 0, 1))


if __name__ == "__main__":
    main()
