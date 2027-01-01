"""Step 4 of the harbour's surfaces, system Python: where each surface lies, and where the blades, stones, and weed of the dressed strip stand.

    python Tools/art/harbour_surface_maps.py

Needs survey.bin from harbour_surface_survey.gd, and land.npz from the land's own build in F:/PlatformerScratch/harbour.
Places are x east and y north, as in harbour_land_v2.py.
"""
import json, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import RegularGridInterpolator
sys.path.insert(0, str(Path(__file__).parent))
import harbour_land_v2 as L
from harbour_land_v2 import ramp, noise, fbm, road
WORK = Path('F:/PlatformerScratch/surf'); rng = np.random.default_rng(31); STEP = .25
raw = np.fromfile(WORK/'survey.bin', 'f4').reshape(577, 673, 3)[::-1]; ground, rock, built = raw[..., 0].astype(float), raw[..., 1].astype(float), raw[..., 2].astype(float)   # South first.
land = np.load('F:/PlatformerScratch/harbour/land.npz'); x, y = np.meshgrid(np.arange(-84, 84.1, STEP), np.arange(-24, 120.1, STEP))
ground = np.where(ground < -40, land['fine'], ground); on_rock = rock > ground+.06; on_house = built > ground+.06; top = np.maximum(np.maximum(ground, np.where(rock > -40, rock, ground)), np.where(built > -40, built, ground))
smooth = nd.gaussian_filter(ground, .8); dy, dx = np.gradient(smooth, STEP); slope = np.degrees(np.arctan(np.hypot(dx, dy)))
# How much sky each place sees: the highest thing in sixteen directions.
seen = np.zeros(x.shape)
for a in np.arange(16)*np.pi/8:
    worst = np.zeros(x.shape)
    for far in (.35, .7, 1.2, 2, 3.2, 5, 8, 13):
        i, j = int(round(np.sin(a)*far/STEP)), int(round(np.cos(a)*far/STEP)); p = np.pad(top, 60, mode='edge'); q = p[60+i:60+i+x.shape[0], 60+j:60+j+x.shape[1]]; worst = np.maximum(worst, (q-ground-.05)/np.hypot(i, j)/STEP)
    seen += 1-np.sin(np.arctan(worst))
seen = nd.gaussian_filter(seen/16, .7)
off = x-road(y); lane = np.where(y < -4, np.hypot(off, y+4), np.abs(off)); near = nd.distance_transform_edt(~(on_rock | on_house))*STEP; hard = nd.distance_transform_edt(~(on_rock & (rock > ground+.25) | on_house))*STEP
path = land['path'].copy()
for a, b, h, r in L.FLATS:                               # The trodden place where the climb begins, and the way to it.
    way = L.from_line(x, y, [(a, b), (a+3, b+1.2), (float(road(48.5)), 48.5)]); path = np.maximum(path, .92*(1-ramp((way-.55-.3*noise(x*.9, y*.9, 17))/1.3))); path = np.maximum(path, .9*(1-ramp((np.hypot(x-a, y-b)-1.3-.5*noise(x*.7, y*.7, 18))/1.4)))
