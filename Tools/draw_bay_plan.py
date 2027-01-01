"""Draws the bay level from above, to scale, as Docs/Images/bay-plan.svg. The places are in bay_layout.py."""
import math
import random
from pathlib import Path

import bay_layout as bay

OUT = Path(__file__).resolve().parents[1] / "Docs/Images/bay-plan.svg"
WEST, EAST, SOUTH, S, SIDE = bay.WEST, bay.EAST, 10 * bay.GRID, 3.7, 440
random.seed(4)
out = []
COLOR = {"Red": "#c23b2e", "DarkRed": "#9c2f28", "Teal": "#2f9a94", "Blue": "#2f6fb0", "White": "#f1efe6", "Yellow": "#e8b93a", "Grey": "#8f8b80", "Plum": "#7b4a8c", "Orange": "#d9772f"}

COAST, CLIFF, UPPER, HILL, START, BOSS, SITE, CRANES = bay.COAST, bay.CLIFF, bay.UPPER, bay.HILL, bay.START, bay.BOSS, bay.SITE, bay.CRANES
ENTRY = [START, (-36, 239), (-16, 224), (1, 207), (14, 195.5), (22, 188)]
STREET = bay.LANES["Main"]
TO_BOSS = [(172, 184), (186, 162), (196, 146), (214, 124), (230, 104), (246, 86), (262, 70)]
LANES = [*bay.LANES.values(), *[[a, b] for _, a, _, b, _ in bay.RAMPS]]
RIVAL = [(x, y) for x, y, _ in bay.RACE]
DASH = [stop[:2] for _, _, stops in bay.DASH for stop in stops]
SWING = [p for i, (x, y, _) in enumerate(bay.LIGHTS) for p in ([(x, y)] + ([bay.HOUSES[bay.KICKS[i + 1]][:2]] if i + 1 in bay.KICKS else []))]
YOURS = "#8fdc6a"
COD = [(x, y) for x, y, _ in bay.COD]
ROOFS = [bay.HOUSES[name][:2] for name in bay.THIEF]
GOALS = [(n, x, y, text, "#ff4a3a" if text == "The boss" else YOURS) for n, x, y, text in bay.GOALS]


def add(text): out.append(text)
def pt(x, y): return f"{x * S:.1f},{y * S:.1f}"


def smooth(points, closed=False):
    n = len(points)
    get = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    path = f"M{pt(*points[0])}"
    for i in range(n if closed else n - 1):
        a, b, c, d = get(i - 1), get(i), get(i + 1), get(i + 2)
        path += f" C{pt(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)} {pt(c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6)} {pt(*c)}"
    return path


def line(points, color, width, dash="", ends=""): add(f'<path d="{smooth(points)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" stroke-linecap="round" {ends}/>')
def land(points, fill, width): add(f'<path d="{smooth(points)} L{pt(345, 350)} L{pt(-125, 350)} Z" fill="{fill}" stroke="#8d3f35" stroke-width="{width}"/>')
def dot(x, y, r, fill, edge="#fff", w=2): add(f'<circle cx="{x * S:.1f}" cy="{y * S:.1f}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="{w}"/>')


def blob(x, y, r, fill, edge, n=9, squash=1.0):
    ring = [(x + r * random.uniform(.8, 1.15) * math.cos(k * math.tau / n), y + r * squash * random.uniform(.8, 1.15) * math.sin(k * math.tau / n)) for k in range(n)]
    add(f'<path d="{smooth(ring, True)} Z" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>')


def box(x, y, w, h, turn, fill, edge="#3b2a26", roof=True, wide=2):
    ridge = f'<line x1="{-w * S / 2:.1f}" y1="0" x2="{w * S / 2:.1f}" y2="0" stroke="{edge}" stroke-width="1.5"/>' if roof else ""
    add(f'<g transform="translate({pt(x, y)}) rotate({turn})"><rect x="{-w * S / 2:.1f}" y="{-h * S / 2:.1f}" width="{w * S:.1f}" height="{h * S:.1f}" rx="2" fill="{fill}" stroke="{edge}" stroke-width="{wide}"/>{ridge}</g>')


def label(x, y, text, size=18, color="#16232e", anchor="middle"):
    for k, part in enumerate(text.split("|")):
        add(f'<text x="{x * S:.1f}" y="{y * S + k * size * 1.12:.1f}" font-size="{size}" font-weight="700" fill="{color}" text-anchor="{anchor}" stroke="#fff" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke">{part}</text>')


