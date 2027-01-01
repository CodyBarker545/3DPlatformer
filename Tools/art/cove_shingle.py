"""Blender study: sorted shingle and a wash line at the foot of Iron Cove."""
import bpy, bmesh, math, random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
dest=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/IronCoveShingle.blend'

def fade(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)

def read(items,k,n):
    a=np.empty((len(items),n),'f')
    items.foreach_get(k,a.ravel())
    return a

def material(orig,name,rough):
    mat=orig.copy()
    mat.name='Shore | '+name
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=rough
    tex=next(n for n in nt.nodes if n.type=='TEX_NOISE')
    tex.inputs['Scale'].default_value=19
    bump=next(n for n in nt.nodes if n.type=='BUMP')
    bump.inputs['Strength'].default_value=.32
    bump.inputs['Distance'].default_value=.012
    col=bs.inputs['Base Color']
    mult=nt.nodes.new('ShaderNodeMixRGB')
    mult.blend_type='MULTIPLY'
    mult.location=(-120,480)
    mult.inputs[0].default_value=1
    nt.links.new(col.links[0].from_socket,mult.inputs[1])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.location=(-460,650)
    for e,t,v in zip(ramp.color_ramp.elements,[.32,.68],[.62,1.32]):
        e.position=t
        e.color=(v,v,v,1)
    nt.links.new(tex.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],mult.inputs[2])
    nt.links.new(mult.outputs[0],col)
    return mat

def scatter(s,bank):
    rng=random.Random(692)
    R=rng.uniform
    # Place families of oblong cobbles on the existing curved bank. Most
    # long axes follow the strand. Resolve overlaps using elliptical radii.
    bins={}
    picked=[]
    for i in range(53000):
        x=R(-5.9,6.4)
        y=R(-17,-6.32)
        hit,p,n,_=bank.ray_cast((x,y,3),(0,0,-1))
        if not hit:continue
        z=p.z
        if z< -1.84 or z>.06:continue
        curve=z+.094*math.sin(1.35*x+.76*y)+.051*math.cos(3.1*x)
        high=curve>-.74
        inwash=curve< -1.28
        pocket=math.sin(1.47*x+.56*y)+.65*math.cos(2.13*y-.4*x)
        if i<85:
            if not inwash and (not high or pocket<.35):continue
            a=R(.28,.56)
        elif i<1600:
            if not high and not inwash and pocket<.55:continue
            a=R(.124,.255)*(1.13 if high else .91)
        elif i<10100:
            a=R(.061,.137)
        else:
            a=R(.026,.077)
        if z< -1.55-a*.52:continue
        b=a*R(.54,.93)
        t=R(-.85,.85)+.24+.29*math.sin(x*.82) if R(0,1)<.78 else R(0,math.pi)
        co,si=math.cos(t),math.sin(t)
        bx,by=math.floor(x/.26),math.floor(y/.26)
        reach=math.ceil((a+.56)/.26)
        accept=True
        for ii in range(bx-reach,bx+reach+1):
            if not accept:break
            for jj in range(by-reach,by+reach+1):
                for u,v,aa,bb,c,d in bins.get((ii,jj),()):
                    dx,dy=u-x,v-y
                    l2=dx*dx+dy*dy
                    if l2>(aa+a)**2:continue
                    r=math.hypot(a*(co*dx+si*dy),b*(co*dy-si*dx))
                    r+=math.hypot(aa*(c*dx+d*dy),bb*(c*dy-d*dx))
                    if l2<r*.845:
                        accept=False
                        break
                if not accept:break
        if not accept:continue
        bins.setdefault((bx,by),[]).append((x,y,a,b,co,si))
        picked.append((x,y,z,a,b,t,n.x,n.y,n.z))
    return np.array(picked)

