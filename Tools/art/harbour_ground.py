"""The open ground of the harbour study: benches, banks, a cut road, lanes, house yards, a gully and the shore.

Used by harbour_land_v2.py, which gives it the first study's smooth ground ("dunes") to join at the cliffs, the saddle and the hills behind.
HARBOUR_GROUND=dunes in the environment brings that first ground back for the whole chain of scripts.

Every flat place is a polygon with a height. Banks are not drawn: high ground is worn back from every edge at a given steepness, so each
bank has a clear brink and foot. Road, lanes and yards come last, and the land around them gives way to them.
"""
import numpy as np
from scipy import ndimage as nd
import harbour_land_v2 as L
from harbour_land_v2 import ramp, mix, noise, fbm, facets, from_line, within, X0, X1, Y0, Y1

STEP = .25                              # The finest squares the ground is worked out on. The mesh takes every second one.
ROAD = 2.3                              # Half the road's level width.
# Height, a slight fall to the east in metres per metre (the beds dip that way), and its outline. Later ones lie over earlier ones.
BENCHES = [
    (2.6, .01, [(-64, 13), (-43, 11), (-37, 0), (-34, -16), (-46, -20), (-58, -12), (-67, 0)]),
    (4.6, .01, [(-38, -14), (-28, -12), (-22, -5), (-14, 2), (-13, 13), (-27, 13), (-38, 12)]),
    (5.6, .02, [(-65, 14), (-50, 11), (-41, 10), (-34, 12.5), (-26, 11.5), (-21, 12.2), (-16, 10.5), (-7, 17), (-7, 25), (-42, 22), (-46, 26), (-66, 26)]),
    (7.0, .01, [(-35, 15.2), (-28, 15.8), (-22, 14.6), (-15, 16.8), (-6, 21), (-6, 30), (-38, 24), (-39, 17)]),
    (7.7, .02, [(-64, 26.5), (-55, 25), (-47, 26), (-43.5, 20), (-38, 18.5), (-38, 37), (-63, 37)]),
    (8.3, .0,  [(-40.3, 18.2), (-31, 17.9), (-20, 18.3), (-13, 21), (-4, 27), (-6, 33), (-40, 37)]),
    (10.0, .02, [(-61, 36), (-52, 34.5), (-44, 36.5), (-40, 35.5), (-40, 52), (-61, 52)]),
    (4.2, .0,  [(-11, 2), (22, 5), (22, 21), (-11, 22)]),
    (2.8, .02, [(18, 3), (22, -7), (37, -17), (52, -18), (60, -4), (64, 6), (40, 4), (30, 5.5)]),
    (5.2, .02, [(19.5, 5.5), (31, 3.5), (41, 5), (50, 2), (62, 5), (64, 22), (20, 22)]),
    (6.2, .0,  [(-9, 21.5), (4, 20.8), (14, 21.6), (26, 20.5), (27, 31), (10, 30), (4, 35), (-9, 38)]),
    (8.2, .01, [(-3.2, 30), (3, 27.6), (11, 28.6), (15, 31), (12, 36), (-4, 36)]),
    (9.4, .01, [(9, 32.6), (18, 30.2), (25, 31), (27, 36), (36, 38.2), (45, 36), (46, 48), (8, 48)]),
    (11.4, .03, [(9.6, 41), (16, 37.6), (24, 38.6), (30, 41.2), (31, 50), (9.6, 52)]),
    (6.7, .03, [(44.5, 21), (53, 18.6), (65, 20), (66, 35), (45, 34)]),
    (9.0, .03, [(45.5, 34.5), (54, 31.8), (64, 34), (63, 46), (45, 46)])]
# House yards: x from, y from, x to, y to, height. The house stands in PADS at the same height.
YARDS = {'Red': (-37.5, -2, -24.6, 10.6, 4.), 'Blue': (-8.6, 4.9, 2.2, 18.6, 4.), 'Orange': (4.5, 6.4, 18.6, 21, 4.7),
         'TealLong': (-40.2, 18.2, -21, 36, 8.3), 'RedLong': (-9, 33.6, 7, 51.6, 10.), 'YellowSmall': (26.4, 21.2, 43.6, 36, 8.)}
