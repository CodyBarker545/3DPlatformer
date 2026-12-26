"""The cargo platform that swings over the water: a flat deck of crooked boards on skids, hung from four rope slings and a rusty hook. He rides it, so the landing is dead level at 0.47 m.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedCargo.py -- [outfolder]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from prop_kit import Prop, X,Y,Z, WOOD,IRON,ROPE,PAINT_A,PAINT_B,PAINT_C, K,light,look,unit,frames,curve

p=Prop("CarvedCargo",72,stands=False)
# Matched wandering seams. Push the rounded shoulders outside the landing.
seams=[-2.01,-1.54,-1.09,-.49,.015,.47,1.06,1.49,2.01]
def edge(i,x):
    return seams[i]+(0 if i in (0,8) else .029*x*np.sin(i*4)+.037*np.cos(x*2+i))

for i,tone in enumerate([.61,.89,.32,.77,.52,.94,.42,.69]):
    name='plank'+str([2,0,1,2,1,0,2,1][i])
    t=K[name]
    _,Q,uv,N,S,H=light(name)
    # Undo rounding to find common grid coordinates on adjacent atlas faces.
    V=S-N*t.r
    V+=N*t.r/np.max(abs(N),axis=1)[:,None]
    x,h,w=np.round(V/[t.L/2,t.T/2,t.W/2],5).T
    u=x*2.008
    a=(w+1)*.5
    y=edge(i,u)*(1-a)+edge(i+1,u)*a
    # End splits, bevels and crooked lower edges. The face itself is dead level.
    low=np.clip((1-h)*.86,0,1)
    xx=u+np.sign(u)*low*(abs(x)>.98)*(.041+.033*np.sin(y*13+i+x))
    yy=y+low*w*np.where(((i==0)&(w<0))|((i==7)&(w>0)),.038,-.018)
    z=.47-(1-h)*(.098+.011*np.sin(u*2+i)+.008*y)
    P=np.c_[xx,yy,z]
    code={1:PAINT_A,3:PAINT_C,4:PAINT_A,6:PAINT_A}.get(i,WOOD)
    p.add(P,Q[:,::-1],tone,code-.25,uv[:,::-1],'deck',shade=1-.39*(abs(w)>.99))
    # Close below with the same perimeter as the foot of each board.
    bottom=np.c_[u+np.sign(u)*(abs(x)>.98)*(.041+.033*np.sin(y*13+i+x)),
                 y+w*np.where(((i==0)&(w<0))|((i==7)&(w>0)),.038,-.018),
                 .47-2*(.098+.011*np.sin(u*2+i)+.008*y)]
    p.add(bottom,Q[H=='1+1'],tone,WOOD-.25,uv[H=='1+1'],'soffit',shade=.78)

for j,(x,lean) in enumerate([(-1.64,.041),(-.07,-.034),(1.68,-.026)]):
    p.wood('post'+str(j),(x,0,.145),(lean,1,0),-Z,(4.13,.314,.46),tone=.21)
    p.P[-1][:,2]=np.maximum(0,p.P[-1][:,2])
for s in [-1,1]:
    p.wood('trim1',(0,1.988*s,.267),(1,.006*s,.009*s),s*Y,(4.14,.15,.19),PAINT_B,.62)
    for x in [-1.62,0,1.66]:
        p.nail((x,2.052*s,.27),s*Y,.041,6)

# Rope with three raised lobes and darker valleys.
def line(C,r,n,code=ROPE,tone=.6,twist=False,label='rope'):
    C=np.array(C)
    _,A,B=frames(C)
    k=np.arange(n)[None,:]
    th=k*2*np.pi/n+np.arange(len(C))[:,None]*(.88 if twist else 0.)
    crest=(k%2) if twist else np.ones_like(k)
    radius=r*(.72+.28*crest)
    P=C[:,None]+(radius*np.cos(th))[:,:,None]*A[:,None]+(radius*np.sin(th))[:,:,None]*B[:,None]
    p.add(P.reshape(-1,3),p.tube_quads(len(C),n),np.tile(.18+.68*crest,len(C)).ravel() if twist else tone,code,label=label)

top=np.array([.035,0,3.89])
def foot(x,y): return np.array([1.89*x,1.89*y,.43])
for x in (-1,1):
    for y in (-1,1):
        F=foot(x,y)
        D=unit(top-F)
        A=unit([y,-x,0])
        B=np.cross(D,A)
        line(np.linspace(F+.28*D,top,38),.092,6,twist=True)
        # Bight around the corner, leading back to a two-turn hitch and tucked tail.
        loop=[F+.30*D-.012*A,[x*1.66,y*2.070,.42],[x*1.72,y*2.065,.19],
              [x*1.96,y*1.95,.085],[x*2.065,y*1.77,.15],[x*2.062,y*1.65,.41],F+.26*D+.128*A]
        if x*y<0: loop[1:-1]=loop[-2:0:-1]
        line(curve(loop,.128),.061,5)
        ang=np.linspace(0,4.62*np.pi,21)
        hitch=[F+D*(.24+.017*j)+.125*(np.cos(t)*A+np.sin(t)*B) for j,t in enumerate(ang)]
        hitch.extend([F+.41*D+.211*B-.085*A,F+.26*D+.115*B+.09*A,F+.14*D+.21*B+.19*A])
        line(hitch,.069,6,twist=True,label='hitch')
        p.turned(hitch[-1],hitch[-1]-hitch[-2],[(.068,-.064),(.069,.012),(.001,.014)],6,PAINT_A,label='whipping')

# Open guard net on the same side as before.
def net(u,v):
    return (1-v)*foot(1,u)+v*top-Z*.119*(1-u*u)*min(1,v*9)
for v in np.linspace(.13,.54,4):
    line([net(u,v) for u in np.linspace(-1,1,7)],.028,5,tone=.52,label='net')
for u in np.linspace(-1,1,7)[1:-1]:
    line([net(u,v) for v in [0,.13,.27,.4,.54]],.028,5,tone=.64,label='net')

line([[.22*np.cos(t),0,4.07+.23*np.sin(t)] for t in np.linspace(-2.99,1.52,14)]+[[0,0,4.43]],.081,6,IRON,.31,label='hook')
p.turned((0,0,4.51),Z,[(.02,-.19),(.17,-.14),(.20,.08),(.14,.17),(.01,.18)],9,IRON,label='block')
for i in range(3):
    line([(.13*np.cos(t)*(1-i%2),.13*np.cos(t)*(i%2),4.836+i*.277+.187*np.sin(t)) for t in np.linspace(0,2*np.pi,11)],.05,5,IRON,.44,label='chain')

def fit(P):
    for k,b in enumerate((2.128,2.117)):
        v=P[:,k]
        P[:,k]=np.interp(v,[v.min(),-2.01,2.01,v.max()],[-b,-2.01,2.01,b])
    return P
p.finish(fit,reach=.34,darkest=.32)
look('CarvedCargo',fixed_wear=True,weathered=1.,silver="93846e",under="785238",wood="79563d",grime="35291e",moss="606441",rust="743922",half_long=2.,nails_at="v-1.64,-0.07,1.68",paint_c="a8452f",paint_a="2f8a86",paint_b="39734b",rope_low="3f2716",rope_high="c79a5e",iron_edge="746157",rusty=1.,worn=.62,salt=.44,damp=.55,damp_height=.28,depth=1.23)
