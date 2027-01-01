"""Build a new coastal exposure study from the saved ground study, in Blender."""
import bpy, math, random
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
source=Path(bpy.data.filepath)
assert source.name=='WestCliffGround.blend'
scene=bpy.context.scene
land=scene.objects['WestCut']
stone=scene.objects['Bank | outcrops'].active_material
bot=scene.objects['Wind grass'].active_material
water=scene.objects['Sea level | reference only']
random.seed(458)
R=random.uniform
def vertex_color(m,colors):
    attr=m.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((colors,np.ones(len(colors)))).astype('f').ravel())
    m.color_attributes.active_color=attr
# Warp the rock, ledges and everything rooted on them together.
for ob in list(scene.objects):
    if ob.type!='MESH' or ob==water: continue
    m=ob.data
    a=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',a)
    x,y,z=a.reshape(-1,3).T
    mask=.49*np.clip((z+1.5)/2,0,1)*np.clip((22-z)/5,0,1)
    fold=np.sin(x*.85+.31*z)+.46*np.sin(1.67*x-.55*z)
    y+=mask*(.37*fold+.2*np.sin(1.4*z-.35*x))
    z+=mask*(.20*fold+.09*np.sin(x*2.8+y*.34))
    x+=mask*(.24*np.sin(.8*z)+.14*np.cos(z*1.66+x))
    m.vertices.foreach_set('co',a)
    m.update()
bpy.context.view_layer.update()
def front(x,h):
    return land.ray_cast((x,-40,h),(0,1,0))
def reefs():
    verts,faces,paint=[],[],[]
    def block(p,r,small=False):
        n=random.choice([7,8,9])
        tilt=R(.10,.43) if not small else R(-.7,.65)
        color=random.choice([(.42,.188,.127),(.335,.139,.113),(.50,.259,.175),(.28,.117,.098)])
        wet=min(1,max(.32,p.z+1.62))
        angle=R(-.38,.38)
        shape=[]
        for j in range(n):
            a=(j+R(-.21,.21))*math.tau/n
            dx=math.copysign(abs(math.cos(a))**.71,math.cos(a))
            dy=math.copysign(abs(math.sin(a))**.71,math.sin(a))
            shape.append((dx*R(.79,1.1),dy*R(.52,.77),R(-.105,.115)))
        layers=[(-.59,.72,.56),(-.12,1,.75),(.27,.91,.98),(.45,.61,1.16)]
        if r>.25:
            layers=[(-.6,.69,.5),(-.18,1,.77),(-.055,.96,.96),(.003,.79,.44),
                    (.062,.93,.68),(.32,.86,1.03),(.44,.69,1.21)]
        t=R(.59,1.09)
        start=len(verts)
        for k,(h,width,shade) in enumerate(layers):
            for j,(dx,dy,dz) in enumerate(shape):
                a=dx*width+R(-.046,.046)+h*.14
                b=dy*width+R(-.047,.047)
                v=V((a*math.cos(angle)-b*math.sin(angle),b*math.cos(angle)+a*math.sin(angle),
                     t*(h+dz)+tilt*a+.12*b))
                verts.append(p+v*r)
                lum=shade*wet*R(.87,1.09)
                paint.append(tuple(c*lum for c in color)+(1.,))
                if k:
                    i=start+n*k+j
                    m=start+n*k+(j+1)%n
                    faces.append((i-n,m-n,m,i))
        faces.append(tuple(reversed(range(start,start+n))))
        faces.append(tuple(range(len(verts)-n,len(verts))))

    for x,h,r in [(-10,12,1.56),(-11.43,11.3,1.04),(-9,12.3,.68),(-12,10.7,.48),
                  (-5.8,15.6,1.18),(-4.9,15.71,.62),(4,19,1.29),(5.2,19.33,.74),
                  (8,4,1.72),(9.3,4.52,.98),(-2,3.2,1.39),(-1.3,3.44,.86)]:
        hit,p,n,_=front(x,h)
        if hit:
            block(p,r)
            for j in range(12):
                ok,q,n,_=front(x+R(-1,1)*r,h-R(.28,1.45)*r)
                if ok and n.z>.21: block(q,r*R(.075,.32),True)
    # Two flooded hollows bounded by broken lips at low tide.
    for cx,cy,r in [(-5,-15.1,2.2),(3,-10.8,1.83)]:
        for j in range(14):
            a=j*.449
            p=V((cx+r*math.cos(a)+.39*math.sin(2*a),cy+.62*r*math.sin(a)+.25*math.cos(3*a),R(-1.71,-1.39)))
            block(p,R(.43,1.09))
            for k in range(3):
                block(p+V((R(-.75,.75),R(-.72,.72),-.08)),R(.14,.5),True)
    for x,y,r in [(-11,-16,2.7),(-13,-16.3,1.42),(-9,-15.85,1.77),(-7,-15.5,1.25),
                  (-1,-12.62,2.28),(.7,-12,1.2),(6,-11.13,2.52),(8,-10,1.74),(9.5,-9.8,.9)]:
        block(V((x,y,-1.54)),r*.87)
        block(V((x-.16*r,y-.26*r,-1.51)),r*.53)

    obj=bpy.data.objects.new('Coastal ledges',bpy.data.meshes.new('Beds'))
    scene.collection.objects.link(obj)
    me=bpy.data.meshes.new(obj.name+' | chipped beds')
    me.from_pydata(verts,[],faces)
    me.update()
    assert not me.validate()
    for key,values in [('Cavity',[(1.,.5,0.,1.)]*len(verts)),('Paint',paint)]:
        attr=me.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
        attr.data.foreach_set('color',[x for rgba in values for x in rgba])
    me.color_attributes.active_color=attr
    obj.data=me
    me.materials.append(stone)
    bevel=obj.modifiers.new('Worn rims','BEVEL')
    bevel.width=.013
    bevel.segments=2
    bevel.angle_limit=.41
    print(obj.name,len(verts),len(faces),flush=True)


