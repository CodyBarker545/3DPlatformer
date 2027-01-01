"""Step 8 of the harbour's surfaces, system Python: where the broken rock, boulders, shelves and turf lips stand.

    python Tools/art/harbour_rock_places.py

Broken rock takes the places of the old plain slabs at the cliff's foot (old-slabs.bin, read once from HarbourCliff.scn), so the ways round them stay as they were.
Places are x east, y north. Writes F:/PlatformerScratch/surf/rockplaces.json for harbour_surface_bake.gd. Run harbour_surface_survey.gd and harbour_surface_maps.py again afterwards.
"""
import json, sys
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).parent))
from harbour_land_v2 import road
WORK = Path('F:/PlatformerScratch/surf'); STEP = .25; r = np.random.default_rng(77); ROOT = Path(__file__).resolve().parents[2]
first = WORK/'survey_before_rocks3.bin'              # Written by harbour_ground3.py: the new ground without these rocks, so that lips and boulders are not laid on their own old places.
raw = np.fromfile(first, 'f4').reshape(577, 673, 3)[::-1].astype(float); ground, rock, built = raw[..., 0], raw[..., 1], raw[..., 2]; rocky = (rock > ground+.15) | (built > ground+.06); smooth = nd.gaussian_filter(np.maximum(ground, -6), 1.2); dy, dx = np.gradient(smooth, STEP); slope = np.degrees(np.arctan(np.hypot(dx, dy)))
def at(a, x, y): return float(nd.map_coordinates(a, [[(y+24)/STEP], [(x+84)/STEP]], order=1, mode='nearest')[0])
shapes = json.loads((WORK/'rocks.json').read_text()); soup = np.fromfile(WORK/'rocks.bin', 'f4').reshape(-1, 11); size = {}; i = 0
for k, v in shapes.items(): p = soup[i:i+v['points'], :3]; i += v['points']; size[k] = (p.min(0), p.max(0))
out = []
def put(kind, M, o, look, solid=True): out.append(dict(kind=kind, basis=np.asarray(M, float).round(5).ravel().tolist(), at=np.asarray(o, float).round(4).tolist(), look=look, solid=solid))       # M: columns are the piece's own x, y (up), z in Godot's axes.
def turned(yaw, pitch=0., roll=0., s=1.):
    c, q = np.cos, np.sin; Y = np.array(((c(yaw), 0, q(yaw)), (0, 1, 0), (-q(yaw), 0, c(yaw)))); X = np.array(((1, 0, 0), (0, c(pitch), -q(pitch)), (0, q(pitch), c(pitch)))); Z = np.array(((c(roll), -q(roll), 0), (q(roll), c(roll), 0), (0, 0, 1))); return Y@X@Z*s
# 1. Broken rock where the plain slabs lay.
f = np.fromfile(ROOT/'SourceAssets/Levels/Village/HarbourShoreRock/old-slabs.bin', 'f4').reshape(-1, 3); u, i = np.unique(f.round(3), axis=0, return_inverse=True); i = i.ravel().reshape(-1, 3); n, part = connected_components(coo_matrix((np.ones(len(i)*2), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), (len(u), len(u))), False)
for k in range(n):
    p = u[part == k].astype(float); c = (p.min(0)+p.max(0))/2; flat = p[:, [0, 2]]-p[:, [0, 2]].mean(0); w = np.linalg.eigh(flat.T@flat)[1][:, 1]; yaw = np.arctan2(-w[1], w[0]); A = turned(yaw)
    q = (p-c)@A; span = np.ptp(q, 0); kind = f'Broken{r.integers(0, 5)}'; lo, hi = size[kind]; fit = span*np.array((1.02, 1.15, 1.02))/(hi-lo); fit = np.clip(fit, fit.mean()*.72, fit.mean()*1.4); flip = r.choice((0, np.pi)); M = turned(yaw+flip+r.normal(0, .15), r.normal(0, .12), r.normal(0, .12))*fit; o = c-M@((lo+hi)/2); put(kind, M, o, 'red')
    if span.max() > 2.6:                                 # A smaller piece or two that broke off it.
        for _ in range(r.integers(1, 3)):
            a = r.uniform(0, 6.28); x, y = c[0]+np.cos(a)*span[0]*.62, -c[2]+np.sin(a)*span[0]*.62; g = at(ground, x, y)
            if g < 1 or np.hypot(x+19, y-46.5) < 3.4 or abs(x-road(y)) < 4.2 or abs(g-c[1]) > 2.2: continue
            kind = f'Broken{r.integers(0, 5)}'; s = r.uniform(.28, .5); put(kind, turned(r.uniform(0, 6.28), r.normal(0, .25), r.normal(0, .25), s), (x, g+.10*s, -y), 'red')
# 2. Round boulders by the road, and Codex's pieces.  kind, x, y, turn in degrees, size, sunk, look
def stand(kind, x, y, turn, s, sunk, look, lean=.5, base=None):
    gx, gy = at(dx, x, y)*lean, at(dy, x, y)*lean; up = np.array((-gx, 1, gy)); up /= np.linalg.norm(up); A = turned(np.radians(turn), 0, 0); X = A[:, 0]-up*(A[:, 0]@up); X /= np.linalg.norm(X); M = np.stack([X, up, np.cross(X, up)], 1)*s; z = at(ground, x, y) if base is None else base; put(kind, M, np.array((x, z, -y))-up*(sunk+(size[kind][0][1] if kind.startswith('Round') else 0)*s), look)
