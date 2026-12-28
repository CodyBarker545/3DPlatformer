"""Draws the bay level from above, to scale, as Docs/Images/bay-plan.svg. The places are in bay_layout.py."""
import math
import random
from pathlib import Path

import bay_layout as bay

OUT = Path(__file__).resolve().parents[1] / "Docs/Images/bay-plan.svg"
S, SIDE = 4.4, 430  # Pixels a metre, and the room for the key.
WIDE = bay.EAST - bay.WEST
random.seed(4)
out = []


def add(text): out.append(text)
def pt(x, y): return f"{x * S:.1f},{y * S:.1f}"


def smooth(points, closed=False):
    """A soft line through the points."""
    n = len(points)
    get = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    path = f"M{pt(*points[0])}"
    for i in range(n if closed else n - 1):
        a, b, c, d = get(i - 1), get(i), get(i + 1), get(i + 2)
        path += f" C{pt(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)} {pt(c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6)} {pt(*c)}"
    return path


def land(line, fill, edge, width=3):
    add(f'<path d="{smooth(line)} L{pt(262, 300)} L{pt(-62, 300)} Z" fill="{fill}" stroke="{edge}" stroke-width="{width}"/>')


def blob(x, y, r, fill, edge, n=9, squash=1.0):
    ring = [(x + r * random.uniform(.8, 1.15) * math.cos(k * math.tau / n), y + r * squash * random.uniform(.8, 1.15) * math.sin(k * math.tau / n)) for k in range(n)]
    add(f'<path d="{smooth(ring, True)} Z" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>')


def box(x, y, w, h, turn, fill, edge="#3b2a26", roof=True):
    ridge = f'<line x1="{-w * S / 2:.1f}" y1="0" x2="{w * S / 2:.1f}" y2="0" stroke="{edge}" stroke-width="1.5"/>' if roof else ""
    add(f'<g transform="translate({pt(x, y)}) rotate({turn})"><rect x="{-w * S / 2:.1f}" y="{-h * S / 2:.1f}" width="{w * S:.1f}" height="{h * S:.1f}" rx="2" fill="{fill}" stroke="{edge}" stroke-width="2"/>{ridge}</g>')


def boat(x, y, length, turn, fill):
    a, b = length * S / 2, length * S / 5
    add(f'<g transform="translate({pt(x, y)}) rotate({turn})"><path d="M{-a:.1f},{-b * .7:.1f} Q0,{-b * 1.4:.1f} {a:.1f},0 Q0,{b * 1.4:.1f} {-a:.1f},{b * .7:.1f} Z" fill="{fill}" stroke="#2b2b33" stroke-width="2"/>'
        f'<rect x="{-a * .6:.1f}" y="{-b * .45:.1f}" width="{a * .6:.1f}" height="{b * .9:.1f}" fill="#f3ead2" stroke="#2b2b33" stroke-width="1.5"/></g>')


def route(points, color, dash="", width=5):
    add(f'<path d="{smooth(points)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" stroke-linecap="round" marker-end="url(#{"w" if color == WALK else "s"})" marker-start="url(#{"w" if color == WALK else "s"})" opacity=".95"/>')


def label(x, y, text, size=19, color="#16232e", anchor="middle", weight=700):
    for k, line in enumerate(text.split("|")):
        add(f'<text x="{x * S:.1f}" y="{y * S + k * size * 1.12:.1f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}" stroke="#ffffff" stroke-width="4.5" stroke-linejoin="round" paint-order="stroke">{line}</text>')


def badge(x, y, number, px=False):
    cx, cy = (x, y) if px else (x * S, y * S)
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="16" fill="#ffcf3a" stroke="#4a3200" stroke-width="2.5"/><text x="{cx:.1f}" y="{cy + 7:.1f}" font-size="20" font-weight="800" text-anchor="middle" fill="#3a2700">{number}</text>')


WALK, SEA = "#fff3c4", "#ff5fa2"
W, H = int(WIDE * S + SIDE), int(bay.SOUTH * S)
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif">')
add('<defs>' + "".join(f'<marker id="{i}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="{c}"/></marker>' for i, c in (("w", WALK), ("s", SEA)))
    + f'<clipPath id="map"><rect width="{WIDE * S}" height="{H}"/></clipPath></defs><g clip-path="url(#map)"><g transform="translate({-bay.WEST * S:.1f} 0)">')
add(f'<rect x="{bay.WEST * S}" width="{WIDE * S}" height="{H}" fill="#2f78a8"/>')

