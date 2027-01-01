"""Run in background Blender on WestCliffReview.blend. Only writes the isolated study."""
import bpy, bmesh, random, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=root/'SourceAssets/Levels/Village'
assert Path(bpy.data.filepath).name=='WestCliffReview.blend'
scene=bpy.context.scene
meadow='--meadow' in sys.argv
obj=scene.objects['WestCut']
mesh=obj.data
def render(name):
    scene.render.filepath=str(root/'Docs/Images'/('bluff-'+name+'.png'))
    bpy.ops.render.render(write_still=True)

# Keep the bank continuous across the split beds. Refine the exposed faces.
bm=bmesh.new()
bm.from_mesh(mesh)
for step in (.32,.19,.125):
    edges=[e for e in bm.edges if e.calc_length()>step and
           (step>.14 or -6<e.verts[0].co.x<11 and e.verts[0].co.z<19)]
    bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
def read(data,key,size):
    a=np.empty(len(data)*size,np.float32)
    data.foreach_get(key,a)
    return a.reshape(-1,size)
p=read(mesh.vertices,'co',3)
x,y,z=p.T
ao,pig,turf,_=read(mesh.color_attributes[0].data,'color',4).T
print('Study',len(x),mesh.color_attributes[0].name, p.min(0),p.max(0),flush=True)
rng=np.random.default_rng(82)
def sat(x): return np.clip(x,0,1)
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def noise(u,v):
    i,j=np.floor(u).astype(int),np.floor(v).astype(int)
    a,b=smooth(u-i),smooth(v-j)
    r=rng.uniform(-1,1,(512,512)).astype('f')
    return (1-a)*((1-b)*r[i,j]+b*r[i,j+1])+a*((1-b)*r[i+1,j]+b*r[i+1,j+1])
u=x+.21*y
w=z-.28*x+.12*y
big=noise(u*.59,w*.64)
flake=noise(u*2.4,w*4.8)
grain=noise(u*6,w*8)
bed=w+.16*big+.045*flake+.06*np.sin(x*1.7)
rock=1-smooth((turf-.32)*1.7)
split=np.zeros_like(x)
for a,h,d,length,width in [(-1,11,.53,4,.33),(3,13,-.37,5,.29),(5,5,-.46,5,.36),
        (1,5,.38,4,.26),(7,13,.49,5,.22),(-3,8,-.37,2,.19),(4,14,.76,2,.18),
        (1.7,9,-.69,2,.21),(8,6,-.23,4,.24),(-7,5,.6,4,.21)]:
    f=x-a-d*(z-h)+.23*big+.073*flake+.06*y
    split=np.maximum(split,smooth(1-abs(f)/width)*smooth(2-abs(z-h)*2/length))
seam=np.zeros_like(z)
for h,lo,hi in [(2,-3,7),(3.5,3,11),(6.3,-1,8),(7,-6,4),(9.6,-4,9),
                 (10,-3,4),(12,3,10),(13,-3,6),(13.46,0,5),(14.9,-3,9)]:
    seam=np.maximum(seam,sat(1-abs(bed-h)/.2)*smooth(x-lo)*smooth(hi-x))
chip=noise(u*1.7,bed*3.3)
cut=.32*split+.21*seam
delta=rock*(cut+.135*big+.052*chip+.022*grain+.033*flake+.041*np.sin(bed*5+big))
new=p.copy()
new[:,1]+=delta
new[:,0]+=rock*(.046*chip+.124*big-.22*cut)
new[:,2]+=rock*(.08*big+.029*flake+.07*cut)
if meadow:
    # Raised turf ribs and shallow wind-scoured runs across the upper slope.
    bank=smooth((z-9)/6)*smooth((turf-.42)*2)
    swale=.53*np.sin(.82*z-.38*x+big)+.47*np.sin(.57*x+.94*y+big*.64)
    new[:,2]+=bank*(.32*swale+.066*chip+.07*big)
    new[:,1]-=bank*(.24*swale+.05*chip)
