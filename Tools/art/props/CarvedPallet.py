"""The fish-plant pallet: seven uneven boards on three chunky skids, one of them orange. Dead level on top at 0.376 m.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedPallet.py -- [outfolder]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import Prop, K, SPOT, PX, SIZE, WOOD, PAINT_B, IRON, Z, look

p = Prop("CarvedPallet", 66)
TOP = .376
edges = [-1.331, -.95, -.55, -.15, .15, .55, .95, 1.331]


def edge(i, u):
    if i in (0, 7):
        return edges[i] + .007*np.sin(3*u+i)
    return edges[i] + .014*u*np.cos(i*3) + .008*np.sin(3*u+i*4)


def slat(i, tone):
    # Map the shared wood atlas onto a level face. Extra cuts on one board
    # let its split run through the end grain as well as the top.
    name = "plank" + str([0,2,1,0,2,1,2][i])
    t = K[name]
    S,N,Q,kinds,U = t.grid((.124 if i == 0 else 9, 1.14), 1)
    uv = []
    for q,(axis,sign) in zip(Q,kinds):
        x,y,lo,turn = SPOT[name, f"{axis}{sign:+d}"]
        v = U[q]-lo
        uv.append(([x,y] + (v[:,::-1] if turn else v)*PX)/SIZE)
    V = S - N*t.r + N*t.r/np.max(abs(N),axis=1)[:,None]
    u,h,w = np.round(2*V/[t.L,t.T,t.W],5).T
    low = (1-h)*.5
    gap = .020 + .004*np.cos(i*2+u*3)
    left = edge(i,u) + (gap if i else 0)
    right = edge(i+1,u) - (gap if i<6 else 0)
    x = left + (right-left)*(w+1)/2
    # Each shoulder starts beyond the original solid. Leave a longer
    # overhang at alternating ends and shear the sawn faces.
    shoulder = 1.129+.004*np.sin(i*5+u)+.003*w*np.cos(i)
    y = np.where(abs(u)>.96, np.sign(u)*shoulder, u*1.13)
    y += np.sign(u)*(abs(u)>.99)*(.018+.008*np.sin(i*4+w*2+u))
    shade = 1-.26*(abs(w)>.99)
    if i == 0:
        # Gather the two lips of the split around the centre cut.
        end = u < -.96
        x = np.where(end & (abs(w)<.6), -1.15+.094*w, x)
        y += .38*(end & (w==0))
        shade -= .81*(end & (w==0))
    # Round over the end grain outside the landing. Offset the rings
    # from plank to plank, so the cuts do not all look identical.
    z = TOP-low*(.132+.012*np.sin(4*u+i)+.008*w)
    z -= .017*(abs(u)>.99)*(1-low)
    for j,(axis,sign) in enumerate(kinds):
        if axis==0:
            center = np.mean([uv[n] for n,k in enumerate(kinds) if k==(axis,sign)],axis=(0,1))
            uv[j] = center+(uv[j]-center)*.68 + .005*np.sin(i*4+sign)
    # Recede at the underside, leave the entire standing face level.
    x -= .013*w*(abs(w)>.99)*np.minimum(1,low*3)
    y += u*(abs(u)>.99)*np.minimum(1,low*3)*(.010+.012*np.sin(i+w*2))
    P = np.c_[x,y,z]
    code = PAINT_B if i==1 else WOOD
    p.add(P,Q,tone,code+.25,np.array(uv),"deck",shade)
    top = np.array([k==(1,1) for k in kinds])
    base = P.copy()
    base[:,2] = TOP-(.132+.012*np.sin(4*u+i)+.008*w)
    base[:,0] -= .013*w*(abs(w)>.99)*(low==0)
    base[:,1] += u*(abs(u)>.99)*(low==0)*(.010+.012*np.sin(i+w*2))
    p.add(base,Q[top,::-1],tone,WOOD+.25,np.array(uv)[top,::-1],"underside",.78)


for i,tone in enumerate([.46,.81,.22,.67,.36,.96,.57]):
    slat(i,tone)

# Three solid runners, with low recessed ties holding them square.
for j,(x,skew,width) in enumerate([(-1.11,.036,.344),(.02,-.042,.30),(1.11,.025,.326)]):
    p.wood("post"+str(j),(x,0,.163),(skew,1,0),-Z,(2.208,.201,width),tone=.15+.08*j)
    P = p.P[-1]
    P[:,2] = np.clip(P[:,2],.076,.263)
for j,y in enumerate([-.991,.982]):
    p.wood("post"+str(j),(0,y,.049),(1,.017*(-1)**j,0),-Z,(2.56,.101,.249),tone=.24)
    p.P[-1][:,2] = np.maximum(0,p.P[-1][:,2])

# Clinched iron, folded back against the end grain.
for s in [-1,1]:
    for x,k in [(-1.066,1),(.29,1),(1.12,-1)]:
        path = [(x,1.10*s,.323),(x,1.15*s,.332),(x+.034*k,1.154*s,.317),
                (x+.096*k,1.137*s,.292)]
        p.cord(path,.034,5,.048,IRON,.13)
        p.nail((x+.078*k,1.151*s,.302),(.3*k,s,-.4),.032,5)

# A torn length of net twine looped round the exposed middle runner.
p.rope([(-.16,-.92,.21),(-.158,-1.105,.17),(-.09,-1.126,.136),
        (.128,-1.127,.17),(.224,-1.096,.19),(.235,-1.01,.142),
        (.20,-1.098,.092),(.11,-1.129,.084),(-.14,-1.13,.18),
        (-.196,-1.132,.121),(-.29,-1.131,.114),(-.42,-1.12,.123),
        (-.5,-1.083,.115)],.055,pitch=.22,sides=4,step=.05)
p.solid_box((0,0,TOP/2),(2.6,2.24,TOP))
def fit(P):
    # Compress just the protruding tips without flattening their caps.
    d = abs(P[:,1])
    P[:,1] = np.sign(P[:,1])*np.where(d>1.15,1.15+(d-1.15)*.36,d)
    P[:,2] = np.where(P[:,2]<.012,0,P[:,2])
    return P


p.finish(fit,reach=.30,darkest=.32)
look(p.name,weathered=1.,silver="95856f",under="754528",wood="845736",
     grime="37241c",moss="656342",rust="843e22",half_long=1.13,
     nails_at="v-1.12,0.02,1.11",paint_b="db672c",rope_low="086467",rope_high="36c9bb",
     iron="332327",iron_edge="594345",rusty=.78,worn=.91,salt=.45,damp=.55,damp_height=.19,depth=.94)