def badge(x, y, number, fill, px=False):
    cx, cy = (x, y) if px else (x * S, y * S)
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="{fill}" stroke="#4a3200" stroke-width="2.5"/><text x="{cx:.1f}" y="{cy + 6:.1f}" font-size="17" font-weight="800" text-anchor="middle" fill="#3a2700">{number}</text>')


def metres(points): return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


WIDE = EAST - WEST
W, H = int(WIDE * S + SIDE), int(SOUTH * S)
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif"><defs>')
for name, color in (("w", "#fff3c4"), ("s", "#ff5fa2"), ("g", "#5fc24a"), ("r", "#7b2fbe")):
    add(f'<marker id="{name}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="{color}"/></marker>')
add(f'<clipPath id="map"><rect width="{WIDE * S}" height="{H}"/></clipPath></defs><g clip-path="url(#map)"><g transform="translate({-WEST * S:.1f} 0)">')
add(f'<rect x="{WEST * S}" width="{WIDE * S}" height="{H}" fill="#2f78a8"/>')
line([(x, y - 3) for x, y in COAST], "#4c97ba", 26)
land(COAST, "#d9a392", 3); land(CLIFF, "#7fa552", 7); land(UPPER, "#93b862", 5); land(HILL, "#5f8a47", 6)
for _ in range(150):
    x, y = random.uniform(WEST, EAST), random.uniform(240, SOUTH)
    edge = min(HILL, key=lambda p: abs(p[0] - x))[1]
    if y > edge + 14 and math.dist((x, y), START) > 24 and not (212 < x < 312 and 286 < y < 332) and min(math.dist((x, y), p) for p in ENTRY) > 14:
        add(f'<path d="M{pt(x, y - 2.4)} L{pt(x + 1.7, y + 1.4)} L{pt(x - 1.7, y + 1.4)} Z" fill="#2f5b3b"/>')
for points in LANES: line(points, "#c9a06a", 4 * S)
dot(*bay.SQUARE[:2], bay.SQUARE[2] * S, "#d9c3a0", "#a68457")
add(f'<ellipse cx="{-2 * S}" cy="{95 * S}" rx="{12 * S}" ry="{7 * S}" fill="#dcbc55"/>')

# The broken construction zone and the boss room.
add(f'<path d="{smooth(SITE, True)} Z" fill="#b9a78e" stroke="#e8922e" stroke-width="6" stroke-dasharray="16 10"/>')
line([(226, 106), (238, 95)], "#77736c", 5 * S); line([(243, 90), (252, 82)], "#77736c", 5 * S)  # The new road, snapped.
for item in bay.SCRAP: box(*item, "#8d8a84", "#4a4744", False)
dot(BOSS[0], BOSS[1], BOSS[2] * S, "#6d6862", "#c23b2e", 6)
for a in (20, 95, 160, 235, 310):  # Cracks.
    r = math.radians(a); add(f'<path d="M{pt(BOSS[0] + 5 * math.cos(r), BOSS[1] + 5 * math.sin(r))} L{pt(BOSS[0] + 13 * math.cos(r + .3), BOSS[1] + 13 * math.sin(r + .3))} L{pt(BOSS[0] + 22 * math.cos(r), BOSS[1] + 22 * math.sin(r))}" stroke="#2e2b29" stroke-width="4" fill="none"/>')
for x, y, turn, long in CRANES:
    add(f'<g transform="translate({pt(x, y)}) rotate({turn})"><rect x="-10" y="-10" width="20" height="20" fill="#e8b93a" stroke="#3b2a26" stroke-width="2"/><path d="M0,-4 H{long * S} M0,4 H{long * S} ' + " ".join(f"M{k * 12},-4 L{k * 12 + 12},4" for k in range(int(long * S / 12))) + '" stroke="#e8b93a" stroke-width="3"/></g>')

# Lighthouse island, arch, iceberg, wharf and what floats: as in the level today.
blob(*bay.ISLAND, bay.ISLAND_SHORE, "#a34a3e", "#6e2c25", 11); blob(*bay.ISLAND, bay.ISLAND_TOP, "#7fa552", "#6e2c25")
for color, width in (("#6e2c25", 42), ("#a34a3e", 36), ("#7fa552", 17)): line([(166, 78), (163, 64), (167, 47)], color, width)
for r, c in ((10, "#fff"), (7, "#d8412f"), (4, "#ffe58a")): dot(*bay.TOWER, r * S, c, "#333")
blob(100, 27, 26, "#bfe6f5", "#6fb2d0", 11, .72); blob(98, 25, 16, "#e6f7fd", "#9fd3e8", 8, .75); blob(94, 21, 7, "#fff", "#9fd3e8", 7)
for item in bay.WHARF: box(*item, "#a98258", roof=False)
for *item, color in bay.STAGES: box(*item, COLOR[color])
for x, y, r in bay.ROCKS: blob(x, y, r, "#a34a3e", "#6e2c25", 7)
for x, y, r in bay.ICE: blob(x, y, r, "#e6f7fd", "#8cc7de", 6)
for x, y, long, turn, color in bay.BOATS: add(f'<ellipse transform="translate({pt(x, y)}) rotate({turn})" rx="{long * S / 2}" ry="{long * S / 5}" fill="{COLOR[color]}" stroke="#2b2b33" stroke-width="2"/>')
for x, y in bay.FLOATS: dot(x, y, 6, "#ff8a3c", "#7a3300")
for x, y, _ in bay.SLABS: box(x, y, 6, 4, random.uniform(-40, 40), "#8d8a84", "#4a4744", False)