mesh.vertices.foreach_set('co',new.ravel())
mesh.update()
mesh.validate()
assert not mesh.validate()
mat=obj.active_material
obj.active_material=next(m for m in bpy.data.materials if 'clay' in m.name.lower())
if not meadow: render('carved')
obj.active_material=mat
tree=BVHTree.FromPolygons(new,[tuple(f.vertices) for f in mesh.polygons],all_triangles=True)
def front(x,z):
    return tree.ray_cast((x,-40,z),(0,1,0))
# Weathering follows gravity across tilted beds. Damp recesses keep their moss.
def mix(a,b,t):
    t=sat(t)[:,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
stain=noise(4*x+.24*big,.29*z+.14*y)
vein=noise(u*1.25,bed*2.7)
warm=.28+pig*.5+.32*big+.21*vein+.1*grain
paint=mix((.121,.048,.067),(.61,.22,.114),warm)
paint=mix(paint,(.62,.38,.254),.16+vein*.24+grain*.14+stain*.13)
paint*= (1-.24*sat(stain*2-.42)-.47*split-.35*seam)[:,None]
lichen=smooth((.4*chip+.31*grain+.42*big+.33*seam+.43*split+.38*turf-.48)*4)
paint=mix(paint,(.26,.30,.064),lichen*.76)
paint=mix(paint,(.087,.119,.023),sat(split+seam)*smooth(.35+vein+big)*.85)
paint=mix(paint,(.206,.093,.044),smooth((turf+.076*flake-.13)*4))
sward=mix((.044,.104,.015),(.32,.425,.061),.54+.32*big+.16*chip+.12*grain)
paint=mix(paint,sward,smooth((turf+.07*grain-.36)*2))
if meadow:
    heather=mix((.036,.103,.025),(.37,.445,.074),.46+.4*swale+.22*big+.13*grain+.11*chip)
    paint=mix(paint,heather,bank*.85)
wet=smooth((.44-z+.13*flake)/1.62)
paint*=((.36+.64*ao)*(1-.63*wet))[:,None]
def vertex_color(m,colors):
    attr=m.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((colors,np.ones(len(colors)))).astype('f').ravel())
    m.color_attributes.active_color=attr
vertex_color(mesh,paint)
def pigment(material):
    material.use_nodes=True
    nt=material.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    vc=nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Paint'
    vc.location=(-260,510)
    nt.links.new(vc.outputs[0],bs.inputs[0])
    return nt,bs
nt,bs=pigment(mat)
bump=next(n for n in nt.nodes if n.type=='BUMP')
bump.inputs['Distance'].default_value=.087
bump.inputs['Strength'].default_value=.61
if meadow:
    # Preserve mineral relief on rock, fading it beneath the growing turf.
    cavity=nt.nodes.new('ShaderNodeVertexColor')
    cavity.layer_name=mesh.color_attributes[0].name
    channels=nt.nodes.new('ShaderNodeSeparateColor')
    strength=nt.nodes.new('ShaderNodeMapRange')
    cavity.location=(-1160,-920)
    channels.location=(-920,-920)
    strength.location=(-680,-920)
    for i,v in enumerate((.15,.69,.61,0),1): strength.inputs[i].default_value=v
    nt.links.new(cavity.outputs[0],channels.inputs[0])
    nt.links.new(channels.outputs[2],strength.inputs[0])
    nt.links.new(strength.outputs[0],bump.inputs['Strength'])
geo=nt.nodes.new('ShaderNodeNewGeometry')
sep=nt.nodes.new('ShaderNodeSeparateXYZ')
ramp=nt.nodes.new('ShaderNodeMapRange')
geo.location=(-980,880)
sep.location=(-750,880)
ramp.location=(-490,880)
for i,v in enumerate((-1.34,.32,.27,.88),1): ramp.inputs[i].default_value=v
nt.links.new(geo.outputs[0],sep.inputs[0])
nt.links.new(sep.outputs[2],ramp.inputs[0])
nt.links.new(ramp.outputs[0],bs.inputs['Roughness'])
if not meadow: render('weathered')


