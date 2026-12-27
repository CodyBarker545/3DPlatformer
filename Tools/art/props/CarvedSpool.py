"""A wharf cable reel. Run in background Blender with -- OUTPUT_FOLDER."""
import sys
import os
import json
import struct
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.dont_write_bytecode = True
sys.path.insert(0, "D:/SoftwareEng/Platformer/Tools/art")
from prop_kit import (Prop, WOOD, PAINT_A, PAINT_B, PAINT_C, ROPE, IRON, DARK,
                      Z, PX, SPOT, SIZE, frames, curve, look)

folder = (sys.argv[sys.argv.index("--") + 1:] or [""])[0] if "--" in sys.argv else ""

p = Prop("CarvedSpool", 43)
TOP = 1.66
tau = np.pi * 2


def circle(n, phase=0.):
    a = np.arange(n) * tau / n + phase
    return np.c_[np.cos(a), np.sin(a)]


# The collision drums retain the original phase, counts and heights.
for radius, lo, hi, sides in [(1.5, 0, .22, 16), (.92, .20, 1.45, 10), (1.5, 1.43, TOP, 16)]:
    p.solids.append([(x, y, z) for x, y in radius * circle(sides) for z in (lo, hi)])


def atlas(i, x, y):
    u, v, lo, turn = SPOT['plank' + str((2*i+1) % 3), '1+1']
    xy = np.stack([x * (-1 if i % 2 else 1), y], -1) - lo
    return (np.array([u, v]) + PX * (xy[..., ::-1] if turn else xy)) / SIZE