# Town.
for name, (*item, turn, color, _) in bay.HOUSES.items(): box(*item, turn, COLOR[color], *(("#ff2f86", True, 5) if name in bay.KICKS.values() else ()))
box(*bay.FLAKE, "#cfc7b4", roof=False)

# The sawmill's run: the animal's belt, the decks, and his way out and back.
(sx, sy), back = bay.SAW, bay.SAW_BACK
box(sx + 32, bay.SAW_BELT, 57, 3.4, 0, "#2b2b33", roof=False); dot(sx + 5, bay.SAW_BELT, 13, "#dfe3ea", "#4a4744", 3)
for x, y, _ in bay.STUMPS: dot(x, y, 6, "#a98258", "#3b2a26")
for x, y, w, h in ((sx + 35, sy, 7.5, 6), (sx + 48, sy, 18, 5), (sx + 61, sy, 8, 8), (sx + 61, back, 8, 8), (sx + 10.5, back, 9, 7), (sx - 1.5, back, 9, 9)): box(x, y, w, h, 0, "#a98258", roof=False)
for off in (50.5, 36.5, 22.5): dot(sx + off, back, 6, "#ff2f86")
add(f'<path d="M{pt(sx, sy)} L{pt(sx + 61, sy)} L{pt(sx + 61, back)} L{pt(sx - 2, back)}" fill="none" stroke="#ffb347" stroke-width="4" stroke-dasharray="12 7" marker-end="url(#s)"/>')

# Ways.
line(ENTRY, "#c9a06a", 5 * S)
for x, y, size, _ in bay.STONES: blob(x, y, size, "#a34a3e", "#6e2c25", 7)  # The gap he comes out of.
line(ENTRY, "#5fc24a", 4, "", 'marker-end="url(#g)"')
line(RIVAL, "#7b2fbe", 5, "14 7", 'marker-end="url(#r)"')
line(TO_BOSS, "#fff3c4", 5, "", 'marker-end="url(#w)"')
line([(60, 157), (46, 138), (40, 118), (40, 98), (60, 89)], "#fff3c4", 4, "", 'marker-end="url(#w)"')
for stops in bay.WATER.values(): line(stops, "#ff5fa2", 4, "2 10", 'marker-end="url(#s)" marker-start="url(#s)"')
add(f'<polyline points="{" ".join(pt(*p) for p in SWING)}" fill="none" stroke="#ff2f86" stroke-width="3" stroke-dasharray="7 5"/>')
line(DASH, "#7a5200", 6, "1 13"); line(DASH, "#ffe14a", 4, "1 13")
line(COD, "#0b2e44", 7, "16 9"); line(COD, "#7de3d8", 5, "16 9", 'marker-end="url(#s)"')
line(ROOFS, "#fff", 4, "4 7")
for x, y, _ in bay.LIGHTS: dot(x, y, 6, "#ff2f86")