random.seed(416)
R=random.uniform
V=Vector
up=V((0,0,1))
def radial(a): return V((math.cos(a),math.sin(a),0))
class Batch:
    def __init__(self,name):
        self.name=name
        self.v,self.f,self.c=[],[],[]
    def point(self,p,c,k):
        self.v.append(tuple(p))
        self.c.append(tuple(a*k for a in c))
        return len(self.v)-1
    def stem(self,path,width,c,n=5):
        for i,p in enumerate(path):
            t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            a=t.cross(V((1,.32,.14))).normalized()
            b=t.cross(a)
            start=len(self.v)
            for j in range(n):
                ang=j*math.tau/n
                self.point(p+width[i]*(math.cos(ang)*a+math.sin(ang)*b),c,.66+.34*i/len(path))
                if i:
                    m=start+j
                    q=start+(j+1)%n
                    self.f.append((m-n,q-n,q,m))
    def blade(self,p,d,h,w,fall,c):
        side=V((-d.y,d.x,0)).normalized()*w
        mid=p+d*.47+up*h
        end=p+d+up*(h-fall)
        if self.name in ('Wind grass','Bank | bent grass'):
            # A curved, tapering ribbon can hang below the lip without folding in half.
            ctl=p+d*.51+up*(h+max(0,fall)*.57)
            for j in range(6):
                t=j/5
                center=p*(1-t)**2+ctl*(2*t*(1-t))+end*t*t
                width=side*(.69+.24*math.sin(t*math.pi)-.67*t*t)
                a=self.point(center-width,c,.39+.89*t)
                self.point(center+width,c,.34+.76*t)
                if j: self.f.append((a-2,a,a+1,a-1))
            return
        a=self.point(p,c,.31)
        b=self.point(mid-side,c,.79)
        m=self.point(mid+up*w*.45,c,.97)
        e=self.point(mid+side,c,.85)
        tip=self.point(end,c,1.27)
        self.f.extend([(a,m,e),(a,b,m),(b,tip,m),(m,tip,e)])
    def finish(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.v,[],self.f)
        me.update()
        assert len(self.v) and not me.validate()
        vertex_color(me,self.c)
        o=bpy.data.objects.new(self.name,me)
        scene.collection.objects.link(o)
        me.materials.append(bot)
        print(self.name,len(me.polygons),flush=True)
bot=bpy.data.materials.new('Coastal colours')
pigment(bot)[1].inputs['Roughness'].default_value=.79
chips,grass,shrubs,roots,flowers=[Batch(n) for n in ('Scree and flakes','Wind grass','Crowberry','Woody roots','Lupins and daisies')]
def shard(p,r):
    c=random.choice([(.32,.134,.086),(.46,.236,.138),(.243,.105,.088),(.44,.17,.095)])
    k=R(.7,1.1)*min(1,max(.38,p.z+1.75))
    a=R(0,6.28)
    ring=[radial(a+i*math.tau/6)*R(.72,1.16) for i in range(6)]
    i=len(chips.v)
    dip=R(-.6,.72)
    for z0,s in [(-.53,.68),(.06,1),(.46,.73)]:
        for d in ring:
            chips.point(p+r*V((s*d.x+.15*z0,.68*s*d.y,z0+dip*d.x*s+R(-.1,.1))),c,k*(.83+z0*.42))
    for l in [i,i+6]:
        for j in range(6):
            b=l+(j+1)%6
            chips.f.append((l+j,b,b+6,l+j+6))
    chips.f.extend([tuple(range(i+5,i-1,-1)),tuple(range(i+12,i+18))])
for cx,cz,r in [(-11,1,2.2),(-8,2,2.6),(-5,.1,2),(-1,0,2),(4,0,2),(8,.2,2.6),(-6,6,1.75),(-9,8,1.2)]:
    for j in range(85):
        q,n,idx,_=front(cx+R(-r,r),cz+R(-r,r))
        if q and (n.z>.32 or -1.48<q.z<-1.06):
            size=.065+.37*random.random()**3
            shard(q+n*.09*size,size)
