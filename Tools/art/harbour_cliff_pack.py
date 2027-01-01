"""Step 3 of the harbour's west cliff, version 3: sections, broken rock and the new ground behind them as files Godot can read. Ordinary Python.

Where the sections lie is read from the wedge file. Their beds always run on into one another: the lean of a turned section is corrected, and its height follows from its place.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
import harbour_cliff_rock as R
WORK = Path('F:/PlatformerScratch/cliff'); DIP = .245; SIZE = 1.15; PILE = 20.3
HOLD = {'Tall': (4, -7), 'Shoulder': (-3, -7)}      # The point of the sculpt that is held. Where it goes is read from the wedge file.
turn = lambda a: np.stack((a[:, 0], a[:, 2], -a[:, 1]), 1)          # Blender's axes to Godot's.
def to_srgb(a): a = np.clip(a, 0, 1); return np.where(a < .0031308, a*12.92, 1.055*a**(1/2.4)-.055)
def save(a, name): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('u1')).save(WORK/name)
def placed(hold, to, deg, lift=0):
    c, n = np.cos(np.radians(deg)), np.sin(np.radians(deg)); M = np.zeros((3, 3)); M[0] = (SIZE*c, -SIZE*n, 0); M[1] = (SIZE*n, SIZE*c, 0)
    t = np.array((*to, 0.))-M@np.array((*hold, 0.)); M[2] = DIP*M[0]+np.array((-SIZE*DIP, 0, SIZE)); t[2] = DIP*t[0]+PILE+lift; return M, t      # z-.245x is then the same pile of beds for every section.
if __name__ == '__main__':
    shape = json.loads((WORK/f'shape_{sys.argv[1]}.json').read_text()); where = {k: placed(HOLD[k], p[:2], p[2], shape['lift']) for k, p in shape['sections'].items()}; about = {'sections': {}, 'wedges': []}; blob = []
    for name, (M, t) in where.items():
        if not (WORK/f'{name}.npz').exists(): continue
        G = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.))); B = G@M@G.T; about['sections'][name] = {'basis': B.T.ravel().tolist(), 'at': (G@t).tolist(), 'corners': []}
        if not (WORK/f'{name}_color.png').exists() or (WORK/f'{name}_color.png').stat().st_mtime < (WORK/f'{name}.npz').stat().st_mtime:
            d = np.load(WORK/f'{name}.npz'); n = d['pic_normal']*2-1; l = np.linalg.norm(n, axis=2, keepdims=True); miss = (l[..., 0] < .5) | (l[..., 0] > 1.5); n = np.where(miss[..., None], 0, n/np.maximum(l, 1e-4)); print('  found no rock: %.2f%% of the picture' % (miss.mean()*100)); save(turn(n.reshape(-1, 3)).reshape(n.shape)*.5+.5, f'{name}_normal.png')
            big = d['pic_color'].shape[0]; grown = np.asarray(Image.fromarray(np.clip(d['pic_turf'][..., 0], 0, 1).astype('f4')).resize((big, big), Image.BICUBIC)); save(np.dstack((to_srgb(d['pic_color']), grown)), f'{name}_color.png'); e = d['pic_shade'][..., 0]; e = np.pad(e, 1, 'edge'); e = sum(np.roll(np.roll(e, i, 0), j, 1)*(2-abs(i))*(2-abs(j)) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1]/16; save(e, f'{name}_shade.png')
        d = np.load(WORK/f'{name}.npz'); parts = []
        for k in range(3):
            v, nn, u = turn(d[f'v{k}']), turn(d[f'n{k}']), d[f'u{k}'].copy(); u[:, 1] = 1-u[:, 1]; a = np.hstack((v, nn, u)).astype('f4').reshape(-1, 3, 8)[:, ::-1].reshape(-1, 8); parts.append(a.tobytes()); about['sections'][name]['corners'].append(len(a))      # Godot's front faces turn the other way.
        (WORK/f'{name}.bin').write_bytes(b''.join(parts)); print(name, [c//3 for c in about['sections'][name]['corners']])
    ax, ay, z = R.ground(shape); from scipy.interpolate import RegularGridInterpolator; whole = np.load(R.ROOT/'SourceAssets/Levels/Village/HarbourCliff_v03_ground.npz')['z'][192:, :385]; look = RegularGridInterpolator((np.arange(24, 120.1, .25), np.arange(-84, 12.1, .25)), whole, bounds_error=False, fill_value=0); look2 = RegularGridInterpolator((ay, ax), z, bounds_error=False, fill_value=0)
    ground_at = lambda x, y: np.where(np.asarray(y) >= 48, look2(np.stack(np.broadcast_arrays(y, x), -1)), look(np.stack(np.broadcast_arrays(y, x), -1)))
    v, q, d, n = R.make(shape, where, ground_at); no = R.flat(v, q)
    way, far = R.climb(d, n, ground_at, where); print('climb: %d of 9 steps found' % far, ' '.join('(%.1f, %.1f, %.1f)' % tuple(p) for p in way))
    def put(name, t, o): a = np.dstack((turn(t.reshape(-1, 3)).reshape(-1, 3, 3)[:, ::-1], turn(o.reshape(-1, 3)).reshape(-1, 3, 3)[:, ::-1])).astype('f4'); blob.append(a.tobytes()); about['wedges'].append([name, len(a)*3])
    t = np.concatenate((v[q[:, [0, 1, 2]]], v[q[:, [0, 2, 3]]])); o = np.repeat(np.concatenate((no, no))[:, None], 3, 1); keep = t[:, :, 2].max(1) > ground_at(t[:, :, 0].mean(1), t[:, :, 1].mean(1))-1.2; put('Rock', t[keep], o[keep])
    t, o, count = R.slabs(shape, d, n, ground_at, way); put('Fallen slabs', t, o); print('rock triangles', int(keep.sum()), 'slabs', count)
    np.savez(WORK/f"rock_{shape['option']}.npz", v=v, q=q, ax=ax, ay=ay, z=z, climb=np.array(way))
    about['beside'] = {'x': float(ax[0]), 'y': float(ay[0]), 'step': .5, 'size': list(z.shape)}; (WORK/'beside.bin').write_bytes(np.stack((z, z-whole[96::2, ::2])).astype('f4').tobytes())
    cols = int(np.searchsorted(ax, -12+.01)); z = z[:, :cols].astype('f4'); x, y = np.meshgrid(ax[:cols], ay); z = np.vstack((z[:1]-.35, z)); y = np.vstack((y[:1]-.6, y)); x = np.vstack((x[:1], x)); gy, gx = np.gradient(z.astype(float), .5); gy[:2] = gy[2]; no = np.dstack((-gx, np.ones_like(z), gy)); no /= np.linalg.norm(no, axis=2, keepdims=True)
    about['ground'] = list(z.shape); blob.append(np.dstack((x, z, -y, no)).astype('f4').tobytes()); (WORK/'mass.bin').write_bytes(b''.join(blob)); (WORK/'cliff.json').write_text(json.dumps(about)); print('packed', shape['title'])
