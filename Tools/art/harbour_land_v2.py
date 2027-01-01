"""Harbour land study, second version. Shape first: every surface comes from the numbers in this file.

Step 1 of 3, system Python:   python Tools/art/harbour_land_v2.py [res=0.19]
Step 2, headless Blender:     Tools/art/harbour_land_v2_blender.py (layers, light meshes, .blend, GLB, review renders)
Step 3, headless Godot:       Tools/art/harbour_land_v2_bake.gd (solid shapes and the scene's resources)

x is east, y is north (inland), z is up, the sea is 0. In Godot that is (x, z, -y).
Codex's harbour outline, road and six house pads are kept from harbour_form.py. The cliffs are new: separate rocks cut from
one tilted stack of beds, so that the layers of neighbouring rocks belong together.
"""
import sys, json, os
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WORK = Path("F:/PlatformerScratch/harbour")
SEED = 71
SHAPED = os.environ.get('HARBOUR_GROUND', '') != 'dunes'   # The benches of harbour_ground.py. HARBOUR_GROUND=dunes builds the first study's smooth ground.
X0, X1, Y0, Y1 = -84, 84, -24, 120     # The land, in metres.
CHUNK, CELL = 24, .5                   # A ground tile and its finest squares.
DIP = np.array([.27, -.06])            # How far the beds rise to the west and to the north, per metre.
CORNER = (-41, -3, 32, 76)             # The finished corner: x from, to, y from, to.

# ------------------------------------------------------------ small tools

def ramp(v):
    u = np.clip(v, 0, 1); return u*u*(3-2*u)
def hill(x, y, w, d): return np.exp(-(x/w)**2-(y/d)**2)
def mix(a, b, w): return a+(b-a)*w
def smax(a, b, k):                      # A rounded "the larger one": edges come out worn, about k wide.
    h = np.maximum(k-np.abs(a-b), 0)/k
    return np.maximum(a, b)+h*h*k*.25
def rnd(*p):                            # Whole-number hash, 0 to 1.
    n = np.uint32(SEED*977)
    with np.errstate(over='ignore'):
        for k, v in enumerate(p):
            n = (n ^ (np.asarray(v).astype(np.int64) & 0xffffffff).astype(np.uint32))*np.uint32(2654435761)
            n = n ^ (n >> np.uint32(15))
        n = n*np.uint32(2246822519); n = n ^ (n >> np.uint32(13))
    return (n & np.uint32(0xffffff)).astype(np.float64)/0xffffff
def noise(x, y, s=0):                   # Smooth, -1 to 1.
    i, j = np.floor(x), np.floor(y); f, g = x-i, y-j
    f, g = f*f*(3-2*f), g*g*(3-2*g)
    return 2*mix(mix(rnd(i, j, s), rnd(i+1, j, s), f), mix(rnd(i, j+1, s), rnd(i+1, j+1, s), f), g)-1
def fbm(x, y, s=0, n=3): return sum(noise(x*2**k, y*2**k, s+k)*.5**k for k in range(n))/1.75
def facets(x, y, z, s=0):               # Joined flat planes, as if cut with a chisel. -1 to 1.
    i, j, k = np.floor(x), np.floor(y), np.floor(z)
    f = np.stack([x-i, y-j, z-k]); order = np.argsort(-f, axis=0); f = np.take_along_axis(f, order, 0)
    at = np.stack([i, j, k]); v = rnd(*at, s)*(1-f[0])
    for a in range(3):
        at = at+(order[a] == np.arange(3).reshape(3, *[1]*x.ndim))
        v = v+rnd(*at, s)*(f[a]-(f[a+1] if a < 2 else 0))
    return 2*v-1

# ------------------------------------------------------------ the layout kept from Codex

def first_road(y): return -13+4.6*np.sin((y-10)*.125)+.11*(y-15)
def road(y): return first_road(y)-(1.7*np.exp(-((y-17)/6.)**2) if SHAPED else 0)   # It now keeps clear of the blue house.
def shore(x): return 1.5+4*np.cos(.068*x)+1.4*np.sin(.22*x)-15*hill(x+42, 0, 13, 1)-12*hill(x-43, 0, 15, 1)
PADS = [('RedLong', -1, 44, 10, 8, 8), ('Red', -31, 5, 4, 5, 5), ('Blue', -3, 13, 4, 5.0, 5.3),
        ('Orange', 11, 15, 4.7, 6.5, 5.5), ('TealLong', -31, 28, 8.3, 8, 9), ('YellowSmall', 35, 30, 8, 7.5, 5.5)]

