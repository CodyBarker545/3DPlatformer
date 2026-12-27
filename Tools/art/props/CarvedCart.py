"""Wharf rail cart. RailCart.tscn owns the box, including the bumpers."""
import os
import sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prop_kit as kit
from prop_kit import Prop, X, Y, Z, WOOD, IRON, PAINT_A, PAINT_B, SPOT, PX, SIZE, look

p = Prop('CarvedCart', 74, stands=False)
seams = [-1.72,-1.43,-1.07,-.57,-.18,.33,.68,1.11,1.43,1.72]


def edge(i, y):
    if i in (0,9):
        return seams[i]
    return seams[i]+.021*y*np.sin(3.7*i)+.019*np.cos(2*y+2.4*i)


# The seam shoulders meet at ride height. A dark bevel on either side
# continues down into a real open joint underneath.
def plank(i, tone):
    buffer = i in (0,8)
    code = PAINT_A if i in (2,6) else WOOD
    # Same stations along every seam. Only the end grain below
    # the walkable plane is sawn back by unequal amounts.
    rows = [-1,-.958,-.75,-.55,.01,.51,.72,.958,1]
    # Clockwise in the x,z section, travelling along +y.
    shape = [(-1,0),(-.81,0),(.81,0),(1,0),(.948,.24),(.91,.81),
             (.75,1),(-.73,1),(-.92,.81),(-.94,.23)]
    rings = []
    for t in rows:
        end = abs(t)==1
        y = t*1.101
        a,b = edge(i,y),edge(i+1,y)
        ring = []
        for w,h in shape:
            x = (a+b+(b-a)*w)*.5
            yy = y
            if end and h:
                yy += t*h*(.037*np.sin(3*i+t+.9*w)-.036)
                if buffer:
                    yy = t*(1.104-.018*h-.012*abs(w))

            if buffer and w*(i-4)>3:
                x += np.sign(w)*(.036+.009*np.sin(6*y+i))*min(1,h*4)
            depth = .386+.021*np.sin(3*y+i) if buffer else .169+.014*np.cos(4*y+i)-.055*np.exp(-((abs(x)-.95)/.30)**4)
            if end and h>0:
                x += (.012 if w<0 else -.012)*min(1,h*5)
            ring.append([x,yy,.90-depth*h])
        if end:
            cap = np.array(ring)
            cap[:,1] = t*np.minimum(1.114,abs(cap[:,1])+.018)
            cap[:,0] += np.array([.028,.013,-.012,-.026,-.019,-.020,-.011,.013,.018,.022])
            cap[:,2] += np.array([-.034,-.017,-.021,-.036,-.013,.011,.021,.024,.01,-.015])
            rings.extend([cap,ring] if t<0 else [ring,cap])
        else:
            rings.append(ring)
    P = np.array(rings)
    n = len(shape)
    uvx,uvy,lo,turn = SPOT['wall'+str([2,6,5,0,2,5,6,0,2][i]),'1+1']
    def atlas(x,y):
        return ([uvx,uvy]+np.stack([y,x] if turn else [x,y],-1)*PX)/SIZE
    Q = p.tube_quads(len(P),n)
    # Map the width of the face, then wrap onto the underside.
    U = np.tile([.034,.088,.524,.578,.49,.14,.08,.53,.44,.12],len(P))
    V = P.reshape(-1,3)[:,1]+1.79+.12*np.sin(i)
    shade = np.tile([.23,1,1,.23,.73,.85,.8,.8,.85,.73],len(P))
    # Darken the crease but keep the bevel catching sunlight.
    shade[:n] = shade[-n:] = [.65,.98,.95,.66,.82,.85,.75,.75,.8,.88]
    band = np.isin(np.arange(len(Q))//n,[3,6]) & buffer
    for mask,paint in [(~band,code),(band,PAINT_B)]:
        q = Q[mask]
        if len(q):
            p.add(P.reshape(-1,3),q,tone,paint+.25,atlas(V[q],U[q]),'boards',shade)
    for k in (0,-1):
        q = np.array([[0,1,7,9],[1,2,6,7],[2,3,4,6],[4,5,6,4],[7,8,9,7]])
        if k==0:
            q = q[:,::-1]
        v = P[k]
        uvx,uvy,_,turn = SPOT['plank'+str(i%3),'0+1' if k else '0-1']
        u = (v[:,0]-v[:,0].min())/np.ptp(v[:,0])
        h = (v[:,2]-v[:,2].min())/np.ptp(v[:,2])
        end_uv = atlas(.023+.53*u[q],.014+.112*h[q])
        p.add(v,q,tone,code+.25,end_uv,'ends',shade=[.68,.96,.98,.76,.91,.88,.74,.74,.88,.96])


for i,t in enumerate([.09,.78,.88,.99,.64,.90,.7,.94,.16]):
    plank(i,t)


def beam(x,y,z,half,width,height,metal=False):
    # Side rails and cast journal blocks. The ends of the long
    # timbers die inside the buffers. No internal caps there.
    section = np.array([(1,.72),(.75,1),(-.76,1),(-1,.73),
                        (-1,-.72),(-.75,-1),(.76,-1),(1,-.73)])
    stations = [-1,-.81,.8,1] if metal else [-1,-.8,-.5,.04,.51,.82,1]
    rings = []
    for t in stations:
        u = x+t*half
        scale = .84 if metal and abs(t)==1 else 1
        v,w = section.T*scale
        rings.append(np.c_[u+0*v,y+width*v+.009*np.sin(3*u+y),z+height*w+.013*np.cos(3*u+y)])
    P = np.vstack(rings)
    q = p.tube_quads(len(rings),8)
    if metal:
        cap = np.array([[0,1,2,3],[0,3,4,7],[4,5,6,7]])
        q = np.vstack((q,cap[:,::-1],cap+24))
        p.add(P,q,np.tile([.35,.64,.52,.23,.34,.66,.85,.44],4),IRON,label='journal')
    else:
        ox,oy,_,turn = SPOT['wall2','1+1']
        h = np.tile([.48,.56,.11,.18,.45,.53,.054,.107],len(rings))
        u = P[:,0]+1.84
        uv = ([ox,oy]+np.stack([h,u] if turn else [u,h],-1)*PX)/SIZE
        p.add(P,q,.075,WOOD-.25,uv[q],'frame')


for s in (-1,1):
    beam(0,s*.465,.585,1.49,.163,.216)
    for x in (-.95,.95):
        beam(x,s*.48,.371,.225,.172,.165,True)
    # Straps around the frame, visible between the wheels.
    for x in (-.38,.38):
        points = [(x+.018*s,.59*s,.398),(x,.628*s,.43),(x-.014,.633*s,.68),(x-.02,.61*s,.779)]
        if s<0:
            points.reverse()
        p.strap(points,[s*Y]*4,.115,.033)
        p.turned((x-.007,s*.65,.532),s*Y,[(.039,-.022),(.04,.01),(.027,.021),(0,.021)],6,IRON,(1,),.34,'rivet')
    for x in (-1.582,1.582):
        p.turned((x,s*1.09,.70),s*Y,[(.076,-.045),(.074,.004),(.054,.019),(0,.019)],7,IRON,(1,),.31,'stud')
    p.turned((s*.95,0,.36),Y,[(.086,-.71),(.086,.71)],12,IRON,tone=.40,label='axle')

centers = [np.zeros(3)]


def wheel(x,s):
    origin = np.array([x,s*.82,.36])
    centers.append(origin)
    start = len(p.C)
    axis = s*Y
    # Inner lip clears the inside rail edge at .755. The tread
    # bears directly on the rail head at .345 above the sleepers.
    p.turned(origin,axis,[(.251,-.103),(.388,-.155),(.417,-.137),(.417,-.089),
                        (.36,-.069),(.36,.115),(.341,.135),(.267,.135),
                        (.248,.111),(.251,-.103)],24,IRON,(2,5,6),.22,'rim')
    rim = p.C[-1][:,0].reshape(-1,24)
    rim[4] = .55
    rim[8] = .31
    p.turned(origin,axis,[(.077,-.165),(.127,-.10),(.129,.105),(.109,.139),
                          (.081,.139),(.079,.164)],12,IRON,(2,4),.34,'boss')
    p.turned(origin,axis,[(.084,.137),(.087,.18),(.067,.20),(0,.20)],8,IRON,(1,),.56,'pin')
    for a in np.arange(6)*np.pi/3+.17*x:
        radial = X*np.cos(a)+Z*np.sin(a)
        cross = np.cross(radial,axis)
        section = [(-1,-.6),(-.65,-1),(.65,-1),(1,-.6),(1,.6),(.65,1),(-.65,1),(-1,.6)]
        v = [origin+r*radial+axis*(.019+.065*u)+cross*w*v
             for r,w in [(.116,.046),(.265,.038)] for u,v in section]
        p.add(v,p.tube_quads(2,8),np.tile([.2,.3,.44,.81,.81,.44,.3,.2],2),IRON,label='spokes')
    # Temporary tag carried through the kit's occlusion pass.
    for c in p.C[start:]:
        c[:,1] += len(centers)-1


for x in (-.95,.95):
    for s in (-1,1):
        wheel(x,s)

for uv in p.U:
    if np.all(uv==.97):
        uv[:] = [[.96,.96],[.99,.96],[.99,.99],[.96,.99]]

make_mesh = kit.mesh


def split(name,P,Q,uv,cols,weld=False):
    import bpy
    color = cols['Color']
    tag = color[:,1].astype(int)
    color[:,1] -= tag
    mat = bpy.data.materials.new("Cart")
    triangles = Q[:,[[0,1,2],[2,3,0]]].reshape(-1,3)
    tex = uv[:,[[0,1,2],[2,3,0]]].reshape(-1,3,2)
    a,b,c = P[triangles].transpose(1,0,2)
    valid = np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8
    # Include corners in the visibility test so a partially exposed
    # spoke or supporting timber is not cut off at its midpoint.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(P.tolist(),triangles[valid].tolist(),all_triangles=True)
    dirs = [Vector(d).normalized() for d in np.random.default_rng(1).normal(size=(40,3))]
    def visible(points):
        a,b,c = map(Vector,points)
        normal = (b-a).cross(c-a).normalized()
        mid = (a+b+c)/3
        ways = [w if w.dot(normal)>0 else -w for w in dirs]
        for pt in [mid]+[mid.lerp(v,.72) for v in [a,b,c]]:
            o = pt+normal*.002
            if any(tree.ray_cast(o,w)[0] is None for w in ways):
                return True
        return False
    valid[valid] = [visible(f) for f in P[triangles[valid]]]
    print("Cart export triangles",valid.sum())
    assert valid.sum() <= 6000
    for k,center in enumerate(centers):
        sel = valid & (tag[triangles[:,0]]==k)
        used,idx = np.unique(triangles[sel],return_inverse=True)
        obj = make_mesh('Wheel'+str(k) if k else 'RailCart',P[used]-center,
                        idx.reshape(-1,3),tex[sel],{'Color':color[used]},False)
        obj.data.materials.append(mat)
        if k:
            # Keep the machined annulus flat between its two bevels.
            d = P[used]-center
            radius = np.hypot(d[:,0],d[:,2])
            normals = np.zeros_like(d)
            outer = np.isclose(abs(d[:,1]),.135) & (radius>.24)
            normals[outer,1] = np.sign(center[1])
            normals[outer,0] = d[outer,0]*np.where(radius[outer]>.3,.88,-.98)
            normals[outer,2] = d[outer,2]*np.where(radius[outer]>.3,.88,-.98)
            normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1.e-8)
            obj.data.normals_split_custom_set_from_vertices(normals.tolist())
            obj.parent = main
            obj.location = center
            obj.select_set(True)
        else:
            main = obj
    return main


try:
    kit.mesh = split
    p.finish(reach=.27,darkest=.34)
finally:
    kit.mesh = make_mesh

look(p.name,fixed_wear=True,weathered=.19,wood='763823',grey_wood='bc8046',
     silver='c68a52',under='75341e',paint_a='276f70',paint_b='d5bd90',
     iron='1f3043',iron_edge='849cb2',rough_iron=.29,rusty=.43,rust='873e20',
     half_long=1.10,nails_at='v-0.48,0.48,99',depth=.56,worn=.85,salt=.21,damp=.12,damp_height=.24)
