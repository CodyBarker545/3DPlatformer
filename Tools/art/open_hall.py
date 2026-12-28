"""Bake the rolling headlands surrounding Village. Run from project root, then bake_open_hall.gd."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter

out = Path("Temp")
rng = np.random.default_rng(617)
z, x = np.mgrid[-256:256, -256:256]

def smooth(a, b, v):
    t = np.clip((v-a)/(b-a), 0, 1)
    return t*t*(3-2*t)

def noise(scale):
    f = gaussian_filter(rng.normal(size=x.shape), scale)
    return f/f.std()

def dome(cx, cz, w, d):
    return np.exp(-(((x-cx)/w)**2 + ((z-cz)/d)**2))

# Bare granite crowns above spruce-filled folds, with channels between the capes.
folds = noise(10)*2.6 + noise(3)*.95 + noise(1)*.31
upland = (31 + 23*dome(-36,-105,36,26) + 33*dome(80,-121,42,43)
          + 14*dome(19,-86,18,29) + 14*dome(124,-39,30,30) + folds)
rim = np.maximum(-z-68, x-94)
north = upland * smooth(0,15,rim) * smooth(-99,-58,x+folds) * smooth(100,17,z+folds)
north *= smooth(240,155,np.hypot(x,z))
west = (42*dome(-129,-16,42,54) + 24*dome(-154,42,45,27)
        + 13*dome(-100,19,22,22) + folds) * smooth(-77,-92,x)
south = (23*dome(-81,156,47,23) + 18*dome(-11,176,70,32)
         + 29*dome(124,127,47,29) + folds*.82) * smooth(91,114,z)
h = np.maximum.reduce([north,west,south])-6
slope = np.hypot(*np.gradient(h))
exposed = smooth(.47,1.0,slope+.19*noise(6)+.08*noise(1))
stone = np.maximum(exposed, smooth(5,1,h))
brush = smooth(-1.3,1.5,noise(6)+.25*noise(1))
def mix(a,b,t):
    return np.array(a)+(np.array(b)-a)*t[...,None]
grass = mix([55,102,77],[165,174,74],brush)
rose = mix([97,67,84],[198,133,109],smooth(-1,1,noise(3)+.5*np.sin(.56*h+.19*x)))
rgb = mix(grass,rose,stone)
rgb *= (.94+.06*noise(1))[...,None]
rgba = np.dstack([rgb,np.full_like(h,140)])
h.astype('<f4').tofile(out/'hall.height')
np.clip(rgba,0,255).astype('uint8').tofile(out/'hall.color')