reefs()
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
        if self.name in ('Straw','Wrack'):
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





flowers=Batch('Coastal flowers')
grass=Batch('Straw')
wrack=Batch('Wrack')
scrub=Batch('Wind pruned juniper')
def bog(q,s,iris):
    for i in range(7):
        d=radial(i*2.4)
        if iris:
            flowers.blade(q,d*.25*s,.4*s,.033*s,-.13*s,(.12,.31,.065))
        else:
            t=q+(d*.19+up*R(.21,.37))*s
            flowers.stem([q,t-up*.085*s,t,t+up*.012*s],[.012*s,.06*s,.04*s,.064*s],(.53,.096,.048),8)
            flowers.blade(t,-d*.1*s,.09*s,.064*s,.03*s,(.48,.22,.037))
    t=q+up*.7*s
    flowers.stem([q,t],[.016*s,.012*s],(.22,.35,.04))
    for j in range(3 if iris else 5):
        d=radial(j*(2.094 if iris else 1.257))
        if iris:
            flowers.blade(t,d*.17*s,.058*s,.062*s,.136*s,(.37,.22,.92))
            flowers.blade(t,-d*.096*s,.124*s,.041*s,-.025*s,(.54,.38,.96))
            flowers.blade(t+up*.012,d*.099*s,.046*s,.019*s,.018*s,(1,.64,.02))
        else:
            flowers.blade(t,d*.113*s,.037*s,.065*s,.135*s,(.56,.045,.029))
for cx,h,r,kind in [(-8,18.9,2,0),(-10,14,1.67,1),(3,20.6,2,0),(7,17.8,1,1),
                    (-6,9,1.45,2),(-5.1,7.9,1.1,3),(-2,16.5,1.15,1),(-4,12,1,2)]:
    for j in range(68 if kind<2 else 23):
        hit,q,n,f=front(cx+random.gauss(0,.58)*r,h+random.gauss(0,.29)*r)
        if not hit or n.z<.33 or land.data.color_attributes['Cavity'].data[land.data.polygons[f].vertices[0]].color[2]<.47: continue
        s=R(.61,1.26)
        if kind>=2: bog(q,s,kind==2)
        elif kind==0: bloom(q,s,True)
        else:
            t=q+up*.44*s
            flowers.stem([q,t],[.012,.007],(.22,.34,.04))
            for k in range(6):
                flowers.blade(t,radial(k*1.047)*.103*s,.031,.045*s,-.014,(1,.60,.022))
