"""One option's wedges, melted together and broken into rock; the ground behind it; fallen slabs; a line for the climb. Ordinary Python, used by harbour_cliff_pack.py.

The rock is broken by place in the world, not wedge by wedge: one pile of tilted, uneven beds and one set of cracks run through the whole lump. So no wedge keeps its own edges.
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import ConvexHull, cKDTree
import harbour_land_v2 as L
from harbour_ground import nets
ROOT = Path(__file__).resolve().parents[2]; DIP = .245; RES = .32; LO = np.array((-83., 40., -3.)); HI = np.array((-5., 102., 44.))
def h1(*p):                       # Whole-number hash, 0 to 1.
    n = np.uint32(977)
    with np.errstate(over='ignore'):
        for k, v in enumerate(p): n = (n ^ (np.asarray(v).astype(np.int64).astype(np.uint32)*np.uint32((1597334673, 3812015801, 2798796415)[k])))*np.uint32(2246822519); n = n ^ (n >> np.uint32(13))
    return (n & np.uint32(0xffffff)).astype('f4')/0xffffff
def soft(x, y, z, k=0):
    i = [np.floor(a) for a in (x, y, z)]; f = [a-b for a, b in zip((x, y, z), i)]; f = [a*a*(3-2*a) for a in f]; out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out+h1(i[0]+a+k*57, i[1]+b, i[2]+c)*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2])
    return out
def beds(seed=5):                 # Uneven: a few thick, many thin, never the same twice running.
    r = np.random.default_rng(seed); b = [-30.]
    while b[-1] < 75: b.append(b[-1]+float(r.choice((.45, .8, 1.5, 2.6, 4.4), p=(.2, .22, .22, .22, .14))*r.uniform(.8, 1.25)))
    return np.array(b)
BEDS = beds()
def broken(x, y, z, lift):        # How far the rock has fallen back here.
    h = z-lift-DIP*x+1.1*(soft(x/14, y/14, z/30)-.5); b = np.searchsorted(BEDS, h); under = h-BEDS[b-1]; back = np.zeros(x.shape, 'f4')
    for size, per, big, k in ((7.5, 3, 2.3, 0), (3.2, 1, .85, 9)):       # Great blocks through several beds, and smaller ones in one.
        g = b//per; jx, jy = x/size+h1(g, k)*7, y/size+h1(g, k+1)*7; i, j = np.floor(jx), np.floor(jy); near = np.full(x.shape, 9., 'f4'); nxt = near.copy(); who = np.zeros(x.shape, 'f4'); cx = who.copy(); cy = who.copy()
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                u, v = i+a, j+c; px, py = u+.15+.7*h1(u, v, g+k), v+.15+.7*h1(u, v, g+k+50); d = np.hypot(jx-px, jy-py); m = d < near; nxt = np.where(m, near, np.minimum(nxt, d)); who = np.where(m, h1(u, v, g+k+99), who); cx = np.where(m, px, cx); cy = np.where(m, py, cy); near = np.where(m, d, near)
        turn = who*40; back += big*np.where(who > .8, 1, who*who*.55)+((jx-cx)*np.cos(turn)+(jy-cy)*np.sin(turn))*size*.16; back += (.35 if per > 1 else .2)*np.exp(-((nxt-near)*size/.3)**2)*(who > .3)
    back += .95*h1(b, 3)*(.4+.6*soft(x/6, y/6, h*0+b, 3))-.25*np.exp(-under/.25)*(h1(b, 8) > .5)
    return back*(.45+.75*np.clip((soft(x/11, y/11, z/11, 5)-.3)*2.6, 0, 1))           # Calm faces beside busy ones.
def polyline(x, y, line):
    best = np.full(x.shape, 1e9); z = np.zeros(x.shape)
    for (ax, ay, az), (bx, by, bz) in zip(line, line[1:]):
        dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy), 0, 1); d = np.hypot(x-ax-t*dx, y-ay-t*dy); z = np.where(d < best, az+t*(bz-az), z); best = np.minimum(best, d)
    return best, z
def ground(shape):
    """The land behind: it climbs back into the hill, with the clefts cut into it."""
    z = np.load(ROOT/'SourceAssets/Levels/Village/HarbourCliff_v03_ground.npz')['z'][288::2, :385:2].astype(float); ax, ay = np.arange(-84, 12.1, .5), np.arange(48, 120.1, .5); x, y = np.meshgrid(ax, ay); inside = L.within(x, y, L.WEST+L.WEST_BACK[1:-1])
    d = np.where(inside, L.from_line(x, y, L.WEST), 0); foot = np.interp(x, (-76, -70, -64, -56, -48, -36, -9), (3, 5, 7.5, 9.5, 11, 11.5, 12.5)); new = np.where(inside, foot+np.maximum(z-foot, 0)*shape['hill']*L.ramp((d-1.5)/17), z)
    for _, wide, pts in shape['clefts']: off, floor = polyline(x, y, pts); cut = floor+np.maximum(off-wide*.45, 0)*2.2; new = np.where((y > 50) & (cut < new) & (off < 14), cut, new)
    edge = np.clip((y-48)/3, 0, 1); new = new*edge+z*(1-edge); return ax, ay, new
def make(shape, places, ground_at):
    """places: each section's matrix and offset, as harbour_cliff_pack.placed gives them."""
    n = np.round((HI-LO)/RES).astype(int); hulls = [(ConvexHull(np.array(p)).equations.astype('f4'), .5 if 'shelf' in name else 1.) for name, p in shape['wedges']]; lift = shape['lift']; kept = {}
    def field(x, y, z):
        x, y, z = (a.astype('f4') for a in (x, y, z)); d = None; rough = None
        for e, calm in hulls:
            one = np.full(x.shape, -1e9, 'f4')
            for a, b, c, k in e: np.maximum(one, a*x+b*y+c*z+k, out=one)
            if d is None: d = one; rough = np.full(d.shape, calm, 'f4')
            else: rough = np.where(one < d, calm, rough); m = np.maximum(1.6-np.abs(d-one), 0)/1.6; d = np.minimum(d, one)-m*m*.4       # Melted together where they meet.
        near = d < 1.5; r = np.zeros(d.shape, 'f4'); r[near] = broken(x[near], y[near], z[near], lift); r *= rough; d = d+r-.95*rough; col = np.arange(x.shape[0])
        fx, fy = x[:, :, 0], y[:, :, 0]
        for _, wide, pts in shape['clefts']: off, floor = polyline(fx, fy, pts); off = off[..., None]; floor = floor[..., None]; gap = np.maximum(off-wide*.5-.05*np.maximum(z-floor, 0), floor-z); d = np.maximum(d, -gap+np.where(np.abs(gap) < 3, (r-.9)*.7, 0))
        for name, (M, t) in places.items():       # Room for the sections: the lump stands back behind their faces.
            A = np.linalg.inv(M); px, py, pz = ((A[i, 0]*(x-t[0])+A[i, 1]*(y-t[1])+A[i, 2]*(z-t[2])) for i in range(3)); lo, hi = (-8.0, .9) if name == 'Shoulder' else (-.6, 8.3); front = -7.4+.28*np.maximum(pz, 0)+2.7
            room = np.maximum.reduce([lo-px, px-hi, py-front, -6-pz, pz-(23 if name == 'Tall' else 18.5)])*1.15; d = np.maximum(d, -room)
        inside = d < 0; was = inside.copy(); land = ground_at(x[:, :, 0], y[:, :, 0])+.3; reach = nd.generate_binary_structure(2, 2)
        for k in range(1, inside.shape[2]): inside[:, :, k] &= nd.binary_dilation(inside[:, :, k-1] | (z[:, :, k-1] < land), reach, iterations=1+k % 2)      # Nothing hangs out farther than a broken ledge could.
        core = nd.binary_erosion(inside, iterations=4); thick = nd.binary_dilation(core, iterations=7) & inside; tags, count = nd.label(thick); size = np.bincount(tags.ravel()); size[0] = 0; small = size*RES**3 < 60; thick &= ~small[tags]      # No spires, no crumbs in the air.
        d = np.where(was & ~thick, .15, d); kept['d'] = d; return d
    v, q = nets(field, n, LO, RES); return v, q, kept['d'], n
