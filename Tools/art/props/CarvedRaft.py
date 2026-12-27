"""Barrel raft. The scene owns its box. Keep the full 4.4 x 3.4 landing at 1.27."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import Prop, K, light, look, curve, SIZE, PX, SPOT, X, Y, Z, WOOD, PAINT_A, PAINT_B, IRON, ROPE

p = Prop("CarvedRaft", 48, stands=False)
# Matched edges, including the two sides of a seam. Round down beyond the box.
seams = [-2.202,-1.74,-1.15,-.68,-.055,.52,1.06,1.69,2.202]
def edge(i, x):
    x = np.clip(x,-1.705,1.705)
    return seams[i] + (0 if i in (0, 8) else .044*np.sin(i*4+1.25*x)+.026*x*np.cos(i))

for i, tone in enumerate([.91,.65,.94,.87,.88,.32,.56,.92]):
    name = 'plank'+str([2,0,1,2,0,1,0,2][i])
    t = K[name]
    _, Q, uv, N, S, H = light(name)
    V = S-N*t.r+N*t.r/np.max(abs(N),axis=1)[:,None]
    x,h,w = np.round(V/[t.L/2,t.T/2,t.W/2],5).T
    # Let the ends project past the collision box by different amounts.
    length = np.where(x>0,[.018,.074,.033,.081,.010,.042,.068,.012][i],
                      [.081,.036,.074,.013,.046,.020,.070,.029][i])
    u = x*1.706 + np.sign(x)*(abs(x)>.98)*(length+.008*w*np.cos(i+x))
    y = edge(i,u)*(1-w)/2+edge(i+1,u)*(1+w)/2
    outside = ((i==0)&(w<0))|((i==7)&(w>0))
    def board(h):
        k = np.clip((1-h)*1.45,0,1)
        xx = u+np.sign(u)*k*(abs(x)>.98)*(.024+.017*np.sin(y*6+i+x*3))
        yy = y+k*w*np.where(outside,.018,-.034)
        return np.c_[yy,-xx,1.27-(1-h)*(.128+.007*np.sin(u*1.9+i)+.003*y)]
    code = {1:PAINT_A,5:PAINT_B,6:PAINT_A}.get(i,WOOD)
    # The quieter house siding has just one shallow cut per board.
    top = H=='1+1'
    ox,oy,_,turn = SPOT['wall'+str([0,2,6,5,0,6,2,5][i]),'1+1']
    along = 1.85+u[Q]
    width = .31+.28*w[Q]
    mapped = np.stack([width,along] if turn else [along,width],-1)
    uv = uv.copy()
    uv[top] = ([ox,oy]+mapped[top]*PX)/SIZE
    p.add(board(h),Q[:,::-1],tone,code+.25,uv[:,::-1],'deck',shade=(1-.74*(abs(w)>.99))*(1-.17*(abs(x)>.99)))
    sel = H=='1+1'
    p.add(board(-1),Q[sel],tone,WOOD+.25,uv[sel],'bottom',shade=.7)


def barrel(side,row):
    origin = [1.173*side,1.113*row,.486]
    axis, across = side*X, side*Y
    n = 16
    a = np.arange(n)*2*np.pi/n + p.r.uniform(-.035,.035,n) + p.r.uniform(-.2,.2)
    out = np.outer(np.cos(a),across)+np.outer(np.sin(a),Z)
    tone = p.r.uniform(.015,.31,n)
    def radius(x):
        return .573-.131*(x/1.009)**2
    def ring(x,r):
        return origin + np.asarray(x)[...,None]*axis + np.asarray(r)[...,None]*out
    def stave(x):
        return ring(x,radius(x))
    def skin(rings, code, tones, label, shade=1.):
        p.add(np.vstack(rings),p.tube_quads(len(rings),n),
              np.broadcast_to(tones,(len(rings),n)).flatten(),code,label=label,
              shade=np.broadcast_to(shade,(len(rings),n)).flatten())

    def timber(rings):
        # The short lips beyond the outer hoops continue the rim colours.
        if np.max(abs((rings[0]-origin)@axis))>.99 or np.max(abs((rings[-1]-origin)@axis))>.99:
            skin(rings,WOOD-.25,tone,'lip',.87)
            return
        # A hairline joint occupies the last centimetre of each stave.
        A = np.array(rings)
        B = np.roll(A,-1,axis=1)
        C = .945*B+.055*A
        for start,end,k in [(A,C,1.),(C,B,.43)]:
            v = np.stack([start,end],axis=2)
            j = np.arange(len(rings)*2*n).reshape(-1,n,2)[:-1,:,0].ravel()
            q = np.stack([j,j+1,j+1+2*n,j+2*n],1)
            p.add(v.reshape(-1,3),q,np.tile(np.repeat(tone,2),len(rings)),WOOD-.25,
                  label='staves',shade=.88*k)
    ends = {s:s*(1.009+p.r.uniform(-.020,.020,n)) for s in (-1,1)}
    last = stave(ends[-1])
    for h in [-.822,-.476,.476,.822]:
        x = h+.020*np.sin(a+row+h)+.009*np.cos(3*a+side)
        dents = .005*np.sin(3*a+row)+p.r.uniform(-.004,.004,n)
        painted = side==-1 and row==-1 and h==.822
        rings = [stave(x-.076),ring(x-.057,radius(x-.057)+.029+dents),
                 ring(x+.057,radius(x+.057)+.029+dents),stave(x+.076)]
        timber([last,stave(0),rings[0]] if h==.476 else [last,rings[0]])
        # Separate the broad metal face from its two bevels.
        for k,levels in enumerate([[.14,.74],[.27,.35],[.78,.11]]):
            skin(rings[k:k+2],PAINT_A-.25 if painted else IRON,np.array(levels)[:,None],'hoop')
        last = rings[-1]
    timber([last,stave(ends[1])])
    for sign,x in ends.items():
        rim = [stave(x),ring(x,.385),ring(sign*.929,.381)]
        skin(rim[::sign],WOOD-.25,tone+.29,'rim',np.array([.96,.91,.48])[::sign,None])
        # Flat recessed circular head built from four planks.
        angle = p.r.uniform(-.8,.8)
        U = across*np.cos(angle)+Z*np.sin(angle)
        V = np.cross(sign*axis,U)
        for j in range(4):
            lo = -.402+.201*j
            v = lo+np.array([0,.017,.102,.184,.201])
            w = np.sqrt(.414**2-v*v)
            grid = [[origin+sign*axis*.937+U*k*b+V*c for k in (-1,1)] for b,c in zip(w,v)]
            p.sheet(grid,WOOD+.25,[.63,.39,.67,.50][j],shade=np.repeat([.42,1,1,1,.42],2),label='head')

for side in [-1,1]:
    for row in [-1,0,1]:
        barrel(side,row)

# Three ridges wind continuously around each closed sling.
for s in [-1,1]:
    half = [(0,-.06),(1.10,-.06),(1.36,-.028),(1.59,.11),(1.72,.32),(1.74,.56),
            (1.76,.94),(1.782,1.18),(1.738,1.286),(1.57,1.313)]
    path = half+[(0,1.313)]+[(-y,z) for y,z in half[:0:-1]]+[half[0]]
    C = curve([(s*1.176+.019*y*s+.028*np.sin(3*z+s),y,z) for y,z in path],.142)
    # Keep the unlit straight run under the barrels economical.
    C = C[(C[:,2]>-.045) | (abs(C[:,1])>1.05) | (abs(C[:,1])<.01)]
    T = np.gradient(C,axis=0)
    T[0] = T[-1] = C[1]-C[-2]
    T /= np.linalg.norm(T,axis=1,keepdims=True)
    A = np.cross(T,X)
    A /= np.linalg.norm(A,axis=1,keepdims=True)
    B = np.cross(T,A)
    k = np.arange(9)[None,:]
    th = 2*np.pi*(k/9+np.linspace(0,9,len(C))[:,None])
    crest = (k%3!=0)
    r = .055+.019*crest
    P = C[:,None]+(r*np.cos(th))[...,None]*A[:,None]+(r*np.sin(th))[...,None]*B[:,None]
    P[:,:,2] = np.clip(P[:,:,2],-.0877,1.376)
    # Split each twisted quad along its shorter diagonal.
    p.add(P.reshape(-1,3),np.roll(p.tube_quads(len(C),9),1,axis=1),np.tile(.08+.70*crest,len(C)).ravel(),ROPE,label='lash')

for uv in p.U:
    if np.all(uv==.97):
        uv[:] = [[.96,.96],[.99,.96],[.99,.99],[.96,.99]]

def fit(P):
    P[:,2] = np.maximum(-.0877,P[:,2])
    for i,b in enumerate((2.208,1.803)):
        v = P[:,i]
        a = (2.202,1.705)[i]
        P[:,i] = np.interp(v,[v.min(),-a,a,v.max()],[-b,-a,a,b])
    return P

# Keep the original mesh and node names while exporting to CarvedRaft.glb.
# The kit resets Blender, so set the name at mesh construction.
import prop_kit
make_mesh = prop_kit.mesh
def raft_mesh(name,*args,**kw):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P,Q,uv,colors = args
    # The kit tests nearby occlusion. Also test long rays through the
    # narrow channels between barrels before discarding buried surfaces.
    triangles = Q[:,[[0,1,2],[2,3,0]]].reshape(-1,3)
    tree = BVHTree.FromPolygons(P.tolist(),triangles.tolist(),all_triangles=True)
    dirs = [Vector(v).normalized() for v in np.random.default_rng(10).normal(size=(48,3))]
    def exposed(points):
        a,b,c = map(Vector,points)
        normal = (b-a).cross(c-a).normalized()
        mid = (a+b+c)/3
        ways = [w if w.dot(normal)>0 else -w for w in dirs]
        for point in [mid]+[mid.lerp(v,.5) for v in [a,b,c]]:
            o = point+normal*.002
            if any(tree.ray_cast(o,w)[0] is None for w in ways):
                return True
        return False
    keep = np.array([exposed(q) for q in P[triangles]])
    # The landing must remain continuous even directly below a sling.
    keep |= np.all(abs(P[triangles,2]-1.27)<1e-6,axis=1)
    print('Exporting',int(keep.sum()),'triangles after removing buried faces')
    used,idx = np.unique(triangles[keep],return_inverse=True)
    return make_mesh('BarrelRaft',P[used],idx.reshape(-1,3),uv[:,[[0,1,2],[2,3,0]]].reshape(-1,3,2)[keep],{'Color':colors['Color'][used]},**kw)
prop_kit.mesh = raft_mesh
try:
    p.finish(fit,reach=.32,darkest=.32)
finally:
    prop_kit.mesh = make_mesh
look('CarvedRaft',fixed_wear=True,weathered=.2,wood='733623',grey_wood='b87b43',silver='c08a52',under='75341e',
     paint_a='287573',paint_b='bca880',rope_low='512b18',rope_high='c99251',iron='263448',iron_edge='718ca1',
     rough_iron=.31,rusty=.15,rust='843e20',half_long=1.7,nails_at='v-1.1,1.1,99',depth=.53,worn=.58,salt=.29,damp=.45,damp_height=.32)