# Land, from the shore up. The coast runs left to right round the U.
add(f'<path d="{smooth([(x, y - 5) for x, y in bay.COAST])} L{pt(262, 300)} L{pt(-62, 300)} Z" fill="#4c97ba"/>')
land(bay.COAST, "#d9a392", "#a86a5c")       # Pebble beach, pink like the real one.
land(bay.CLIFF, "#7fa552", "#8d3f35", 9)    # Grass above red rock.
land(bay.UPPER, "#93b862", "#8d3f35", 6)  # The upper town.
land(bay.HILL, "#5f8a47", "#8d3f35", 7)     # The back hill.
edge = bay.curve(bay.BACK)
for _ in range(90):
    x = random.uniform(bay.WEST, bay.EAST)
    y = min(edge, key=lambda p: abs(p[0] - x))[1] + random.uniform(2, 14)
    add(f'<path d="M{pt(x, y - 2.2)} L{pt(x + 1.5, y + 1.3)} L{pt(x - 1.5, y + 1.3)} Z" fill="#2f5b3b"/>')
for points in bay.LANES.values(): add(f'<path d="{smooth(points)}" fill="none" stroke="#c9a06a" stroke-width="{4 * S}"/>')
add(f'<circle cx="{bay.SQUARE[0] * S}" cy="{bay.SQUARE[1] * S}" r="{bay.SQUARE[2] * S}" fill="#d9c3a0" stroke="#a68457" stroke-width="2"/>')
add(f'<ellipse cx="{bay.FIELD[0] * S}" cy="{bay.FIELD[1] * S}" rx="{bay.FIELD[2] * S}" ry="{bay.FIELD[3] * S}" fill="#dcbc55"/>')

# The lighthouse island, and the sea arch that reaches it.
blob(*bay.ISLAND, bay.ISLAND_SHORE, "#a34a3e", "#6e2c25", 11); blob(*bay.ISLAND, bay.ISLAND_TOP, "#7fa552", "#6e2c25", 9)
add(f'<path d="{smooth([(166, 76), (163, 64), (167, 50)])}" fill="none" stroke="#6e2c25" stroke-width="50"/><path d="{smooth([(166, 78), (163, 64), (167, 47)])}" fill="none" stroke="#a34a3e" stroke-width="43"/><path d="{smooth([(166, 80), (163, 64), (167, 44)])}" fill="none" stroke="#7fa552" stroke-width="20"/>')
for r, c in ((6.5, "#ffffff"), (4.4, "#d8412f"), (2.4, "#ffe58a")): add(f'<circle cx="{bay.TOWER[0] * S}" cy="{bay.TOWER[1] * S}" r="{r * S:.1f}" fill="{c}" stroke="#333" stroke-width="2"/>')

# The iceberg.
blob(100, 32, 20, "#bfe6f5", "#6fb2d0", 11, .8); blob(98, 30, 12, "#e6f7fd", "#9fd3e8", 8, .8); blob(95, 28, 5, "#ffffff", "#9fd3e8", 7)

# The wharf: out from the shore, then a turn along the bay.
COLOR = {"Red": "#c23b2e", "DarkRed": "#9c2f28", "Teal": "#2f9a94", "Blue": "#2f6fb0", "White": "#f1efe6", "Yellow": "#e8b93a", "Grey": "#8f8b80", "Plum": "#7b4a8c", "Orange": "#d9772f"}
for item in bay.WHARF: box(*item, "#a98258", roof=False)
for *item, color in bay.STAGES: box(*item, COLOR[color])

# Things to jump on in the water.
for x, y, r in bay.ROCKS: blob(x, y, r, "#a34a3e", "#6e2c25", 7)
for x, y, r in bay.ICE: blob(x, y, r, "#e6f7fd", "#8cc7de", 6)
for *item, color in bay.BOATS: boat(*item, COLOR[color])
for x, y in bay.FLOATS: add(f'<circle cx="{x * S}" cy="{y * S}" r="8" fill="#ff8a3c" stroke="#7a3300" stroke-width="2"/>')

# The village: two rows round the bay, church on the hill, stores at the shore.
for x, y, wide, deep, high in bay.KNOLLS: add(f'<ellipse cx="{x * S}" cy="{y * S}" rx="{wide * S}" ry="{deep * S}" fill="#93b862" stroke="#8d3f35" stroke-width="4"/>')
for *item, color, high in bay.HOUSES.values(): box(*item, COLOR[color])
for x, y, _ in bay.LIGHTS: add(f'<circle cx="{x * S}" cy="{y * S}" r="5" fill="#ff5fa2" stroke="#fff" stroke-width="1.5"/>')
box(*bay.FLAKE, "#cfc7b4", roof=False)
for name, a, _, b, _ in bay.RAMPS: add(f'<path d="M{pt(*a)} L{pt(*b)}" stroke="#c9a06a" stroke-width="{4 * S}"/>')

