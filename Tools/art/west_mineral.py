"""Bake a seamless 4 m ironstone relief. RG slope, B mineral tone, A joint shade."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
N=1024
rng=np.random.default_rng(5723)
y,x=np.mgrid[:N,:N].astype(float)/N
def field(n,m=None):
    return map_coordinates(rng.standard_normal((m or n,n)),[y*(m or n),x*n],mode='grid-wrap',order=3)
def joint(n,m,warp):
    points=rng.random((n*m,2))*[n,m]
    grid=np.stack(((x+warp*.39)*n,(y+warp)*m),axis=-1)
    ds,ix=cKDTree(points,boxsize=[n,m]).query(grid,k=2)
    return ds[:,:,1]-ds[:,:,0],rng.uniform(-1,1,n*m)[ix[:,:,0]]
def sat(v): return np.clip(v,0,1)
f=field(9)*.009+field(31)*.0027+field(81)*.0014+field(200)*.00065
a,panels=joint(4,7,f)
b,flakes=joint(12,17,f*.5)
c,grit=joint(35,45,f*.25)
grain=field(48)*.37+field(110)*.27+field(245)*.23+field(490)*.15
layers=np.abs(np.sin((y+f*.67)*np.pi*16))
split=np.exp(-a*31)*sat(.6+.44*field(5))
chips=np.exp(-b*19)*sat(.36+.5*field(11))
hair=np.exp(-c*13)*sat(.5+.41*field(19))
veins=np.exp(-layers*10)*sat(.45+.51*field(9,19))
h=3.9*panels+1.6*flakes+.49*grit-7*split-3.6*chips-hair-2.6*veins+1.85*grain+1.4*field(20,54)
h=gaussian_filter(h,.92,mode="wrap")
dx=(np.roll(h,1,1)-np.roll(h,-1,1))*.5
dy=(np.roll(h,1,0)-np.roll(h,-1,0))*.5
length=np.sqrt(dx*dx+dy*dy+2.6)
tone=.51+.075*panels+.048*flakes+.12*grain+.083*field(6)+.05*field(4,18)
occlusion=1-.59*split-.39*chips-.18*hair-.3*veins-.10*sat(gaussian_filter(h,6,mode="wrap")-h)
data=np.stack((.5+.5*dx/length,.5+.5*dy/length,tone,occlusion),axis=-1)
Image.fromarray((sat(data)*255+.5).astype('uint8')).save(Path(__file__).resolve().parents[2]/'Game/Assets/Props/OpenHall/WestMineral.png')