ragged = 1.98+.62*fbm(x*.42, y*.42, 161)+.16*noise(x*1.5, y*1.5, 162); path = np.where((y > 5) & (np.abs(off) < 3.2), np.minimum(path, 1-ramp((np.abs(off)-ragged+.25)/.55)), path)        # Low grass creeps in from the sides in tongues.
path = np.where(y > 47, path*ramp((88-y)/10), path); steep = ramp((slope-52+16*fbm(x*.35, y*.35, 131))/14)
brink = ramp((nd.maximum_filter(slope, 5)-30)/14)*ramp((smooth-nd.uniform_filter(smooth, 9)-.02)/.12)*.22          # The edge over a bank is worn open.
bare = np.clip(np.maximum(steep, brink*(.5+.5*noise(x*.6, y*.6, 134))), 0, 1); dry = np.clip(.5+.55*fbm(x*.06, y*.06, 141)+.22*noise(x*.25, y*.25, 142)-.45*land['wet']+.25*ramp((slope-8)/15)*np.sign(-dx-.3*dy), 0, 1)
join = np.exp(-near/.45)*(near > 0)+(near == 0); sea = nd.distance_transform_edt(ground > .05)*STEP
beach = ramp((1.35+.35*fbm(x*.3, y*.3, 150)-smooth)/.5)*ramp((8-nd.distance_transform_edt(ground > .1)*0-nd.distance_transform_edt(ground > .0)*STEP)/2); beach = np.maximum(beach, land['beach']*ramp((1.5-smooth)/.3))
in_strip = ramp((7.5-lane)/1.)*(y > -4)*(y < 50); in_strip = np.maximum(in_strip, ramp((np.minimum(np.minimum(x+21, 5-x), np.minimum(y+2.5, 7-y)))/1.)); in_strip = np.maximum(in_strip, ramp((7-np.hypot(x+20, y-46.5))/1.))
def save(name, *parts): a = np.stack([np.clip(p, 0, 1) for p in parts], -1)[:-1, :-1]; a = nd.zoom(a, (2, 2, 1), order=1, grid_mode=True, mode='nearest'); Image.fromarray((a[::-1]*255).round().astype('uint8'), 'RGBA' if a.shape[2] == 4 else 'RGB').save(WORK/name)
save('place.png', path, seen, dry, bare); save('join.png', join, beach, in_strip)
up = np.stack([-dx, dy, np.ones_like(dx)], -1); up /= np.linalg.norm(up, axis=-1)[..., None]; save('slope.png', up[..., 0]*.5+.5, up[..., 1]*.5+.5, up[..., 2])
# The sea's own map: how far every place on the water is from what stands out of it, rocks too. 300 m around the middle, white is 32 m.
n = 1200; sx, sy = np.meshgrid((np.arange(n)+.5)*.25-150, 150-(np.arange(n)+.5)*.25); inside = (sx > -84) & (sx < 84) & (sy > -24) & (sy < 120); dry_land = np.zeros((n, n), bool)
j, i = ((sx+84)/STEP).round().astype(int).clip(0, 672), ((sy+24)/STEP).round().astype(int).clip(0, 576); dry_land[inside] = (np.maximum(ground, np.where(rock > -40, rock, -50))[i, j] > .02)[inside]; d = nd.distance_transform_edt(~dry_land)*.25
Image.fromarray((np.clip(np.sqrt(nd.gaussian_filter(d, .7)/32), 0, 1)*255).round().astype('uint8')).save(WORK/'shore.png')               # The root, so that the first metre has fine steps.
depth = np.full((n, n), -9.); depth[inside] = ground[i, j][inside]; 

# ------------------------------------------------ what stands on it
axes = (np.arange(-24, 120.1, STEP), np.arange(-84, 84.1, STEP)); G = RegularGridInterpolator(axes, ground, bounds_error=False, fill_value=-9)
def at(a, u, v): return a[((np.asarray(v)+24)/STEP).round().astype(int).clip(0, 576), ((np.asarray(u)+84)/STEP).round().astype(int).clip(0, 672)]
places = {}
def put(kind, u, v, size, lean=.6, sink=.02, tall=None, yaw=None, tip=0., color=None):
    n = len(u)
    if not n: return
    size = np.broadcast_to(size, n); yaw = rng.uniform(0, 6.28, n) if yaw is None else yaw; z = G((v, u))-sink*size; nx, ny = -at(dx, u, v)*lean+rng.normal(0, tip, n), -at(dy, u, v)*lean+rng.normal(0, tip, n); up = np.stack([nx, ny, np.ones(n)], -1); up /= np.linalg.norm(up, axis=1)[:, None]
    a = np.stack([np.cos(yaw), np.sin(yaw), np.zeros(n)], -1); a -= up*(a*up).sum(1)[:, None]; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(up, a); t = np.ones(n) if tall is None else tall; flip = lambda m: np.stack([m[:, 0], m[:, 2], -m[:, 1]], -1)
    X, Y, Z, O = flip(a)*size[:, None], flip(up)*(size*t)[:, None], -flip(b)*size[:, None], np.stack([u, z, -v], -1); c = np.ones((n, 3)) if color is None else color
    row = np.concatenate([X, Y, Z, O, c], 1); places.setdefault(kind, []).append(row)
