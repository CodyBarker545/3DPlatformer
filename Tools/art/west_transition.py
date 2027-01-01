"""Sculpt the western cliff's grass-to-bedrock transition in a separate Blender study."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

source=Path(bpy.data.filepath)
assert source.name=='WestCliffCoast.blend'
scene=bpy.context.scene
land=scene.objects['WestCut']
def read(items,key,n):
    a=np.empty(len(items)*n,'f')
    items.foreach_get(key,a)
    return a.reshape(-1,n)
def sat(v): return np.clip(v,0,1)
def ease(v):
    v=sat(v)
    return v*v*(3-2*v)
def mix(c,tint,f):
    f=sat(f)[:,None]
    return c*(1-f)+np.asarray(tint)*f

# Each bed dies out in the slope. Its underside steps back faster than the grassy cap.
# Centre, height, half span, exposed thickness, projection, rise per metre.
beds=[
    (-3.95,13.98,4.55,1.20,.93,.29),(-5.73,12.92,2.92,.57,.49,.27),
    (-3.79,10.29,3.42,.86,.83,.35),(-5.48,9.09,2.54,.46,.54,.33),
    (-2.94,7.12,3.63,1.09,.72,.21),(-4.88,6.23,2.59,.57,.36,.19),
    (-.96,16.41,3.74,.74,.65,.24),(3.23,17.9,3.65,.77,.62,.27),
    (7.94,17.8,3.22,.84,.67,.29),(9.6,14.6,2.81,1.11,.8,.29),
    (10.7,10.17,2.94,1.17,.85,.32),(11.34,8.88,2.3,.73,.58,.25),
    (-11.54,11.9,3.25,1.44,.77,.32),(-13.32,10.34,2.31,.69,.41,.36),
    (-12.39,8.97,2.29,1.63,.66,.27),(-13.94,7.48,1.93,1.13,.41,.3),
    (-11.54,5.72,2.43,1.42,.63,.34),(-12.18,4.74,1.53,.72,.32,.29),
    (-10.38,16.9,3.22,.72,.68,.22)]
def sculpt(p):
    x,y,z=p.T
    small=np.sin(4.51*x+1.3*z)*np.cos(3.16*z-.42*y)
    joint=.115*np.sin(2.08*x+.33*z)+.061*small+.075*np.sin(.88*y+x)
    push=np.zeros_like(x)
    face=push.copy()
    crown=push.copy()
    recess=push.copy()
    for a,h,span,thick,depth,dip in beds:
        dx=x-a
        level=(z-h-dip*dx+joint)/thick
        width=ease((1-abs(dx/span)+.083*np.sin(z*3.27+x))/.61)
        split=ease((.32-abs(dx-.26*(z-h)-.11*small-.44*np.sin(h)))/.32)
        width*=1-.54*split
        across=width*ease((level+.64)/.32)*ease((1.04-level)/.91)
        ledge=width*ease((level-.04)/.53)*ease((1.47-level)/.77)
        under=width*ease((level+.97)/.34)*ease((-.22-level)/.33)
        push+=depth*(across-.14*under)
        face=np.maximum(face,across)
        crown=np.maximum(crown,ledge)
        recess=np.maximum(recess,under)
    # Colluvium fills the gully against the large cliff. It narrows between spurs.
    bank=np.exp(-((x+3.6+.14*(z-10)+.73*np.sin(z*1.1))/1.72)**2)*ease((z-2)/4)*ease((18-z)/4)
    rim=np.exp(-((z-16.12-.24*x+.39*np.sin(x*1.4))/1.14)**2)*ease((x+5)/4)*ease((11-x)/3)
    apron=np.maximum(bank,rim)
    p[:,1]-=.82*push+.44*apron+.19*crown
    p[:,2]+=.14*crown+.105*apron
    return face,crown,recess,apron,small

# The same continuous displacement keeps the original planting and ledge pieces attached.
skip={'Sea level | reference only','Sea | foam and shallows','Wrack'}
stones=['Coastal ledges','Bank | outcrops','Scree and flakes']
for obj in scene.objects:
    if obj.type!='MESH' or obj.name in skip: continue
    m=obj.data
    p=read(m.vertices,'co',3)
    active=(p[:,2]>1.1)&(p[:,2]<22.5)
    local=p[active]
    fields=sculpt(local)
    p[active]=local
    if obj==land:
        face,crown,recess,apron,small=fields
        keep=active
    m.vertices.foreach_set('co',p.ravel())
    m.update()

bpy.context.view_layer.update()
m=land.data
xyz=read(m.vertices,'co',3)[keep]
x,y,z=xyz.T
normal=read(m.vertices,'normal',3)[keep,2]
attr=m.color_attributes['Cavity'].data
masks=read(attr,'color',4)
turf=masks[keep,2]
rgba=read(m.color_attributes['Paint'].data,'color',4)
base=rgba[keep,:3]
patch=np.sin(2.75*x+z*.8)*np.sin(z*3.41-y*.7)+.57*small
chips=np.sin(11*x+3*z)*np.cos(8*z-.7*y)
slant=.55+.21*np.sin(.9*x+z*3.7)+.15*patch+.08*chips
rock=mix((.129,.053,.059),(.49,.22,.134),slant)
grass=mix((.041,.089,.021),(.291,.37,.056),.48+.21*patch+.23*normal+.14*chips)
expose=ease((face+.1*patch-.16)/.69)*(1-.65*ease((normal-.65)*3))
cap=ease((crown+.22*patch+.12*chips-.21)/.7)*ease((normal+.02)*1.48)
soil=ease((apron+.17*patch-.24)/.57)*ease((normal+.04)*1.54)*(1-expose)
creep=np.maximum(cap,soil)
color=mix(base,rock,expose)
color=mix(color,(.167,.081,.039),creep*(1-turf))
color=mix(color,grass,ease((creep-.16)*1.24)*.83)
color*= (1-.46*recess)[:,None]
masks[keep,2]=np.maximum(turf*(1-expose),creep)
rgba[keep,:3]=color
attr.foreach_set('color',masks.ravel())
m.color_attributes['Paint'].data.foreach_set('color',rgba.ravel())
m.update()
# Bury free-standing stones slightly and carry damp soil and moss across contact edges.
tree=BVHTree.FromObject(land,bpy.context.evaluated_depsgraph_get())
for name in stones:
    me=scene.objects[name].data
    p=read(me.vertices,'co',3)
    c=read(me.color_attributes['Paint'].data,'color',4)
    for i in np.where(p[:,2]>2)[0]:
        q,n,f,d=tree.find_nearest(p[i],1.8)
        if q is None: continue
        height=masks[m.polygons[f].vertices[0],2]
        if height<.14: continue
        t=min(1.,height*1.5)
        p[i]-=np.array(n)*min(.105,.2*d+.025)*t
        stain=t*max(0,1-d/.38)**1.5
        c[i,:3]=c[i,:3]*(1-.81*stain)+np.array([.105,.135,.028])*stain*.73
    me.vertices.foreach_set('co',p.ravel())
    me.color_attributes['Paint'].data.foreach_set('color',c.ravel())
    me.update()
# Scatter chips cut from the same fractured outcrops in pockets beneath the beds.
import bmesh
bm=bmesh.new()
bm.from_mesh(scene.objects['Bank | outcrops'].data)
layer=bm.verts.layers.float_color['Paint']
templates=[]
for v in bm.verts:
    if v.tag: continue
    group=[v]
    v.tag=True
    for w in group:
        for edge in w.link_edges:
            other=edge.other_vert(w)
            if not other.tag:
                other.tag=True
                group.append(other)
    if len(group)<38: continue
    lookup={w:i for i,w in enumerate(group)}
    center=sum((w.co for w in group),Vector())/len(group)
    radius=max((w.co-center).length for w in group)
    templates.append(([(w.co-center)/radius for w in group],
        [tuple(lookup[k] for k in f.verts) for f in sorted({f for w in group for f in w.link_faces},key=lambda f:f.index)],
        [tuple(w[layer]) for w in group]))
bm.free()
rng=np.random.default_rng(79)
verts,faces,colors=[],[],[]
for a,h,span,thickness,depth,dip in beds:
    for j in range(24):
        dx=rng.normal(.31*span,.34*span)
        if abs(a+dx)>14.7: continue
        q,n,_,_=tree.ray_cast((a+dx,-40,h+dx*dip-rng.uniform(.3,1.7)*thickness),(0,1,0))
        if q is None or n.z<.23 or q.z<2: continue
        points,polys,tones=templates[rng.integers(len(templates))]
        r=.06+.37*rng.random()**2
        offset=len(verts)
        for p in points:
            verts.append(q+r*Vector((p.x,p.y*.84,p.z*.83)))
        faces.extend(tuple(i+offset for i in f) for f in polys)
        colors.extend(tones)
chips=bpy.data.meshes.new('Weathered spill')
chips.from_pydata(verts,[],faces)
chips.update()
assert not chips.validate()
for key,data in [('Cavity',[(1,.5,0,1)]*len(verts)),('Paint',colors)]:
    attr=chips.color_attributes.new(name=key,type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.asarray(data,'f').ravel())
chips.color_attributes.active_color=attr
chips.materials.append(scene.objects['Bank | outcrops'].active_material)
scene.collection.objects.link(bpy.data.objects.new('Stone chips | slope pockets',chips))
print('Exposed, capped and infilled vertices:',*(int((a>.5).sum()) for a in (expose,cap,soil)),flush=True)
assert np.isfinite(rgba).all() and not m.validate()
study=scene.camera.copy()
study.name='Stone to turf'
study.location=(-11,-19,13.2)
study.rotation_euler=(Vector((-2,-4.5,11.8))-study.location).to_track_quat('-Z','Y').to_euler()
scene.collection.objects.link(study)
scene.render.filepath='//WestCliffTransition.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source.with_name('WestCliffTransition.blend')),compress=True)
for cam,label in [(scene.camera,'transition'),(study,'seam'),(scene.objects['Upper meadow'],'transition-close')]:
    scene.camera=cam
    scene.render.filepath=str(Path(__file__).resolve().parents[2]/'Docs/Images'/('bluff-'+label+'.png'))
    bpy.ops.render.render(write_still=True)