# Trodden side ways: half width, then (x, y, height). They join the road to every yard.
LANES = {'Teal': (1.9, [(-9.2, 31, 8.25), (-15, 31.2, 8.3), (-21.5, 30, 8.3)]),
         'Red': (1.7, [(-16, 6.6, 3.35), (-20.5, 6.2, 3.7), (-25, 4.6, 4.)]),
         'Front': (1.5, [(-12.4, 9.8, 3.5), (-8.8, 7.1, 4.), (1.8, 6.8, 4.), (5.2, 7.9, 4.7)]),
         'Yellow': (1.7, [(-7.4, 25, 6.4), (0, 25.1, 6.3), (9, 24.6, 6.4), (18, 25.3, 6.9), (26.8, 24, 8.)]),
         'West': (1.3, [(-34, 9.8, 4.), (-37.4, 11.2, 4.05), (-40, 12.6, 4.8), (-44, 17, 5.7), (-46, 22, 6.), (-47, 27.5, 7.8), (-46, 32, 7.8), (-47.5, 39, 10.1)])}
GULLY = [(1.5, 76, 12.7), (4.6, 67, 11.7), (7.6, 58, 10.7), (8.8, 50, 9.5), (8.6, 40, 8.6), (6.4, 34, 7.6), (4.2, 28.4, 5.7), (3.4, 21, 3.7), (3.35, 9, 3.1), (3.2, 5.2, 2.3), (2.6, 1, .1), (2, -4, -1.2)]
HOLLOWS = [(-19.5, 9.6, 2.0, .45), (-1.2, 30.2, 2.2, .5), (-1.5, 23, 1.9, .4), (-45.5, 42.5, 2.4, .5), (29, 12, 2.6, .5)]
BEACH = (-15.5, 4.2, 4.4, .75, .2)      # x from and to, its back, the height there and how fast it falls.
SHINGLE = (4., 15.6, 3.4, .85, .33)      # A narrow strip on from the beach to the first hopping rock.
# Stepping rocks with level tops: x, y, half width, half depth, turn, top.
SPINE = [(15.9, 1.6, 1.35, 1.2, -12, 1.95), (19.2, 1.6, 1.8, 1.5, 20, 3.4), (22.2, 5.0, 1.9, 1.5, -15, 4.65), (20.9, 9.2, 1.8, 1.6, 10, 5.9), (23.2, 13.2, 1.9, 1.5, 28, 6.8), (21.0, 17.2, 1.8, 1.6, -12, 7.7),
         (22.4, 21.2, 1.9, 1.5, 12, 8.5), (20.6, 28.6, 2.0, 1.5, -18, 9.1), (17.6, 32.2, 1.7, 1.5, 24, 10.2), (19.2, 36.0, 1.8, 1.4, 4, 11.1)]
SEAWALL = [(-5.2, 3.6, 2.1, 1.1, 6, 2.5), (-1.2, 4.0, 1.9, 1.0, -8, 3.1), (1.4, 3.3, 1.2, 1.0, 20, 1.5), (6.4, 4.9, 2.0, 1.2, 4, 3.5), (9.6, 4.6, 1.8, 1.3, -14, 2.6), (12.9, 4.9, 2.3, 1.3, 7, 3.7), (16.4, 4.2, 1.7, 1.4, 22, 2.4),
           (-20.8, 2.0, 1.9, 1.3, 35, 3.2), (-23.6, -1.4, 2.2, 1.4, 30, 3.0)]   # Rock that carries the yards above the beach.
STEPS = [(-7.9, 2.1, 1.4, 1.1, 14, 2.3),             # From the beach to the blue house.
         (-27.4, 14.4, 1.7, 1.1, 8, 6.9), (-24.2, 17.6, 1.5, 1.0, -14, 8.2),              # From the lower field to the teal yard.
         (1.5, 27.0, 1.6, 1.0, -8, 7.4), (37.5, 19.6, 1.8, 1.1, 10, 6.7),                 # Up to the bench below the long red house, and to the yellow yard.
         (-53.5, 33.8, 1.8, 1.1, -12, 9.0), (-53, 12.4, 1.7, 1.1, 10, 4.2)]