dot(*START, 14, "#5fc24a", "#fff", 4)
# The grid, under the place names: the name of each square in its corner.
for k in range(1, 12): add(f'<line x1="{(WEST + k * bay.GRID) * S:.1f}" y1="0" x2="{(WEST + k * bay.GRID) * S:.1f}" y2="{H}" stroke="#fff" stroke-width="1.6" opacity=".6"/>')
for k in range(1, 10): add(f'<line x1="{WEST * S}" y1="{k * bay.GRID * S:.1f}" x2="{EAST * S}" y2="{k * bay.GRID * S:.1f}" stroke="#fff" stroke-width="1.6" opacity=".6"/>')
for i in range(12):
    for j in range(10):
        x, y = (WEST + i * bay.GRID) * S, j * bay.GRID * S
        name = bay.square(WEST + (i + .5) * bay.GRID, (j + .5) * bay.GRID)
        add(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{34 if len(name) < 3 else 44}" height="23" rx="4" fill="#16232e" opacity=".78"/><text x="{x + 7:.1f}" y="{y + 19.5:.1f}" font-size="18" font-weight="800" fill="#fff">{name}</text>')
label(-58, 272, "START:|a gap in the rocks", 19)
label(66, 14, "ICEBERG", 21); label(170, 10, "LIGHTHOUSE", 21); label(141, 68, "SEA ARCH", 16); label(26, 62, "WHARF", 21); label(276, 12, "BOSS ROOM", 24, "#9c1f14"); label(283, 104, "BROKEN|CONSTRUCTION ZONE", 18)
label(-52, 95, "FARMS", 18); label(3, 146, "HARBOUR|ROW", 16); label(45, 178, "THE HUDDLE", 16); label(131, 187, "FLAKE|FAMILIES", 14); label(112, 226, "SQUARE", 15); label(28, 250, "CHURCH AND|SCHOOL YARD", 15)
label(135, 258, "UPPER TOWN", 17); label(236, 168, "GARDENS", 16); label(262, 222, "PARTY GREEN", 15); label(272, 316, "SAWMILL", 15); label(200, 113, "BOARDED-UP|ROW", 15); label(212, 22, "broken|bridge", 15); label(150, 298, "WOODED HILL", 18); label(-40, 30, "OPEN SEA", 20)
label(60, 106, "planned: salt water|burns, he leaps out", 14, "#0f4166")
for n, x, y, _, level in GOALS:
    if x is not None: badge(x, y, n, level)
add(f'<line x1="{(EAST - 58) * S}" y1="{H - 20}" x2="{(EAST - 8) * S}" y2="{H - 20}" stroke="#fff" stroke-width="5"/>'); label(EAST - 33, SOUTH - 9, "50 m, 5 s running", 15)
add("</g></g>")

# The key.
X, y = WIDE * S + 22, 42
add(f'<rect x="{WIDE * S}" width="{SIDE}" height="{H}" fill="#fbf7ec"/>')
def key(text, size=16, weight=400, gap=6, dx=0):
    global y
    for part in text.split("|"):
        add(f'<text x="{X + dx}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="#20303a">{part}</text>'); y += size * 1.25
    y += gap
way = metres(ENTRY) + metres(STREET) + metres(TO_BOSS)
key("The bay, as built in greybox", 27, 800, 2); key(f"Land {WIDE} m wide, about 270 m deep.", 16, 400, 2); key(f"Start to boss by the street: {way:.0f} m, about {way / 10:.0f} s.", 16, 400, 8)
key("Squares: a letter from the left, a number from|the top. One is 34 m, about 3.5 s running.", 16, 700, 14)
key("Ways", 20, 700, 6)
for color, dash, text in (("#5fc24a", "", "The way in"), ("#7b2fbe", "14 7", "The ant, round the beach"), ("#ffe14a", "1 13", f"Coin dash: {metres(DASH):.0f} m, round the level"), ("#fff3c4", "", "On land"), ("#ff5fa2", "2 10", "Over the water"), ("#7de3d8", "16 9", f"The big one drags him: {metres(COD):.0f} m"), ("#fff", "4 7", "The gull, over the roofs"), ("#ffb347", "12 7", "The sawmill run"), ("#ff2f86", "7 5", "Light the street: poles, and pink-edged|houses to kick off where a pole is missing")):
    add(f'<rect x="{X}" y="{y - 17:.1f}" width="50" height="22" rx="4" fill="#2f78a8"/><line x1="{X + 7}" y1="{y - 6:.1f}" x2="{X + 43}" y2="{y - 6:.1f}" stroke="{color}" stroke-width="5" stroke-dasharray="{dash}"/>'); key(text, 16, 400, 7, 62)
y += 8
key("Challenges, easy to hard (a guess)", 20, 700, 6)
for level, name in ((YOURS, "Built"),):
    key(name, 16, 700, 9)
    for n, gx, gy, text, own in GOALS:
        if own == level: badge(X + 15, y - 5, n, level, True); key(text + (f"  ({bay.square(gx, gy)})" if gx is not None else "  (everywhere)"), 16, 400, 11, 40)
y += 4; badge(X + 15, y - 5, 15, "#ff4a3a", True); key("The boss (K2), once Lights out is done:|the lobster stands in for now", 16, 700, 0, 40)
add("</svg>")
OUT.write_text("\n".join(out), encoding="utf-8", newline="\n")
print(f"coin dash {metres(DASH):.0f} m")
print(OUT, f"route {way:.0f} m", "key ends", round(y), "of", H)