def flat(v, q):                   # Broad faces get one direction each; the small grid must not show.
    a, b, c, d = (v[q[:, i]] for i in range(4)); no = np.cross(c-a, d-b); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); mid = v[q].mean(1); tree = cKDTree(mid); _, i = tree.query(mid, k=9, workers=-1); w = np.clip((no[i]*no[:, None]).sum(2)-.72, 0, 1)**2; s = (no[i]*w[..., None]).sum(1); return s/np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
def lookup(d, n, p): return nd.map_coordinates(d, ((np.asarray(p)-LO)/RES+1).T, order=1, mode='nearest')
def slabs(shape, d, n, ground_at, climb, seed=3):
    """Fallen rock: thick slabs, big ones nearest the cliff, more below the clefts. Never on the road or the way up."""
    r = np.random.default_rng(seed); tris = []; spots = []
    for _ in range(9000):
        if len(spots) > 120: break
        x, y = r.uniform(-76, -13), r.uniform(41, 62); z = float(ground_at(x, y)); far = float(lookup(d, n, [(x, y, z+.8)])[0])
        if far < .2 or far > 8 or z < 1 or np.hypot(x+19, y-46.5) < 4.5 or x > L.road(y)-5: continue
        mouth = min(polyline(np.array([x]), np.array([y]), c[2])[0][0] for c in shape['clefts']); p = np.exp(-far/2.6)*(1.6 if mouth < 7 else .8)
        if mouth < 1.6 or r.random() > p: continue
        size = r.uniform(.7, 1.5)*(2.1-.19*far); 
        if size < .5 or any(np.hypot(x-a, y-b) < (size+s)*.62 for a, b, s in spots): continue
        if len(climb) and min(np.hypot(*(np.array(c)[:2]-(x, y))) for c in climb[:4]) < 2.4: continue
        box = np.array([(a, b, c) for a in (-1, 1) for b in (-.72, .72) for c in (-.34, .34)])*r.uniform(.72, 1.08, (8, 3)); box = np.vstack((box, box[r.integers(0, 8, 4)]*r.uniform(.5, .95, (4, 1))+r.normal(0, .12, (4, 3)))); tilt, turn = r.uniform(-.45, .35), r.uniform(0, 6.3)
        R = np.array(((np.cos(turn), -np.sin(turn), 0), (np.sin(turn), np.cos(turn), 0), (0, 0, 1)))@np.array(((1, 0, 0), (0, np.cos(tilt), -np.sin(tilt)), (0, np.sin(tilt), np.cos(tilt)))); p = (box*size)@R.T+(x, y, z+size*.12); hull = ConvexHull(p); t = p[hull.simplices].copy(); o = hull.equations[:, :3]; flip = (np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])*o).sum(1) < 0; t[flip] = t[flip][:, ::-1]; tris.append((t, np.repeat(o[:, None], 3, 1))); spots.append((x, y, size))
    return np.concatenate([a for a, _ in tris]), np.concatenate([b for _, b in tris]), len(spots)