# Cliff lines, west to east, and where the hill behind them runs out.
WEST = [(-73, 64), (-69, 54), (-61, 49), (-53, 48.5), (-45, 48), (-41, 53), (-36, 55), (-32, 59), (-25, 61), (-20, 63), (-15, 65), (-12, 69), (-10, 76), (-9, 86)]
WEST_BACK = [(-9, 86), (-7, 112), (-76, 112), (-73, 64)]
EAST = [(13, 79), (12.8, 66), (13.5, 57), (15.5, 50), (22, 48.3), (31, 48), (39, 49.5), (46, 52.5), (52, 57)]
EAST_BACK = [(52, 57), (68, 64), (66, 112), (15, 112), (13, 79)]
def west_top(x, y): return np.interp(x, [-78, -70, -64, -57, -46, -41, -36, -19, -14, -8], [20, 27, 34.5, 37.4, 34.6, 32.4, 31.9, 28.35, 26, 22.5])-.04*(y-56)
def east_top(x, y): return np.interp(x, [8, 14, 17, 33, 42, 54, 66], [27, 31.5, 32.5, 28.6, 23, 15.5, 11])-.05*(y-54)

def from_line(x, y, line):              # Distance to a bent line.
    best = np.full(np.broadcast(x, y).shape, 1e9)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx-ax, by-ay
        t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy), 0, 1)
        best = np.minimum(best, np.hypot(x-ax-t*dx, y-ay-t*dy))
    return best
def within(x, y, ring):
    hit = np.zeros(np.broadcast(x, y).shape, bool)
    for (ax, ay), (bx, by) in zip(ring, ring[1:]+ring[:1]):
        if ay != by: hit ^= ((ay > y) != (by > y)) & (x < (bx-ax)*(y-ay)/(by-ay)+ax)
    return hit
def from_pad(x, y, pad):
    _, a, b, h, w, l = pad
    return np.hypot(np.maximum(np.abs(x-a)-w, 0), np.maximum(np.abs(y-b)-l, 0))

def open_ground(x, y):                  # The run of the land without its cliffs.
    d = y-shore(x); lane = np.abs(x-first_road(y))
    z = 3.5+6.8*ramp((y-9)/35)+2.8*ramp((y-46)/21)
    z = z+(2.4*hill(x+24, y-41, 11, 12)+3.6*hill(x-23, y-36, 13, 13)+2.9*hill(x-36, y-14, 12, 11)+1.6*hill(x+35, y-14, 11, 7)-1.35*hill(x-9, y-28, 9, 7))*ramp((lane-2)/6)
    rough = ramp((lane-2.3)/4.5)
    z = z+rough*(.34*np.sin(.32*x+.12*y)+.24*np.cos(.43*y-.07*x)+.2*fbm(x*.11, y*.11, 3)+.11*noise(x*.34, y*.34, 9))
    # Raised grassy shoulders beside the road, broken here and there.
    z = z+.24*np.exp(-((lane-3.3)/1.0)**2)*ramp(.55+.9*noise(y*.16, np.sign(x-first_road(y)), 5))*ramp((y-6)/6)
    # Low steps where harder beds lie under the turf. They follow the tilt of the cliffs and come and go.
    bed = (z+.16*x+1.6*fbm(x*.045, y*.045, 21))/4.2
    step = (np.floor(bed)+ramp((bed-np.floor(bed)-.5)/.5+.5)-bed)*4.2
    z = z+.5*step*ramp((lane-5)/6)*ramp((fbm(x*.04, y*.04, 31)+.15)/.4)*ramp((y-shore(x)-6)/8)
    z = mix(-1.9+.17*d+.25*np.sin(x*.42), z, ramp((d+7)/12))
    edge = np.minimum(np.minimum(x+83, 83-x)+5*noise(y*.07, 0, 41)+2*noise(y*.2, 0, 43), 117-y+5*noise(x*.07, 0, 42))
    return mix(np.minimum(z, -3), z, np.clip(edge/25, 0, 1)**.75)

