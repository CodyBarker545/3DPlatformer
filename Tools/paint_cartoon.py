"""Paints the pictures for the Cartoon look (F2 menu of the style test). Needs only numpy and Pillow.

    python Tools/paint_cartoon.py            all of them
    python Tools/paint_cartoon.py Boat       those whose name contains a word

Each of our own pictures loses its thin dark lines, then every small mark melts into the few big ones around it, with
clean borders (a Kuwahara filter). StyleSwitcher.cs puts a picture from Assets/Styles/Cartoon in the place of the one with
the same file name. Marks.png is new: a handful of broad brush strokes that tile, for everything drawn from flat color.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ASSETS = Path(__file__).resolve().parent.parent / "Game" / "Assets"
OUT = ASSETS / "Styles" / "Cartoon"

# Picture: (size it is worked and saved at, widest dark line taken out, size of the marks that are left, times over)
PICTURES = {
    "Props/Wharf/FishBox_Hand.png": (1024, 9, 9, 3),
    "Props/Wharf/Boat_Boat_Color.png": (1024, 5, 8, 3),
    "Props/Wharf/Boot_Boot_Color.png": (512, 9, 11, 3),
    "Props/Wharf/Cod_Cod_Color.png": (1024, 7, 7, 2),
    "Props/Wharf/Tub_Tub_Color.png": (512, 7, 6, 2),
    "Props/Wharf/Anchor_Anchor_Color.png": (512, 5, 5, 2),
    "Props/Wharf/Buoy_Buoy_Color.png": (512, 5, 5, 2),
    "Props/Wharf/MooringPost_MooringPost_Color.png": (512, 5, 5, 2),
    "Props/Wharf/Pulley_Pulley_Color.png": (512, 5, 5, 2),
    "Props/Wharf/RopeCoil_RopeCoil_Color.png": (1024, 1, 3, 1),
    "Props/Wharf/LobsterPot_LobsterPot_Color.png": (1024, 3, 3, 2),
    "Props/Wharf/LongShed_LongShed_Color.png": (1024, 3, 3, 2),
    "Props/Wharf/TealShed_TealShed_Color.png": (1024, 3, 3, 2),
    "Props/Wharf/BigShed_BigShed_Color.png": (2048, 3, 3, 1),
    "Props/Wharf/RedShed_RedShed_Color.png": (1024, 3, 3, 2),
    "Materials/WharfBoards.png": (1360, 13, 9, 3),
    "Characters/Frog/FrogSkin_Color.png": (1024, 7, 7, 3),
    "Characters/Frog/FrogSweater_Color.png": (1024, 11, 9, 2),
    "Characters/Frog/FrogHat_Color.png": (1024, 9, 7, 2),
    "Enemies/Clocker/Clocker_Clocker_Color.png": (1024, 5, 8, 2),
    "Enemies/Stamper/Stamper_Stamper_Color.png": (1024, 3, 5, 2),
    "Enemies/Lookout/Lookout_Lookout_Color.png": (1024, 5, 7, 2),
}


def box(a, r):
    """Average over a (r+1) by (r+1) square whose top left corner is each pixel."""
    p = np.pad(a, ((0, r + 1), (0, r + 1), (0, 0)), mode="edge").astype(np.float64)
    s = np.pad(p.cumsum(0).cumsum(1), ((1, 0), (1, 0), (0, 0)))
    h, w = a.shape[:2]
    n = r + 1
    return (s[n:n + h, n:n + w] - s[:h, n:n + w] - s[n:n + h, :w] + s[:h, :w]) / (n * n)


def melt(a, r):
    """Every pixel takes the average of whichever of its four corners is the most even, so borders stay clean."""
    mean = box(a, r)
    spread = (box(a * a, r) - mean * mean).sum(2)
    h, w = a.shape[:2]
    best, out = np.full((h, w), np.inf), np.zeros_like(a)
    yy, xx = np.mgrid[:h, :w]
    for dy in (0, -r):
        for dx in (0, -r):
            y, x = np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)
            s = spread[y, x]
            take = s < best
            best[take] = s[take]
            out[take] = mean[y, x][take]
    return out


def simplify(path, size, line, marks, times):
    image = Image.open(ASSETS / path).convert("RGB")
    image = image.resize((size, round(image.height * size / image.width)), Image.LANCZOS)
    if line > 1:  # Grow the light, then the dark: anything dark and thinner than this is gone.
        image = image.filter(ImageFilter.MaxFilter(line)).filter(ImageFilter.MinFilter(line))
    a = np.asarray(image).astype(np.float64)
    for _ in range(times):
        a = melt(a, marks)
    Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)).save(OUT / Path(path).name, optimize=True)


def marks(size=1024, seed=11):
    """R is a pale stroke, G a dark one, B a slow wash. Strokes run up the picture; it tiles both ways."""
    rng = np.random.default_rng(seed)
    v, u = np.mgrid[:size, :size] / size
    picture = np.zeros((size, size, 3))
    for channel, count in ((0, 9), (1, 8)):
        for i in range(count):
            cu, cv = (i + rng.uniform(0.2, 0.8)) / count, rng.uniform()
            wide, long = rng.uniform(0.022, 0.060), rng.uniform(0.10, 0.27)
            lean = rng.uniform(-0.06, 0.06)
            du = (u - cu + 0.5) % 1 - 0.5
            dv = (v - cv + 0.5) % 1 - 0.5
            du = du - lean * dv - 0.008 * np.sin(dv * 14 + i)
            # A loaded brush: fat in the middle, drawn out to a point, one edge clean and the other dry.
            along = np.clip(np.abs(dv) / long, 0, 1)
            across = du / wide / np.sqrt(np.clip(1 - along ** 2.2, 0.0004, 1))
            across = across + 0.10 * np.sin(dv * 60 + i * 2.0) + 0.05 * np.sin(dv * 143 + i)
            side = np.where(along < 1, 1 - np.abs(across), 0)
            hard, soft = np.clip(side / 0.12, 0, 1), np.clip(side / 0.60, 0, 1)
            shape = np.where(across * (1 if i % 2 else -1) > 0, hard, soft)
            picture[..., channel] = np.maximum(picture[..., channel], shape)
    wash = sum(np.sin(2 * np.pi * (a * u + b * v) + rng.uniform(0, 6.3)) for a, b in ((1, 0), (0, 1), (2, 1), (-1, 2), (3, 1)))
    picture[..., 2] = np.clip(0.5 + wash / 7, 0, 1)
    Image.fromarray((picture * 255 + 0.5).astype(np.uint8)).save(OUT / "Marks.png", optimize=True)


if __name__ == "__main__":
    words = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    if not words or "Marks" in words:
        marks()
    for path, how in PICTURES.items():
        if not words or any(w in path for w in words):
            simplify(path, *how)
            print(path)
