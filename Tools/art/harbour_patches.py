"""Step 2 of the harbour's surfaces: small square patches of real ground, modelled and then photographed straight from above, so that each repeats without a seam.

    D:/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P Tools/art/harbour_patches.py -- [Turf Meadow Dirt Cobble Shingle Bank Rock Moss] [save]

Everything in a patch is a mesh: each blade, stone, crumb and root. What sticks out on one side is put in again on the other side.
Writes color, normal, height and shade pictures to F:/PlatformerScratch/surf/<name>_*.png. "save" also keeps the meshes as <name>.blend there.
"""
import bpy, sys, time, numpy as np
from pathlib import Path
WORK = Path('F:/PlatformerScratch/surf'); SIZE = 2048; GRID = 900
TILE = dict(Turf=3.5, Meadow=4., Dirt=5., Cobble=5., Shingle=2.5, Bank=4., Rock=6., Moss=3.)        # Metres. The shader has the same numbers, in this order.
HIGH = dict(Turf=(-.03, .11), Meadow=(-.03, .26), Dirt=(-.05, .07), Cobble=(-.06, .26), Shingle=(-.03, .05), Bank=(-.16, .16), Rock=(-.3, .22), Moss=(-.03, .14))   # Lowest and highest place.
kit = np.load(WORK/'stones.npz'); STONES, TINTS, FACES = kit['at'].astype(float), kit['paint'].astype(float), kit['faces']
def lin(*c): c = np.array(c, float); return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def mix(a, b, t): return a+(b-a)*t
def ramp(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)

# ------------------------------------------------ bare ground that repeats: a grid one tile wide, every number of it taken round the edge
class Ground:
    def __init__(s, S, seed): s.S = S; s.r = np.random.default_rng(seed); u = (np.arange(GRID)+.5)*S/GRID; s.x, s.y = np.meshgrid(u, u, indexing='ij')
    def rough(s, size, power=2., stretch=(1, 1)):       # Uneven at every width below `size` metres; finer bumps are lower by `power`.
        f = np.fft.fftfreq(GRID, s.S/GRID); a, b = np.meshgrid(f*stretch[0], f*stretch[1], indexing='ij'); k = np.hypot(a, b); w = np.where(k > 0, 1/np.maximum(k, 1/size)**power, 0)*np.exp(-(1/size/np.maximum(k, 1e-9))**4*.5)
        h = np.fft.ifft2(np.fft.fft2(s.r.normal(size=(GRID, GRID)))*w).real; return h/h.std()
    def cells(s, n, warp=0.):                            # Distance to the nearest and the next of n points, and which it is.
        p = s.r.uniform(0, s.S, (n, 2)); wx, wy = (s.rough(.8)*warp, s.rough(.8)*warp) if warp else (0, 0); near = np.full((GRID, GRID), 9.); next_ = near.copy(); who = np.zeros((GRID, GRID), int)
        for i, (a, b) in enumerate(p):
            dx, dy = np.abs(s.x+wx-a) % s.S, np.abs(s.y+wy-b) % s.S; d = np.hypot(np.minimum(dx, s.S-dx), np.minimum(dy, s.S-dy)); new = d < near; next_ = np.where(new, near, np.minimum(next_, d)); who = np.where(new, i, who); near = np.where(new, d, near)
        return near, next_, who
    def at(s, a, x, y): return a[(np.asarray(x) % s.S/s.S*GRID).astype(int) % GRID, (np.asarray(y) % s.S/s.S*GRID).astype(int) % GRID]

def rounder(faces, n):                                   # Loop's rule for rounding a mesh, as one table of weights: every stone has the same corners.
    f = faces; edges = {}; near = [set() for _ in range(n)]
    for t in f.tolist():
        for a, b, c in ((t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1])): edges.setdefault((min(a, b), max(a, b)), []).append(c); near[a].add(b); near[b].add(a)
    old = np.zeros((n, n))
    for i, q in enumerate(near): k = len(q); w = (5/8-(3/8+np.cos(2*np.pi/k)/4)**2)/k; old[i, i] = 1-k*w; old[i, list(q)] = w
    mid = np.zeros((len(edges), n)); ids = {}
    for j, ((a, b), c) in enumerate(edges.items()): mid[j, [a, b]] = 3/8; mid[j, c] = 1/8; ids[a, b] = ids[b, a] = n+j
    new = [q for a, b, c in f.tolist() for q in ((a, ids[a, b], ids[c, a]), (b, ids[b, c], ids[a, b]), (c, ids[c, a], ids[b, c]), (ids[a, b], ids[b, c], ids[c, a]))]; return np.concatenate([old, mid]), np.array(new)