def field(step, box=(-32, 14, -3, 54)): gx, gy = np.meshgrid(np.arange(box[0], box[1], step), np.arange(box[2], box[3], step)); u, v = (gx+rng.uniform(-.5, .5, gx.shape)*step).ravel(), (gy+rng.uniform(-.5, .5, gx.shape)*step).ravel(); k = at(in_strip, u, v) > rng.random(len(u)); return u[k], v[k]
def chance(p, *cols): k = rng.random(len(p)) < p; return [c[k] for c in cols]
def free(u, v): return ~at(on_rock | on_house, u, v) & (at(ground, u, v) > 1.0)
run_up = np.min([np.hypot(x-a, y-b)-r for a, b, h, r in L.FLATS], 0)
u, v = field(.26); k = free(u, v); u, v = u[k], v[k]; wild = .5+.55*fbm(u*.16, v*.16, 151)+.55*np.exp(-at(near, u, v)/.5)+.35*np.exp(-((at(lane, u, v)-3.4)/.8)**2)-.9*at(path, u, v)-.25*at(bare, u, v); away = ramp((at(run_up, u, v)+.2)/1.2)
p = np.clip((.45+.75*wild)*(at(path, u, v) < .42)*(1-.7*at(bare, u, v))*away*(at(slope, u, v) < 48), 0, 1); a, b, w = chance(p, u, v, wild); tall = (w > .72) & (at(lane, a, b) > 3.0) & (at(slope, a, b) < 40)
put('Wild', a[tall], b[tall], .7+.45*np.clip(w[tall]-.6, 0, .8)); put('Short', a[~tall], b[~tall], .75+.4*np.clip(w[~tall], 0, 1))
u, v = field(.17); k = free(u, v) & (at(near, u, v) < .55) & (at(near, u, v) > .05) & (at(path, u, v) < .75); u, v = u[k], v[k]; a, b = chance(np.full(len(u), .7), u, v); put('Short', a, b, rng.uniform(.7, 1.15, len(a)))          # Thickest at the foot of walls, stones and houses.
u, v = field(.2); off_ = u-road(v); k = free(u, v) & (np.abs(off_) < .5) & (v > 7); u, v, off_ = u[k], v[k], off_[k]; a, b = chance(np.exp(-(off_/.28)**2)*ramp(.55+.9*fbm(u*.35, v*.35, 153)), u, v); put('Short', a, b, rng.uniform(.38, .62, len(a)))  # The low strip between the ruts.
u, v = field(.3); nr = at(near, u, v); rough = at(on_rock & (rock > ground+.35), u, v); hr = at(hard, u, v); l = at(lane, u, v); k = free(u, v) & (at(path, u, v) < np.where(hr < .5, 1.1, .3)) & (l > 2.5) & (at(slope, u, v) < 48) & (at(run_up, u, v) > .9); u, v, hr, l = u[k], v[k], hr[k], l[k]
a, b = chance(1.5*np.exp(-((hr-.38)/.33)**2)*ramp(.72+1.3*fbm(u*.4, v*.4, 163)), u, v); m = rng.random(len(a)) < .55; put('Heath', a[m], b[m], rng.uniform(.6, 1.15, m.sum()), lean=.3, sink=.06); put('Wild', a[~m], b[~m], rng.uniform(.9, 1.25, (~m).sum()))         # A skirt of low bushes and tall grass at the foot of every big stone.
a, b = chance(.38*np.exp(-((hr-.45)/.25)**2)*ramp(1.4*fbm(u*.3, v*.3, 164)), u, v); put('Leaf', a, b, rng.uniform(.55, .9, len(a)), lean=.3)
u, v = field(.34); k = ~at(on_rock | on_house, u, v) & (at(ground, u, v) > 1.1) & (at(slope, u, v) > 36) & (at(slope, u, v) < 68) & (at(path, u, v) < .2) & (at(lane, u, v) > 2.6) & (at(run_up, u, v) > .9); u, v = u[k], v[k]
a, b = chance(.55*ramp(.55+1.5*fbm(u*.35, v*.35, 167)), u, v); m = rng.random(len(a)); put('Heath', a[m < .34], b[m < .34], rng.uniform(.6, 1.1, (m < .34).sum()), lean=.55, sink=.05); put('Wild', a[m > .42], b[m > .42], rng.uniform(.7, 1.05, (m > .42).sum()), lean=.45); k = (m >= .34) & (m <= .42); put('Leaf', a[k], b[k], rng.uniform(.5, .85, k.sum()), lean=.5)          # Banks grow over; bare earth shows between.
for q, side in ((13.5, -1), (33.2, 1), (36.6, -1), (40.5, -1)):      # Big clear leaves low beside the road, in three places.
    n = 9; v = q+rng.normal(0, .75, n); u = road(v)+side*rng.uniform(2.75, 3.5, n); k = free(u, v); put('Leaf', u[k], v[k], rng.uniform(.75, 1.15, k.sum()), lean=.3)