# Dry-stone edges on the downhill sides, as lines of corners. Gaps are the ways in and out.
WALLS = {'Red': [[(-24.9, 1.6), (-25.1, -1.6), (-31, -1.9), (-37.1, -1.7), (-37.3, 5)]],
         'Blue': [[(-6.8, 5.2), (-2, 5.1), (1.9, 5.3)], [(-8.3, 10), (-8.6, 13.4), (-8.5, 18)]],
         'Orange': [[(6.4, 6.6), (12, 6.7), (18.2, 6.8), (18.3, 11.5)]],
         'TealLong': [[(-39.9, 24), (-39.8, 18.6), (-33, 18.5), (-26.2, 18.5)], [(-22.4, 18.7), (-21.3, 19.4), (-21.2, 27.4)]],
         'RedLong': [[(-6.4, 33.9), (0, 33.9), (6.4, 34)]],
         'YellowSmall': [[(28.2, 21.6), (35, 21.5)], [(39.8, 21.6), (43.2, 21.7), (43.3, 28)]]}
WALL_HIGH, WALL_THICK = .72, .5

_ry, _rz = None, None
def road_z(y): return np.interp(y, _ry, _rz)
def polyline(x, y, line):               # Distance to a bent line with heights, and its height at the nearest place.
    best = np.full(np.broadcast(x, y).shape, 1e9); high = np.zeros(best.shape)
    for (ax, ay, az), (bx, by, bz) in zip(line, line[1:]):
        dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy), 0, 1); d = np.hypot(x-ax-t*dx, y-ay-t*dy)
        new = d < best; best = np.where(new, d, best); high = np.where(new, az+t*(bz-az), high)
    return best, high
def road_line(): ys = np.arange(-3, 90, 1.); return [(float(L.road(y)), float(y), float(road_z(y))) for y in ys]
def g_in(x, y): a, b, c, d = L.CORNER; return (y < 50) & ~((x > a-1) & (x < b-6) & (y > c+3))
def from_yard(x, y, q): return np.hypot(np.maximum(np.maximum(q[0]-x, x-q[2]), 0), np.maximum(np.maximum(q[1]-y, y-q[3]), 0))
def wear_back(h, steep):                # High ground is cut back until nothing is steeper. Brink and foot stay sharp.
    offs = [(i, j) for i in range(-3, 4) for j in range(-3, 4) if (i or j) and np.gcd(i, j) == 1]
    for _ in range(60):
        old = h
        for i, j in offs:
            p = np.pad(h, 3, mode='edge'); h = np.minimum(h, p[3+i:3+i+h.shape[0], 3+j:3+j+h.shape[1]]+steep*STEP*np.hypot(i, j))
        if np.abs(h-old).max() < .002: break
    return h

_r = np.random.default_rng(L.SEED+5); THIN = [-20.]
while THIN[-1] < 50: THIN.append(THIN[-1]+_r.choice([.22, .38, .6, .9], p=[.2, .3, .3, .2])*_r.uniform(.85, 1.2))
THIN = np.array(THIN); STAND = _r.uniform(-.5, .5, len(THIN)); STAND[1::2] -= .28; STAND[::2] += .2    # Thin beds and how far each stands out of a bank, the same everywhere.
RELIEF = .5
def solid(z, h, slant, w, x, y):       # The ground as a solid: below nought inside. In banks the beds stand in and out; flat ground is left alone.
    b = L.bedding(x, y, z)+.2*facets(x/3.1, y/3.1, x*0, 272); k = np.clip(np.searchsorted(THIN, b)-1, 1, len(THIN)-1)
    return (z-h)*slant-w*RELIEF*mix(STAND[k-1], STAND[k], ramp((b-THIN[k])/.09))