def tuft(q,s,drape):
    c=random.choice([(.18,.33,.026),(.32,.46,.048),(.42,.48,.093),(.105,.24,.028)])
    for j in range(12):
        d=radial(R(0,6.28))
        p=q+d*R(0,.06)*s-up*.055+V((0,.048,0))
        tail=drape and j<7
        if tail: d=radial(R(-2.48,-.68))
        grass.blade(p,(d*R(.13,.42)+V((.09,0,0)))*s,s*R(.16,.44),R(.018,.043)*s,s*(R(.38,.74) if tail else R(-.16,.14)),c)
def bloom(q,s,purple):
    h=s*(.94 if purple else .49)
    top=q+up*h+V((.1*s,0,0))
    flowers.stem([q-up*.07,top],[.017*s,.009*s],(.15,.31,.04))
    if purple:
        c=random.choice([(.41,.093,.77),(.29,.089,.65),(.7,.215,.53)])
        for k in range(9):
            p=top-up*(.043*s*k)
            for j in range(5):
                r=s*(.047+.008*k)
                flowers.blade(p,radial(j*1.257+k)*r,.025*s,.44*r,-.022*s,c if k>1 else (.71,.42,.93))
    else:
        for j in range(9):
            flowers.blade(top,radial(j*.698)*.122*s,.025*s,.031*s,.014*s,(.98,.92,.76))
        flowers.stem([top,top+up*.047*s,top+up*.05*s],[.05*s,.032*s,0],(1,.56,.03))


def bush(q,s):
    for j in range(13):
        d=radial(j*2.4)
        tip=q+(d*R(.22,.81)+up*R(.22,.57)+V((.17,0,0)))*s
        roots.stem([q-up*.12,q+d*.27*s,tip],[.057*s,.038*s,.015*s],(.215,.089,.033))
        for k in range(28):
            e=radial(k*2.4)
            c=random.choice([(.115,.246,.028),(.044,.174,.046),(.223,.359,.044)])
            shrubs.blade(tip,e*R(.15,.4)*s,R(.03,.28)*s,.071*s,R(-.12,.09)*s,c)
    if roots.name=='Bank | stems': return
    for j in range(4):
        path=[q]
        drift=R(-.72,.72)
        for i in range(1,22):
            t=i*.091*s
            hit=front(q.x+drift*t+.074*math.sin(t*6+j),q.z-t)[0]
            if not hit or (hit-path[-1]).length>.38: break
            path.append(hit+V((0,-.023,0)))
        if len(path)>2:
            roots.stem(path,[s*.086*(1-i/len(path)) for i in range(len(path))],(.279,.133,.049),7)
# Find outward-facing pockets, scoring horizontal shelves over sheer stone.
spots=[(-8,6,3),(-6,9,2.1),(-4,12,2),(-1,11.6,1.7),(3,12,1.65),
       (7,13,1.7),(8,8,1.45),(1,16,2.1),(6,17.5,2),(-3,5,1.5),
       (-7,15,2.5),(-1,19,2.5),(9,19,2.2),(-10,11,2.5)]
for j,(cx,cz,span) in enumerate(spots):
    pockets=[]
    for i in range(470):
        dx,dz=random.gauss(0,.49),random.gauss(0,.41)
        if dx*dx+dz*dz>1: continue
        q,n,f,_=front(cx+dx*span,cz+dz*span)
        if not q or n.z<.29: continue
        green=turf[mesh.polygons[f].vertices[0]]
        if green<.34 and n.z<.68: continue
        pockets.append((n.z+.6*green-.55*(abs(dx)+abs(dz)),q))
        if i%2==0: tuft(q,R(.54,1.23),n.z>.59 and green<.86)
    pockets.sort(key=lambda a:-a[0])
    if not pockets: continue
    if j in [0,2,4,6,8,9,10,12,13]:
        bush(pockets[0][1],R(.88,1.51))
    if j in [0,1,2,3,5,7,9,10,13]:
        for _,q in pockets[2:24]:
            bloom(q,R(.61,1.18),random.random()<.48)
