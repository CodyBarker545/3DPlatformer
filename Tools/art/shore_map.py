"""Step 2 of the shore map: python Tools/art/shore_map.py PICTURE.png   (step 1 is shore_map.gd)

Writes ShoreMap.png, the distance to land that VillageSea.gdshader reads, and the rocks that waves strike in SeaSpray.tscn.
"""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ART = Path(__file__).resolve().parents[2] / "Game/Assets"
OUT = ART / "Materials/VillageArt/ShoreMap.png"
SPRAY = ART / "Props/VillageArt/SeaSpray.tscn"
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
sea=(a[...,0]>150)&(a[...,2]>150)&(a[...,1]<90)
wide=nd.binary_opening(sea,iterations=5); sea=wide|(sea&nd.binary_dilation(wide,iterations=4)) # Drops the thin gaps between hills.
land=nd.binary_opening(~sea,iterations=1)
Image.fromarray((np.clip(nd.gaussian_filter(nd.distance_transform_edt(~land)*.5,.8)/32,0,1)*255).round().astype('uint8')).save(OUT)
d=np.asarray(Image.open(OUT)).astype(float)/255*32
gz,gx=np.gradient(nd.gaussian_filter(d,3)); pts=[]
ys,xs=np.where((d>.25)&(d<.9)); order=np.random.default_rng(4).permutation(len(ys))
def at(x,z):
    i,j=int(round((z/300+.5)*600)),int(round((x/300+.5)*600)); return d[i,j] if 0<=i<600 and 0<=j<600 else 99
for k in order:
    i,j=ys[k],xs[k]; x,z=(j+.5)/600*300-150,(i+.5)/600*300-150; n=np.array([gx[i,j],gz[i,j]]); l=np.hypot(*n)
    if l<.15 or max(abs(x),abs(z))>140: continue
    n/=l
    if any(at(x+n[0]*s,z+n[1]*s)<1.0 for s in range(3,27,2)): continue          # Needs 26 m of open water in front.
    if np.hypot(x+22.4,z-14.2)<7: continue                                      # The lighthouse raft lands here.
    if z<8 and -45<x<50: continue                                              # The village beach stays calm.
    if any(np.hypot(x-p[0],z-p[1])<7 for p in pts): continue
    pts.append((x,z,np.arctan2(n[0],n[1])))
print(len(pts),'places')
V=', '.join(f'{x:.1f}, {a:.2f}, {z:.1f}' for x,z,a in pts)
text=SPRAY.read_text(encoding='utf-8')
SPRAY.write_text(re.sub(r'Places = PackedVector3Array\([^)]*\)',f'Places = PackedVector3Array({V})',text),encoding='utf-8',newline='\n')
