"""Draws Marks.png for the Painted comic look (F2 menu of the style test). Needs only numpy and Pillow.

    python Tools/paint_comic.py

Grain strokes, knots and flaked paint with hard edges, laid on in metres by the shaders in Assets/Styles/PaintedComic.
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "Game" / "Assets" / "Styles" / "PaintedComic" / "Marks.png"


def noise(rng, size, across, along):
    """Smooth noise from 0 to 1 that repeats at the borders."""
    grid = rng.random((along, across))
    y, x = np.arange(size) * along / size, np.arange(size) * across / size
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    y1, x1 = (y0 + 1) % along, (x0 + 1) % across
    top = grid[np.ix_(y0, x0)] * (1 - fx) + grid[np.ix_(y0, x1)] * fx
    low = grid[np.ix_(y1, x0)] * (1 - fx) + grid[np.ix_(y1, x1)] * fx
    return top * (1 - fy)[:, None] + low * fy[:, None]


def marks(size=2048, metres=4.0, seed=11):
    """Four metres of drawn wood, grain up the picture; it tiles both ways. Every mark has a hard edge.
    R pale strokes. G dark strokes and knots. B a field for flaked paint: cut it at any height for ragged islands."""
    rng = np.random.default_rng(seed)
    per = size / metres
    ink = [np.zeros((size, size)), np.zeros((size, size))]

    def patch(u, v, half_u, half_v):
        """The pixels round a place, wrapped, and their distance from it in metres."""
        rows = np.arange(int((v - half_v) * per), int((v + half_v) * per) + 1)
        columns = np.arange(int((u - half_u) * per), int((u + half_u) * per) + 1)
        return np.ix_(rows % size, columns % size), columns[None, :] / per - u, rows[:, None] / per - v

    def stroke(where, u, v, wide, long, lean, bow):
        at, du, dv = patch(u, v, wide + abs(lean) * long + abs(bow) + 0.03, long)
        along = np.clip((dv / long + 1) / 2, 0, 1)
        middle = lean * dv + bow * np.sin(np.pi * along) + 0.006 * np.sin(dv * 9 + u * 7)
        # Pressed down near one end, then drawn out to a hair. The dry side breaks up a little.
        body = np.sin(np.pi * along ** 0.62) ** 0.8 * wide * 0.5
        dry = 0.07 * wide * (np.sin(dv * 29 + u * 90) + np.sin(dv * 71 + v * 60)) * (along > 0.35)
        inside = np.minimum(body - (du - middle), body + (du - middle) + dry)
        where[at] = np.maximum(where[at], np.clip(inside * per + 0.5, 0, 1) * (body > 0.002))

    for channel, count, thin, fat in ((0, 40, 0.022, 0.075), (1, 52, 0.020, 0.062)):
        for i in range(count):
            u, v = (i * 0.618 + rng.uniform(0, 0.03)) % 1 * metres, rng.uniform(0, metres)
            wide = thin + (fat - thin) * rng.random() ** 1.6
            long = rng.uniform(0.28, 0.75)
            stroke(ink[channel], u, v, wide, long, rng.uniform(-0.02, 0.02), rng.uniform(-0.03, 0.03))
            if rng.random() < 0.55:  # A thinner one follows it, as from a split brush.
                stroke(ink[channel], u + wide * 1.1 + 0.012, v + rng.uniform(-0.2, 0.2), wide * 0.45, long * 0.6, 0, rng.uniform(-0.02, 0.02))
    for i in range(2):
        u, v, big = (i * 0.62 + 0.15) % 1 * metres, (i + rng.uniform(0.2, 0.8)) * metres / 2, rng.uniform(0.06, 0.10)
        at, du, dv = patch(u, v, big * 3.2, big * 7)
        turn = np.arctan2(dv, du)
        around = np.hypot(du / big, dv / (big * np.where(dv > 0, 2.6, 1.6))) + 0.10 * np.sin(turn * 3 + u)
        clear = np.clip((around - 2.3) * 8, 0, 1)
        for channel in ink:
            channel[at] *= clear
        eye = np.clip((0.62 - around) * big * per + 0.5, 0, 1)
        ring = np.clip((0.085 - np.abs(around - 1.15)) * big * per + 0.5, 0, 1) * (np.sin(turn + u) > -0.75)
        outer = np.clip((0.075 - np.abs(around - 1.8)) * big * per + 0.5, 0, 1) * (np.cos(turn + u) > 0.55)
        ink[1][at] = np.maximum(ink[1][at], np.maximum(eye, np.maximum(ring, outer)))
    ink[0] *= 1 - ink[1]
    # Big islands, stretched along the grain, with broken borders. Evened out, so a cut at 0.7 leaves 30 percent.
    field = 0.52 * noise(rng, size, 9, 4) + 0.28 * noise(rng, size, 22, 9) + 0.13 * noise(rng, size, 60, 22) + 0.07 * noise(rng, size, 150, 50)
    some = np.sort(field[::8, ::8].ravel())
    field = np.interp(field, some, np.linspace(0, 1, some.size))
    picture = np.stack([ink[0], ink[1], field], 2)
    Image.fromarray((picture * 255 + 0.5).astype(np.uint8)).save(OUT, optimize=True)


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    marks()