for i in range(1450):
    a=R(-14,14)
    hit,q,n,f=front(a,R(9,26))
    if not hit or n.z<.39 or land.data.color_attributes['Cavity'].data[land.data.polygons[f].vertices[0]].color[2]<.62: continue
    if math.sin(q.z*1.8-a*.63)<.18: continue
    for j in range(8):
        grass.blade(q-up*.044,V((R(.13,.44),R(-.23,.19),0)),R(.2,.48),.019,R(-.1,.12),(.68,.477,.126))
for a,h in [(-9.7,12.8),(-5,16),(5,19.6),(-7.1,7),(8,14.1),(-11,20.2)]:
    hit,q,n,f=front(a,h)
    if not hit: continue
    for i in range(24):
        d=radial(i*2.4)
        t=q+d*R(.21,.94)+V((.51,0,R(.22,.73)))
        scrub.stem([q-up*.12,t],[.058,.016],(.147,.066,.029))
        for j in range(28):
            scrub.blade(t,radial(j*2.4)*R(.13,.48)+V((.15,0,0)),R(.04,.28),.069,.018,
                        random.choice([(.037,.163,.094),(.095,.218,.062),(.18,.313,.094)]))
for b in (scrub,grass,flowers): b.finish()
# Salt deposits and lichen on the stone only.
for obj in [land,scene.objects['Coastal ledges'],scene.objects['Bank | outcrops'],scene.objects['Scree and flakes']]:
    m=obj.data
    def read(data,key,size):
        a=np.empty(len(data)*size,'f')
        data.foreach_get(key,a)
        return a.reshape(-1,size)
    x,y,z=read(m.vertices,'co',3).T
    c=read(m.color_attributes['Paint'].data,'color',4)
    bare=1-np.clip(read(m.color_attributes['Cavity'].data,'color',4)[:,2]*2,0,1)
    v=z-.21*x+.096*np.sin(x*2+y)+.034*np.sin(7*x+z)
    line=np.clip(1-abs(np.sin(v*1.46+.51*np.sin(.5*x)))*12,0,1)*np.clip(np.sin(x+y*.61),0,1)
    rust=np.clip((np.sin(4*x+2*y)+np.cos(5*z-y)+np.cos(7*x-9*z)+np.sin(x+z)-2.08)*1.3,0,1)
    for weight,tint in [(line*.54,(.782,.592,.389)),(rust*.74,(.754,.299,.039))]:
        f=(bare*weight*np.clip(z+1,0,1))[:,None]
        c[:,:3]=c[:,:3]*(1-f)+f*tint
    c[:,:3]*=(1-.26*np.clip(.42-z,0,1))[:,None]
    m.color_attributes['Paint'].data.foreach_set('color',c.ravel())


bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
trees=[BVHTree.FromObject(o,deps) for o in (land,scene.objects['Coastal ledges'],scene.objects['Scree and flakes'])]
water.hide_render=True
water.hide_viewport=True
tide=Batch('Sea | foam and shallows')
xs=[-300,*np.linspace(-19,19,544),300]
ys=[-300,*np.linspace(-22,2,344),300]
for j,y in enumerate(ys):
    for i,x in enumerate(xs):
        fade=max(0,min(1,(19-abs(x))*.65,(22+y)*.42,(2-y)*.5))
        p=V((x,y,-1.5+fade*(.014*math.sin(3*y+math.sin(x*1.32))+.009*math.sin(7*y+2*x))))
        near=min((tree.find_nearest(p,4)[3] for tree in trees),key=lambda v: 5 if v is None else v)
        d=near if near is not None else 5.
        froth=math.sin(x*7+math.cos(11*y))*.055+.043*math.sin(y*19+x*11)+R(-.047,.047)
        spray=max(0,min(1,(.185+froth-d)*11))
        if abs(d-.33-froth)<.038 and math.sin(4*x+y)>0: spray=.53
        k=math.exp(-.82*d)*fade
        c=(.017+.049*k,.116+.28*k,.191+.197*k)
        tide.point(p,tuple(v*(1-spray)+spray*.97 for v in c),1.)
        if i and j:
            a=len(tide.v)-1
            tide.f.append((a-len(xs)-1,a-len(xs),a,a-1))
        if d<.068 and R(0,1)<.021:
            for b in range(11):
                wrack.blade(p-up*.04,radial(R(0,6.28))*R(.14,.41),R(.073,.18),.039,.105,
                            random.choice([(.123,.125,.018),(.204,.112,.018),(.044,.114,.033)]))
