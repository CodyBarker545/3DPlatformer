"""A split salt-fish box. Run inside Blender with -- [output directory]."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prop_kit import Prop, WOOD, PAINT_A, PAINT_B, DARK, IRON, X, Y, Z, look, unit

from house_wood import SPOT, SIZE, PX

name = "CarvedCracked"
p = Prop(name, 92)

# Posts and the sound cheeks. A shadow well is set back from the open faces.
for a in (-1, 1):
    for b in (-1, 1):
        p.wood("post1", (.735*a,.736*b,.701), Z, b*Y, (1.49,.29,.282),
               tone=.24+.11*a*b, upright=True)
        for h in (.19,1.24):
            if not (a==b==-1 and h>1):
                p.nail((a*.738,b*.88,h),b*Y,.046)
    for i,(h,w,slope) in enumerate(((.18,.36,.02),(.565,.346,-.052),(.932,.34,.028),(1.291,.34,-.028))):
        p.wood("plank"+str(i%3),X*a*(.733+.026*np.sin(i))+Z*h,Y+Z*slope*a,a*X,
               (1.40,.143,w),PAINT_A if i==2 else WOOD,tone=(.2,.69,.47,.83)[i])
    p.sheet([[a*X*.61+Y*y*a+Z*z for y in (-.67,.67)] for z in (0,1.44)],shade=.42)
    p.sheet([[a*Y*.57-X*x*a+Z*z for x in (-.68,.68)] for z in (0,1.44)],shade=.36)

    # One frayed-looking low loop each, sagging unevenly.
    path=[a*X*x+Y*y+Z*z for x,y,z in ((.78,-.39,1.26),(.87,-.37,1.23),(.875,-.24,.995),
          (.876,.036,.89+.055*a),(.866,.30,1.03),(.854,.392,1.26),(.78,.39,1.28))]
    p.rope(path,.097,sides=4,step=.082,pitch=.36)
    for y in (-.39,.39):
        p.turned(a*X*.79+Y*y+Z*1.27,a*X,[(.098,-.025),(.09,.028),(.046,.04)],8,edge=(1,))

# A board torn loose from the rear rail.
for i,h in enumerate((.17,.535,1.277)):
    if i==2:
        p.r.integers(2)  # Preserve the hanging board orientation.
        continue
    p.wood("plank"+str(i),(0,.753,h),X+Z*(.03,-.045,.012)[i],Y,(1.38,.148,.346),tone=.32+.224*i)
p.wood("frame2",(.095,.891,.731),X+.448*Z,Y,(1.565,.136,.279),PAINT_A,tone=.61)
p.nail((.707,.958,1.006),Y,.057)

def strip(rows,code,tone,reverse=False,shade=1.):
    grid=np.asarray(rows)
    p.sheet(grid[:,::-1] if reverse else grid,code,tone,shade=shade)

def grain(index,along,across):
    # Use just the broad face from the shared timber atlas.
    x,y,lo,turn=SPOT["plank"+str(index),"1+1"]
    uv=np.column_stack([along,across])-lo
    uv=uv[p.Q[-1]-p.n+len(p.P[-1])]
    p.U[-1]=((x,y)+PX*(uv[...,::-1] if turn else uv))/SIZE

# Independent broken boards. Each break has a broad planed shoulder,
# a freshly exposed facet, and a receding end wall. No sliver triangles.
def split(bottom,top,profile,tone,paint,lean,depth,rear=False):
    start=len(p.P)
    for side in (-1,1):
        body,lip,end=[],[],[]
        for j,(t,x,gap) in enumerate(profile):
            z=bottom+(top-bottom)*t
            edge=x+side*gap
            def point(u,d=0):
                return (u,-depth+d+.037*u*u,z+lean*u+.017*u*u)
            bevel=.027 if j in (0,len(profile)-1) else 0
            rim=point(edge+side*(.092 if j%2 else .033),bevel)
            body.append([point(side*.68,bevel),point(side*.53,bevel),rim])
            lip.append([rim,point(edge,bevel+.026)])
            end.append([lip[-1][-1],point(edge+side*.025,.147)])
        for rows,code,light in ((body,paint,1.),(lip,PAINT_B,1.),(end,PAINT_B,.72)):
            strip(rows,code,tone,side>0,light)
            if rows is body:
                u,_,h=p.P[-1].T
                grain(int(tone*3),1.70+2.36*u,.014+.55*(h-lean*u-.017*u*u-bottom)/(top-bottom))
        for k in (0,-1):
            line=body[k]+[lip[k][-1]]
            strip([line,[(x,-depth+.15,z) for x,y,z in line]],WOOD,tone,(side>0)^(k==0))

    if rear:
        for q in p.P[start:]:
            q[:,:2]*=-1

# Small runouts at the foot and head, with the two full snaps offset
# along the joints. The middle plank still carries the worn blue.
split(.016,.336,[(0,-.32,.018),(.12,-.31,.022),(.64,-.255,.038),(.75,-.315,.031),(1,-.243,.045)],.27,WOOD,.026,.801)
split(.378,.694,[(0,-.13,.048),(.12,-.109,.057),(.52,.127,.089),(.66,.003,.069),(.91,.116,.097),(1,.13,.088)],.55,PAINT_A,-.038,.87)
split(.735,1.071,[(0,.267,.109),(.12,.218,.113),(.55,-.105,.091),(.68,.052,.09),(.91,-.069,.069),(1,-.087,.062)],.76,WOOD,.017,.831)
split(1.11,1.421,[(0,.012,.053),(.12,.035,.049),(.61,.134,.029),(.75,.091,.032),(1,.103,.025)],.84,WOOD,.021,.813)
split(1.106,1.451,[(0,.057,.139),(.14,.129,.122),(.53,.292,.076),(.67,.165,.073),(.91,.253,.045),(1,.265,.038)],.78,WOOD,-.012,.826,rear=True)

# Lid planks. Each profile gives the position across the board, centre
# of the snap and half its opening. Leave a shallow bed of torn fibres.
profiles=[
    [(-.91,.176,.037),(-.884,.172,.039),(-.80,.15,.036),(-.7,.05,.038),
     (-.64,.124,.031),(-.60,.05,.034),(-.5,-.05,.027),(-.48,-.06,.024),(-.46,-.064,.02)],
    [(-.46,-.245,.021),(-.44,-.246,.027),(-.4,-.25,.03),(-.30,-.15,.035),
     (-.254,-.24,.031),(-.20,-.15,.036),(-.1,-.05,.039),(-.076,-.023,.038),(-.056,-.015,.031)],
    [(-.056,.155,.035),(-.035,.15,.039),(0,.15,.036),(.1,.25,.037),
     (.2,.35,.034),(.26,.208,.025),(.3,.25,.03),(.4,.35,.026),(.425,.358,.021),(.446,.36,.018)],
    [(.446,.163,.031),(.469,.156,.035),(.5,.15,.034),(.6,.05,.039),
     (.7,-.05,.03),(.75,.031,.032),(.8,-.05,.026),(.904,-.128,.019),(.93,-.137,.016)]]
for i,path in enumerate(profiles):
    y0,y1=path[0][0],path[-1][0]
    tone=(.45,.79,.52,.68)[i]
    rows=[]
    for j,(y,x,g) in enumerate(path):
        # Broad and narrow lips alternate where the grain pulls away.
        l,r=x-g,x+g
        w=(.092,.126,.079,.106)[i] if j in (3,5) else .019
        a,b=(w,.016) if i%2 else (.014,w)
        outer=(i==0 and j==0) or (i==3 and j==len(path)-1)
        depth=.031 if outer else (0 if j in (0,len(path)-1) else (.035,.029,.037,.025)[i])
        rows.append([(u,y,1.56-d*depth) for u,d in
                     ((-.872,0),(l-a,0),(l,0),(l+.009,1),(r-.009,1),(r,0),(r+b,0),(.896,0))])
    codes=(WOOD,PAINT_B,PAINT_B,WOOD,PAINT_B,PAINT_B,WOOD)
    for j,code in enumerate(codes):
        for k,light in enumerate((.44,1.,.51)):
            shade=(1.,.96,.78,.37,.72,.97,1.)[j]
            strip(np.array(rows)[[0,1] if k==0 else [-2,-1] if k==2 else slice(1,-1),j:j+2],code,tone,shade=light*shade)
            if j in (0,6):
                u,v,_=p.P[-1].T
                grain((i+1)%3,1.68+1.81*u,.008+.564*(v-y0)/(y1-y0))
    for s in (-1,1):
        x=-.872 if s<0 else .896
        strip([[(x+s*d,y,h) for d,h in ((0,1.56),(.037,1.532),(.035,1.426),(0,1.397),(-.256,1.397))]
               for y in (y0,y1)],WOOD,tone,s<0)
    if i in (0,3):
        s=-1 if i==0 else 1
        # Cut through the nosing too. Set the freshly exposed end grain
        # back from the rolled edge and taper the opening underneath.
        rim=rows[0 if i==0 else -1]
        sections=[]
        for d,h,cut in ((0,1.56,0),(.026,1.517,.045),(.026,1.426,.064),
                        (0,1.397,.064),(-.215,1.397,0)):
            section=[]
            for k,(x,y,z) in enumerate(rim):
                inset=cut if k in (3,4) else 0
                roll=.037*np.sign(x) if abs(x)>.85 and d!=0 else 0
                section.append((x+roll,y+s*(d-inset),z if h==1.56 else 1.532 if h==1.517 and roll else h))
            sections.append(section)
        for j,code in enumerate(codes):
            strip(np.array(sections)[:,j:j+2],code,tone,s<0,.36 if j==3 else 1.)

# Iron corner sprung up over the rim, curled back on itself.
def buckle():
    path=[(-.687,-.88,1.047),(-.746,-.892,1.31),(-.765,-.946,1.48),
          (-.733,-.947,1.59),(-.658,-.902,1.676),(-.597,-.853,1.686)]
    pts=np.array(path)
    normal=np.cross(np.gradient(pts,axis=0),-X)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    section=[(-.104,-.017),(-.104,.012),(-.086,.03),(.086,.03),(.104,.012),(.104,-.017)]
    rings=np.stack([pts+X*w+normal*d for w,d in section],axis=1)
    p.add(rings.reshape(-1,3),p.tube_quads(len(pts),6),np.tile([.21,.96,.61,.6,.94,.17],len(pts)),IRON,label="buckle")
    strip([rings[-1,:3],rings[-1,5:2:-1]],IRON,.74)
buckle()
p.nail((-.724,-.917,1.218),-Y,.057)

def sag(q):
    x,y,z=q.T
    bend=np.sin(np.pi*np.clip(z/1.44,0,1))
    x=x+.061*bend+.033*(z-1.4)
    y=y+.062*bend*y+.025*(1-np.clip(z/1.4,0,1))
    z=np.where(z<0,z*3.1,z)
    z=z-.076*bend*(1-x*x)+.031*x*bend
    def fit(u,lo,hi):
        return np.interp(u,[u.min(),-.81,.81,u.max()],[lo,-.81,.81,hi])
    return np.c_[fit(x,-.9294,.9752),fit(y,-.9377,.9707),np.maximum(z,-.0586)]

p.solid_box((0,0,.78),(1.6,1.6,1.56))
# Trim after the kit shades the boards. A blocked centre alone is insufficient
# for wide slats and the strands of the handles. Sample near each corner too.
import prop_kit
from mathutils import Vector
from mathutils.bvhtree import BVHTree

kit_mesh=prop_kit.mesh

def exposed_mesh(label,points,quads,uv,cols,weld):
    # Keep plain faces inside the shader's untextured corner of the atlas.
    plain=(uv==.97).all(axis=(1,2))
    uv[plain]=[(.96,.96),(.99,.96),(.99,.99),(.96,.99)]
    source=kit_mesh("CrackedCrate",points,quads,uv,cols,weld)
    me=source.data
    me.calc_loop_triangles()
    indices=np.array([tri.vertices[:] for tri in me.loop_triangles])
    loops=np.array([tri.loops[:] for tri in me.loop_triangles])
    normals=np.array([v.normal[:] for v in me.vertices])
    tree=BVHTree.FromPolygons(points,indices.tolist(),all_triangles=True)
    dirs=np.random.default_rng(173).normal(size=(96,3))
    dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    dirs=np.vstack([dirs,dirs[:48]*[1,1,.038]])
    dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    def visible(i,tri):
        a,b,c=tri
        n=unit(np.cross(b-a,c-a))
        centre=tri.mean(axis=0)
        directions=np.vstack((n,dirs[dirs@n>.015]))
        for v in (centre,*(.88*tri+.12*centre)):
            if v[2]<=0:
                continue
            for w in directions:
                eye=v+4*w
                if eye[2]>.001 and tree.ray_cast(Vector(eye),Vector(-w))[2]==i:
                    return True
        return False
    keep=np.array([visible(i,tri) for i,tri in enumerate(points[indices])])
    # Cull tiny disconnected flecks left over from a nearly buried edge.
    from collections import defaultdict
    adjacent=defaultdict(list)
    for i in np.flatnonzero(keep):
        for v in indices[i]:
            adjacent[v].append(i)
    unseen=set(np.flatnonzero(keep))
    while unseen:
        queue=[unseen.pop()]
        for i in queue:
            for v in indices[i]:
                for j in adjacent[v]:
                    if j in unseen:
                        unseen.remove(j)
                        queue.append(j)
        patch=points[indices[queue]].reshape(-1,3)
        # Retain the short facets that close a split at a board seam.
        if patch[:,2].max()<1.50 and np.linalg.norm(np.ptp(patch,axis=0))<.033:
            keep[queue]=False
    used,inv=np.unique(indices[keep],return_inverse=True)
    obj=kit_mesh("CrackedCrateVisible",points[used],inv.reshape(-1,3),
                 uv.reshape(-1,2)[loops[keep]],{"Color":cols["Color"][used]},False)
    import bpy
    bpy.data.objects.remove(source,do_unlink=True)
    obj.name="CrackedCrate"
    obj.data.normals_split_custom_set_from_vertices(normals[used].tolist())
    print("EXPOSED",int(sum(keep)),"triangles")
    return obj

prop_kit.mesh=exposed_mesh
try:
    p.finish(sag,reach=.31,darkest=.26)
finally:
    prop_kit.mesh=kit_mesh
look(name,fixed_wear=True,weathered=.48,wood="895134",grey_wood="ba8858",silver="bc9468",
     under="85502d",grime="392117",moss="67532d",rust="793618",half_long=.87,
     nails_at="v-0.74,0.74,99",paint_a="47738e",paint_b="daa768",rope_low="73462b",
     rope_high="cb9358",iron_edge="938779",rough_iron=.65,worn=.83,salt=.36,damp=.55,damp_height=.38,depth=1.2)




