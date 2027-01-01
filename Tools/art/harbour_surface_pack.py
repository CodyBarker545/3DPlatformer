"""Step 5 of the harbour's surfaces, system Python: each patch's four pictures become two, as the shader reads them.

    python Tools/art/harbour_surface_pack.py [size]

<name>_a.png: color, and how high it stands. <name>_b.png: which way it faces, and how much sky it sees.
"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
WORK = Path('F:/PlatformerScratch/surf'); size = next((int(w) for w in sys.argv[1:] if w.isdigit()), 2048)
for name in ('Turf', 'Meadow', 'Dirt', 'Cobble', 'Shingle', 'Bank', 'Rock', 'Moss'):
    color, turn, high, shade = (np.asarray(Image.open(WORK/f'{name}_{k}.png').convert('RGB')).astype(float) for k in ('color', 'normal', 'height', 'shade')); low, top = np.percentile(high[..., 0], (1.5, 98.5)); high = np.clip((high[..., 0]-low)/(top-low), 0, 1)*255
    shade = shade[..., 0]/np.percentile(shade[..., 0], 97)*255; a = np.dstack([color, high]); b = np.dstack([turn[..., :2], shade])
    for part, mode, end in ((a, 'RGBA', 'a'), (b, 'RGB', 'b')): im = Image.fromarray(np.clip(part, 0, 255).round().astype('uint8'), mode); (im if size == im.width else im.resize((size, size), Image.BOX)).save(WORK/f'{name}_{end}.png')
    c = color/255; c = np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4); print('%-8s linear mean %s' % (name, c.reshape(-1, 3).mean(0).round(3)))