wrack.finish()
tide.finish()
sea=scene.objects[tide.name]
surf=bot.copy()
surf.name='Sea glass'
sea.data.materials[0]=surf
bs=next(n for n in surf.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Roughness'].default_value=.32
waves=surf.node_tree
pos=waves.nodes.new('ShaderNodeNewGeometry')
stretch=waves.nodes.new('ShaderNodeVectorMath')
stretch.operation='MULTIPLY'
stretch.inputs[1].default_value=(.53,1.5,1)
noise=waves.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=2.1
noise.inputs['Detail'].default_value=2.4
noise.inputs['Distortion'].default_value=.36
bump=waves.nodes.new('ShaderNodeBump')
bump.inputs['Distance'].default_value=.071
bump.inputs['Strength'].default_value=.54
for i,node in enumerate([pos,stretch,noise,bump]): node.location=(-1030+218*i,-330)
waves.links.new(pos.outputs['Position'],stretch.inputs[0])
waves.links.new(stretch.outputs[0],noise.inputs[0])
waves.links.new(noise.outputs[0],bump.inputs['Height'])
waves.links.new(bump.outputs[0],bs.inputs['Normal'])
for f in sea.data.polygons: f.use_smooth=True
sun=scene.objects['Sun'].data
sun.energy=27500
sun.color=(1,.804,.57)
sun.size=7.6
sky=scene.objects['Sky'].data
sky.energy=16200
sky.color=(.54,.77,1)
# Mist in the distant studio background, leaving foreground detail clear.
nt=scene.world.node_tree
bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
tex=nt.nodes.new('ShaderNodeTexCoord')
sep=nt.nodes.new('ShaderNodeSeparateXYZ')
ramp=nt.nodes.new('ShaderNodeMapRange')
mix=nt.nodes.new('ShaderNodeMixRGB')
for i,node in enumerate([tex,sep,ramp,mix]): node.location=(-1020+210*i,80)
nt.links.new(tex.outputs['Normal'],sep.inputs[0])
nt.links.new(sep.outputs[2],ramp.inputs[0])
ramp.inputs[1].default_value=-.33
ramp.inputs[2].default_value=.02
nt.links.new(ramp.outputs[0],mix.inputs[0])
mix.inputs[1].default_value=(.16,.45,.82,1)
mix.inputs[2].default_value=(.96,1.17,1.31,1)
nt.links.new(mix.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.54
shore=scene.camera.copy()
shore.name='Tide pools'
shore.location=(-7,-28,6.7)
shore.rotation_euler=(V((-3,-13,-.1))-shore.location).to_track_quat('-Z','Y').to_euler()
scene.collection.objects.link(shore)
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//WestCliffCoast.png'
scene.cycles.samples=8
bpy.ops.wm.save_as_mainfile(filepath=str(source.with_name('WestCliffCoast.blend')),compress=True)
for cam,label in [(scene.camera,'coast'),(shore,'tide'),(scene.objects['Upper meadow'],'coast-close')]:
    scene.camera=cam
    scene.render.filepath=str(Path(__file__).resolve().parents[2]/'Docs/Images'/('bluff-'+label+'.png'))
    bpy.ops.render.render(write_still=True)
