"""Blender MCP pass on a clean IronCove.blend. Keep the first study intact."""
import bpy, math, random, numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
dest=root/'SourceAssets/Levels/Village/IronCoveMeadow.blend'

def read(seq,field,n):
    a=np.empty((len(seq),n),'f')
    seq.foreach_get(field,a.ravel())
    return a

def fade(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def beds(s):
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    me=s.objects['WestCut'].data
    p=read(me.vertices,'co',3)
    n=read(me.vertices,'normal',3)
    paint=me.color_attributes['Paint'].data
    col=read(paint,'color',4)
    x,y,z=p.copy().T
    rock=fade((col[:,0]-col[:,1]+.006)/.056)*fade((-y-1.2)/1.4)*fade((z-.2)/2)
    rock*=fade((.79-abs(n[:,2]))/.29)*fade((-n[:,1]-.02)/.42)
    ids=np.flatnonzero(rock)
    x,y,z=x[ids],y[ids],z[ids]
    # Trace the sloping bedding and cross joints through the original sculpt.
    # Long, shallow planes end abruptly in a steeper return face.
    h=z-.245*x+.045*y
    j=x-.31*h+.14*y+.063*np.abs(h-9)
    def relief(u,stops,heights):
        return np.interp(u,stops,heights)
    planes=relief(j,[-21,-13,-11,-10.6,-9,-8.7,-7.3,-6.9,-5,-4.65,-3.9,-3.63,-1.8,-1.27,-.6,-.34,1.6,2,3.35,3.7,5.4,5.8,7.5,8,14],
        [0,.06,.14,-.08,.05,-.12,.14,-.12,.14,-.16,.03,-.11,.19,-.14,.01,-.1,.18,-.14,.15,-.08,.19,-.11,.13,-.1,0])
    lip=relief(h+.044*j,[0,1.7,1.96,3.31,3.6,4.19,4.42,5.8,6.2,6.74,6.93,7.37,7.6,8.63,8.91,9.55,9.86,11.46,11.74,12.45,12.71,13.68,13.91,14.85,15.15,17],
        [0,.09,-.08,.1,-.14,.085,-.08,.06,-.08,.16,-.095,.05,-.11,.15,-.11,.14,-.07,.12,-.1,.08,-.1,.12,-.12,.095,-.07,0])
    # Shoulder facets break off in short runs, leaving pockets for plants.
    split=fade((np.sin(.91*h+.32*x)+.71)*.79)
    jut=planes*(.48+.64*split)+lip*(.68+.31*np.cos(1.8*x))
    weather=np.maximum(0,np.minimum(1,(.09-jut)*3))
    m=rock[ids]
    p[ids,1]-=m*jut
    col[ids,:3]*=1+(m*(.085-.32*weather))[:,None]
    me.vertices.foreach_set('co',p.ravel())
    paint.foreach_set('color',col.ravel())
    me.update()
    me.set_sharp_from_angle(angle=math.radians(24))
    print('stone',len(ids),np.max(abs(m*jut)))

def tuft_material():
    mat=bpy.data.materials.new('SimpleGrassTextured | seaside tufts')
    mat.use_nodes=True
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    im=bpy.data.images.load(str(root/'Game/addons/simplegrasstextured/textures/grassbushcc008.png'))
    im.pack()
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-720,100)
    vc=nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Paint'
    vc.location=(-720,350)
    bw=nt.nodes.new('ShaderNodeRGBToBW')
    bw.location=(-510,20)
    nt.links.new(tex.outputs[0],bw.inputs[0])
    scale=nt.nodes.new('ShaderNodeMath')
    scale.operation='MULTIPLY_ADD'
    scale.inputs[1].default_value=1.66
    scale.inputs[2].default_value=.54
    scale.location=(-360,50)
    nt.links.new(bw.outputs[0],scale.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.location=(-170,280)
    nt.links.new(vc.outputs[0],mix.inputs[1])
    nt.links.new(scale.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    nt.links.new(mix.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.29
    bs.inputs['Roughness'].default_value=.94
    nt.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
    return mat

def grass(lane):
    bpy.context.window.scene=lane
    bpy.context.view_layer.update()
    ground=lane.objects['Upper lane | 4 m running surface']
    old=lane.objects['Clump1'].active_material
    for ob in lane.objects:
        if ob.name.startswith(('Clump','Oat grass')):
            ob.hide_render=ob.hide_viewport=True
    rng=random.Random(8235)
    R=rng.uniform
    sin,cos=math.sin,math.cos
    def axis(y):
        return -.2*y-(2/3-.2)*(max(0,y+1.4)**2-max(0,y-1.4)**2)/5.6
    def bank(x,y):
        return abs(x-axis(y))/math.hypot(1,.2+(2/3-.2)*max(0,min(1,(y+1.4)/2.8)))
    def foot(x,y):
        hit,p,_,_=ground.ray_cast((x,y,5),(0,0,-1))
        return p.z if hit else None
    v,f,c,uv=[],[],[],[]
    b,g,d=[],[],[]
    for _ in range(10400):
        x,y=R(-12.7,8.7),R(-10.7,12.7)
        dist=bank(x,y)
        if dist<2.12: continue
        patch=.46+.22*sin(1.36*x+.74*y)+.17*cos(1.98*y-.65*x)+.125*sin(3.9*x+2.1*y)
        if patch<R(-.45,.26): continue
        yellow=max(0,min(1,.41+.26*cos(1.39*x+.29*y)+.25*sin(1.65*y-.55*x)+R(-.15,.15)))
        size=R(.26,.55)*(.62+.95*patch)*min(1,(dist-1.8)*1.45)
        tint=(np.array([.098,.215,.028])*(1-yellow)+np.array([.46,.399,.095])*yellow)*R(.69,1.15)
        wind=.23+.19*sin(.88*x+.55*y)+.12*patch
        t=R(0,math.pi)
        for a in [t,t+R(1.15,1.92)]:
            half=R(.46,.72)*size
            height=size*R(.92,1.34)
            dx,dy=half*cos(a),half*sin(a)
            ends=[foot(x+k*dx,y+k*dy) for k in [-1,1]]
            if None in ends: continue
            i=len(v)
            for h in [0,.48,1]:
                for k,z in zip([-1,1],ends):
                    v.append((x+k*dx+wind*height*h*h,y+k*dy+.09*h*height,z-.035+h*height))
                    uv.append(((k+1)/2,h))
                    c.append(tint*(.43+.85*h))
            f.extend([(i,i+1,i+3,i+2),(i+2,i+3,i+5,i+4)])
        # Curved foreground blades and soft oat heads catch grazing light.
        for _ in range(rng.randint(3,9)):
            u,w=x+R(-.2,.2),y+R(-.2,.2)
            if bank(u,w)<2.04:continue
            z=foot(u,w)
            if z is None: continue
            a=R(0,6.283)
            stalk=patch>.44 and R(0,1)<.084
            h=size*R(.63,1.38)*(1.44 if stalk else 1)
            width=R(.004,.012) if not stalk else .003
            slant=R(.12,.61) if not stalk else .16
            dx,dy=cos(a),sin(a)
            i=len(b)
            for j in range(7):
                q=j/6
                tip=width*(1-q**1.65)
                px=u+h*(wind*q*q+dx*slant*q**1.62)
                py=w+h*(.08*q*q+dy*slant*q**1.62)
                pz=z-.023+h*(q-.78*slant*q**3)
                for sign in ([-1,1] if j<6 else [0]):
                    b.append((px-dy*sign*tip,py+dx*sign*tip,pz))
                    d.append(tint*(.46+1.09*q))
                if 0<j<6:
                    k=i+2*j
                    g.append((k-2,k-1,k+1,k))
            g.append((i+10,i+11,i+12))
            if stalk:
                i=len(b)
                for q in (0,.32,.71,1):
                    r=.012*sin(math.pi*q)+.0006
                    for sign in (-1,1):
                        b.append((px+.052*q+sign*r,py+.014*q+sign*r*.55,pz+.092*q))
                        d.append([.73,.535,.208])
                for k in (i,i+2,i+4):g.append((k,k+1,k+3,k+2))
    tufts=mesh(lane,'SimpleGrassTextured | coastal grass',v,f,c,tuft_material())
    # Ground-level rays cross many clear texels before reaching the hillside.
    lane.cycles.transparent_max_bounces=96
    tufts.visible_shadow=False
    me=tufts.data
    layer=me.uv_layers.new()
    indices=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',indices)
    layer.data.foreach_set('uv',np.array(uv,'f')[indices].ravel())
    mesh(lane,'Bent grass | summer seed heads',b,g,d,old)
    print('tufts',len(v)//6,'blade faces',len(g))

def build(s,lane):
    assert not dest.exists()
    assert Path(bpy.data.filepath).name=='IronCove.blend' and not bpy.data.is_dirty
    beds(s)
    grass(lane)
    lane.camera=lane.objects['Summer verge']
    bpy.context.window.scene=s
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).parent))
    from iron_cove import mesh
    build(bpy.data.scenes['Iron coast'],bpy.data.scenes['Meadow lane'])
