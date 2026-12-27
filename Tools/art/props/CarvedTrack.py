"""Wharf track. Local X repeats every four metres in PropYard."""
import os
import sys
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prop_kit as kit
from prop_kit import Prop, IRON, WOOD, PAINT_A, PX, SIZE, SPOT, Z, Y, look

p = Prop('CarvedTrack', 22)
p.solid_box((0,0,.07),(4,2.2,.14))
# centre, half width, skew, two sawn lengths, honey
ties = [(-1.68,.204,.047,1.108,1.148,.73),
        (-1.04,.172,-.062,1.142,1.079,.28),
        (-.35,.222,.016,1.083,1.128,.88),
        (.31,.194,.072,1.124,1.089,.54),
        (1.02,.212,-.05,1.095,1.143,.34),
        (1.69,.189,-.022,1.137,1.103,.81)]


def centre(i,y):
    x,w,k,*_ = ties[i]
    return x+k*y+.018*np.sin(i*2.3+3*y)


def half(i,y):
    return ties[i][1]+.014*np.cos(4*y+i)


def sleeper(i):
    x,w,k,left,right,tone = ties[i]
    stations = [-left,-left+.039,-1.024,-.93,-.71,-.616,-.27,.06,.38,.616,.71,.93,1.024,right-.039,right]
    rings = []
    for j,y in enumerate(stations):
        tip = j in (0,len(stations)-1)
        top = .14 + (.012*np.sin(5*y+3*i) if abs(y)<.6 else 0)
        a = half(i,y)
        r = .038+.011*np.cos(6*y+2*i)
        # Open bottom below deck. The top is cut away under each foot.
        section = [(-a,-.019),(-a,.087),(-a+.012,top-.016),(-a+r,top),
                   (a-.039,top),(a-.009,top-.022),(a,.073),(a,-.019)]
        ring = []
        for u,h in section:
            v = y
            if tip:
                v -= np.sign(y)*(.015+.014*np.sin(i+9*u+4*h))
                u *= .89
                h -= max(0,h)*(.14+.075*np.sin(i+10*u))
            ring.append((centre(i,y)+u,v,h))
        rings.append(ring)
    P = np.vstack(rings)
    Q = p.tube_quads(len(rings),8)
    Q = np.array([q for j,q in enumerate(Q) if j%8!=7 and not (j%8==3 and j//8 in (2,3,4,9,10,11))])
    code = PAINT_A if i==3 else WOOD
    def atlas(key,u,v):
        a,b,_,turn = SPOT[key]
        return ([a,b]+np.stack([v,u] if turn else [u,v],-1)*PX)/SIZE
    uv = atlas(('wall'+str(i),'1+1'),P[:,1]+1.71,
               np.tile([.24,.11,.057,.035,.566,.538,.476,.35],len(rings)))
    # Two shoulders of exposed timber to either side of each spike.
    extra = []
    for j in (2,4,9,11):
        v = (stations[j]+stations[j+1])*.5
        mid = centre(i,v)+.026*np.cos(3*i+v)
        index = len(P)
        for k in (j,j+1):
            l = k*8+3
            for u in (mid-.051,mid+.051):
                t = (u-P[l,0])/(P[l+1,0]-P[l,0])
                P = np.vstack([P,P[l]*(1-t)+P[l+1]*t])
                uv = np.vstack([uv,uv[l]*(1-t)+uv[l+1]*t])
        l = j*8+3
        extra.extend([[l,index,index+2,l+8],[index+1,l+1,l+9,index+3]])
    Q = np.vstack([Q,extra])
    p.add(P,Q,tone,code+.25,uv[Q],'sleepers')
    for j in (0,-1):
        V = np.array(rings[j])
        cap = np.array([[0,1,6,7],[1,2,5,6],[2,3,4,5]])
        if j==0:
            cap = cap[:,::-1]
        uv = atlas(('plank'+str(i%3),'0+1' if j else '0-1'),
                   .30+(V[:,0]-V[:,0].mean())*1.23,.026+.79*V[:,2])
        p.add(V,cap,tone,code+.25,uv[cap],'endgrain',.89)


for i in range(len(ties)):
    sleeper(i)


def rail(y):
    side = [(.110,.140,.19),(.110,.167,.32),(.099,.180,.48),
            (.044,.192,.32),(.026,.207,.18),(.026,.252,.26),
            (.036,.268,.32),(.058,.279,.44),(.061,.322,.34),
            (.055,.338,.74),(.044,.345,1)]
    profile = side+[(-a,b,c) for a,b,c in reversed(side)]
    stations = [-2,-1.45,-.72,0,.71,1.14,1.345,1.36,1.375,1.58,2] if y<0 else [-2,-1.45,-.72,0,.71,1.37,2]
    P = [(x,y+a,b) for x in stations for a,b,c in profile]
    n = len(profile)
    Q = p.tube_quads(len(stations),n)
    tone = np.tile([c for a,b,c in profile],(len(stations),1))
    Q = Q[Q[:,0]%n!=n-1]
    if y<0:
        # Narrow wear line over the fishplate. Keep the running plane level.
        tone[6,8:14] *= .46
        Q = np.array([q for q in Q if not (5<=q[0]//n<9 and 15<=q[0]%n<=17)])
    p.add(P,Q,tone.ravel(),IRON,label='rail')
    # Omit the foot underside facing the deck and the end faces at joins.
    for i in range(len(ties)):
        for s in (-1,1):
            v = y+s*.157
            x = centre(i,v)+.026*np.cos(3*i+v)
            # Forged square spike with a sloped lip bearing on the foot.
            # The buried stem and inside cheek against the rail are omitted.
            outline = [(.11,.14),(.204,.14),(.213,.195),(.203,.225),
                       (.18,.238),(.109,.236),(.088,.217),(.088,.1824),(.11,.167)]
            if s<0:
                outline = outline[::-1]
            rings = []
            for t in (-1,-.68,.68,1):
                ring = []
                for a,b in outline:
                    end = abs(t)==1
                    u = x+t*(.051+.011*(b-.14)/.10)
                    if end and b>.19:
                        a = .15+(a-.15)*.81
                        b = .14+(b-.14)*.84
                    ring.append((u,y+s*a,b))
                rings.append(ring)
            q = p.tube_quads(4,9)
            q = q[~np.isin(q[:,0]%9,[0,7,8])]
            cap = np.array([[0,1,2,8],[8,2,3,7],[7,3,4,6],[6,4,5,6]])
            if s<0:
                cap = 8-cap[:,::-1]
            tones = [.22,.26,.39,.73,.98,.76,.48,.32,.33]
            p.add(np.vstack(rings),np.vstack([q,cap[:,::-1],cap+27]),
                  np.tile(tones[::s],4),IRON,label='spikes')


for y in (-.82,.82):
    rail(y)


def plate(x,y,z,a,b,h,label):
    # Octagonal forging with a rolled lip and no buried back.
    shape = np.array([(1,-.62),(1,.62),(.89,1),(-.89,1),
                      (-1,.62),(-1,-.62),(-.89,-1),(.89,-1)])
    rings = []
    for d,f in [(0,1),(h-.012,1),(h,.86)]:
        u,v = (shape*[a*f,b*f]).T
        rings.append(np.c_[x+u,y-d+0*u,z+v] if label=='joint' else np.c_[x+u,y+v,z+d+0*u])
    if label=='joint':
        # Fit the casting directly into the cut-out in the web.
        rings[0] = np.array([(x+sign*.22,-.82-offset,height)
                             for sign in (1,-1)
                             for offset,height in ([(.044,.192),(.026,.207),(.026,.252),(.036,.268)]
                             if sign==1 else [(.036,.268),(.026,.252),(.026,.207),(.044,.192)])])
        rings[0] = np.roll(rings[0],-1,axis=0)
    Q = np.vstack([p.tube_quads(3,8),np.array([[0,1,2,7],[7,2,3,6],[6,3,4,5]])+16])
    p.add(np.vstack(rings),Q,np.repeat([.23,.65,.47],8),IRON,label=label)


plate(1.36,-.846,.231,.25,.034,.062,'joint')
for x in (1.18,1.30,1.42,1.54):
    p.turned((x,-.908,.231),-Y,[(.031,0),(.026,.026),(.021,.036),(0,.036)],6,IRON,(2,),.47,'bolt')
plate(centre(4,-.36),-.36,.126,.166,.061,.05,'mend')
for x in (-.103,.103):
    p.turned((centre(4,-.36)+x,-.36,.176),Z,[(.033,0),(.027,.017),(0,.017)],6,IRON,(1,),.33,'stud')

for uv in p.U:
    if np.all(uv==.97):
        uv[:] = [[.96,.96],[.99,.96],[.99,.99],[.96,.99]]

make_mesh = kit.mesh


def track_mesh(name,P,Q,uv,cols,weld=False):
    # Triangulate the fans ourselves. The kit welds their apex,
    # leaving a repeated index which Blender would otherwise discard.
    order = [[0,1,2],[2,3,0]]
    tri = Q[:,order].reshape(-1,3)
    tex = uv[:,order].reshape(-1,3,2)
    a,b,c = P[tri].transpose(1,0,2)
    good = np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8
    # Test the exported triangles as well as the kit's quads. Include
    # near-corner rays for faces only partly covered by a fastener.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(P.tolist(),tri[good].tolist(),all_triangles=True)
    ways = [Vector(v).normalized() for v in np.random.default_rng(1).normal(size=(128,3))]
    def exposed(face):
        a,b,c = map(Vector,face)
        normal = (b-a).cross(c-a).normalized()
        mid = (a+b+c)/3
        for pt in [mid]+[mid.lerp(v,.89) for v in (a,b,c)]:
            o = pt+normal*.0005
            for w in ways:
                if tree.ray_cast(o,w if w.dot(normal)>0 else -w)[0] is None:
                    return True
        return False
    good[good] = [exposed(face) for face in P[tri[good]]]
    print('Visible triangles',good.sum())
    assert good.sum() <= 4000
    used,idx = np.unique(tri[good],return_inverse=True)
    return make_mesh('RailTrack',P[used],idx.reshape(-1,3),tex[good],
                     {'Color':cols['Color'][used]},weld)


try:
    kit.mesh = track_mesh
    p.finish(reach=.27,darkest=.35)
finally:
    kit.mesh = make_mesh

look(p.name,weathered=.43,wood='602a1c',grey_wood='975c32',silver='af723b',
     under='652d19',paint_a='246869',iron='1f3043',iron_edge='889fb2',
     rough_iron=.18,rusty=.24,rust='873e20',half_long=1.10,
     nails_at='v-0.82,0.82,99',depth=.78,worn=.83,salt=.16,damp=.14,damp_height=.17)