ONE, FACES1 = rounder(FACES, 42); TWO, FACES2 = rounder(FACES1, len(ONE)); ROUND = {0: (np.eye(42), FACES), 1: (ONE, FACES1), 2: (TWO@ONE, FACES2)}
made = []
def mesh(name, v, f, color, own, speckle, smooth=True):
    f = np.asarray(f); m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); k = f.shape[1]; m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel().astype('i4')); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i4'))
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); a = m.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(color, 0, 1), np.broadcast_to(np.asarray(speckle, float).reshape(-1, 1), (len(v), 1))], 1).astype('f4').ravel())
    a = m.attributes.new('Own', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(own, 'f4').ravel()); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); made.append(o); return o
def floor(g, h, color, speckle=.0):                      # The bare ground, a little wider than the tile.
    e = 40; i = np.arange(-e, GRID+e); n = len(i); a, b = np.meshgrid(i % GRID, i % GRID, indexing='ij'); u = (i+.5)*g.S/GRID; x, y = np.meshgrid(u, u, indexing='ij'); q = np.arange(n*n).reshape(n, n)
    mesh('ground', np.stack([x, y, h[a, b]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4), color[a, b].reshape(-1, 3), np.stack([x, y, x*0], -1).reshape(-1, 3), speckle)
def rounds(S, x, y, reach):                              # Every place, and again on the far side where it reaches over an edge.
    who, ox, oy = [], [], []
    for a in (-S, 0, S):
        for b in (-S, 0, S): k = np.nonzero((x+a > -reach) & (x+a < S+reach) & (y+b > -reach) & (y+b < S+reach))[0]; who.append(k); ox.append(np.full(len(k), a)); oy.append(np.full(len(k), b))
    return np.concatenate(who), np.concatenate(ox), np.concatenate(oy)
def stones(g, x, y, z, size, color, flat=.75, tip=.25, speckle=1., chip=0.):
    n = len(x); r = g.r; kind = r.integers(0, len(STONES), n); t = r.uniform(0, 6.28, n); c, s_ = np.cos(t), np.sin(t); p = STONES[kind]*np.stack([np.ones(n), r.uniform(.7, 1., n), np.broadcast_to(flat, n)*r.uniform(.8, 1.15, n)], -1)[:, None]
    if chip: p = p*(1+chip*r.normal(size=(n, 42, 1)))     # Broken stone: corners knocked in and out.
    lx, ly = r.normal(0, tip, (2, n)); p = np.stack([p[..., 0], p[..., 1], p[..., 2]+p[..., 0]*lx[:, None]+p[..., 1]*ly[:, None]], -1); p = np.stack([p[..., 0]*c[:, None]-p[..., 1]*s_[:, None], p[..., 0]*s_[:, None]+p[..., 1]*c[:, None], p[..., 2]], -1)*np.asarray(size)[:, None, None]
    size = np.broadcast_to(size, n); own = STONES[kind]*np.minimum(size, .2)[:, None, None]*9+(np.arange(n)[:, None, None] % 977)*3.1; who, ox, oy = rounds(g.S, x, y, .5); level = np.where(size > .045, 2, np.where(size > .011, 1, 0))*(not chip)
    for k in range(3):
        here = np.nonzero(level[who] == k)[0]; W, F = ROUND[k]; q = who[here]
        if len(q): v = (W@p[q]+np.stack([x[q]+ox[here], y[q]+oy[here], z[q]], -1)[:, None]).astype('f4'); mesh('stones', v.reshape(-1, 3), (F[None]+np.arange(len(q))[:, None, None]*len(W)).reshape(-1, 3), np.repeat(color[q], len(W), 0), (W@own[q]).reshape(-1, 3), speckle, not chip)
def packed(g, sizes, tight=.86, tries=40):               # Places for stones of falling size that hardly overlap.
    px, py, ps = np.zeros(0), np.zeros(0), np.zeros(0)
    for q in np.sort(sizes)[::-1]:
        for _ in range(tries):
            a, b = g.r.uniform(0, g.S, 2); dx, dy = np.abs(px-a), np.abs(py-b); d = np.hypot(np.minimum(dx, g.S-dx), np.minimum(dy, g.S-dy))
            if (d > tight*(ps+q)).all(): px, py, ps = np.append(px, a), np.append(py, b), np.append(ps, q); break
    return px, py, ps
def shore_tints(g, n, bright=1.75, soft=.25):            # Iron Cove's own stone colours, lifted: they were painted for a darker light.
    c = TINTS[g.r.integers(0, len(TINTS), n)]*bright*g.r.uniform(.72, 1.25, (n, 1)); return mix(c, c.mean(1, keepdims=True)*np.array([1.05, .99, .96]), soft)
def blades(g, x, y, z, way, long, wide, lean, root, tip):   # Each one a bent ribbon, three pieces long and folded along its middle.
    who, ox, oy = rounds(g.S, x, y, .45); n = len(who); t = np.array([0, .36, .72, 1.])[None]; way, long, wide, lean = way[who, None], long[who, None], wide[who, None], lean[who, None]
    out = long*np.sin(lean*t**.8*1.35)*(.35+.65*t)*t**.25; up = long*(t*np.cos(lean*.75)-.30*lean*t*t); w = wide*np.array([.75, 1., .72, .06])[None]; cx, cy = np.cos(way), np.sin(way); mx, my, mz = x[who, None]+ox[:, None]+cx*out, y[who, None]+oy[:, None]+cy*out, z[who, None]+np.maximum(up, -.01)
    left, right = np.stack([mx-cy*w, my+cx*w, mz+.25*w], -1), np.stack([mx+cy*w, my-cx*w, mz+.25*w], -1); mid = np.stack([mx, my, mz-.35*w], -1); v = np.stack([left, mid, right], 2); f = []
    for a in range(3):
        for b in range(2): f.append([a*3+b, a*3+b+1, a*3+b+4, a*3+b+3])
    c = mix(root[who, None], tip[who, None], ramp(t*1.1)[..., None]); mesh('blades', v.reshape(-1, 3), (np.array(f)[None]+np.arange(n)[:, None, None]*12).reshape(-1, 4), np.repeat(c[:, :, None], 3, 2).reshape(-1, 3), v.reshape(-1, 3)*0, 0.)
def clumps(g, count, each, spread, long, wide, lean, h, hue, wind=0., centre=True):
    r = g.r; n = count*each; cx, cy = r.uniform(0, g.S, (2, count)); big = r.gamma(6, 1/6, count); d = spread*np.sqrt(r.random(n))*np.repeat(big, each); a = r.uniform(0, 6.28, n); x, y = np.repeat(cx, each)+d*np.cos(a), np.repeat(cy, each)+d*np.sin(a)
    way = a+r.normal(0, .5, n); way = np.arctan2(np.sin(way)*(1-wind)+wind*.35, np.cos(way)*(1-wind)+wind); size = np.repeat(big, each)**.5*r.uniform(.7, 1.2, n); root, tip = hue(r, n, np.repeat(r.random(count), each), x, y)
    blades(g, x, y, g.at(h, x, y)-.004, way, long*size, wide*r.uniform(.75, 1.25, n), np.clip(lean+.5*d/spread*r.uniform(.5, 1, n)+r.normal(0, .12, n), .1, 1.45), root, tip)

# ------------------------------------------------ the patches
def turf():
    g = Ground(3.5, 1); h = .014*g.rough(.7)+.004*g.rough(.08); floor(g, h, mix(lin(.16, .19, .08), lin(.27, .24, .13), ramp(.5+.4*g.rough(.25))[..., None])); patch = g.rough(1.1)
    def hue(r, n, t, x, y):
        k = np.clip(.5+.22*g.at(patch, x, y)+(t-.5)*.7, 0, 1)[:, None]; tip = mix(lin(.34, .47, .15), lin(.56, .62, .24), k); tip = np.where(r.random((n, 1)) < .07, lin(.70, .63, .36), tip)*r.uniform(.85, 1.12, (n, 1)); return tip*np.array([.42, .46, .42]), tip
    clumps(g, 1500, 18, .075, .085, .0062, .62, h, hue, .25); clumps(g, 420, 22, .07, .125, .0065, .5, h, hue, .2)
    n = 1500; x, y = g.r.uniform(0, 3.5, (2, n)); q = np.repeat(np.arange(n), 3); a = np.tile([0, 2.09, 4.19], n)+np.repeat(g.r.uniform(0, 6, n), 3)            # Clover: three round leaves to a stalk.
    near = g.at(patch, x, y)[q] > .35; q, a = q[near], a[near]; tint = np.repeat(lin(.30, .47, .20)[None], len(q), 0)*g.r.uniform(.85, 1.2, (len(q), 1)); stones(g, x[q]+.013*np.cos(a), y[q]+.013*np.sin(a), g.at(h, x[q], y[q])+.055, np.full(len(q), .0125), tint, .25, .2, 0.)
def meadow():
    g = Ground(4., 2); h = .02*g.rough(.9)+.005*g.rough(.09); floor(g, h, mix(lin(.17, .17, .08), lin(.30, .25, .14), ramp(.5+.4*g.rough(.3))[..., None])); patch = g.rough(1.3)
    def hue(r, n, t, x, y):
        k = np.clip(.45+.25*g.at(patch, x, y)+(t-.5)*.8, 0, 1)[:, None]; tip = mix(lin(.33, .44, .16), lin(.60, .60, .27), k); straw = r.random((n, 1)) < np.clip(.17+.2*k, 0, 1); tip = np.where(straw, mix(lin(.62, .54, .30), lin(.78, .70, .46), r.random((n, 1))), tip)*r.uniform(.85, 1.12, (n, 1)); return tip*np.array([.38, .40, .38]), tip
    clumps(g, 900, 22, .10, .26, .0068, .85, h, hue, .5); clumps(g, 700, 16, .09, .15, .0075, .6, h, hue, .3)
def dirt():                                              # Large quiet areas of trodden earth. The stones lie in loose gatherings.
    g = Ground(5., 3); r = g.r; lump = g.rough(.9); fine = g.rough(.05, 1.6); wash = g.rough(.9, 2., (1, 3)); group = g.rough(1.3, 2.6); h = .009*lump+.0018*fine+.005*np.minimum(wash, 0)
    floor(g, h, mix(lin(.445, .375, .305), lin(.60, .52, .425), ramp(.5+.28*lump+.05*fine)[..., None])*(1+.045*fine[..., None]), .2)
    x, y, s = packed(g, np.clip(.028*(1-r.random(900))**-.5, .028, .13), 1.15, 12); keep = g.at(group, x, y)+r.normal(0, .25, len(x)) > .75; x, y, s = x[keep], y[keep], s[keep]; n = len(x); col = mix(shore_tints(g, n, 2.1, .55), lin(.56, .49, .43)[None], .45); stones(g, x, y, g.at(h, x, y)-s*.20, s, col, .55, .08)
    n = 9000; x, y = r.uniform(0, 5, (2, n)); keep = g.at(group, x, y)+r.normal(0, .45, n) > 1.0; x, y = x[keep], y[keep]; n = len(x); s = np.clip(.007*(1-r.random(n))**-.4, .007, .022); stones(g, x, y, g.at(h, x, y)+s*.1, s, mix(shore_tints(g, n, 2., .5), lin(.57, .50, .43)[None], .5), .7, .3)
    n = 9000; x, y = r.uniform(0, 5, (2, n)); keep = g.at(group, x, y)+r.normal(0, .8, n) > .2; x, y = x[keep], y[keep]; n = len(x); s = r.uniform(.003, .009, n); stones(g, x, y, g.at(h, x, y)+s*.1, s, mix(lin(.46, .385, .31), lin(.62, .54, .44), r.random((n, 1))), .8, .3, 0., .16)            # Crumbs of earth.
def cobble():
    g = Ground(5., 4); r = g.r; h = -.03+.012*g.rough(.6)+.004*g.rough(.05); floor(g, h, lin(.20, .18, .17)*(1+.25*g.rough(.04)[..., None]), .2)
    n = 9000; x, y = r.uniform(0, 5, (2, n)); s = r.uniform(.022, .05, n); stones(g, x, y, g.at(h, x, y)+r.uniform(-.01, .02, n), s, shore_tints(g, n, 1.5), .75, .35)
    x, y, s = packed(g, np.clip(.06*(1-r.random(1500))**-.50, .06, .25), .9, 30); n = len(x); stones(g, x, y, -.015+s*.42, s, mix(shore_tints(g, n, 2.0), lin(.60, .53, .50)[None], .22), .72, .18)
    n = 900; x, y = r.uniform(0, 5, (2, n)); s = r.uniform(.03, .06, n); stones(g, x, y, r.uniform(.0, .05, n), s, shore_tints(g, n, 2.0), .75, .4)
def shingle():
    g = Ground(2.5, 5); r = g.r; h = -.012+.006*g.rough(.4)+.002*g.rough(.03); floor(g, h, lin(.30, .265, .24)*(1+.2*g.rough(.03)[..., None]), .2)
    n = 16000; x, y = r.uniform(0, 2.5, (2, n)); s = r.uniform(.006, .016, n); stones(g, x, y, g.at(h, x, y)+r.uniform(-.002, .008, n), s, shore_tints(g, n, 1.8), .75, .35)
    x, y, s = packed(g, np.clip(.017*(1-r.random(1500))**-.5, .017, .06), .95, 16); n = len(x); stones(g, x, y, -.002+s*.35, s, shore_tints(g, n, 2.0), .68, .18)
def bank():                                              # Seen from the side: up is up. Crumbling earth in uneven steps, with roots and stones standing out of it.
    g = Ground(4., 6); r = g.r; lump = g.rough(.55, 1.9, (1, 1.6)); fine = g.rough(.05, 1.6); near, far, who = g.cells(90, .05); tilt = r.uniform(-.045, .045, 90)[who]; h = .032*lump+.004*fine+tilt*ramp((far-near)/.06); streak = g.rough(1., 2., (1, .35))
    c = mix(lin(.30, .235, .175), lin(.47, .375, .28), ramp(.5+.3*lump+.15*streak+4*tilt)[..., None])*(1+.08*fine[..., None]); floor(g, h, c, .2)
    x, y, s = packed(g, np.clip(.03*(1-r.random(420))**-.5, .03, .13), 1.3, 12); keep = g.at(g.rough(1.1), x, y) > .9; x, y, s = x[keep], y[keep], s[keep]; n = len(x); stones(g, x, y, g.at(h, x, y)+s*.05, s, mix(shore_tints(g, n, 1.6, .6), lin(.44, .36, .29)[None], .6), .7, .25)
    n = 9000; x, y = r.uniform(0, 4, (2, n)); s = r.uniform(.005, .02, n)*r.uniform(.5, 1, n); stones(g, x, y, g.at(h, x, y)+s*.2, s, mix(lin(.27, .20, .14), lin(.52, .40, .29), r.random((n, 1))), .8, .3, 0., .16)
    for k in range(150):                                 # Roots hang, wander and thin out.
        m = r.integers(9, 22); thick = r.uniform(.004, .013); way = -1.57+np.cumsum(r.normal(0, .28, m)); x = r.uniform(0, 4)+np.cumsum(np.cos(way))*.05; y = r.uniform(0, 4)+np.cumsum(np.sin(way))*.05; z = g.at(h, x, y)+thick*.6+.02*np.abs(np.sin(np.arange(m)*.7+k)); w = thick*np.linspace(1, .25, m); t = np.arange(6)*np.pi/3; tint = mix(lin(.33, .22, .14), lin(.62, .47, .32), r.random())
        ring = np.stack([x[:, None]-np.sin(way)[:, None]*np.cos(t)*w[:, None], y[:, None]+np.cos(way)[:, None]*np.cos(t)*w[:, None], z[:, None]+np.sin(t)*w[:, None]], -1); f = [[a*6+b, a*6+(b+1) % 6, a*6+6+(b+1) % 6, a*6+6+b] for a in range(m-1) for b in range(6)]
        for ox in (-4, 0, 4):
            for oy in (-4, 0, 4):
                v = ring.reshape(-1, 3)+(ox, oy, 0)
                if v[:, 0].max() > -.1 and v[:, 0].min() < 4.1 and v[:, 1].max() > -.1 and v[:, 1].min() < 4.1: mesh('root', v, f, np.repeat(tint[None], len(v), 0), v, 0.)
def rock():                                              # Hard old rock, worn round by ice: broad swells, a few long cracks, pits and crusts of lichen.
    g = Ground(6., 7); r = g.r; near, far, who = g.cells(13, .05); edge = far-near; open_ = ramp(.35+.9*g.rough(1.5)); swell = .05*g.rough(1.6, 2.4); tip = r.uniform(-.03, .03, 26)[who]; crack = np.exp(-(edge/.022)**2)*(.35+.65*open_); near2, far2, _ = g.cells(60, .02); small = np.exp(-((far2-near2)/.010)**2)*ramp(.8*g.rough(1.1)-.5)
    grain = g.rough(.06, 1.5); pits = np.minimum(g.rough(.035, .8)+1.5, 0); h = swell+tip*ramp(edge/.16)+.045*ramp(edge/.28)-.045*crack-.012*small+.0022*grain+.0035*pits
    broad = g.rough(1.2); c = mix(lin(.385, .345, .325), lin(.60, .545, .50), ramp(.5+.28*broad+.14*grain)[..., None]); c = mix(c, lin(.56, .44, .40), ramp(.35*g.rough(.9)-.05)[..., None]*.6); c = mix(c, lin(.22, .18, .17), np.clip(crack*.9+small*.5, 0, 1)[..., None]*.8)
    for tint, size, cut in (((.66, .65, .58), .10, 1.15), ((.66, .55, .29), .13, 1.55), ((.30, .31, .28), .09, 1.5)): blob = g.rough(size, 2.6)+.5*g.rough(.9); c = mix(c, lin(*tint), (ramp((blob-cut)/.18)*(.7+.1*grain)).clip(0, 1)[..., None]*.75); h = h+.0025*ramp((blob-cut)/.12)
    floor(g, h, c, .35)
def moss():
    g = Ground(3., 8); r = g.r; h = np.full((GRID, GRID), -.01)+.004*g.rough(.1); tone = np.zeros((GRID, GRID)); wob = g.rough(.12)
    for k in range(560):
        a, b = r.uniform(0, 3, 2); q = np.clip(.035*(1-r.random())**-.5, .035, .17); dx, dy = np.abs(g.x-a), np.abs(g.y-b); d = np.hypot(np.minimum(dx, 3-dx), np.minimum(dy, 3-dy))/q*(1+.07*wob); dome = q*.62*np.sqrt(np.clip(1-d*d, 0, 1))-.008; new = dome > h; h = np.where(new, dome, h); tone = np.where(new, r.random()*.6+.4*(1-d), tone)
    fuzz = g.rough(.02, .8); h = h+.0022*fuzz; floor(g, h, mix(lin(.23, .29, .09), lin(.52, .56, .20), np.clip(tone+.12*fuzz, 0, 1)[..., None]), 0.)

# ------------------------------------------------ the camera
def look(kind, S, low, high):                            # What the picture shows: color, direction, height or shade.
    m = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **v: (lambda n: ([setattr(n, a, b) for a, b in v.items()], n)[1])(t.nodes.new(k)); out, glow = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'); t.links.new(glow.outputs[0], out.inputs[0]); L = t.links.new; geo = N('ShaderNodeNewGeometry')
    if kind == 'normal': a = N('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5); L(geo.outputs['Normal'], a.inputs[0]); L(a.outputs[0], glow.inputs[0])
    if kind == 'height': s = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeMapRange'); L(geo.outputs['Position'], s.inputs[0]); L(s.outputs[2], q.inputs[0]); q.inputs[1].default_value = low; q.inputs[2].default_value = high; L(q.outputs[0], glow.inputs[0])
    if kind == 'shade': d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); L(d.outputs[0], out.inputs[0])       # White under an even white sky: what is dark is hidden from it.
    if kind == 'color':
        col, own = N('ShaderNodeAttribute', attribute_name='Col'), N('ShaderNodeAttribute', attribute_name='Own'); L(col.outputs['Color'], glow.inputs[0]); last = col.outputs['Color']
        def over(size, lo, hi, tint, much, warp=0.):      # Specks and pale veins, each stone its own.
            nonlocal last
            n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = size; n.inputs['Detail'].default_value = 4; n.inputs['Distortion'].default_value = warp; L(own.outputs['Vector'], n.inputs['Vector']); r = N('ShaderNodeMapRange'); L(n.outputs[0], r.inputs[0])
            if warp: d = N('ShaderNodeMath', operation='SUBTRACT'); d.inputs[1].default_value = .5; e = N('ShaderNodeMath', operation='ABSOLUTE'); L(n.outputs[0], d.inputs[0]); L(d.outputs[0], e.inputs[0]); L(e.outputs[0], r.inputs[0])
            r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; k = N('ShaderNodeMath', operation='MULTIPLY'); L(r.outputs[0], k.inputs[0]); k2 = N('ShaderNodeMath', operation='MULTIPLY'); k2.inputs[1].default_value = much; L(col.outputs['Alpha'], k.inputs[1]); L(k.outputs[0], k2.inputs[0]); x = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY' if max(tint) < .7 else 'MIX'); x.inputs[0].default_value = 0; L(k2.outputs[0], x.inputs[0]); L(last, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); last = x.outputs[2]
        over(2.2, .42, .68, (.62, .58, .60), .8); over(9., .52, .62, (.55, .52, .52), .6); over(16., .60, .68, (.74, .71, .68), .35); over(.9, .012, .0, (.78, .74, .70), .55, .6); L(last, glow.inputs[0])
    return m
def shoot(name):
    S = TILE[name]; s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = 1.; s.cycles.max_bounces = 0
    s.cycles.device = 'CPU'                               # The graphics card hung twice between two pictures, and this is as quick.
    cam = bpy.data.objects.new('above', bpy.data.cameras.new('above')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = S; cam.location = (S/2, S/2, 3); s.collection.objects.link(cam); s.camera = cam; s.render.resolution_x = s.render.resolution_y = SIZE; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.view_settings.look = 'None'
    w = s.world = bpy.data.worlds.new('sky'); w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (1, 1, 1, 1)
    for kind, rays in (('color', 12), ('normal', 12), ('height', 8), ('shade', 40)):
        m = look(kind, S, *HIGH[name]); [(o.data.materials.clear(), o.data.materials.append(m)) for o in made]; s.cycles.samples = rays; s.view_settings.view_transform = 'Standard' if kind == 'color' else 'Raw'; s.render.image_settings.color_depth = '16' if kind == 'height' else '8'; s.render.filepath = str(WORK/f'{name}_{kind}.png'); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    words = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in [w for w in words if w in TILE] or TILE:
        t = time.time(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]; made.clear(); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]; [bpy.data.materials.remove(m) for m in list(bpy.data.materials)]; globals()[name.lower()](); top = [max(c[2] for c in o.bound_box) for o in made]; n = sum(len(o.data.polygons) for o in made); shoot(name); print('PATCH %-8s %d faces, highest %.3f, %.0f s' % (name, n, max(top), time.time()-t), flush=True)
        if 'save' in words: bpy.ops.wm.save_as_mainfile(filepath=str(WORK/f'{name}.blend'), compress=True)