for v in (('Round0', -17.1, 40.6, 20, .78, .42, 'grey'), ('Gull', -15.8, 39.2, 150, .95, .42, 'block'), ('Round1', -7.0, 37.4, 70, .62, .40, 'grey'), ('Round2', -15.6, 23.0, 200, .80, .45, 'grey'), ('Gull', -14.6, 21.4, 40, .8, .36, 'block'), ('Round1', -17.9, 8.9, 310, .55, .33, 'grey'), ('Gull', -3.9, 21.9, 250, .8, .38, 'block'),
          ('Scree', -9.4, 46.8, 200, 1., .12, 'stone'), ('Round2', -10.5, 3.0, 170, .7, .80, 'grey'), ('Scree', 2.6, 2.9, 15, 1., .10, 'stone'), ('Scree', -14.0, 27.0, 100, .9, .12, 'stone')): stand(*v)
for v in (('Skerry', 1.2, 31.9, 185, .85, .55, 'stone', .8), ('Sound', 6.3, 31.6, 20, .9, .35, 'stone', .8), ('Slip', -27.6, 16.3, 172, .9, .50, 'stone', .8), ('Sound', -21.3, 19.7, 200, .85, .35, 'stone', .8)): stand(*v)
for kind, x, y, turn, s, z in (('Slip', -8.9, -2.0, 190, 1., -.30), ('Sound', .2, -.6, 12, 1., -.20), ('Skerry', 8.4, -3.0, 160, 1., -.34)): put(kind, turned(np.radians(turn), 0, 0, s), (x, min(z, at(ground, x, y)+.12), -y), 'stone')
# 3. Turf lips along the brinks: where level ground ends and a bank begins.
down = np.stack([-dx, -dy], -1); down /= np.maximum(np.linalg.norm(down, axis=-1), 1e-6)[..., None]; x, y = np.meshgrid(np.arange(-84, 84.1, STEP), np.arange(-24, 120.1, STEP)); steep = slope > 40
def look(a, k): return nd.map_coordinates(a.astype(float), [(y+24+down[..., 1]*k)/STEP, (x+84+down[..., 0]*k)/STEP], order=1, mode='nearest')
fall = smooth-look(smooth, 1.1); edge = (look(slope, .5) > 34) & (slope < 39) & (look(slope, -.6) < 29) & (fall > .36) & (ground > 1.5) & ~nd.binary_dilation(rocky, iterations=2); edge &= (np.abs(x-road(y)) < 15) & (np.abs(x-road(y)) > 2.5) & (y > 2) & (y < 56) & ~nd.binary_dilation(built > ground+.06, iterations=2)
far = nd.distance_transform_edt(~edge)*STEP; taken = np.zeros_like(edge); pts = np.argwhere(edge); r.shuffle(pts); lips = 0; LONG = {'Tear4': 4., 'Tuft3': 3., 'Tuft2': 2.}; last = ''
for a, b in pts:
    if taken[a, b]: continue
    c = np.array((x[a, b], y[a, b])); dn = down[a, b]; side = np.array((-dn[1], dn[0])); side = -side       # Right-handed: his right when he looks down the bank.
    for kind in ('Tear4', 'Tuft3', 'Tuft2', 'Tuft2'):
        s = r.uniform(.92, 1.08); half = LONG[kind]*s/2; t = np.linspace(-half*.92, half*.92, 9); q = c+t[:, None]*side; far_ = [at(far, *p) for p in q]; h = np.array([at(smooth, *p) for p in q])
        if kind == last and r.random() < .6 and kind != 'Tuft2': continue
        if max(far_) > .62 or np.ptp(h-np.polyval(np.polyfit(t, h, 1), t)) > .42 or any(at(taken, *p) > .5 for p in q[1:-1]): continue
        climb = np.polyfit(t, h, 1)[0]; back = at(smooth, *(c-dn*.62*s)); mid = at(smooth, *c); pitch = np.clip(np.arctan((back-mid)/(.62*s))-np.arctan(.2/.62), -.45, .35)
        X = np.array((side[0], climb, -side[1])); X /= np.linalg.norm(X); Z = np.array((dn[0], 0, -dn[1])); Z -= X*(Z@X); Z /= np.linalg.norm(Z); Y = np.cross(Z, X)
        Y, Z = Y*np.cos(pitch)+Z*np.sin(pitch), Z*np.cos(pitch)-Y*np.sin(pitch); M = np.stack([X, Y, Z], 1)*s; o = np.array((c[0], mid, -c[1]))-Y*(.245*s); rear = (o-Z*.62*s+Y*.44*s)[1]; o[1] -= max(0, rear-back+.02); put(kind, M, o, 'lip', False); lips += 1; last = kind
        for p in c+np.linspace(-half*.9, half*.9, 24)[:, None]*side: i, j = int(round((p[1]+24)/STEP)), int(round((p[0]+84)/STEP)); taken[i-2:i+3, j-2:j+3] = True
        break
(WORK/'rockplaces.json').write_text(json.dumps(out)); print('ROCKS', len(out)-lips, 'LIPS', lips)
