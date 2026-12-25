"""Draws the to-scale pictures in Docs/LevelCheatSheet.md.

When movement values change: run Game/Tests/ReachBench.gd (see its header), put the new numbers in the lists below,
save the PATH lines from "-- jumps paths" as Tools/reach_paths.txt, and run this again.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
OUT = HERE.parent / "Docs" / "Images"
SKY, GRID, INK = (232, 243, 250), (203, 221, 234), (24, 32, 52)
FEET, HANDS, TONGUE = (76, 175, 92), (246, 190, 66), (232, 84, 138)
GROUND = (150, 118, 92)
FROG = Image.open(OUT / "frog-side.png").convert("RGBA")


def font(size, bold=True):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)


def frog(img, x, feet, scale):
    tall = round(1.5 * scale)
    small = FROG.resize((round(FROG.width * tall / FROG.height), tall), Image.LANCZOS)
    img.paste(small, (round(x - small.width / 2), round(feet - tall)), small)


def key(d, x, y, items):
    for color, text in items:
        d.rectangle((x, y, x + 34, y + 26), fill=color, outline=INK, width=2)
        d.text((x + 44, y - 2), text, INK, font(26, False))
        x += 80 + d.textlength(text, font(26, False))


def heights():
    # name, lands on his feet, catches with his hands, color of the second part
    moves = [("Walks\nup", 0.3, None, HANDS), ("Jump", 2.1, 3.7, HANDS), ("Side\nsomersault", 3.8, 5.5, HANDS),
             ("Wall kick", 3.3, 4.9, HANDS), ("Robot,\nno jump", 0.9, 2.5, HANDS), ("Robot +\njump", 3.3, 4.9, HANDS),
             ("Tongue", None, 7.6, TONGUE), ("Jump +\ntongue", None, 9.7, TONGUE)]
    s, left, wide, top, floor = 90, 90, 205, 150, 150 + 90 * 10.5
    img = Image.new("RGB", (left + wide * len(moves) + 230, int(floor) + 130), SKY)
    d = ImageDraw.Draw(img)
    d.text((left, 24), "How high he gets", INK, font(46))
    key(d, left, 90, [(FEET, "lands on his feet"), (HANDS, "catches the edge with his hands"), (TONGUE, "tongue, then hands")])
    for m in range(11):
        y = floor - m * s
        d.line((left, y, img.width - 20, y), GRID, 2)
        d.text((left - 14, y), f"{m} m" if m else "", INK, font(24, False), anchor="rm")
    d.rectangle((0, floor, img.width, img.height), fill=GROUND)
    frog(img, left + 100, floor, s)
    for i, (name, feet, hands, color) in enumerate(moves):
        x = left + 210 + i * wide
        if hands:
            d.rectangle((x, floor - hands * s, x + 120, floor), fill=color, outline=INK, width=3)
            d.text((x + 60, floor - hands * s - 8), f"{hands}", INK, font(34), anchor="mb")
        if feet:
            d.rectangle((x, floor - feet * s, x + 120, floor), fill=FEET, outline=INK, width=3)
            inside = feet > 0.6
            d.text((x + 60, floor - feet * s + (8 if inside else -8)), f"{feet}", INK, font(34), anchor="mt" if inside else "mb")
        d.multiline_text((x + 60, floor + 14), name, (255, 255, 255), font(27), anchor="ma", align="center")
    img.save(OUT / "reach-height.jpg", quality=92)


def gaps():
    moves = [("Side somersault", 5.6, 6.7, HANDS), ("Standing jump", 7.1, 9.0, HANDS), ("Running jump", 7.8, 9.7, HANDS),
             ("Wall kick", 9.6, None, HANDS), ("Running jump + dash", 9.6, 11.7, HANDS), ("Robot + jump", 10.0, None, HANDS),
             ("Long jump", 10.3, 14.0, HANDS), ("Running jump + tongue", None, 14.5, TONGUE),
             ("Long jump + tongue", None, 18.5, TONGUE), ("Swing, running jump", 19.9, None, HANDS),
             ("Swing, long jump", 22.0, None, HANDS)]
    s, left, top, row = 62, 380, 150, 62
    img = Image.new("RGB", (left + s * 23 + 60, top + row * len(moves) + 70), SKY)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "How far he gets, both sides at the same height", INK, font(46))
    key(d, 40, 90, [(FEET, "lands on his feet"), (HANDS, "catches the far edge"), (TONGUE, "tongue reaches a tall wall")])
    bottom = top + row * len(moves)
    for m in range(0, 24):
        d.line((left + m * s, top - 4, left + m * s, bottom), GRID, 4 if m % 5 == 0 else 2)
        if m % 2 == 0:
            d.text((left + m * s, bottom + 8), f"{m} m" if m == 0 else f"{m}", INK, font(26, False), anchor="mt")
    for i, (name, feet, hands, color) in enumerate(moves):
        y = top + i * row + 8
        d.text((left - 16, y + 22), name, INK, font(27), anchor="rm")
        if hands:
            d.rectangle((left, y, left + hands * s, y + 44), fill=color, outline=INK, width=3)
            d.text((left + hands * s + 10, y + 22), f"{hands}", INK, font(32), anchor="lm")
        if feet:
            d.rectangle((left, y, left + feet * s, y + 44), fill=FEET, outline=INK, width=3)
            d.text((left + feet * s - 10, y + 22), f"{feet}", INK, font(32), anchor="rm")
    img.save(OUT / "reach-gap.jpg", quality=92)


def arcs():
    colors = {"run": (76, 175, 92), "run + dash": (40, 120, 200), "long": (214, 70, 60), "flip": (240, 160, 30), "wall kick": (130, 80, 190)}
    names = {"run": "Running jump", "run + dash": "with a dash", "long": "Long jump", "flip": "Side somersault", "wall kick": "Wall kick"}
    s, left, zero = 78, 330, 150 + 78 * 4.4
    img = Image.new("RGB", (left + s * 19, int(zero + s * 5.4)), SKY)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "His real arcs (the line is his feet)", INK, font(46))
    key(d, 40, 92, [(c, names[n]) for n, c in colors.items()])
    for m in range(-5, 5):
        y = zero - m * s
        d.line((left, y, img.width, y), GRID, 5 if m == 0 else 2)
        d.text((img.width - 12, y - 4), f"{m:+d} m" if m else "0", INK, font(24, False), anchor="rb")
    for m in range(0, 20):
        d.line((left + m * s, zero - s * 4, left + m * s, img.height), GRID, 2)
        if 0 < m < 19:
            d.text((left + m * s, zero + 6), f"{m}", INK, font(24, False), anchor="mt")
    d.rectangle((0, zero, left, img.height), fill=GROUND)
    frog(img, left - 60, zero, s)
    for line in (HERE / "reach_paths.txt").read_text().splitlines():
        name, _, points = line.removeprefix("PATH ").partition(": ")
        if name not in colors:
            continue
        at = [tuple(map(float, p.split(","))) for p in points.split()]
        d.line([(left + x * s, zero - y * s) for x, y in at if y > -5.3], colors[name], 9, joint="curve")
    img.save(OUT / "reach-arcs.jpg", quality=92)


heights()
gaps()
arcs()