def nets(f, n, lo, res):               # Surface nets over an open box of (n+1) cells from lo-res. Neighbouring boxes meet exactly and share no face.
    m = [n[0]+2, n[1]+2, n[2]+2]; g = np.meshgrid(*[lo[k]+(np.arange(m[k])-1)*res for k in range(3)], indexing='ij'); v = f(*g); inside = v < 0
    hit = np.zeros([q-1 for q in m], int); sums = np.zeros((*hit.shape, 3))
    for axis in range(3):
        a, b = np.take(v, range(m[axis]-1), axis), np.take(v, range(1, m[axis]), axis); cross = (a < 0) != (b < 0); t = np.where(cross, a/np.where(cross, a-b, 1), 0); o1, o2 = (axis+1) % 3, (axis+2) % 3
        for s1 in (0, 1):
            for s2 in (0, 1):
                cut = [slice(None)]*3; cut[o1] = slice(s1, m[o1]-1+s1); cut[o2] = slice(s2, m[o2]-1+s2); c = cross[tuple(cut)]
                hit += c; sums[..., axis] += np.where(c, t[tuple(cut)], 0); sums[..., o1] += c*s1; sums[..., o2] += c*s2
    live = hit > 0; ids = np.full(hit.shape, -1); ids[live] = np.arange(live.sum()); at = np.argwhere(live); verts = (at-1+sums[live]/hit[live][:, None])*res+lo; faces = []
    for axis in range(3):
        o1, o2 = (axis+1) % 3, (axis+2) % 3; a, b = np.take(inside, range(m[axis]-1), axis), np.take(inside, range(1, m[axis]), axis); e1, e2 = np.eye(3, dtype=int)[o1], np.eye(3, dtype=int)[o2]
        for flip, where in ((False, a & ~b), (True, ~a & b)):
            p = np.argwhere(where); p = p[(p > 0).all(1) & (p[:, o1] < m[o1]-1) & (p[:, o2] < m[o2]-1)]; q = [ids[tuple((p-c).T)] for c in (e1*0, e1, e1+e2, e2)]; faces.append(np.stack(q[::-1] if flip else q, -1))
    q = np.concatenate(faces); used = np.unique(q); new = np.zeros(len(verts), int); new[used] = np.arange(len(used)); return verts[used], new[q]
def grids(base, w):                     # Smooth lookups of the two grids that solid() needs, by place.
    gy, gx = np.gradient(nd.gaussian_filter(base, 1), STEP); slant = 1/np.sqrt(1+gx*gx+gy*gy)
    def at(a, x, y): return nd.map_coordinates(a, [(y-Y0)/STEP, (x-X0)/STEP], order=1, mode='nearest')
    return lambda x, y: (at(base, x, y), at(slant, x, y), at(w, x, y))