# Routes.
route([(97, 160), (70, 155), (50, 142), (39, 120), (40, 98), (60, 89)], WALK)
route([(103, 160), (132, 154), (152, 137), (158, 115), (155, 93), (164, 74), (166, 50)], WALK)
for name, stops in bay.WATER.items():
    route(stops, SEA, "2 11")

add(f'<circle cx="{bay.START[0] * S}" cy="{bay.START[1] * S}" r="13" fill="#5fc24a" stroke="#fff" stroke-width="4"/>')
label(91, 160.5, "START", 20)
label(100, 11, "ICEBERG", 24); label(176, 10, "LIGHTHOUSE", 24); label(142, 69, "SEA ARCH", 21); label(30, 63, "WHARF", 24)
label(66, 143, "BEACH", 22, "#6b2f25"); label(8, 219, "CHURCH", 17); label(50, 130, "BIG RED|STORE", 16); label(103, 188, "SQUARE", 17); label(56, 233, "SCHOOL", 17); label(160, 205, "UPPER TOWN", 20); label(-22, 88, "FARMS", 18); label(214, 122, "GARDENS", 18); label(130, 262, "HILL", 20)
label(186, 119, "OLD|SHEDS", 17); label(189, 92, "YELLOW|SHACK", 17); label(76, 113, "BOATS AND|FLOATS", 17); label(151, 152, "OLD FLAKE", 16); label(126, 88, "ROCKS", 17); label(22, 20, "OPEN SEA", 20)
for n, x, y, _ in bay.GOALS:
    if x is not None: badge(x, y, n)
add(f'<line x1="{(bay.WEST + 5) * S}" y1="{H - 20}" x2="{(bay.WEST + 55) * S}" y2="{H - 20}" stroke="#fff" stroke-width="5"/>'); label(bay.WEST + 30, bay.SOUTH - 7, "50 m, 5 s running", 16)
add("</g></g>")

# The key.
X, y = WIDE * S + 24, 46
add(f'<rect x="{WIDE * S}" width="{SIDE}" height="{H}" fill="#fbf7ec"/>')
def key(text, size=18, weight=400, gap=8, dx=0):
    global y
    for line in text.split("|"):
        add(f'<text x="{X + dx}" y="{y}" font-size="{size}" font-weight="{weight}" fill="#20303a">{line}</text>'); y += size * 1.25
    y += gap
key("The bay, seen from above", 29, 800, 4); key("Bay 200 m across, land 284 x 210 m.", 18, 400, 20)
key("Ways round", 22, 700, 6)
for color, dash, text in ((WALK, "", "On land: easy, round the U"), (SEA, "2 11", "Over the water: boats, rocks,|floats and ice. Harder, faster")):
    add(f'<rect x="{X}" y="{y - 20}" width="62" height="26" rx="5" fill="#2f78a8"/><line x1="{X + 9}" y1="{y - 7}" x2="{X + 53}" y2="{y - 7}" stroke="{color}" stroke-width="6" stroke-dasharray="{dash}" stroke-linecap="round"/>'); key(text, 18, 400, 8, 76)
add(f'<circle cx="{X + 31}" cy="{y - 6}" r="6" fill="#ff5fa2" stroke="#7a2a4a"/>'); key("Light poles to swing along,|over the main street", 18, 400, 20, 76)
key("Squeezebox ideas, to pick from", 21, 700, 12)
for n, _, _, text in bay.GOALS:
    badge(X + 17, y - 6, n, True); key(text, 18, 400, 11, 46)
y += 8; key("Heights", 22, 700, 6)
for color, text in (("#d9a392", "Beach, 0 m"), ("#7fa552", "Lower town, 7 to 9 m"), ("#93b862", "Upper town, 12 m"), ("#5f8a47", "Hill, 20 m and up"), ("#bfe6f5", "Iceberg, 29 m"), ("#d8412f", "Lighthouse, 48 m")):
    add(f'<rect x="{X}" y="{y - 17}" width="28" height="20" rx="4" fill="{color}" stroke="#55443c"/>'); key(text, 18, 400, 8, 46)
add("</svg>")
OUT.write_text("\n".join(out), encoding="utf-8", newline="\n")
print(OUT)
