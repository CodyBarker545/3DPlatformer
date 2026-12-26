"""Draws the pictures for the surface test in the style test's F2 menu (Painted comic, Surface). Needs only numpy and Pillow.

    python Tools/paint_surfaces.py

All are laid on in metres by the shaders in Assets/Styles/PaintedComic, so every prop gets the same sharpness.
Bold.png, 6 m: R big grain curves and knots, G broad pale strokes, B big paint chips.
Grain.png, 4 m: R wood grain, G drying cracks, B stains and weather. Even around 0.5, so it does not change a color, only varies it.
Rough.png, 4 m: R pitted metal, G broken stone, B twisted fibre. Also even around 0.5.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from paint_comic import noise

OUT = Path(__file__).resolve().parent.parent / "Game" / "Assets" / "Styles" / "PaintedComic"
SIZE = 2048


def even(field, contrast=1.0):
    """Mean 0.5, and about the same spread for every picture."""
    field = (field - field.mean()) / field.std()
    return np.clip(0.5 + field * 0.17 * contrast, 0, 1)


def save(name, *channels):
    picture = np.stack(channels, 2)
    Image.fromarray((np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT / name, optimize=True)
    print(name, "means", picture.mean((0, 1)).round(4))


def bold(metres=6.0):
    rng = np.random.default_rng(5)
    per = SIZE / metres
    v, u = np.mgrid[0:SIZE, 0:SIZE] / per
    dark, light, chip = (np.zeros((SIZE, SIZE)) for _ in range(3))

    def wrapped(value, middle):
        return (value - middle + metres / 2) % metres - metres / 2

    def curve(where, at_u, at_v, wide, long, bow, clear=None):
        du, dv = wrapped(u, at_u), wrapped(v, at_v)
        along = np.clip(dv / long * 0.5 + 0.5, 0, 1)
        body = wide * 0.5 * np.sin(np.pi * along ** 0.7) ** 0.7
        inside = (body - np.abs(du - bow * np.sin(np.pi * along) - 0.03 * np.sin(dv * 2.3 + at_u))) * per
        where[:] = np.maximum(where, np.clip(inside + 0.5, 0, 1) * (np.abs(dv) < long))

    # Three knots. One grain line bends past each; a line on both sides would look like an eye.
    for i in range(3):
        a, b = (0.7 + i * 2.1) % metres, (1.1 + i * 2.3) % metres
        du, dv = wrapped(u, a), wrapped(v, b)
        around = np.hypot(du / 0.085, dv / 0.15) + 0.08 * np.sin(np.arctan2(dv, du) * 3 + i)
        dark = np.maximum(dark, np.clip((1 - around) * 0.085 * per + 0.5, 0, 1))
        side = 1 if i % 2 else -1
        curve(dark, a + side * 0.07, b + 0.2, 0.060, 1.15, side * 0.15)
    for i in range(9):
        curve(dark, (0.25 + i * 0.6667) % metres, (i * 0.618 % 1) * metres, rng.uniform(0.045, 0.075), rng.uniform(0.7, 1.4), rng.uniform(-0.12, 0.12))
    for i in range(7):
        curve(light, (0.55 + i * 0.857) % metres, (0.3 + i * 0.382 % 1) * metres, rng.uniform(0.09, 0.16), rng.uniform(0.6, 1.2), rng.uniform(-0.08, 0.08))
    light *= 1 - dark
    # Chips have a few straight, broken sides, like a cut-out.
    for i in range(6):
        du, dv = wrapped(u, (0.4 + i * 1.03) % metres), wrapped(v, (i * 0.618 % 1) * metres)
        turn = np.linspace(0, 2 * np.pi, 11)[:-1] + rng.uniform(-0.18, 0.18, 10)
        far = np.where(np.arange(10) % 2, rng.uniform(0.32, 0.50, 10), rng.uniform(0.20, 0.36, 10))
        x, y = np.cos(turn) * far, np.sin(turn) * far * 2.1
        picture = Image.new("L", (SIZE, SIZE))
        middle = SIZE / 2
        ImageDraw.Draw(picture).polygon([(middle + p * per, middle + q * per) for p, q in zip(x, y)], fill=255)
        soft = np.asarray(picture.resize((SIZE // 2, SIZE // 2), Image.LANCZOS).resize((SIZE, SIZE), Image.BILINEAR)) / 255
        chip = np.maximum(chip, np.roll(soft, (int(middle + (i * 0.618 % 1) * SIZE), int(middle + (0.4 + i * 1.03) % metres * per)), (0, 1)))
    save("Bold.png", dark, light, chip)


def grain():
    rng = np.random.default_rng(8)
    u = np.arange(SIZE)[None, :] / SIZE
    # Year rings cut lengthwise: many lines across, bent slowly along the board, wide and tight in turn.
    bend = noise(rng, SIZE, 5, 2) * 5.0 + noise(rng, SIZE, 13, 5) * 1.3 + noise(rng, SIZE, 40, 14) * 0.25
    ring = (u * 34 + bend) % 1
    late = np.where(ring < 0.8, ring / 0.8, (1 - ring) / 0.2) ** 1.6 # Slowly darker, then a quick return.
    fibre = 0.6 * noise(rng, SIZE, 500, 26) + 0.4 * noise(rng, SIZE, 900, 60)
    broad = noise(rng, SIZE, 24, 5)
    wood = even(-late * (0.5 + 0.8 * noise(rng, SIZE, 7, 3)) + (fibre - 0.5) * 1.5 + (broad - 0.5) * 0.7)
    # Drying cracks run with the grain and end in points.
    long = noise(rng, SIZE, 30, 7)
    line = np.abs(((u * 17 + bend * 0.5) % 1) - 0.5) / 17 * 4 # Metres from the nearest place a crack may be.
    crack = np.clip(((long - 0.66) * 0.035 - line) * SIZE / 4 + 0.5, 0, 1)
    stain = even(noise(rng, SIZE, 4, 3) + 0.5 * noise(rng, SIZE, 11, 6) + 0.25 * noise(rng, SIZE, 40, 16))
    save("Grain.png", wood, crack, stain)


def cloud(rng, slope, stretch=1.0, finest=400):
    """Noise without a grid that still tiles. A higher slope is softer."""
    down, across = np.fft.fftfreq(SIZE)[:, None] * SIZE, np.fft.rfftfreq(SIZE)[None, :] * SIZE
    size = np.hypot(down * stretch, across)
    size[0, 0] = 1
    power = np.where((size > 1.5) & (size < finest), size ** -slope, 0)
    field = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((SIZE, SIZE))) * power, (SIZE, SIZE))
    return (field - field.mean()) / field.std()


def rough():
    rng = np.random.default_rng(3)
    pits = np.clip((cloud(rng, 0.6, finest=160) - 1.5) * 2, 0, 1) * np.clip(cloud(rng, 1.8) + 0.3, 0, 1)
    metal = even(cloud(rng, 1.5) - pits * 2.5)
    # Rock breaks into planes: creases where soft noise crosses the middle.
    stone = even(sum(np.sqrt(np.abs(cloud(rng, 2.4, 0.6, top))) * w for top, w in ((40, 1.0), (120, 0.6), (300, 0.35))) + 0.35 * cloud(rng, 1.7))
    v, u = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    yarn = np.sin((u * 60 + v * 60 + cloud(rng, 2.2) * 0.1) * 2 * np.pi)
    fibre = even(yarn * 0.9 + cloud(rng, 0.5) * 0.7 + cloud(rng, 2.0) * 0.4)
    save("Rough.png", metal, stone, fibre)


if __name__ == "__main__":
    bold()
    grain()
    rough()