lib = np.load(WORK/'stones.npz'); tints = lib['paint']
def tint(n, warm=.35): c = tints[rng.integers(0, len(tints), n)]*1.55*rng.uniform(.75, 1.25, (n, 1)); return np.clip(c*(1-warm)+np.array([.23, .185, .155])*warm, 0, 1)
def pebbles(u, v, size, **more):
    kind = rng.integers(0, 6, len(u)); size = np.broadcast_to(size, len(u))
    for q in range(6): k = kind == q; put(f'Stone{q}', u[k], v[k], size[k], lean=.9, sink=more.get('sink', .25), tall=rng.uniform(.6, .9, k.sum()), tip=.12, color=tint(k.sum(), more.get('warm', .35)))
u, v = field(.16); l = at(lane, u, v); k = ~at(on_rock | on_house, u, v) & (at(ground, u, v) > .6); u, v, l = u[k], v[k], l[k]; a, b = chance(.30*np.exp(-((l-2.0)/.42)**2)*np.clip(.35+1.5*fbm(u*.5, v*.5, 155), 0, 1.5), u, v); pebbles(a, b, np.clip(.028*(1-rng.random(len(a)))**-.45, .028, .085))    # Kicked to the road's edges.
a, b = chance(.05*ramp((l-1.1)/.6)*(l < 2), u, v); pebbles(a, b, rng.uniform(.018, .034, len(a)), sink=.4)       # In the road itself only what his foot does not feel.
u, v = field(.15); k = ~at(on_rock | on_house, u, v) & (at(hard, u, v) < .6) & (at(ground, u, v) > .6); u, v = u[k], v[k]; a, b = chance(.28*np.exp(-at(hard, u, v)/.25), u, v); pebbles(a, b, np.clip(.025*(1-rng.random(len(a)))**-.5, .025, .09))         # At the foot of rock and wall.
u, v = field(.17, (-22, 6, -3, 8)); z = at(ground, u, v); k = ~at(on_rock & (rock > ground+.3) | on_house, u, v) & (at(beach, u, v) > .5) & (at(lane, u, v) > 2.5) & (z > -.9) & (at(seen, u, v) > .5); u, v, z = u[k], v[k], z[k]; back = ramp((z-.25)/.8)
a, b, q = chance(np.clip(.30+.5*back+.5*fbm(u*.5, v*.5, 157), .05, .9), u, v, back); size = np.clip((.045+.045*q)*(1-rng.random(len(a)))**-.42, .04, .11+.10*q); pebbles(a, b, size, sink=.3, warm=.12)                 # Large stones at the back, small below.
z_ = G((v, u)); k = (np.abs(z_-.46-.10*fbm(u*.6, v*.6, 158)) < .055); a, b = chance(np.full(k.sum(), .55), u[k], v[k]); m = rng.random(len(a)) < .35; put('Kelp', a[m], b[m], rng.uniform(.3, .6, m.sum()), lean=1., sink=.05, tall=rng.uniform(.3, .5, m.sum())); print('kelp', m.sum())
count = {k: len(np.concatenate(r)) for k, r in places.items()}; print('PLACED', count)
blob = b''; about = {}
for k, r in places.items(): r = np.concatenate(r).astype('f4'); about[k] = len(r); blob += r.tobytes()
(WORK/'places.bin').write_bytes(blob); (WORK/'places.json').write_text(json.dumps(about)); print('MAPS path %.0f m2, bare %.0f m2, beach %.0f m2, strip %.0f m2' % tuple((q > .5).sum()*STEP**2 for q in (path, bare, beach, in_strip)))
# Six of the real stones, as plain triangles with soft corners.
F = lib['faces']; out = []
for k in (3, 17, 41, 66, 90, 120):
    v = lib['at'][k].astype(float); c = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]]); no = np.zeros_like(v); [np.add.at(no, F[:, i], c) for i in range(3)]; no /= np.linalg.norm(no, axis=1)[:, None]; g = lambda m: np.stack([m[:, 0], m[:, 2], -m[:, 1]], -1)
    out.append(np.concatenate([g(v)[F[:, ::-1]], g(no)[F[:, ::-1]]], -1).astype('f4').tobytes())
(WORK/'pebbles.bin').write_bytes(b''.join(out))
if 'look' in sys.argv: s = np.stack([path, seen*.6+.2*ramp((ground)/.1), beach*.8+in_strip*.2], -1); Image.fromarray((np.clip(s, 0, 1)[::-1]*255).astype('uint8')).save(WORK/'maps.jpg')