GRES = .2
def skins(z, base, bank):               # Every tile of the ground as a fine skin, for Blender to thin. Its own Python has no scipy.
    look = grids(base, bank); n_ = int(round(L.CHUNK/STEP)); n = int(round(L.CHUNK/GRES)); out = {}
    for i in range((X1-X0)//L.CHUNK):
        for j in range((Y1-Y0)//L.CHUNK):
            cut = (slice(j*n_, j*n_+n_+1), slice(i*n_, i*n_+n_+1)); part = base[cut]
            if z[cut].max() < -1.5: continue
            low = np.floor((part.min()-1)/GRES)*GRES
            def f(x, y, h): a, c, w = (np.broadcast_to(q[..., None], x.shape) for q in look(x[..., 0], y[..., 0])); return solid(h, a, c, w, x, y)
            v, q = nets(f, (n, n, int(np.ceil((part.max()+1-low)/GRES))), np.array([X0+i*L.CHUNK, Y0+j*L.CHUNK, low]), GRES); out[f'{i}_{j}|v'] = v.astype('f'); out[f'{i}_{j}|q'] = q.astype('i')
    return out
def top_of(base, w, x, y):              # How high the finished ground is at every grid place: down each column to the first solid.
    look = grids(base, w); h, c, u = look(x, y); out = h.copy(); busy = u > .01; X, Y, H, C, U = x[busy], y[busy], h[busy], c[busy], u[busy]; top = np.full(H.shape, np.nan)
    last = None
    for dz in np.arange(.85, -.9, -.05):
        d = solid(H+dz, H, C, U, X, Y)
        if last is not None: new = np.isnan(top) & (d < 0); top = np.where(new, H+dz+.05*np.clip(-d/np.maximum(last-d, 1e-6), 0, 1), top)
        last = d
    out[busy] = np.where(np.isnan(top), H, top); return out
def shape(old):                         # old: the first study's heights, asked at any place.
    """Heights on the STEP grid, and masks: path, water, beach and the distance to everything that must stay free."""
    global _ry, _rz
    xs, ys = np.arange(X0, X1+STEP/2, STEP), np.arange(Y0, Y1+STEP/2, STEP); x, y = np.meshgrid(xs, ys); was = old(x, y)
    # The road keeps the heights it had above the shore, smoothed. Below, it runs straight down into the water as a slipway.
    ry = np.arange(8, 92, .5); rz = nd.gaussian_filter1d(old(L.road(ry), ry), 5, mode='nearest'); rz = np.maximum.accumulate(rz)
    _ry, _rz = np.concatenate([[-12, -3, 6.6], ry]), np.concatenate([[-3.2, -1., 3.3], rz]); _rz[3:] = np.maximum(_rz[3:], 3.35)
    sea = was < 0; inland = nd.distance_transform_edt(~sea)*STEP-nd.distance_transform_edt(sea)*STEP; inland = nd.gaussian_filter(inland, 2)
    # Benches, with edges that wander and break like rock.
    u = x+1.5*fbm(x*.09, y*.09, 201)+.38*facets(x/3.4, y/3.4, x*0, 202); v = y+1.5*fbm(x*.09, y*.09, 203)+.38*facets(x/3.4, y/3.4, x*0, 204)
    h = was.copy(); mine = np.zeros(x.shape, bool)
    for top, fall, ring in BENCHES:
        hit = within(u, v, ring); cx = np.mean([p[0] for p in ring]); h = np.where(hit, top-fall*(x-cx), h); mine |= hit
    steep = np.tan(np.radians(mix(27, 54, ramp((fbm(x*.055, y*.055, 211)+.42)/.5))))
    h = np.where(inland < 0, np.minimum(was, -1.1), h); steep = np.where(inland < 5, 1.35, steep)
    worn = wear_back(h, steep)
    # Outside the benches the old hills go on. Inside the painted corner and at the cliffs the ground keeps its heights.
    keep = ramp(nd.distance_transform_edt(mine)*STEP/3.)
    z = np.where(mine, worn, np.minimum(mix(worn, was, .0), worn))
    corner = ramp((np.minimum(np.minimum(x+42, -9-x), y-36.5))/3.5); z = mix(z, was, corner)
    hill = L.within(x, y, L.WEST+L.WEST_BACK[1:-1]) | L.within(x, y, L.EAST+L.EAST_BACK[1:-1]); near_hill = np.minimum(from_line(x, y, L.WEST), from_line(x, y, L.EAST))
    z = np.where(hill, was, mix(was, z, ramp((near_hill-.3)/2.2)))
    calm = z+.07*fbm(x*.23, y*.23, 221)*ramp(inland/3); z = calm
    for a, b, r, deep in HOLLOWS: z = z-deep*(1-ramp((np.hypot(x-a, (y-b)*1.25)-.5*r+.3*noise(x, y, 222))/r))
    gate = z
    d, bed = polyline(x+.5*noise(x*.3, y*.3, 231), y+.5*noise(x*.3, y*.3, 232), GULLY); wide = .6+.25*noise(y*.25, x*0, 233)
    gully = bed+.95*np.maximum(d-wide, 0); wet = ramp((1.5-d)/1.2)*(z > gully-.3); z = np.minimum(z, gully)
    # The beach, and everything trodden or built, lie over all that.
    beach = np.zeros(x.shape, bool)
    for x_, b_, back, top, fall in (BEACH, SHINGLE):
        side = np.maximum(np.maximum(x_-x, x-b_), 0); cobbles = top-fall*(back-y)+.05*noise(x*.9, y*.9, 241)-.7*side-np.maximum(y-back, 0)*3
        beach |= (cobbles > z) & (y < back+.2); z = np.maximum(z, cobbles)
    free = np.full(x.shape, 99.); path = np.zeros(x.shape)
    def press(z, d, top, up=1.15, down=.95): return np.clip(z, top-down*np.maximum(d, 0), top+up*np.maximum(d, 0))
    wall = np.full(x.shape, 99.)
    for lines in WALLS.values():
        for line in lines: wall = np.minimum(wall, from_line(x, y, line))
    for name, q in YARDS.items():          # Where no wall holds the edge, a yard runs out unevenly.
        d = from_yard(x, y, q)-ramp((wall-.8)/3)*(.9+.9*noise(x*.22, y*.22, 245)+.35*facets(x/1.7, y/1.7, x*0, 246))*ramp((from_yard(x, y, q)+.1)/.1); z = press(z, d, q[4], 1.2, 1.5); free = np.minimum(free, d)
    for name, (half, line) in LANES.items():
        d, top = polyline(x, y, line); d = d-half-.18*noise(x*.5, y*.5, 251); z = press(z, d, top); free = np.minimum(free, d); path = np.maximum(path, 1-ramp((d+.7)/1.1))
    ford = ramp((1.3-np.abs(x-3.35))/.7)*ramp((y-4.9)/1)*(y < 27); z = np.where((free < 0) & (x < 5) & (x > 1.7), z-.3*ford, z)
    off = x-L.road(y); lane = np.abs(off); d = lane-ROAD; top = road_z(y); on = (y > -5) & (y < 88)
    fade = ramp((88-y)/12); w = press(z, d-.2, top, mix(1.25, 2.3, ramp((noise(x*.16, y*.16, 261)+.5)/.5)), 1.25); ditch = .24*ramp((d-.02)/.25)*ramp((1.0-d)/.5)*(z > top+.15)*ramp((y-7)/2)   # Rain runs off along the foot of the bank.
    w = w-ditch-.05*(1-ramp(np.abs(lane-.95)/.5))*(d < 0); z = np.where(on, mix(z, w, fade), z); free = np.where(on, np.minimum(free, d), free)
    path = np.maximum(path, (1-ramp((d+.5)/.9))*on*ramp((y+1)/4))
    gy, gx = np.gradient(z, STEP); w = nd.gaussian_filter(ramp((np.degrees(np.arctan(np.hypot(gx, gy)))-27)/12), 1.5)*ramp((noise(x*.13, y*.13, 271)+.85)/.5)
    w = w*ramp((free-.05)/.5)*g_in(x, y)*ramp((z-.2)/.6)*ramp((67-np.abs(x))/3)
    for a, b, top, r in L.FLATS: z = mix(z, top, 1-ramp((np.hypot(x-a, y-b)-r)/3))
    base = z; z = top_of(base, w, x, y)
    return dict(x=x, y=y, z=z, base=base, bank=w, path=path, wet=wet, beach=beach, free=free, inland=inland, mine=mine | (near_hill > 99))

def low_rocks(g):
    """Rock breaking through the banks and along the shore, cut from the cliffs' own beds. Returned as rock() rows for harbour_land_v2."""
    x, y, z = g['x'], g['y'], g['z']; r = np.random.default_rng(L.SEED+9); out = []; taken = []
    def at(a, px, py): return a[int(np.clip(round((py-Y0)/STEP), 0, a.shape[0]-1)), int(np.clip(round((px-X0)/STEP), 0, a.shape[1]-1))]
    for k, (a, b, w, d, turn, top) in enumerate(SPINE+STEPS):
        ring = [at(z, a+.9*w*np.cos(t), b+.9*d*np.sin(t)) for t in np.arange(8)*np.pi/4]
        out.append(L.rock(a, b, w, d, turn, min(ring)-.9, top, True, 'low', name=('Hop%d' % (k+1) if k < len(SPINE) else 'Step%d' % (k+1-len(SPINE))), rough=.5, lean=.1)); taken.append((a, b, max(w, d)+.9))
    for a, b, w, d, turn, top in SEAWALL: out.append(L.rock(a, b, w, d, turn, -1.6, top, False, 'low', rough=.55, lean=.16)); taken.append((a, b, w*.9))
    wall = np.full(x.shape, 99.)
    for lines in WALLS.values():
        for line in lines: wall = np.minimum(wall, from_line(x, y, line))
    gully, _ = polyline(x, y, GULLY); cliffs = np.minimum(from_line(x, y, L.WEST), from_line(x, y, L.EAST))
    sm = nd.gaussian_filter(z, 2); gy, gx = np.gradient(sm, STEP); n = int(2.1/STEP)*2+1; upper, lower = nd.maximum_filter(sm, n), nd.minimum_filter(sm, n); drop = upper-lower
    a, b, c, d = L.CORNER; corner = (x > a-1) & (x < b+1) & (y > c-1)
    good = g['mine'] & (np.hypot(gx, gy) > .5) & (drop > 1.15) & (g['free'] > 1.1) & (wall > 1.3) & (gully > 1.9) & (cliffs > 4.5) & ~corner & (g['inland'] > 2.5) & (y < 48)
    spots = np.argwhere(good); r.shuffle(spots); n = 0
    for i, j in spots:
        px, py = x[i, j], y[i, j]; big = np.clip(r.gamma(5, .4), 1.3, 2.9); size = big
        if noise(np.float64(px*.1), np.float64(py*.1), 261) < -.25 or any(np.hypot(px-q, py-s) < t+size*.75 for q, s, t in taken): continue
        if g['free'][i, j] < size*.62: continue
        turn = np.degrees(np.arctan2(gy[i, j], gx[i, j]))-90+r.normal(0, 14); deep = r.uniform(.9, 1.25)+.16*drop[i, j]
        out.append(L.rock(float(px), float(py), float(size), float(deep), float(turn), float(lower[i, j]-.8), float(upper[i, j]+r.uniform(-.4, .1)), False, 'low', rough=.55, lean=.16)); taken.append((px, py, size*.9)); n += 1
        if n >= 46: break
    shore = np.argwhere((np.abs(g['inland']-.5) < .5) & (y < 24) & (g['free'] > 2.4) & ~((x > 2) & (x < 16.5) & (y > .6) & (y < 4.2)) & ~nd.binary_dilation(g['beach'] & (z > -.9), iterations=5)); r.shuffle(shore); m = 0
    for i, j in shore:
        px, py = x[i, j], y[i, j]; size = np.clip(r.gamma(5, .42), 1.3, 3.3)
        if abs(px) > 74 or any(np.hypot(px-q, py-s) < t+size*.72 for q, s, t in taken): continue
        gyy, gxx = np.gradient(nd.gaussian_filter(g['inland'], 4)) if m < 0 else (0, 0)
        turn = np.degrees(np.arctan2(gy[i, j], gx[i, j]))-90+r.normal(0, 20)
        out.append(L.rock(float(px), float(py), float(size), float(r.uniform(1., 1.7)), float(turn), -2.4, float(np.clip(r.normal(1.15, .5), .45, 2.3)), False, 'low', rough=.6, lean=.2)); taken.append((px, py, size*.85)); m += 1
        if m >= 52: break
    print('low rock: %d on the banks, %d along the shore, %d with level tops' % (n, m, len(SPINE+STEPS)))
    return out

def wall_stones(ground):
    """Every stone of the walls as (kind, 4x4 rows), and plain boxes for the solid shape: middle x, y, z, half length, half thickness, half height, turn."""
    r = np.random.default_rng(L.SEED+11); stones, boxes = [], []
    def lay(x, y, z, turn, l, t, h, tip=.0):
        c, s = np.cos(turn), np.sin(turn); m = np.eye(4); m[:3, :3] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])@np.array([[1, 0, tip], [0, 1, 0], [-tip, 0, 1]])@np.diag([l, t, h]); m[:3, 3] = (x, y, z)
        stones.append((f'Wall_Stone{r.integers(1, 4)}', [round(float(k), 4) for k in m.ravel()]))
    for name, lines in WALLS.items():
        top = YARDS[name][4]+WALL_HIGH
        for line in lines:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                long = np.hypot(bx-ax, by-ay); turn = np.arctan2(by-ay, bx-ax); ux, uy = np.cos(turn), np.sin(turn); nx, ny = -uy, ux
                t = np.linspace(0, long, max(int(long*3), 2)); p = np.concatenate([[ground(ax+ux*t+nx*o, ay+uy*t+ny*o)] for o in (-.25, .25)]); foot = p.min()-.15
                boxes.append([(ax+bx)/2, (ay+by)/2, (top+foot)/2, long/2+WALL_THICK/2, WALL_THICK/2, (top-foot)/2, float(np.degrees(turn))])
                level = top-.17; course = 0
                while level > foot:
                    high = .17 if course == 0 else r.uniform(.2, .3); q = -.25-(.25*r.random() if course else 0)
                    while q < long+.2:
                        l = r.uniform(.42, .8) if course else r.uniform(.5, .85); s = min(q+l/2, long+.2); px, py = ax+ux*s, ay+uy*s
                        if level+high > ground(px, py)-.05 or level > top-1.0:
                            lay(px+nx*r.normal(0, .015), py+ny*r.normal(0, .015), level+high/2, turn+r.normal(0, .035), l*.99, (WALL_THICK+.06 if course == 0 else WALL_THICK*r.uniform(.94, 1.06)), high*.985, 0 if course == 0 else r.normal(0, .02))
                        q += l
                    level -= r.uniform(.21, .27); course += 1
    for side in (-1, 1):                   # Kerb stones, sunk to a hand's height, mark both edges of the road. Gaps are where lanes leave it.
        y = -1.5
        while y < 84:
            l = r.uniform(.5, 1.05); m = y+l/2; x = L.road(m)+side*(ROAD+.12); y += l*1.03+(r.uniform(.4, 2.6) if r.random() < .14 else 0)
            if min(polyline(np.array(x), np.array(m), line)[0]-half for half, line in LANES.values()) < .45: continue
            turn = np.arctan2(1, L.road(m+.5)-L.road(m-.5)); rise = float(road_z(m+.5)-road_z(m-.5)); high = r.uniform(.1, .2)
            lay(x+r.normal(0, .05), m, float(road_z(m))+high-.2, turn+r.normal(0, .06), l, r.uniform(.28, .42), .4, -rise)
    return stones, boxes

def ground_map(file):                   # From above, north up: light and shadow, with every slope that matters in colour.
    from PIL import Image
    z = np.load(L.WORK/'land.npz')['z']; step = (X1-X0)/(z.shape[1]-1); gy, gx = np.gradient(z, step); s = np.degrees(np.arctan(np.hypot(gx, gy)))
    n = np.stack([-gx, -gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; lit = np.clip((n*[.787, -.418, .454]).sum(-1), 0, 1)*.6+.4*n[..., 2]
    img = np.repeat((lit*235)[..., None], 3, -1)
    for over, tint in ((20, (120, 190, 90)), (32, (240, 200, 70)), (45, (220, 60, 40))): img = np.where((s > over)[..., None], img*.35+np.array(tint)*.65, img)
    img = np.where((z < 0)[..., None], img*.3+[20, 70, 120], img); scale = 1680/(X1-X0)
    Image.fromarray(np.clip(img[::-1], 0, 255).astype('uint8')).resize((1680, int((Y1-Y0)*scale)), Image.LANCZOS).save(file); print('ground map', file)
if __name__ == '__main__':
    import sys
    ground_map(sys.argv[1] if len(sys.argv) > 1 else L.WORK/'ground-map.png')
