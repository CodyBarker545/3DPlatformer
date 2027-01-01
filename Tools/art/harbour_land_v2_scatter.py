"""Step 1b of the harbour land study, system Python: loose rock, plants, ground maps and the measurements.

    python Tools/art/harbour_land_v2_scatter.py

Places only, never shapes: run it again after any change of the land and everything finds its ground anew.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import harbour_land_v2 as L
from harbour_land_v2 import WORK, X0, X1, Y0, Y1, land, ramp, noise, fbm, road, from_pad, PADS, CORNER

stored = np.load(WORK/'land.npz'); L.use_land(stored['z']); wet0 = stored['wet']
maps = np.load(WORK/'maps.npz'); FINE = .2
ground, high, stone, opened = (maps[k] for k in ('ground', 'high', 'stone', 'open'))
rng = np.random.default_rng(L.SEED+5)
def cell(x, y): return (np.clip(((np.asarray(y)-Y0)/FINE).astype(int), 0, ground.shape[0]-1), np.clip(((np.asarray(x)-X0)/FINE).astype(int), 0, ground.shape[1]-1))
def at(a, x, y): return a[cell(x, y)]
gx, gy = np.meshgrid(np.arange(X0+FINE/2, X1, FINE), np.arange(Y0+FINE/2, Y1, FINE))
dy, dx = np.gradient(nd.gaussian_filter(ground, 1.2), FINE); slope = np.degrees(np.arctan(np.hypot(dx, dy)))
solid = stone & (high > ground+.3)
near_rock = nd.distance_transform_edt(~solid)*FINE           # Metres to a cliff rock.
house = np.min([from_pad(gx, gy, p)+1.4*0 for p in [(n, a, b, h, w*.72, l*.72) for n, a, b, h, w, l in PADS]], 0)
lane = np.abs(gx-road(gy)); lane = np.where(gy < 4, np.hypot(lane, 4-gy), lane)
free = nd.zoom(stored['free'][:-1, :-1], (ground.shape[0]/(stored['free'].shape[0]-1), ground.shape[1]/(stored['free'].shape[1]-1)), order=1, grid_mode=True, mode='nearest') if L.SHAPED else np.full(gx.shape, 99.)
keep_off = np.minimum(lane, free+2.3)                      # Side ways and yards stay as clear as the road.
run_up = np.min([np.hypot(gx-a, gy-b)-r for a, b, h, r in L.FLATS], 0)
ledge = np.min([np.hypot(np.maximum(np.abs(gx-s.x)-s.w, 0), np.maximum(np.abs(gy-s.y)-s.d, 0)) for s in L.SOLIDS if s.ledge or s.low and s.level], 0)

def corner(x, y, soft=2.5):                                  # 1 inside the finished corner. The same sum as in the shaders.
    a, b, c, d = CORNER
    far = np.minimum(np.minimum(x-a, b-x), np.minimum(y-c, d-y))+2.2*fbm(x*.16, y*.16, 91)
    return np.clip(far/soft, 0, 1)

def turn(yaw, nx=0., ny=0., size=(1, 1, 1)):                 # Turned, leaned to a slope, sized.
    up = np.array([nx, ny, 1.]); up /= np.linalg.norm(up); c, s = np.cos(yaw), np.sin(yaw)
    a = np.array([c, s, 0]); a -= up*a.dot(up); a /= np.linalg.norm(a); return np.stack([a, np.cross(up, a), up], 1)*np.array(size)
def stand(m, x, y, z): out = np.eye(4); out[:3, :3] = m; out[:3, 3] = (x, y, z); return [round(float(v), 4) for v in out.ravel()]

# --------------------------------------------------------- loose rock
placed = {}; taken = []
shape = np.load(WORK/'rocks.npz'); under = {}
for k in L.KIT: v = shape[f"Kit_{k['name']}|v"].astype(float); under[k['name']] = v[v[:, 2] < -.5][::7]
def settle(name, m, x, y, z, size):                          # Lowered until its whole underside is in the ground. None: it would vanish, or stand over the sea's edge.
    p = under[name]@m.T+(x, y, z)
    if p[:, 0].min() < X0+.5 or p[:, 0].max() > X1-.5 or p[:, 1].min() < Y0+.5 or p[:, 1].max() > Y1-.5: return None
    gap = (p[:, 2]-np.min([land(p[:, 0]+a, p[:, 1]+b) for a, b in ((0, 0), (.25, 0), (-.25, 0), (0, .25), (0, -.25))], 0)).max()+.09+.05*size
    return None if gap > .55*size else z-max(gap, 0)
def try_rock(x, y, size, lean, along=False):
    if at(keep_off, x, y) < 2.3+size*1.3 or at(house, x, y) < 1.2+size or at(run_up, x, y) < .6+size or at(ledge, x, y) < .2+size*.9: return False
    if at(solid, x, y) and size > .5 and at(high, x, y)-at(ground, x, y) > 1.5: return False
    if any((x-a)**2+(y-b)**2 < (.95*(size+r))**2 for a, b, r in taken): return False
    kind = rng.choice([k['name'] for k in L.KIT], p=[.22, .2, .17, .15, .14, .12] if size > .55 else [.06, .06, .2, .2, .24, .24])
    yaw = rng.uniform(0, 2*np.pi)
    if along: kind = rng.choice(['Slab1', 'Slab2', 'Block1']); yaw = np.pi*(.5+rng.integers(0, 2))+rng.normal(.12, .2)   # Ribs run with the beds.
    px, py = x+size*np.array([0, .8, -.8, 0, 0]), y+size*np.array([0, 0, 0, .8, -.8])
    z = land(px, py); z = z.min()*.6+z.mean()*.4-.1*size        # Sunk: its low side is always in the ground.
    gz = (at(dx, x, y), at(dy, x, y)); dip = (-L.DIP[0]*lean-gz[0]*(1-lean)*.7, -L.DIP[1]*lean-gz[1]*(1-lean)*.7)
    dip = np.array(dip)*-1 if lean > .5 else np.array(dip); dip += rng.normal(0, .07, 2)
    m = turn(yaw, dip[0] if lean <= .5 else L.DIP[0], dip[1] if lean <= .5 else L.DIP[1], size*np.array([1, 1, 1])*rng.uniform(.85, 1.15, 3))
    z = settle(kind, m, x, y, z, size)
    if z is None: return False
    placed.setdefault('Kit_'+kind, []).append(stand(m, x, y, z)); taken.append((x, y, size)); return True
# The steep bank in the finished corner is the same rock coming through: slabs along the beds, biggest first.
bank = np.argwhere((slope > 27) & (slope < 62) & (corner(gx, gy) > .5) & (near_rock > 1.5) & (gy < 47)); rng.shuffle(bank); n = 0
for k, (i, j) in enumerate(bank[:900]): n += try_rock(gx[i, j], gy[i, j], np.clip(1.5-k/260, .4, 1.5)*rng.uniform(.8, 1.1), 1., along=rng.random() < .7)
print('bank', n)
# Broken rock at the foot of the cliffs: big pieces by the wall, small ones farther out, in heaps with gaps between.
foot = np.argwhere((near_rock > .1) & (near_rock < 6.5) & (ground > .2) & (ground < 15) & (slope < 42)); rng.shuffle(foot)
n = 0
for i, j in foot[:5200]:
    x, y, d = gx[i, j], gy[i, j], near_rock[i, j]; heap = fbm(x*.14, y*.14, 101)+.25
    if rng.random() > np.clip(heap*1.5, 0, 1)*np.exp(-d/2.1): continue
    size = np.clip(.34*rng.pareto(1.7)+.26, .26, 1.9)*(1.25 if d < 1.5 else 1.)*np.clip(1.25-d/8, .5, 1)
    n += try_rock(x, y, size, .2)
print('foot of the cliffs', n); n = 0
# Ribs of the same beds breaking through the turf on the steeper steps, and stones along the shore.
rib = np.argwhere((near_rock > 5) & (slope > 15) & (slope < 44) & (ground > 1.2) & (gy < 108)); rng.shuffle(rib)
for i, j in rib[:2600]:
    x, y = gx[i, j], gy[i, j]
    if fbm(x*.07, y*.07, 111) < .3 or rng.random() > (.4 if not L.SHAPED else .12): continue
    n += try_rock(x, y, np.clip(.5*rng.pareto(2)+.45, .45, 1.8), 1., True)
print('ribs', n); n = 0
beach = np.argwhere((ground > -.75) & (ground < .9)); rng.shuffle(beach)
for i, j in beach[:3000]:
    x, y = gx[i, j], gy[i, j]
    if fbm(x*.09, y*.09, 121) < .1 or rng.random() > .3: continue
    n += try_rock(x, y, np.clip(.4*rng.pareto(1.9)+.3, .3, 1.8), .3)
print('shore', n); n = 0
# Small stones along the worn edge of the road, in the corner. Looks only, too low to trip on.
for _ in range(1500):
    x, y = rng.uniform((CORNER[0], CORNER[2]), (CORNER[1], CORNER[3])); off = at(lane, x, y)
    if not (2.05 if L.SHAPED else 1.1) < off < 2.9 or rng.random() > np.exp(-((off-(2.6 if L.SHAPED else 1.9))/.5)**2)*.5 or at(solid, x, y) or fbm(x*.3, y*.3, 125) < -.1: continue
    size = .05+.11*rng.random()**2; kind = rng.choice(['Wedge1', 'Wedge2', 'Block1']); m = turn(rng.uniform(0, 6.28), *rng.normal(0, .15, 2), (size*1.3, size, size)); z = settle(kind, m, x, y, float(land(x, y))-.1*size, size*3)
    if z is not None: placed.setdefault('Kit_'+kind, []).append(stand(m, x, y, z)); n += 1
print('road stones', n)

if L.SHAPED:
    placed.update({})
    for kind, m in json.loads((WORK/'walls.json').read_text())['stones']: placed.setdefault(kind, []).append(m)
    beach = np.argwhere(nd.zoom(stored['beach'][:-1, :-1].astype(float), (ground.shape[0]/(stored['beach'].shape[0]-1), ground.shape[1]/(stored['beach'].shape[1]-1)), order=0, grid_mode=True, mode='nearest') > .5); rng.shuffle(beach); n = 0
    for i, j in beach:                                       # Cobbles: in bands along the water, too low to trip on.
        x, y = gx[i, j], gy[i, j]; z = float(land(x, y))
        if z < -.12 or n >= 420 or rng.random() > np.clip(.25+.9*fbm(x*.3, y*.9, 127), 0, 1) or at(keep_off, x, y) < 2.6: continue
        size = .14+.3*rng.random()**2.2
        placed.setdefault(f'Wall_Stone{rng.integers(1, 4)}', []).append(stand(turn(rng.uniform(0, 6.28), *rng.normal(0, .2, 2), (size*1.35, size, size*.75)), x, y, z+size*.08)); n += 1
    print('cobbles', n)
fine = stored['fine'] if L.SHAPED else stored['z']; ny_, nx_ = np.gradient(fine, (X1-X0)/(fine.shape[1]-1)); up_ = np.stack([-nx_, ny_, np.ones_like(fine)], -1); up_ /= np.linalg.norm(up_, axis=-1)[..., None]   # x east, z south, up: edges stay crisp however light the mesh.
Image.fromarray(np.concatenate([up_[::-1, :, :2]*.5+.5, up_[::-1, :, 2:]], -1).__mul__(255).round().astype('uint8')[:-1, :-1]).save(WORK/'slope.png')
# --------------------------------------------------------- ground maps
path = nd.zoom(stored['path'][:-1, :-1], (ground.shape[0]/(stored['path'].shape[0]-1), ground.shape[1]/(stored['path'].shape[1]-1)), order=1, grid_mode=True, mode='nearest') if L.SHAPED else 1-ramp((lane-1.5-.28*noise(gy*.45, gx*0, 7)-.35*noise(gx*.8, gy*.8, 8))/1.05)
if not L.SHAPED: path *= ramp((gy-1.5)/4)*(1-ramp((gy-72)/10))
for a, b, h, r in L.FLATS:                                   # A trodden patch where the climb begins, joined to the road.
    way = L.from_line(gx, gy, [(a, b), (a+3, b+1.2), (float(road(48.5)), 48.5)]); path = np.maximum(path, .92*(1-ramp((way-.55-.3*noise(gx*.9, gy*.9, 17))/1.3)))
    path = np.maximum(path, .9*(1-ramp((np.hypot(gx-a, gy-b)-1.3-.5*noise(gx*.7, gy*.7, 18))/1.4)))
wet = nd.zoom(wet0, (ground.shape[0]/wet0.shape[0], ground.shape[1]/wet0.shape[1]), order=1)
bare = np.clip(ramp((slope-31+9*fbm(gx*.3, gy*.3, 131))/11)+.9*ramp((1.15-near_rock+.8*noise(gx*.7, gy*.7, 132))/1.0), 0, 1)
bare = np.maximum(bare, 1-ramp((ground-.9-.5*noise(gx*.3, gy*.3, 133))/.9))
dry = np.clip(.5+.55*fbm(gx*.06, gy*.06, 141)+.25*noise(gx*.25, gy*.25, 142)-.5*wet, 0, 1)
kinds = np.stack([path, nd.gaussian_filter(opened, .8), dry, bare], -1)
Image.fromarray((np.clip(kinds, 0, 1)[::-1]*255).round().astype('uint8'), 'RGBA').save(WORK/'mask.png')   # North is at the top.
sea = np.pad(ground > .05, 0); shore = nd.distance_transform_edt(~sea)*FINE
wide = np.full((600, 600), 32.); sx, sy = np.meshgrid(np.arange(600)*.5-149.75, 149.75-np.arange(600)*.5)
in_map = (sx > X0) & (sx < X1) & (sy > Y0) & (sy < Y1); wide[in_map] = at(shore, sx[in_map], sy[in_map])
edge_x, edge_y = np.clip(sx, X0+.2, X1-.2), np.clip(sy, Y0+.2, Y1-.2); out = ~in_map
wide[out] = np.hypot(at(shore, edge_x[out], edge_y[out]), np.hypot(sx-edge_x, sy-edge_y)[out])
Image.fromarray((np.clip(nd.gaussian_filter(wide, .8)/32, 0, 1)*255).round().astype('uint8')).save(WORK/'shore.png')

# --------------------------------------------------------- plants, in the finished corner
def plant(kind, x, y, z, size, lean=(0, 0)): placed.setdefault(kind, []).append(stand(turn(rng.uniform(0, 2*np.pi), *lean, (size*rng.uniform(.85, 1.15),)*3), x, y, z-.03))
a, b, c, d = CORNER; rocks = np.array(taken)
open_turf = lambda x, y: at(path, x, y) < .3 and not at(solid, x, y) and at(slope, x, y) < 40 and at(house, x, y) > .3
pts = rng.uniform((a-1, c-1), (b+1, d+1), (46000, 2)); counts = {}
for x, y in pts:
    w = corner(np.float64(x), np.float64(y))
    if rng.random() > w or not open_turf(x, y): continue
    p, ln, nr, op, dr = at(path, x, y), at(lane, x, y), at(near_rock, x, y), at(opened, x, y), at(dry, x, y)
    lush = np.clip(.42+.62*fbm(x*.2, y*.2, 151)+.5*np.exp(-nr/1.6)+.3*(1-op)+.35*np.exp(-((ln-3.3)/.9)**2), 0, 1.3)
    if at(bare, x, y) > .75 and rng.random() > .25: continue
    lush *= .35+.65*ramp((at(run_up, x, y)-.2)/1.5)
    z = float(land(x, y)); g = (-at(dx, x, y)*.6, -at(dy, x, y)*.6)
    if rng.random() < lush*.6:
        tall = lush > .66 and rng.random() < .62
        plant('Tuft' if tall and dr > .3 or dr > .62 and rng.random() < .4 else str(rng.choice(['Clump1', 'Clump2'])) if not tall else 'Clump3', x, y, z, .62+.5*min(lush, 1), g)
for _ in range(900):                                          # Flowers grow in drifts of one kind, off the path, by the shoulders and the rock.
    x, y = rng.uniform((a, c), (b, d)); w = corner(np.float64(x), np.float64(y))
    if w < .6 or not open_turf(x, y) or at(slope, x, y) > 30 or at(lane, x, y) < 2.9 or at(run_up, x, y) < 1 or fbm(x*.16, y*.16, 161) < .02: continue
    nr = at(near_rock, x, y); kind = 'Lupin' if noise(x*.17, y*.17, 162) > (-.3 if nr < 8 else .1) else ('Daisy' if noise(x*.22, y*.22, 163) > 0 else 'Buttercup')
    for _ in range(rng.integers(3, 8)):
        u, v = x+rng.normal(0, .62), y+rng.normal(0, .62)
        if open_turf(u, v) and at(bare, u, v) < .6: plant(kind, u, v, float(land(u, v)), rng.uniform(.6, .95) if kind == 'Lupin' else rng.uniform(.9, 1.3))
spots = []
def space(x, y, r):
    if any((x-u)**2+(y-v)**2 < (r+q)**2 for u, v, q in spots): return False
    spots.append((x, y, r)); return True
for _ in range(5000):                                          # Ferns and low bushes shelter at the foot of the rock.
    x, y = rng.uniform((a, c), (b, d)); nr = at(near_rock, x, y)
    if corner(np.float64(x), np.float64(y)) < .8 or not open_turf(x, y) or not .25 < nr < 2.6 or at(run_up, x, y) < 2.4 or at(lane, x, y) < 3.2 or at(ledge, x, y) < .8: continue
    if noise(x*.25, y*.25, 171) < -.15 or not space(x, y, .55): continue
    if rng.random() < .42: plant('Bush_Common', x, y, float(land(x, y))-.05, rng.uniform(.34, .6))
    else: plant('Fern_1', x, y, float(land(x, y)), rng.uniform(.3, .5))

# Tufts, ferns and flowers on the natural shelves of the cliff, where a little earth would gather. Never on or over a ledge of the climb.
raw = np.load(WORK/'rocks.npz'); n = 0
for s in L.SOLIDS:
    if s.ledge or not (a-2 < s.x < b and c < s.y < d): continue
    v = raw[f'Rock_{s.index:02d}|v'].astype(float); v = v[rng.permutation(len(v))[:1500]]; up = L.normal_of(s, v, .12); v, up = v[up[:, 2] > .86], up[up[:, 2] > .86]
    for (x, y, z), u in zip(v, up):
        if corner(np.float64(x), np.float64(y)) < .7 or noise(x*.3, y*.3, 190+s.index) < .0 or rng.random() > .3 or z < land(x, y)+.3: continue
        if any(abs(x-o.x) < o.w+.8 and abs(y-o.y) < o.d+.8 and z > o.top-.4 for o in L.SOLIDS if o.ledge): continue
        if any(o is not s and o(np.array([x]), np.array([y]), np.array([z+.15]))[0] < .05 for o in L.SOLIDS if abs(o.x-x) < 9 and abs(o.y-y) < 9): continue
        k = rng.random(); plant('Fern_1' if k < .05 else 'Lupin' if k < .08 else 'Tuft' if k < .6 else 'Clump1', x, y, z-.03, rng.uniform(.5, .9) if k > .08 else rng.uniform(.3, .5), (u[0]*.6, u[1]*.6)); n += 1
print('on the shelves', n)
def top_of(f, x, y, lo, hi):                                  # The highest solid point of a shape at a place.
    zs = np.arange(hi, lo, -.03); d = f(np.full_like(zs, x), np.full_like(zs, y), zs); k = np.argmax(d < 0)
    return None if d[k] >= 0 else zs[k]+.03*d[k]/max(d[k]-d[k-1] if k else 1e9, 1e-6)*-1*0
# Turf caps: a fringe round the edges and tufts against the wall behind. The middle, where he lands, stays bare.
for s in L.SOLIDS:
    if not s.cap or not (a < s.x < b and c < s.y < d+4): continue
    f = L.Turf(s); t = np.radians(s.turn)
    for _ in range(230 if s.level else 420):
        u, v = rng.uniform(-1.12, 1.12), rng.uniform(-1.12, 1.12)
        back = v > .62; side = abs(u) > .8; front = v < -.86
        if s.level and not ((back and rng.random() < .9) or (side and not front and rng.random() < .22) or (front and rng.random() < .1)): continue
        x, y = s.x+u*s.w*np.cos(t)-v*s.d*np.sin(t), s.y+u*s.w*np.sin(t)+v*s.d*np.cos(t)
        z = top_of(f, x, y, s.top-1.5, s.top+(1.5 if not s.level else .1))
        if z is None or (not s.level and noise(x*.5, y*.5, 181) < -.1): continue
        if s.level and z < s.top-.12: continue
        if at(land(gx, gy) if False else ground, x, y) > z+.05: continue
        clear = all((z > o.top+.2) or o is s or abs((x-o.x))-o.w > .2 or abs(y-o.y)-o.d > .2 or o.top < z+.1 for o in L.SOLIDS if o.ledge)
        if not clear: continue
        k = rng.random(); kind = 'Lupin' if back and k < .16 else 'Daisy' if back and k < .24 else 'Tuft' if k < .5 else 'Clump1'
        plant(kind, x, y, z, rng.uniform(.45, .8) if kind != 'Daisy' else 1.)
for k, v in placed.items(): counts[k] = len(v)
print('placed', counts)
# A few wind-bent spruces beside the road and on the crown, never by a landing.
for x, y, size in [(-37.2, 41.6, .95), (-35.6, 40.2, .6), (float(road(57))+4.6, 57, .8), (float(road(61))+3.9, 61.5, 1.05), (-29.5, 65.6, .72), (-24.5, 42.2, .5)]:
    placed.setdefault('Spruce', []).append(stand(turn(rng.uniform(-.6, .6), 0, 0, (size,)*3), x, y, float(land(x, y))-.06))
Image.fromarray((corner(gx, gy)[::-2, ::2]*255).round().astype('uint8')).save(WORK/'corner.png')
(WORK/'placed.json').write_text(json.dumps(placed))

# --------------------------------------------------------- measurements
dry_land = (ground > .1) & ~nd.binary_dilation(solid, iterations=5); play = dry_land & (gy < 62)
print('GROUND he cannot run up (over 45 degrees): %.2f%% of %.0f m2 in front of the cliffs, %.2f%% of all %.0f m2' % (100*(slope[play] > 45).mean(), play.sum()*FINE**2, 100*(slope[dry_land] > 45).mean(), dry_land.sum()*FINE**2))
where = np.argwhere(play & (slope > 45))
if len(where): print('  steep at', sorted({(int(gx[i, j]//6*6), int(gy[i, j]//6*6)) for i, j in where})[:20])
on_road = (lane < 1.4) & (gy > 6) & (gy < 70); print('ROAD steepest %.1f degrees' % slope[on_road].max())
ys = np.arange(6, 70, .25); k = np.argmax(np.where(on_road, slope, 0)); print('  at', gx.ravel()[k].round(1), gy.ravel()[k].round(1))
print('ROAD largest bump along it %.3f m in half a metre of bend' % np.abs(np.diff(land(road(ys), ys), 2)).max())
for n_, aa, bb, h, w, l in PADS:
    box = (np.abs(gx-aa) < w*.9) & (np.abs(gy-bb) < l*.9); print('PAD %-11s off level by %.3f m' % (n_, np.abs(ground[box]-h).max()))