def build_stones(s,bank):
    orig=bank.active_material
    for key in ['Cove | dry cobbles','Cove | wet cobbles']:
        ob=s.objects[key]
        ob.hide_render=ob.hide_viewport=True
    data=scatter(s,bank)
    rng=np.random.default_rng(4143)
    x,y,z,a,b,t,nx,ny,nz=data.T
    count=len(x)
    # Pale quartz, rose ironstone, cool grey slate, occasional sea-green stones.
    palette=np.array([[.50,.418,.36],[.32,.285,.261],[.36,.253,.211],[.445,.329,.29],
        [.191,.174,.191],[.218,.23,.226],[.207,.127,.112],[.106,.138,.125],
        [.145,.156,.17],[.53,.479,.42],[.34,.17,.122]])
    weights=np.array([.12,.15,.15,.115,.08,.075,.08,.045,.08,.055,.045])
    color=palette[rng.choice(len(palette),count,p=weights/weights.sum())]
    damp=1-fade((z+1.345+.06*np.sin(x*2.8)+.045*np.cos(5*y)+rng.uniform(-.054,.054,count))/.265)
    fleck=rng.uniform(.77,1.23,count)
    color*=fleck[:,None]*(1-damp[:,None]*np.array([.61,.61,.615]))
    color*=1+.17*np.sin(x*1.12+.77*y)[:,None]*np.array([1,.49,.18])
    color*=1-.22*fade((-z-.47)/.43)[:,None]
    mats=[material(orig,'sun dried cobbles',.77),material(orig,'damp shingle',.44),material(orig,'wave polished stone',.215)]
    vertices=[];faces=[];paint=[];slots=[];base=0
    piece_ids=[]
    for tier in (1,2,3):
        ids=np.where(np.where(a<.065,1,np.where(a<.32,2,3))==tier)[0]
        if not len(ids):continue
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=tier,radius=1)
        bm.verts.index_update()
        pts=np.array([v.co[:] for v in bm.verts])
        tri=np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        N=len(ids)
        A,B,T=a[ids,None],b[ids,None],t[ids,None]
        h=A*rng.uniform(.31,.75,(N,1))
        phase=rng.uniform(0,6.28,(N,1))
        exponent=rng.uniform(.73,1.08,(N,1,1))
        shape=np.sign(pts)*abs(pts)**exponent
        u,v,w=shape.transpose(2,0,1)
        jitter=1+.079*np.sin(3.1*u+phase)*np.cos(3.7*v-phase)+.057*np.sin(w*3.74+phase)
        u=(u+.13*v*w+.1*w*np.sin(phase))*jitter*A
        v=v*jitter*B
        dx=u*np.cos(T)-v*np.sin(T)
        dy=u*np.sin(T)+v*np.cos(T)
        dz=(w*jitter+.13)*h-(nx[ids,None]*dx+ny[ids,None]*dy)/np.maximum(.66,nz[ids,None])
        dz+=u*rng.uniform(-.21,.21,(N,1))+v*rng.uniform(-.14,.14,(N,1))
        assert np.all(dz.min(1)<0) and np.all(dz.max(1)>0)
        vertices.append(np.stack([x[ids,None]+dx,y[ids,None]+dy,z[ids,None]+dz],axis=-1).reshape(-1,3))
        faces.append((tri+base+np.arange(N)[:,None,None]*len(pts)).reshape(-1,3))
        light=(.845+.26*w+.048*np.sin(4*v+phase))
        # Rare pale quartz seams across larger slates.
        if tier>1:
            vein=(rng.random((N,1))<.14)*np.exp(-((u/A+.37*v/B-.24*w+.15*np.sin(phase))/.135)**2)
            light+=vein*.52
        paint.append((color[ids,None,:]*light[:,:,None]).reshape(-1,3))
        slots.append(np.repeat(np.digitize(damp[ids],[.18,.76]),len(tri)))
        piece_ids.append(np.repeat(ids,len(tri)))
        base+=len(pts)*N
    pos=np.vstack(vertices).astype('f')
    f=np.vstack(faces).astype('i')
    me=bpy.data.meshes.new('Strand | sorted tide stones')
    me.vertices.add(len(pos));me.vertices.foreach_set('co',pos.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    me.update(calc_edges=True)
    assert not me.validate()
    attr=me.color_attributes.new(name='Paint',domain='POINT',type='FLOAT_COLOR')
    attr.data.foreach_set('color',np.column_stack([np.vstack(paint),np.ones(len(pos))]).astype('f').ravel())
    me.color_attributes.active_color=attr
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.concatenate(slots).astype('i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update()
    ob=bpy.data.objects.new(me.name,me)
    ob['stones']=count
    s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    hits=BVHTree.FromObject(bank,dg).overlap(BVHTree.FromObject(ob,dg))
    face_owner=np.concatenate(piece_ids)
    assert len({face_owner[j] for _,j in hits})==count,'Detached beach stone'
    print(count,'stones',len(f),'triangles')
    # Finer grit shows through only in sheltered gaps.
    bank.data.materials[0]=material(orig,'fine strand gravel',.86)
    grit=bank.active_material.node_tree.nodes
    next(n for n in grit if n.type=='TEX_NOISE').inputs['Scale'].default_value=64
    next(n for n in grit if n.type=='BUMP').inputs['Distance'].default_value=.039
    q=read(bank.data.vertices,'co',3)
    c=read(bank.data.color_attributes['Paint'].data,'color',4)
    c[:,:3]*=[.64,.87,1.03]
    c[:,:3]*=(.42+.58*fade((q[:,2]+1.34)/.28))[:,None]
    bank.data.color_attributes['Paint'].data.foreach_set('color',c.ravel())

def wash(s,bank):
    sea=s.objects['Sea | foam and shallows'].data
    p=read(sea.vertices,'co',3)
    c=read(sea.color_attributes['Paint'].data,'color',4)
    ids=np.where((p[:,0]>-6.7)&(p[:,0]<6.8)&(p[:,1]<-6)&(p[:,1]>-21))[0]
    x,y,z=p[ids].T
    # Sample the actual berm's waterline rather than a straight strip.
    X=np.unique(x)
    line=[]
    for u in X:
        samples=[]
        for v in np.arange(-18.,-6.,.043):
            hit,q,n,_=bank.ray_cast((u,v,3),(0,0,-1))
            if hit and q.z>=-1.50:
                samples.append(v);break
        line.append(samples[0] if samples else -10)
    d=np.interp(x,X,line)-y
    weight=fade((6.25-abs(x-.1))/1.55)*fade((y+21)/3.5)*fade((d+1.7)/.92)
    a=np.sin(x*3.7+y*1.41)+.46*np.cos(9*x-2.1*y)+.29*np.sin(21*x+15*y)
    run=d+.102*a+.173*np.cos(1.95*x-.67*y)
    grain=np.random.default_rng(21).random(len(x))
    cells=.5+.26*np.cos(14*x+np.sin(23*y))+.24*np.sin(23*y-8*x)
    rim=fade((.32-abs(run-.175))/.23)*(.64+.29*cells+.16*grain)
    lace=fade((.124-abs(run-.54+.10*cells))/.104)*fade((a+1.28)*.75)
    spume=fade((.73-abs(run-.44))/.38)*fade((cells+grain-1.16)*2.4)
    foam=np.clip(rim+.56*lace+.53*spume,0,1)
    glow=np.exp(-.66*abs(run))*(.85+.15*a)
    water=np.array([.017,.116,.191])+glow[:,None]*[.048,.213,.168]
    water*=1+.086*np.sin(7*run+2*a)[:,None]
    result=water*(1-foam[:,None])+foam[:,None]*[.89,.97,.94]
    c[ids,:3]+=weight[:,None]*(result-c[ids,:3])
    p[ids,2]+=weight*(.064*np.exp(-((run-.35)/.23)**2)+.019*np.sin(run*5+1.3*a))
    sea.color_attributes['Paint'].data.foreach_set('color',c.ravel())
    sea.vertices.foreach_set('co',p.ravel())
    sea.update()

def settle(s):
    # Sink only the two sticking-up sandstone ribs at the middle of the strand.
    ledge=s.objects['Coastal ledges'].data
    bm=bmesh.new()
    bm.from_mesh(ledge)
    seen=set()
    for x,y in [(0,-12),(0,-13)]:
        v=min(bm.verts,key=lambda a:(a.co-Vector((x,y,-.7))).length)
        q=[v]
        while q:
            v=q.pop()
            if v in seen:continue
            seen.add(v)
            q.extend(e.other_vert(v) for e in v.link_edges)
    assert len(seen)==126
    # Use the original indices to keep the mineral paint and bevel weights.
    indices=[a.index for a in seen]
    bm.free()
    for i in indices:
        q=ledge.vertices[i].co
        q.z-=max(.0,.72*(q.z+1.32)+.09*(q.x+.5))
    ledge.update()
    sea=s.objects['Sea | foam and shallows']
    nt=sea.active_material.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    src=bs.inputs['Base Color'].links[0].from_socket
    xyz=next(n for n in nt.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    # Break up bright foam in the cove only. Leave blue water untouched.
    zone=nt.nodes.new('ShaderNodeVectorMath')
    zone.operation='DISTANCE'
    zone.location=(-1240,1050)
    nt.links.new(xyz,zone.inputs[0])
    zone.inputs[1].default_value=(0,-13.6,-1.5)
    fadeout=nt.nodes.new('ShaderNodeMapRange')
    fadeout.location=(-1050,1050)
    nt.links.new(zone.outputs['Value'],fadeout.inputs[0])
    fadeout.inputs[1].default_value=4.6
    fadeout.inputs[2].default_value=7.3
    fadeout.inputs[3].default_value=1
    fadeout.inputs[4].default_value=0
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.location=(-1250,650)
    nt.links.new(xyz,noise.inputs[0])
    noise.inputs['Scale'].default_value=10.2
    noise.inputs['Detail'].default_value=3.8
    noise.inputs['Distortion'].default_value=.46
    lace=nt.nodes.new('ShaderNodeMapRange')
    lace.location=(-1030,650)
    nt.links.new(noise.outputs[0],lace.inputs[0])
    lace.inputs[1].default_value=.36
    lace.inputs[2].default_value=.604
    lace.inputs[3].default_value=-.97
    lace.inputs[4].default_value=.85
    red=nt.nodes.new('ShaderNodeSeparateColor')
    red.location=(-780,320)
    nt.links.new(src,red.inputs[0])
    mask=nt.nodes.new('ShaderNodeMapRange')
    mask.location=(-580,430)
    nt.links.new(red.outputs[0],mask.inputs[0])
    mask.inputs[1].default_value=.074
    mask.inputs[2].default_value=.33
    def mult(a,b,x,y):
        m=nt.nodes.new('ShaderNodeMath')
        m.location=(x,y)
        m.operation='MULTIPLY'
        nt.links.new(a,m.inputs[0]);nt.links.new(b,m.inputs[1])
        return m.outputs[0]
    factor=mult(mult(lace.outputs[0],fadeout.outputs[0],-810,940),mask.outputs[0],-560,930)
    strength=nt.nodes.new('ShaderNodeMath')
    strength.location=(-325,920)
    strength.operation='ADD'
    nt.links.new(factor,strength.inputs[0])
    strength.inputs[1].default_value=1
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.location=(-62,840)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.use_clamp=True
    nt.links.new(src,mix.inputs[1]);nt.links.new(strength.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])

def build(s):
    assert Path(bpy.data.filepath).name=='IronCoveFractures.blend' and not dest.exists()
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    bank=s.objects['Cove | shingle bank']
    build_stones(s,bank)
    wash(s,bank)
    settle(s)
    s.camera=s.objects['Shingle strand']
    cam=s.camera.copy()
    cam.data=cam.data.copy()
    cam.name='Low tide | along the wash'
    cam.location=(5.68,-14.32,.45)
    cam.rotation_euler=(Vector((1.0,-13.44,-1.17))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=39
    s.collection.objects.link(cam)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
