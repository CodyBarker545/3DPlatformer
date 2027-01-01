"""Blender-only surface and loose stone study, built on the saved meadow."""
import bpy
import math
import random
from pathlib import Path
from mathutils import Vector as V

source=Path(bpy.data.filepath)
assert source.name=='WestCliffMeadow.blend'
scene=bpy.context.scene
land=scene.objects['WestCut']
stone=land.active_material.copy()
stone.name='Ironstone | detached beds'
random.seed(107)
R=random.uniform

def surface(mat,loose=False):
    nt=mat.node_tree
    def node(kind,x,y,label):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=label
        return n
    def plug(socket,v):
        if isinstance(v,(tuple,float)): socket.default_value=v
        else: nt.links.new(v,socket)
    def blend(x,y,a,b,t,op='MIX'):
        n=node('MixRGB',x,y,op.title())
        n.blend_type=op
        for socket,v in zip(n.inputs,(t,a,b)): plug(socket,v)
        return n.outputs[0]
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs[0].links[0].from_socket
    normal=bs.inputs['Normal'].links[0].from_socket
    pos=node('NewGeometry',-1660,1820,'Metres').outputs['Position']
    stretch=node('VectorMath',-1430,1820,'Bedding' if loose else 'Wind direction')
    stretch.operation='MULTIPLY'
    plug(stretch.inputs[0],pos)
    plug(stretch.inputs[1],(.84,1.1,3.6) if loose else (.68,1.37,1.21))
    def field(scale,y,title):
        n=node('TexNoise',-1190,y,title)
        plug(n.inputs[0],stretch.outputs[0])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=3.8
        n.inputs['Roughness'].default_value=.63
        n.inputs['Distortion'].default_value=.18
        return n.outputs[0]
    broad=field(3.2 if loose else 1.55,2050,'Colour patches')
    fine=field(17.0 if loose else 9.5,1640,'Broken flakes' if loose else 'Short turf')
    grain=field(46.,1220,'Sand grains' if loose else 'Thatch')
    height=blend(-890,1420,fine,grain,.32)
    tone=blend(-665,1890,broad,height,.57)
    ramp=node('ValToRGB',-452,1910,'Oxide wash' if loose else 'Moss, turf and straw')
    plug(ramp.inputs[0],tone)
    colors=[(.31,(.24,.16,.21,1)),(.47,(.78,.62,.60,1)),(.56,(1.17,1.05,.94,1)),(.68,(1.61,1.49,1.31,1))] if loose else [
        (.31,(.13,.24,.19,1)),(.455,(.41,.61,.34,1)),(.53,(.91,1.04,.63,1)),
        (.596,(1.43,1.29,.83,1)),(.68,(1.9,1.55,1.28,1))]
    cr=ramp.color_ramp
    cr.elements.remove(cr.elements[1])
    for i,(v,c) in enumerate(colors):
        e=cr.elements.new(v) if i else cr.elements[0]
        e.position=v
        e.color=c
    if loose:
        mask=1.
    else:
        mask_node=node('MapRange',-380,1510,'Soil to grass')
        channels=next(n for n in nt.nodes if n.type=='SEPARATE_COLOR' and n.location.y<-800)
        plug(mask_node.inputs[0],channels.outputs[2])
        mask_node.inputs[1].default_value=.085
        mask_node.inputs[2].default_value=.5
        mask=mask_node.outputs[0]
    plug(bs.inputs[0],blend(-90,1790,base,ramp.outputs[0],mask,'MULTIPLY'))
    bump=node('Bump',-65,1420,'Surface grain')
    plug(bump.inputs['Height'],height)
    plug(bump.inputs['Normal'],normal)
    plug(bump.inputs['Strength'],.42 if loose else mask)
    bump.inputs['Distance'].default_value=.027 if loose else .014
    plug(bs.inputs['Normal'],bump.outputs[0])

surface(land.active_material)
surface(stone,True)

def rebuild(obj):
    # Each old six-sided shard supplies a buried centre and a local scale.
    original=obj.data.vertices
    assert len(original)%18==0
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
    def scatter(p,r):
        block(p,r)
        if r<.19: return
        for _ in range(random.randint(5,11)):
            x=p.x+R(-1.7,1.7)*r
            z=p.z-R(.16,1.7)*r
            hit,q,n,_=land.ray_cast((x,-40,z),(0,1,0))
            if hit and n.z>.24 and abs(q.y-p.y)<1.8*r:
                block(q,r*R(.085,.34),True)
    for i in range(0,len(original),18):
        ring=[v.co.copy() for v in original[i+6:i+12]]
        p=sum(ring,V())/6
        r=max((v-p).length for v in ring)
        scatter(p,r)
    if obj.name.startswith('Bank'):
        for a,h,r in [(-9,16.25,.52),(-8.39,16.42,.35),(-6.6,17.36,.29),
                      (-3.27,18.84,.43),(-2.73,18.96,.24),(1.7,19.1,.36),(7,20,.44)]:
            hit,q,n,_=land.ray_cast((a,-40,h),(0,1,0))
            if hit and n.z>.29: scatter(q,r)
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

for key in ['Bank | outcrops','Scree and flakes']: rebuild(scene.objects[key])
scene.cycles.samples=12
scene.render.filepath='//WestCliffGround.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source.with_name('WestCliffGround.blend')),compress=True)
for cam,label in [(scene.camera,'ground'),(scene.objects['Upper meadow'],'ground-close')]:
    scene.camera=cam
    scene.render.filepath=str(Path(__file__).resolve().parents[2]/'Docs/Images'/('bluff-'+label+'.png'))
    bpy.ops.render.render(write_still=True)