def carve_water(z, x, y):               # Rain finds its way down; where a lot of it meets, a shallow channel is worn.
    c = 2; h = z[::c, ::c]+.25*fbm(x[::c, ::c]*.2, y[::c, ::c]*.2, 51); ny, nx = h.shape; flow = np.ones(h.size); f = h.ravel()
    near = [(dy, dx, np.hypot(dy, dx)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    for k in np.argsort(-f):
        i, j = divmod(k, nx); best, to = 0, -1
        for dy, dx, l in near:
            if 0 <= i+dy < ny and 0 <= j+dx < nx:
                s = (f[k]-f[(i+dy)*nx+j+dx])/l
                if s > best: best, to = s, (i+dy)*nx+j+dx
        if to >= 0: flow[to] += flow[k]
    from scipy import ndimage as nd
    wet = np.clip((np.log(flow.reshape(ny, nx))-3.6)/2.6, 0, 1)
    wet = nd.gaussian_filter(nd.zoom(wet, (z.shape[0]/ny, z.shape[1]/nx), order=1, grid_mode=True, mode='nearest'), 1.6)
    return np.clip(wet*1.6, 0, 1)

_land = None
def make_land():
    """Heights on the finest grid, with masks. Everything else asks land() for a height."""
    global _land
    xs, ys = np.arange(X0, X1+CELL/2, CELL), np.arange(Y0, Y1+CELL/2, CELL)
    x, y = np.meshgrid(xs, ys)
    z = open_ground(x, y); lane = np.abs(x-first_road(y))
    wet = carve_water(z, x, y)
    for pad in PADS: wet = wet*ramp((from_pad(x, y, pad)-1)/3)
    wet = wet*ramp((lane-3)/2)*ramp((z-.3)/1.2)
    z = z-.34*wet
    for line, back, top, wide in [(WEST, WEST_BACK, west_top, 38), (EAST, EAST_BACK, east_top, 34)]:
        inside = within(x, y, line+back[1:-1])
        wave = 3.5*fbm(x*.07, y*.07, 71); up = 0                          # Inland it runs down in broad uneven shoulders.
        for edge, far in ((back[:2], 13), (back[1:3], wide), (back[2:], 19)):
            up = up+np.exp(-9*np.clip((from_line(x, y, edge)+wave*ramp(from_line(x, y, edge)/8))/far, 0, 1.3))
        up = np.clip(-np.log(up)/9, 0, 1); up = np.minimum(up*(2-up)**.6, ramp((from_line(x, y, line)-.4)/2.6))*inside
        z = mix(z, np.maximum(top(x, y)+.45*fbm(x*.13, y*.13, 61), z), up)
    for reach in (6.5, 1.4):                                            # The second round wins back a pad that its neighbour tilted.
        for pad in PADS: z = mix(z, pad[3], (1-ramp(from_pad(x, y, pad)/reach))*(1-.9*ramp((3.2-lane)/1.8)))
    for a, b, h, r in FLATS: z = mix(z, h, 1-ramp((np.hypot(x-a, y-b)-r)/3))
    _land = (xs, ys, z, wet)
    return _land
def use_land(z):
    global _land
    _land = (None, None, z, None)
def land(x, y):
    z = _land[2]
    cell = (X1-X0)/(z.shape[1]-1)
    u, v = np.clip((np.asarray(x)-X0)/cell, 0, z.shape[1]-1.001), np.clip((np.asarray(y)-Y0)/cell, 0, z.shape[0]-1.001)
    i, j = u.astype(int), v.astype(int); f, g = u-i, v-j
    a, b, c, d = z[j, i], z[j, i+1], z[j+1, i], z[j+1, i+1]   # The same two triangles as the mesh: cut from (0,0) to (1,1).
    return np.where(f > g, a+(b-a)*f+(d-b)*g, a+(d-c)*f+(c-a)*g)

# ------------------------------------------------------------ rocks

_r = np.random.default_rng(SEED)
BEDS = [-30.]; HARD = []                # Thick hard beds with thin soft ones between them.
while BEDS[-1] < 70:
    HARD.append(True); BEDS.append(BEDS[-1]+_r.choice([.9, 1.3, 2., 3.2, 5.2], p=[.2, .25, .2, .2, .15])*_r.uniform(.85, 1.2))
    if _r.random() < .6: HARD.append(False); BEDS.append(BEDS[-1]+_r.uniform(.3, .6))
BEDS = np.array(BEDS); HARD = np.array(HARD)
OUT = np.where(HARD, _r.uniform(-.75, .95, len(HARD)), -1.15)   # How far each bed stands out, the same in every rock: shelves run on from one to the next.
def bedding(x, y, z): return z+DIP[0]*x+DIP[1]*y+.55*np.sin(x*.06+y*.05)+.16*np.sin(x*.19-y*.13)

# One rock: middle, half width, half depth, turn in degrees, foot and top at the middle.
# The top follows the beds unless it is level, which only ledges to stand on are.
def rock(x, y, w, d, turn, foot, top, level=False, kind='big', cap=False, rough=1., lean=.09, name=None):
    return dict(x=x, y=y, w=w, d=d, turn=turn, foot=foot, top=top, level=level, kind=kind, cap=cap, rough=rough, lean=lean, name=name)

START = 11.1                            # Ground at the foot of the climb.
FLATS = [(-19.5, 46.3, START, 2.4)]
LEDGES = [                              # The way up, in order. He jumps 2.1 m and pulls himself up to 3.7 m.
    rock(-20.6, 50.2, 3.0, 2.3,   9,  7, 12.5, True, 'ledge', True, name='Ledge1'),
    rock(-26.2, 49.3, 3.1, 2.5, -12,  7, 13.9, True, 'ledge', True, name='Ledge2'),
    rock(-32.1, 48.2, 3.6, 2.9,   8,  7, 15.4, True, 'ledge', True, name='Ledge3'),
    rock(-32.6, 52.7, 3.3, 2.5,  -8,  9, 18.2, True, 'ledge', True, name='Ledge4'),
    rock(-26.9, 53.8, 3.1, 2.5,  13,  9, 19.7, True, 'ledge', True, name='Ledge5'),
    rock(-21.0, 55.1, 3.4, 2.5,  -9,  9, 21.2, True, 'ledge', True, name='Ledge6'),
    rock(-20.6, 59.3, 3.2, 2.4,  10, 11, 24.0, True, 'ledge', True, name='Ledge7'),
    rock(-15.2, 61.0, 3.0, 2.6, -18, 11, 25.5, True, 'ledge', True, name='Ledge8'),
    rock(-18.6, 64.9, 3.6, 2.9,   4, 14, 28.3, True, 'ledge', True, name='Crown')]
MASSES = [
    # West headland, the sheer part.
    rock(-69.5, 60, 6.5, 7.5,  55,  0, 27.5), rock(-62.5, 54.5, 7, 7,  14,  3, 34.5), rock(-53.5, 53.5, 6.8, 7, -7,  4, 38.2, cap=True),
    rock(-45.8, 53, 5.2, 6.5,  9,  5, 35), rock(-58, 47.8, 4.6, 3.4,  18,  3, 22.5), rock(-49.3, 47, 3.8, 3.3, -14,  4, 18),
    rock(-66, 48.8, 3.6, 3.2, -24,  0, 14), rock(-42.6, 48.3, 3.1, 3.2,  24,  5, 25.5),
    # West headland, the stepped end beside the road.
    rock(-37.6, 53.2, 4.6, 5.6, -9,  6, 32.4), rock(-37.2, 47.4, 2.7, 2.5,  16,  6, 19.6),
    rock(-31.2, 59.2, 4.8, 4.2,   7,  8, 31.2), rock(-25, 61.2, 4.4, 4.2, -12,  8, 29.6, cap=True),
    rock(-14.2, 66.8, 3.4, 4.4, -32,  8, 26.4), rock(-11.9, 73.5, 3.4, 4.8, -14,  8, 23.5), rock(-10.6, 82, 3.3, 5,  -6,  7, 20), rock(-15.8, 57.2, 2.6, 2.6,  28,  7, 17.5),
    # East headland. Its broken west side looks over the road; its back falls away with the beds.
    rock(17.2, 55.5, 5.4, 7,   9,  6, 33.6), rock(25.2, 53.2, 5.3, 6.2, -8,  6, 31.6, cap=True), rock(33.6, 53, 5.4, 6,  10,  6, 28.4),
    rock(41.8, 54.5, 5, 5.8, -12,  5, 23), rock(49.8, 58, 4.8, 5.4,  14,  4, 16.8), rock(16.4, 67.5, 4.6, 6.4,  -4,  6, 31.8),
    rock(16.4, 78.5, 4.4, 6,   8,  6, 25.5), rock(20.8, 47, 3.7, 3.2,  22,  5, 20), rock(29.2, 46.7, 4.2, 3.1, -11,  5, 16.4),
    rock(11.6, 52, 3, 3.8,  38,  6, 21), rock(38, 47.6, 3.2, 2.7,   8,  4, 15), rock(11.4, 61.6, 2.8, 3.4,  -9,  6, 17.6)]
# Shared smaller rocks, each made once and used many times.
KIT = [rock(0, 0, 2.3, 1.35, 0, -1.2, .75, kind='kit', name='Slab1'), rock(0, 0, 1.9, 1.5, 20, -1.2, .6, kind='kit', name='Slab2'),
       rock(0, 0, 1.5, 1.2, 0, -1.3, 1.25, kind='kit', name='Block1'), rock(0, 0, 1.25, 1.35, 30, -1.3, 1.5, kind='kit', name='Block2'),
       rock(0, 0, 1.0, .75, 10, -.8, .6, kind='kit', name='Wedge1'), rock(0, 0, .85, .9, 0, -.8, .75, kind='kit', name='Wedge2')]

class Solid:
    """A rock as a distance field: a few flat sides, moved in and out from bed to bed, broken by deep joints."""
    def __init__(s, spec, index):
        s.__dict__.update(spec); s.index = index; r = np.random.default_rng(SEED*1000+index)
        s.small = s.kind == 'kit'; s.ledge = s.kind == 'ledge'; s.low = s.kind == 'low'
        t = np.radians(s.turn); n = 4; base = np.array([0, .5, 1, 1.5])*np.pi
        s.side = [(np.cos(a+t+j), np.sin(a+t+j), s.w if k % 2 == 0 else s.d) for k, (a, j) in enumerate(zip(base, r.uniform(-.13, .13, 4)))]
        for k in range(4):              # Cut corners, each at its own angle.
            if r.random() < (.9 if not s.ledge else .75):
                a = base[k]+r.uniform(.5, 1.07); far = s.w*abs(np.cos(a))+s.d*abs(np.sin(a))
                s.side.append((np.cos(a+t), np.sin(a+t), far*r.uniform(.72, .9)))
        unit = min(s.w, s.d); s.unit = unit; high = bedding(s.x, s.y, s.top)
        s.high = high+(r.uniform(0, 40) if s.small else 0); s.shift = s.high-high
        m = len(s.side); s.batter = r.uniform(.3, 1.3, m)*(s.lean if not s.ledge else .12)
        reach = .17*unit if not s.small else .2*unit
        s.jut = (OUT[None, :]+np.where(HARD[None, :], r.normal(0, .42, (m, len(HARD))), 0))*reach
        s.jut = np.clip(s.jut, -.34*unit, .2*unit)
        # The highest beds are broken back on some sides, so that the outline steps.
        k = np.searchsorted(BEDS, s.high)-1
        if not s.ledge and not s.small:
            for lower in range(0, 3):
                for j in range(m):
                    if r.random() < .34-.08*lower: s.jut[j, k-lower:] -= r.uniform(.12, .5)*unit
        if s.low and s.level: s.jut = np.clip(s.jut*.5, -.12*unit, .06*unit); s.batter = s.batter*.5
        if s.ledge: s.jut = np.clip(s.jut*.6, -.16*unit, .02*unit)
        s.joint = []
        if not s.small:
            for _ in range(r.integers(1, 3) if not s.ledge and not s.low else r.integers(0, 2) if not (s.low and s.level) else 0):
                a = t+r.choice([0, np.pi/2])+r.uniform(-.35, .35); z = r.uniform(s.foot, s.top)
                s.joint.append((np.cos(a), np.sin(a), r.uniform(-.55, .55)*unit, r.uniform(.07, .17), r.uniform(-.22, .22), z, r.uniform(3, 9)))
        s.roof = s.top-(.16 if s.level and s.cap else 0)            # Turf lies on it up to the level he lands on.
        s.lo = np.array([s.x-1.5*max(s.w, s.d)-.8, s.y-1.5*max(s.w, s.d)-.8, s.foot-.4]); s.hi = np.array([s.x+1.5*max(s.w, s.d)+.8, s.y+1.5*max(s.w, s.d)+.8, s.top+.5+(0 if s.level else .24*1.2*s.w+.1*s.d)])

    def walls(s, x, y, z, b):
        k = np.clip(np.searchsorted(BEDS, b)-1, 0, len(HARD)-1); soft = .1 if s.small else .25
        t = ramp((b-BEDS[k])/soft); out = None
        for j, (nx, ny, far) in enumerate(s.side):
            jut = mix(s.jut[j][np.maximum(k-1, 0)], s.jut[j][k], t)
            d = nx*(x-s.x)+ny*(y-s.y)+s.batter[j]*(z-(s.foot+s.top)/2)-far-jut
            out = d if out is None else smax(out, d, .07 if s.low else .17 if not s.small else .12)
        return out
    def __call__(s, x, y, z):
        b = bedding(x, y, z)+s.shift; size = 1 if not s.small else .45
        d = s.walls(x, y, z, b)
        d = d+s.rough*size*((.34 if not s.ledge else .3)*facets(x/3.4/size, y/3.4/size, b/2.6/size, 1)+.09*facets(x/1.1/size, y/1.1/size, b/.9/size, 2))
        if s.low:                       # Small outcrops show the thin beds inside the thick ones.
            q = b/.47+.2*np.sin(x*.9+y*.7); i = np.floor(q); d = d-.13*(mix(rnd(i-1, 7), rnd(i, 7), ramp((q-i)/.22))-.45)
        for nx, ny, far, wide, tilt, mid, tall in s.joint:
            u = np.abs(nx*(x-s.x)+ny*(y-s.y)+tilt*(z-mid)-far+.12*np.sin(z*.9))
            d = smax(d, (wide*1.5*(1-np.abs(z-mid)/tall)-u)*1.0-.0, .2) if tall else d
        top = z-s.roof if s.level else (b-s.high+.14*size*facets(x/2.3/size, y/2.3/size, x*0, 3))
        d = smax(d, top, .06 if s.low else .16 if s.ledge else (.24 if not s.small else .14))
        d = smax(d, s.foot-z, .2)
        if not s.small:
            for box in CLEAR:
                if box.index != s.index: d = smax(d, -box(x, y, z, s), .3)
        return d

class Clear:
    """Head room over a ledge: whatever stands behind it is cut back."""
    def __init__(s, spec, index): s.__dict__.update(spec); s.index = index; s.c, s.s = np.cos(np.radians(s.turn)), np.sin(np.radians(s.turn))
    def __call__(s, x, y, z, other):
        u, v = (x-s.x)*s.c+(y-s.y)*s.s, -(x-s.x)*s.s+(y-s.y)*s.c
        low = s.top-.05                                                                 # Under the turf, never a lip above it.
        k = np.clip(np.searchsorted(BEDS, bedding(x, y, z))-1, 0, len(HARD)-1)          # The beds go on across the cut.
        side = smax(np.abs(u)-s.w-.2, np.abs(v)-s.d+.1, .2)+.28*OUT[k]+.3*facets(x/2.6, y/2.6, z/2.1, 8)
        return smax(side, np.maximum(low-z, z-low-4.6-.35*u+.8*facets(x/3, y/3, z*0, 9)), .3)
CLEAR = []
def low_list(): return json.loads((WORK/'low.json').read_text()) if SHAPED and (WORK/'low.json').exists() else []
SOLIDS = [Solid(spec, i) for i, spec in enumerate(LEDGES+MASSES)]+[Solid(spec, 100+i) for i, spec in enumerate(low_list())]
KITS = [Solid(spec, 500+i) for i, spec in enumerate(KIT)]
CLEAR = [Clear(spec, i) for i, spec in enumerate(LEDGES)]

class Turf:
    """A thick cap of turf lying on a rock and hanging over its edge."""
    def __init__(s, under): s.under = under; s.index = under.index; s.lo = under.lo-[.5, .5, 0]; s.hi = under.hi+[.5, .5, .4]; s.lo[2] = under.top-(1.9 if under.level else 1.9+.24*1.2*under.w)
    def __call__(s, x, y, z):
        u = s.under; b = bedding(x, y, z)+u.shift
        over = (z-u.top) if u.level else b-u.high
        flat = u.walls(x, y, np.where(u.level, u.top-.35, z), b*0+u.high-.3)   # The outline of the top bed, all the way down.
        bare = .55*ramp((noise(x*.33, y*.33, 77+u.index)+.1)/.5)*(1 if not u.level else .0)
        flat = flat+bare*1.7
        drop = .22+(.62*ramp(.5+.62*noise(x*.75, y*.75, 78)+.35*noise(x*2.1, y*2.1, 79)))*ramp((flat+.62)/.6)
        thick = np.where(u.level, 0, .17) if u.level else .17
        d = smax(flat-.17-.05*noise(x*2.3, y*2.3, 80), over-thick, .2)
        d = smax(d, -over-drop, .16)
        if not u.level:
            for box in CLEAR: d = smax(d, -box(x, y, z, s), .3)
        return d

def surface(f, lo, hi, res):            # Surface nets: one corner per mixed cell, joined in squares.
    n = np.ceil((hi-lo)/res).astype(int)+1
    ax = [lo[k]+np.arange(n[k])*res for k in range(3)]
    v = np.empty(n, np.float32)
    B = 8; far = B*res*.87+.9                # Blocks well inside or outside are not looked at closely.
    for a in range(0, n[0], B):
        mid = np.meshgrid([ax[0][a:a+B].mean()], [ax[1][b:b+B].mean() for b in range(0, n[1], B)], [ax[2][c:c+B].mean() for c in range(0, n[2], B)], indexing='ij')
        rough = f(*mid)[0]; full = np.repeat(np.repeat(rough, B, 0), B, 1)[:n[1], :n[2]]; v[a:a+B] = full
        near = np.abs(full) < far; j, k = np.nonzero(near)
        g = [np.broadcast_to(ax[0][a:a+B, None], (len(ax[0][a:a+B]), len(j))), np.broadcast_to(ax[1][j], (len(ax[0][a:a+B]), len(j))), np.broadcast_to(ax[2][k], (len(ax[0][a:a+B]), len(j)))]
        if len(j): v[a:a+B, j, k] = f(*g)
    v[[0, -1]] = np.maximum(v[[0, -1]], .01); v[:, [0, -1]] = np.maximum(v[:, [0, -1]], .01); v[:, :, [0, -1]] = np.maximum(v[:, :, [0, -1]], .01)
    hit = np.zeros(n-1, np.int8); sums = np.zeros((*(n-1), 3), np.float32); inside = v < 0
    for axis in range(3):
        a = np.take(v, range(n[axis]-1), axis); b = np.take(v, range(1, n[axis]), axis)
        cross = (a < 0) != (b < 0); t = np.where(cross, a/np.where(cross, a-b, 1), 0)
        o1, o2 = [k for k in range(3) if k != axis]
        for s1 in (0, 1):
            for s2 in (0, 1):
                cut = [slice(None)]*3; cut[o1] = slice(s1, n[o1]-1+s1); cut[o2] = slice(s2, n[o2]-1+s2)
                c, tt = cross[tuple(cut)], t[tuple(cut)]; hit += c
                sums[..., axis] += np.where(c, tt, 0); sums[..., o1] += c*s1; sums[..., o2] += c*s2
    live = hit > 0; ids = np.full(hit.shape, -1); ids[live] = np.arange(live.sum())
    at = np.argwhere(live); verts = (at+sums[live]/hit[live][:, None])*res+lo
    faces = []
    for axis in range(3):
        o1, o2 = (axis+1) % 3, (axis+2) % 3
        a = np.take(inside, range(n[axis]-1), axis); b = np.take(inside, range(1, n[axis]), axis)
        for flip, where in [(False, a & ~b), (True, ~a & b)]:
            p = np.argwhere(where); p = p[(p[:, o1] > 0) & (p[:, o2] > 0) & (p[:, o1] < n[o1]-1) & (p[:, o2] < n[o2]-1)]
            e1, e2 = np.eye(3, dtype=int)[o1], np.eye(3, dtype=int)[o2]
            q = [ids[tuple((p-c).T)] for c in (e1*0, e1, e1+e2, e2)]
            faces.append(np.stack(q[::-1] if flip else q, -1))
    return verts, np.concatenate(faces)

def normal_of(f, p, e=.05):
    g = np.stack([f(*(p+np.eye(3)[k]*e).T)-f(*(p-np.eye(3)[k]*e).T) for k in range(3)], -1)
    return g/np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
def shade_at(p, n, things, ground=True):   # How open a place is, 0 to 1, from the shapes themselves.
    lost = np.zeros(len(p))
    for reach, weight in [(.35, .30), (.9, .32), (2., .3), (4.2, .25)]:
        q = p+n*reach; d = np.full(len(p), 9.)
        for f in things:
            near = np.all((q > f.lo-reach) & (q < f.hi+reach), axis=1)
            if near.any(): d[near] = np.minimum(d[near], f(*q[near].T))
        if ground: d = np.minimum(d, (q[:, 2]-land(q[:, 0], q[:, 1]))*.75)
        lost += weight*np.clip(1-d/reach, 0, 1.3)
    return np.clip(1.06-lost, 0, 1)

def build_one(job):
    kind, index, res = job; make_land_once()
    f = (SOLIDS+KITS)[index] if kind != 'turf' else Turf(SOLIDS[index])
    v, q = surface(f, f.lo, f.hi, res*(.55 if getattr(f, 'low', False) else .5 if f is not None and kind == 'kit' else .8 if kind == 'turf' else 1))
    used = np.unique(q); new = np.zeros(len(v), int); new[used] = np.arange(len(used))
    return kind, index, v[used], new[q]
def make_land_once():
    if _land is None: use_land(np.load(WORK/'land.npz')['z'])

# ------------------------------------------------------------ step 1

def main():
    from concurrent.futures import ProcessPoolExecutor
    from scipy import ndimage as nd
    res = next((float(a[4:]) for a in sys.argv if a.startswith('res=')), .19)
    WORK.mkdir(parents=True, exist_ok=True)
    xs, ys, z, wet = make_land(); extra = {}
    (WORK/'low.json').unlink(missing_ok=True)
    if SHAPED:
        import harbour_ground as G
        sys.modules['harbour_land_v2'].use_land(z); g = G.shape(G.L.land); z, wet = g['z'], g['wet']
        (WORK/'low.json').write_text(json.dumps(G.low_rocks(g)))
        stones, boxes = G.wall_stones(lambda x, y: nd.map_coordinates(g['z'], [(np.atleast_1d(y)-Y0)/G.STEP, (np.atleast_1d(x)-X0)/G.STEP], order=1).squeeze())
        (WORK/'walls.json').write_text(json.dumps(dict(stones=stones, boxes=boxes))); print('wall stones', len(stones), 'boxes', len(boxes))
        extra = dict(fine=g['z'], base=g['base'], bank=g['bank'], path=g['path'], free=g['free'], beach=g['beach'])
    SOLIDS[len(LEDGES+MASSES):] = [Solid(spec, 100+i) for i, spec in enumerate(low_list())]
    use_land(z); np.savez(WORK/'land.npz', z=z, wet=wet, **extra)
    if SHAPED: np.savez(WORK/'skins.npz', **G.skins(z, extra['base'], extra['bank']))
    print('start of the climb', land(-19.5, 46.3), 'top by the crown', land(-18.6, 68), 'foot west', land(-52, 42))
    jobs = [('rock', i, res) for i in range(len(SOLIDS))]+[('kit', len(SOLIDS)+i, res) for i in range(len(KITS))]+[('turf', i, res) for i, s in enumerate(SOLIDS) if s.cap]
    out = {}
    with ProcessPoolExecutor(5) as pool:
        for kind, index, v, q in pool.map(build_one, jobs):
            s = (SOLIDS+KITS)[index]; name = ('Turf_' if kind == 'turf' else 'Rock_' if kind == 'rock' else 'Kit_')+(s.name or f'{s.index:02d}')
            out[name+'|v'], out[name+'|q'] = v.astype('f'), q.astype('i')
    np.savez(WORK/'rocks.npz', **out)
    print(len(jobs), 'rocks,', sum(len(out[k]) for k in out if k.endswith('|q')), 'squares before thinning')
    # How high rock and houses stand, seen from above, on a finer grid. Shade, paths and planting all use it.
    fine = .2; gx, gy = np.meshgrid(np.arange(X0+fine/2, X1, fine), np.arange(Y0+fine/2, Y1, fine))
    ground = land(gx, gy) if not SHAPED else nd.map_coordinates(extra['fine'], [(gy-Y0)/.25, (gx-X0)/.25], order=1); high = ground.copy(); stone = np.zeros(gx.shape, bool)
    for name in out:
        if name.endswith('|v') and not name.startswith('Kit'):
            v = out[name]; i, j = ((v[:, 1]-Y0)/fine).astype(int), ((v[:, 0]-X0)/fine).astype(int)
            np.maximum.at(high, (i, j), v[:, 2])
    stone = nd.binary_closing(high > ground+.05, iterations=2); high = np.where(stone, nd.grey_closing(high, 3), ground)
    for _, a, b, h, w, l in PADS:
        house = (np.abs(gx-a) < w*.68) & (np.abs(gy-b) < l*.68); high = np.where(house, h+5, high)
    lost = np.zeros(gx.shape)
    for k in range(16):
        a = k/16*2*np.pi; worst = np.zeros(gx.shape)
        for r in (.3, .7, 1.4, 2.6, 4.5):
            there = nd.shift(high, (-r/fine*np.sin(a), -r/fine*np.cos(a)), order=0, mode='nearest')
            worst = np.maximum(worst, np.clip((there-ground)/np.hypot(r, .25)*(1-r/6), 0, 1.4))
        lost += worst/16
    np.savez(WORK/'maps.npz', ground=ground.astype('f'), high=high.astype('f'), stone=stone, open=np.clip(1-lost, 0, 1).astype('f'))

if __name__ == '__main__':
    sys.modules['harbour_land_v2'] = sys.modules['__main__']
    main()