def climb(d, n, ground_at, places):
    """Nine places for ledges against the rock that keep to his jumps: 1.45 m up and up to 6 m along, or 2.8 m up and up to 4.6 m along. The easiest line to see from the road wins."""
    tops = np.cumsum((1.4, 1.4, 1.5, 2.8, 1.5, 1.5, 2.8, 1.5, 2.8))+11.1; rise = np.diff(np.concatenate(((11.1,), tops))); states = [(0., [np.array((-19.5, 46.3, 11.1))])]; eye = np.array((-10.4, 27.2))
    def solid(x, y, z):           # Rock or section here? Sections are taken as plain blocks.
        s = lookup(d, n, np.stack((x, y, np.full(x.shape, z)), 1))
        for name, (M, t) in places.items():
            p = (np.stack((x, y, np.full(x.shape, z)), 1)-t)@np.linalg.inv(M).T; lo, hi = (-8.6, 1.6) if name == 'Shoulder' else (0, 9.2); f = -7.2+.28*np.maximum(p[:, 2], 0); s = np.minimum(s, np.maximum.reduce([lo-p[:, 0], p[:, 0]-hi, f-p[:, 1], p[:, 1]-8, p[:, 2]-(20.5 if name == 'Tall' else 16.5)])*1.15)
        return s
    gx, gy = np.meshgrid(np.arange(-64, -8, .5), np.arange(44, 86, .5)); gx, gy = gx.ravel(), gy.ravel()
    for k, top in enumerate(tops):
        low, mid, up = solid(gx, gy, top-.6), solid(gx, gy, top+.8), solid(gx, gy, top+2); ok = (low > -.6) & (low < 1.5) & (mid > .35) & (up > .5) & (ground_at(gx, gy) < top-.3); c = np.stack((gx[ok], gy[ok], np.full(ok.sum(), top)), 1); reach = 6.0 if rise[k] < 2 else 4.6; new = []
        if not len(c): return [s for s in states[0][1][1:]], k
        cost = .035*np.hypot(c[:, 0]-eye[0], c[:, 1]-eye[1])
        for score, way in states:
            gap = np.hypot(c[:, 0]-way[-1][0], c[:, 1]-way[-1][1]); good = (gap > 3.3) & (gap < reach)
            for w in way[-4:-1]: good &= (np.hypot(c[:, 0]-w[0], c[:, 1]-w[1]) > 3.0) | (top-w[2] > 4.5)
            for i in np.nonzero(good)[0]: new.append((score+cost[i]+.25*abs(gap[i]-4.6), way, c[i]))
        if not new: return [s for s in states[0][1][1:]], k
        new.sort(key=lambda s: s[0]); states = []; seen = set()
        for s, way, p in new:
            cell = (round(p[0]/2), round(p[1]/2))
            if cell in seen: continue
            seen.add(cell); states.append((s, way+[p]))
            if len(states) > 60: break
    return states[0][1][1:], 9