def flange(upper):
    global seams, slopes
    # Cut the planks and stencil out of one plane. Even the ironwork is flush.
    seams = np.array([-1.51, -1.13, -.76, -.31, .07, .54, .89, 1.23, 1.51])
    slopes = np.array([0, .04, -.02, .025, -.048, .017, -.038, .054, 0])
    tones = [.76, .28, .87, .46, .75, .25, .94, .53]
    paint = {2: PAINT_A, 3: PAINT_A} if upper else {}
    pts, edges = [], []

    def line(xy, closed=False):
        start = len(pts)
        pts.extend(map(Vector, xy))
        edges.extend((j-1, j) for j in range(start+1, len(pts)))
        if closed:
            edges.append((len(pts)-1, start))

    n = 52 if upper else 40
    rim = circle(n) * (1.503 if upper else 1.459)
    line(rim, True)
    if upper:
        line(circle(n)*1.439, True)  # shoulder for the rounded lip
    for h, slope in zip(seams[1:-1], slopes[1:-1]):
        for d in (-.043, 0., .043):
            line([(-2, h+d-2*slope), (2, h+d+2*slope)])
    if upper:
        # Broken white stencil with bridges left by the template.
        for j in range(2):
            a = np.linspace(.07+j*np.pi, 3.07+j*np.pi, 20)
            d = np.c_[np.cos(a), np.sin(a)]
            line(np.vstack([d*1.225, d[::-1]*1.025]), True)
        hub = circle(16, .13) * p.r.uniform(.34, .38, (16, 1))
        hub[13] *= .81
        for f in (1, .91):
            line(hub*f, True)
        for r in (.163, .132):
            line(circle(10)*r, True)
        bolts = circle(6, .33)*.67
        for j, center in enumerate(bolts):
            for r in (.103, .074):
                line(center+circle(6, .45*j)*r, True)

    vertices, _, faces, *_ = delaunay_2d_cdt(pts, edges, [], 0, .00001)
    V = np.array(vertices)
    F = np.array(faces)
    M = V[F].mean(1)
    F = F[(M @ circle(n, tau/(2*n)).T).max(1) < np.linalg.norm(rim[0])*np.cos(tau/(2*n))+1e-7]
    # The kit processes four corners per face. Repeat the last for
    # triangles, then remove that padding before creating Blender loops.
    P = V[F]
    xy = P[:,[0,1,2,2]]
    x,y = xy.transpose(2,0,1)
    mx,my = P.mean(1).T
    board = (my[:,None] > seams + slopes*mx[:,None]).sum(1)-1
    z = np.full_like(x, TOP) if upper else .266+.009*x-.008*y
    if not upper:
        z -= .032*np.clip(1-abs(y[:,:,None]-seams[1:-1]-x[:,:,None]*slopes[1:-1]).min(2)/.043,0,1)
    group = np.full(len(P), 'wood', dtype='<U10')
    if upper:
        r = np.hypot(mx,my)
        angle = np.arctan2(my,mx) % (tau/2)
        group[(r>1.02)&(r<1.225)&(angle>.07)&(angle<3.07)] = 'stencil'
        group[r<.38] = 'hub'
        group[r<.147] = 'socket'
        dist = np.linalg.norm(P.mean(1)[:,None]-bolts, axis=2).min(1)
        group[dist<.103] = 'bolt'

    def add(mask, tone, code, label, uv=None, shade=1.):
        xyz = np.stack([x[mask],y[mask],z[mask]],-1).reshape(-1,3)
        p.add(xyz, np.arange(len(xyz)).reshape(-1,4), tone, code, uv, label, shade)

    for i, tone in enumerate(tones):
        a = seams[i]+slopes[i]*x
        b = seams[i+1]+slopes[i+1]*x
        # One metre per atlas metre along and across. Keep the edges
        # inside the carved face even on the widest tapered plank.
        w = (y-(a+b)/2)*.78
        gap = np.minimum(y-a,b-y)
        for tag, code in [('wood',paint.get(i,WOOD)), ('stencil', PAINT_B)]:
            mask = (board==i)&(group==tag)
            if mask.any():
                add(mask,tone,code-.25,tag,atlas(i,x[mask],w[mask]),
                    np.interp(gap[mask],[0,.043],[.08,1.]).ravel())
    if upper:
        for tag in ('hub','bolt','socket'):
            mask = group==tag
            R = np.hypot(x[mask],y[mask])
            if tag=='bolt':
                R = np.linalg.norm(xy[mask,:,None]-bolts,axis=3).min(2)
                tone = np.where(R>.088,.22,.88)
            else:
                tone = np.where((R>.34)|(abs(R-.163)<.005),.86,.24)
            add(mask,tone.ravel(),DARK if tag=='socket' else IRON,tag)

    # Trace around the sawn ends, with the damage underneath the landing lip.
    a = np.arctan2(V[:,1],V[:,0])
    on = np.where(abs((V @ circle(n,tau/(2*n)).T).max(1)-np.linalg.norm(rim[0])*np.cos(tau/(2*n)))<.00001)[0]
    boundary = V[on[np.argsort(a[on])]]
    x,y = boundary.T
    angle = np.arctan2(y,x)
    # A sharp bite at the front and a broader, shallower knock on the back.
    phase = angle + (2.0 if upper else 1.25)
    hit = np.maximum(0, 1-abs(np.sin(phase/2))/.095)
    hit += .66*np.maximum(0, 1-abs(np.cos((phase+.45)/2))/.145)
    dist = abs(y[:,None]-seams[1:-1]-x[:,None]*slopes[1:-1]).min(1)
    joint = np.clip(1-dist/.042,0,1)
    broken = (.000 if upper else .038)+.002*np.sin(7*angle)-.137*hit-.036*joint
    high = np.full_like(x,TOP) if upper else .266+.009*x-.008*y
    if not upper:
        high -= .032*joint
    # A slight warp seats the lower flange in the deck at the four low points.
    low = 1.384+.013*x-.009*y-.012*np.sin(3*angle)+.063*hit+.023*joint if upper else -.006*np.cos(4*angle)
    rows = []
    for off,h in [(broken-.049,low), (broken,.05+low), (broken,high-.041-.048*hit), (0,high)]:
        rows.append(np.c_[x*(1+off/1.5), y*(1+off/1.5), h])
    G = np.stack(rows)
    Q = p.tube_quads(4,len(x))
    mid = (boundary+np.roll(boundary,-1,0))/2
    boards = (mid[:,1,None]>seams+slopes*mid[:,0,None]).sum(1)-1
    for i,tone in enumerate(tones):
        q = Q[np.tile(boards==i,3)]
        uv = atlas(i,np.tile(x,4)[q],np.repeat([-.16,-.1,.09,.15],len(x))[q])
        shade = np.outer([.69,.98,1.,.98],1-.94*joint)
        p.add(G.reshape(-1,3),q,tone,paint.get(i,WOOD)-.25,uv,'rim',shade.ravel())
    if upper:
        # Underside out to the exposed edge.
        p.add(np.vstack([G[0],G[0]*[.43,.43,1]]),p.tube_quads(2,len(x))[:,::-1],.38,WOOD,label='underside')


flange(True)
flange(False)

for i, (x,y) in enumerate(circle(10)):
    p.wood('plank'+str(i%3), (.676*x,.676*y,.824), Z, (x,y,0),
           (1.40,.144,.459),tone=p.r.uniform(.36,.95),cut=9, upright=True)
p.turned((0,0,0),Z,[(.649,.18),(.649,1.52)],16,DARK,label='inside')

# Three-strand hawser represented by a single skin, omitting the hidden sides of three octagons.
a = np.linspace(0, tau*2.24, 87)
t = a - a[-1] - 2.68
r = .839+.014*np.sin(2*t)
coil = np.c_[r*np.cos(t),r*np.sin(t),1.075-.29*a/tau+.064*np.sin(t+.45)]
tail = [(-.62,-.66,.397),(-.52,-.94,.38),(-.34,-1.146,.39),
        (-.03,-1.224,.396),(.156,-1.185,.394)]