if meadow:
    for batch in [chips,grass,shrubs,roots,flowers]: batch.finish()
    chips,grass,shrubs,roots,flowers=[Batch(n) for n in (
        'Bank | outcrops','Bank | bent grass','Bank | scrub','Bank | stems','Bank | wildflowers')]
    random.seed(274)
    def soil(a,h):
        q,n,f,_=front(a,h)
        if q and n.z>.22 and turf[mesh.polygons[f].vertices[0]]>.56:
            return q
    # Short bent blades share the prevailing wind. Keep lower, open swales between drifts.
    for i in range(12500):
        a,h=R(-14.85,14.85),R(9,27.7)
        q=soil(a,h)
        if q is None: continue
        wind=math.sin(a*.68-h*1.4+.66*math.sin(a))+math.sin(h*.74+q.y*.57)
        if R(0,1)>(.54+.24*wind)*min(1,(h-9)/6): continue
        scale=R(.57,1.02)*(.91+.17*wind)
        c=random.choice([(.24,.41,.043),(.39,.49,.067),(.107,.28,.037),(.49,.457,.112)])
        for j in range(7):
            d=radial(R(0,6.28))
            grass.blade(q-up*.065+d*.044,(d*R(.09,.29)+V((.225,-.08,0)))*scale,
                        R(.18,.44)*scale,.033*scale,R(-.11,.12)*scale,c)
    # Group low scrub in the lee of exposed rock. Keep the highest crest open.
    for a,h,r in [(-11,17,1.4),(-6,20,1),(-4,20.8,.65),(5,22,1.4),(10,19.8,.9),(-11,13,.8)]:
        for j in range(18):
            q=soil(a+R(-1.65,1.65)*r,h+R(-.65,.65)*r)
            if q is None: continue
            if j<6: bush(q,R(.63,1.05)*r)
            else: shard(q,R(.2,.78)*r)
    for a,h,width,count in [(-11,14,2,55),(-7.5,18.7,3.1,94),(-3.1,17,1.6,34),
                            (2.5,20.4,2.5,58),(9,19,1.6,45),(-8,23,1.9,30)]:
        for j in range(count):
            t=R(-1,1)
            q=soil(a+width*t,h+.62*t+random.gauss(0,.49))
            if q is None: continue
            bloom(q,R(.68,1.21),abs(t)<.68 and random.random()<.72)
            for j in range(7):
                flowers.blade(q-up*.025,radial(j*.898)*R(.12,.26),.13,.046,.026,(.097,.264,.043))
    for i in range(5000):
        q=soil(R(-14.9,14.9),R(13,27))
        if q is None: continue
        for j in range(5):
            grass.blade(q-up*.04,radial(R(0,6.28))*.12+V((.124,0,0)),
                        R(.11,.22),.028,.027,(.26,.394,.052))
for batch in [chips,grass,shrubs,roots,flowers]: batch.finish()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
cam=scene.camera
close=cam.copy()
close.name='Shelf detail'
scene.collection.objects.link(close)
close.location=(-3,-19,12.6)
close.rotation_euler=(V((1,-5,10.6))-close.location).to_track_quat('-Z','Y').to_euler()
scene.cycles.samples=8
bpy.context.preferences.filepaths.save_version=0
if meadow:
    close.name='Upper meadow'
    close.location=(-12,-10,21.5)
    close.rotation_euler=(V((-5,4.7,18.1))-close.location).to_track_quat('-Z','Y').to_euler()
name='WestCliffMeadow' if meadow else 'WestCliffDetail'
scene.render.filepath='//'+name+'.png'
bpy.ops.wm.save_as_mainfile(filepath=str(source/(name+'.blend')),compress=True)
render('meadow' if meadow else 'detail')
scene.camera=close
render('upland' if meadow else 'shelf')