C = curve([*coil,*tail],.163)
T,A,B = frames(C)
# The shared trough lies exactly on the bisector between two strands.
arc = np.arange(-2.5,2.5)*tau/8
offset = np.sin(arc[-1]+tau/8)/np.sqrt(3)-np.cos(arc[0])
section = np.concatenate([(offset+np.exp(1j*arc))*np.exp(1j*k*tau/3) for k in range(3)])
far = np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
scale = np.full(len(C),.074)
scale[[0,-1]] *= .60
scale[[1,-2]] *= .82
twist = section[None,:]*(scale*np.exp(1j*tau*far/1.12))[:,None]
P = C[:,None]+twist.real[...,None]*A[:,None]+twist.imag[...,None]*B[:,None]
p.add(P.reshape(-1,3),p.tube_quads(len(C),15),np.tile([.04,.58,.94,.94,.58],3*len(C)),ROPE,label='hawser')
for end,axis in [(C[0],-T[0]),(C[-1],T[-1])]:
    p.turned(end,axis,[(.082,-.165),(.141,-.141),(.131,-.015),(.105,.002)],7,PAINT_C,label='binding')
    p.turned(end,axis,[(.099,-.02),(.106,.025),(.088,.05),(.001,.043)],7,ROPE,(1,),.52,'cut')


def crook(P):
    x,y,z = P.T
    s = np.sin(np.pi*np.clip(z/TOP,0,1))*np.clip((1.46-np.hypot(x,y))/.38,0,1)
    return np.c_[x+.056*s, y-.038*s, z]


def mixed_faces(name, P, Q, uv, cols, weld=False):
    import bpy
    keep = np.ones(Q.shape, bool)
    keep[:,3] = Q[:,3] != Q[:,2]
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], [list(dict.fromkeys(f)) for f in Q.tolist()])
    assert not me.validate(verbose=True)
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv[keep].ravel().astype(np.float32))
    for key, values in cols.items():
        color = me.color_attributes.new(key, "FLOAT_COLOR", "POINT")
        color.data.foreach_set("color", np.c_[values, np.ones(len(P))].ravel().astype(np.float32))
    me.shade_smooth()
    # Roll the shading at the seam shoulders without cutting any grooves
    # into the landing. Split normals let the two boards turn opposite ways.
    normals = np.zeros((len(me.loops),3))
    for poly in me.polygons:
        if poly.center.z < TOP-.08:
            continue
        for j in poly.loop_indices:
            x,y,z = P[me.loops[j].vertex_index]
            if z < TOP-.00001:
                continue
            r = np.hypot(x,y)
            normal = np.array([0.,0.,1.])
            if r > 1.49:
                normal[:2] = np.array([x,y])*.51
            if poly.center.z > TOP-.00001:
                for h,slope in zip(seams[1:-1],slopes[1:-1]):
                    if abs(y-h-slope*x)<.0001:
                        normal[1] += .65*np.sign(h+slope*poly.center.x-poly.center.y)
            normals[j] = normal/np.linalg.norm(normal)
    me.normals_split_custom_set(normals.tolist())
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Adapt the exporter only for this call in the background process.
import prop_kit
original_mesh = prop_kit.mesh
try:
    prop_kit.mesh = mixed_faces
    p.finish(crook, reach=.32, darkest=.34)
finally:
    prop_kit.mesh = original_mesh
look(p.name,folder,weathered=.19,silver='c49461',under='985729',wood='884d27',grey_wood='c08b55',
     rust='743d28',moss='666448',grime='37291f',half_long=1.42,nails_at='v-0.67,0,0.67',
     paint_a='218784',paint_b='ebd4aa',paint_c='b34a2c',worn=.64,
     iron='3b3436',iron_edge='9a948f',rusty=.6,rough_iron=1.,
     rope_low='3c2012',rope_high='c49258',damp=.14,damp_height=.16,salt=.21,depth=.36)

# Preserve the original visual node name independently of the new filename.
path = os.path.join(folder or os.path.join(prop_kit.ROOT,'Game',prop_kit.MODELS),p.name+'.glb')
with open(path,'rb') as f:
    data = f.read()
length = struct.unpack_from('<I',data,12)[0]
doc = json.loads(data[20:20+length])
for node in doc['nodes']:
    if node['name']==p.name:
        node['name']='CableSpool'
chunk = json.dumps(doc,separators=(',',':')).encode()
chunk += b' '*(-len(chunk)%4)
with open(path,'wb') as f:
    f.write(data[:8]+struct.pack('<II',len(data)+len(chunk)-length,len(chunk))+b'JSON'+chunk+data[20+length:])

