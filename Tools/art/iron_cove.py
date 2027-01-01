"""Run in Blender from the project root. Append the two untouched study scenes."""
import bpy, numpy as np, math, random, bmesh
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
out=base/'IronCove.blend'
def append(file,title):
    with bpy.data.libraries.load(str(base/(file+'.blend'))) as (src,dst):
        dst.scenes=src.scenes
    s=dst.scenes[0]
    s.name=title
    return s

def read(seq,field,n):
    arr=np.empty((len(seq),n),'f')
    seq.foreach_get(field,arr.ravel())
    return arr

def fade(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def fracture(s):
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    me=s.objects['WestCut'].data
    p=read(me.vertices,'co',3)
    n=read(me.vertices,'normal',3)
    paint=me.color_attributes['Paint'].data
    c=read(paint,'color',4)
    # Limit carving to steep exposed stone. Turf, rooted shelves and back stay put.
    x,y,z=p.copy().T
    mask=fade((-n[:,1]-.19)/.54)*fade((.045+c[:,0]-c[:,1])/.077)*fade((2-y)/3)
    ids=np.where(mask>0)[0]
    x,y,z=x[ids],y[ids],z[ids]
    bed=z-.245*x+.09*y
    offset=np.zeros_like(x)
    shade=np.zeros_like(x)
    def score(d,w,depth,taper):
        # Unequal walls and a narrow shadow at the base of the cut.
        u=np.maximum(d/w,-d/(w*.54))
        core=np.maximum(0.,1-u)
        offset[:]+=depth*taper*(core+.15*np.maximum(0.,1-u*.52))
        shade[:]+=taper*(.56*core+.12*np.maximum(0,1-u*.44)-.16*np.maximum(0,1-abs(u-1.17)*3))
    for a,b,lean,length,width,depth in [
        (-2.4,13.4,.32,2.6,.29,.23),(-.48,13.2,.29,1.56,.16,.14),
        (1.18,13.6,-.42,1.98,.24,.19),(4.6,13.3,.31,2.1,.28,.24),
        (5.1,12.9,.32,1.52,.14,.11),(7.8,12.6,-.38,3.7,.26,.26),
        (-3.1,7.8,-.38,2.6,.26,.2),(.6,7.2,.38,2.8,.23,.18),
        (3.2,6.9,.4,2.26,.3,.27),(5.95,7.6,-.18,2.3,.16,.13),
        (7.7,5.4,.34,3.6,.27,.25),(-1.8,3.7,.29,4.7,.24,.28),
        (2.2,2.8,-.28,3.8,.34,.32),(4.85,2,.33,4,.27,.25),
        (-8.1,3,.45,3.3,.24,.19),(-7.35,3.5,.42,2.6,.19,.14)]:
        h=bed-b
        d=x-a-lean*h+.12*y+.095*abs(h-.42)+.032*np.sin(8*bed+a)+.015*np.sin(19*z)
        score(d,width,depth,fade((length-abs(h))/.85))
    for level,centre,span,slope,width in [(13.15,1,6,.018,.19),(12.82,2,3,-.04,.115),
            (11.62,6,4,.08,.18),(8.45,1,6,-.05,.17),(7.23,3,5,.065,.21),
            (6.86,5,3,.04,.13),(4.4,3,7,.05,.19),(2.15,-1,6,-.06,.14),(.3,6,5,.07,.19)]:
        d=bed-level+slope*(x-centre)+.06*np.sin(2*x)+.028*np.cos(7*x+z)
        score(d,width,width*.78,fade((span-abs(x-centre))/1.3))
    m=mask[ids]
    p[ids,1]+=m*np.minimum(.36,offset)
    c[ids,:3]*=(1-m*np.minimum(.73,shade))[:,None]*[.97,.99,1.06]
    # Ochre turf breaking into rusty soil on slanted shoulders.
    x,y,z=p.T
    heath=fade((c[:,1]-c[:,0]+.005)/.055)*fade((.92-n[:,2])/.55)*fade((z-2)/5)
    band=fade((np.sin(2.9*z-.76*x+.6*y)+.57*np.sin(4*x+2*y)+.3)*.64)
    c[:,:3]*=1+(heath*band)[:,None]*[.29,-.19,-.12]
    assert np.isfinite(p).all() and np.isfinite(c).all()
    me.vertices.foreach_set('co',p.ravel())
    paint.foreach_set('color',c.ravel())
    me.update()
    print('cuts',sum(m*offset>.03),'vertices')

def mesh(s,name,v,f,colors,mat,smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    assert not me.validate(),name
    paint=me.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    paint.data.foreach_set('color',np.column_stack((colors,np.ones(len(v)))).astype('f').ravel())
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.materials.append(mat)
    ob=bpy.data.objects.new(name,me)
    s.collection.objects.link(ob)
    return ob

def camera(s,name,pos,target,lens):
    cam=s.camera.copy()
    cam.data=cam.data.copy()
    cam.name=name
    cam.location=pos
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    s.collection.objects.link(cam)
    return cam

def beach(s,lane):
    rng=random.Random(193)
    R=rng.uniform
    def line(x):
        return -10.94+.37*x-.048*x*x+.16*np.sin(1.31*x)+.05*np.sin(3.8*x)
    def elevation(x,y):
        d=y-line(x)
        end=np.maximum(0,abs(x-.3)-4.7)
        return -1.5+.259*d+.052*np.sin(.94*x+1.64*y)+.032*np.sin(4*x-2*y)-.39*end**2
    mat=lane.objects['Buried gravel and verge stones'].active_material
    wet=mat.copy()
    wet.name='Cove | wave washed stone'
    next(n for n in wet.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.29
    x,d=np.mgrid[-7:8:181j,-1:7:97j]
    y=line(x)+d
    z=elevation(x,y)
    v=np.stack([x,y,z],axis=-1).reshape(-1,3)
    idx=np.arange(len(v)).reshape(x.shape)[:-1,:-1].ravel()
    f=np.stack([idx,idx+97,idx+98,idx+1],axis=1)
    shade=.53+.45*fade((z.ravel()+1.35)/.52)+.13*np.sin(6*x.ravel()+y.ravel())
    mesh(s,'Cove | shingle bank',v.tolist(),f.tolist(),shade[:,None]*[.185,.102,.082],mat)
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    bm.verts.index_update()
    pts=np.array([tuple(a.co) for a in bm.verts])
    faces=np.array([[a.index for a in poly.verts] for poly in bm.faces])
    bm.free()
    streams=[([],[],[]),([],[],[])]
    palette=np.array([[.41,.255,.22],[.24,.125,.105],[.35,.297,.26],[.15,.18,.179],
                      [.22,.245,.22],[.18,.11,.125],[.39,.283,.17],[.072,.128,.111]])
    # Size sorting along the strand. Reject crowded centres at each scale.
    taken={}
    for i in range(17500):
        x=R(-5.7,6.5)
        y=line(x)+R(-.84,5.85)
        z=elevation(x,y)
        if z< -1.83 or z>-.08: continue
        radius=R(.25,.59) if i<68 else R(.096,.214) if i<1700 else R(.039,.099)
        if z< -1.39 and i<68 and abs(x)<3:continue
        a,b=math.floor(x/.32),math.floor(y/.32)
        reach=math.ceil((.59+radius)*.76/.32)
        if any((x-u)**2+(y-w)**2<(.76*(radius+r))**2 for j in range(a-reach,a+reach+1)
               for k in range(b-reach,b+reach+1) for u,w,r in taken.get((j,k),[])): continue
        taken.setdefault((a,b),[]).append((x,y,radius))
        damp=z<R(-1.36,-1.13)
        vs,fs,cs=streams[int(damp)]
        t=R(-2,2)
        co,si=math.cos(t),math.sin(t)
        q=pts*(1+R(.05,.18)*np.sin(pts[:,0:1]*4+t)*np.cos(pts[:,2:3]*3))
        q=q*[radius,radius*R(.59,.95),radius*R(.42,.81)]
        q=q@np.array([[co,si,0],[-si,co,0],[0,0,1]])
        q[:,2]+=q[:,1]*.24+q[:,0]*R(-.26,.18)
        color=rng.choice(palette)*R(.73,1.19)*(.46 if damp else 1)
        fs.extend((faces+len(vs)).tolist())
        vs.extend((q+[x,y,z+radius*.12]).tolist())
        cs.extend(((.84+.24*pts[:,2:3])*color).tolist())
    for suffix,(vs,fs,cs),material in zip(['dry cobbles','wet cobbles'],streams,[mat,wet]):
        mesh(s,'Cove | '+suffix,vs,fs,cs,material)
        print(suffix,len(vs)//len(pts))
    sea=s.objects['Sea | foam and shallows'].data
    x,y,z=read(sea.vertices,'co',3).T
    paint=sea.color_attributes['Paint'].data
    c=read(paint,'color',4)
    shore=elevation(x,y)*3.86+5.79
    mask=fade((6-abs(x-.3))*1.3)*fade((y+16)*.8)
    edge=shore+.077*np.sin(x*8+y*6)+.04*np.cos(23*y)
    foam=fade((.24-abs(edge+.12))/.18)*(.79+.21*np.sin(24*x+14*y))
    sea_rgb=[.016,.109,.18]+np.exp(-.86*abs(shore[:,None]))*[.057,.244,.175]
    rgb=sea_rgb+(np.array([.92,.99,1])-sea_rgb)*foam[:,None]
    c[:,:3]+=mask[:,None]*(rgb-c[:,:3])
    paint.foreach_set('color',c.ravel())
    camera(s,'Shingle strand',(6.3,-15.8,1.68),(-1.2,-9.8,-.78),40)

def verge(lane):
    bpy.context.window.scene=lane
    bpy.context.view_layer.update()
    ground=lane.objects['Upper lane | 4 m running surface']
    paint=ground.data.color_attributes['Paint'].data
    c=read(paint,'color',4)
    x,y,z=read(ground.data.vertices,'co',3).T
    def cross(x,y):
        axis=-.2*y-(2/3-.2)*(np.maximum(0,y+1.4)**2-np.maximum(0,y-1.4)**2)/5.6
        return abs(x-axis)/np.hypot(1,.2+(2/3-.2)*np.clip((y+1.4)/2.8,0,1))
    d=cross(x,y)
    track=np.exp(-((d-.87+.06*np.sin(1.4*y+.3*x))/.26)**2)
    c[:,:3]*=1+track[:,None]*[.16,.21,.29]-fade((.65-d)/.6)[:,None]*[.14,.1,.07]
    c[:,:3]*=1+fade((d-2.3)/.8)[:,None]*[.08,-.035,.085]
    paint.foreach_set('color',c.ravel())
    rng=random.Random(229)
    R=rng.uniform
    vs,fs,cs=[],[],[]
    for i in range(5200):
        x,y=R(-11,8),R(-9,11)
        d=cross(x,y)
        if d<2.32: continue
        patch=.48+.24*math.sin(1.41*x+.68*y)+.19*math.cos(2.12*y-.61*x)+.1*math.sin(4*x+2*y)
        if patch<R(.05,.63): continue
        dry=.5+.28*math.cos(1.5*x+.32*y)+.21*math.sin(1.83*y-.57*x)
        size=R(.24,.65)*(.38+.78*patch)*min(1,(d-1.9)*.78)
        color=np.array([.109,.223,.034])*(1-dry)+np.array([.52,.402,.103])*dry
        for j in range(11):
            u,v=x+R(-.17,.17),y+R(-.17,.17)
            hit,point,_,_=ground.ray_cast((u,v,4),(0,0,-1))
            if not hit: continue
            h=size*R(.48,1.24)
            w=R(.009,.027)
            t=R(0,6.283)
            dx,dy=math.cos(t),math.sin(t)
            base=len(vs)
            for k,bend,width in [(0,0,1),(.64,.31,.79),(1,1,0)]:
                for sign in ([-1,1] if width else [0]):
                    vs.append((u+h*bend*(.39*dx+.37)-sign*w*dy*width,v+h*bend*(.41*dy+.09)+sign*w*dx*width,point.z-.035+h*k))
                    cs.append(color*(.34+.95*k)*R(.85,1.14))
            fs.extend([(base,base+1,base+3,base+2),(base+2,base+3,base+4)])
    mesh(lane,'Oat grass | wind along the lane',vs,fs,cs,lane.objects['Clump1'].active_material)
    camera(lane,'Summer verge',(-5,-5.6,1.85),(-1.3,1.5,.24),42)
    print('blades',len(vs)//5)

def widen_strand(s):
    # Open the strand around the existing tidal ribs. Move each cobble rigidly.
    def shift(x,z):
        return 3.18*fade((6.3-abs(x+.12))/3.45)*fade((.36-z)/1.4)
    for ob in s.objects:
        if not ob.name.startswith('Cove |'): continue
        me=ob.data
        p=read(me.vertices,'co',3)
        if 'cobbles' in ob.name:
            lumps=p.reshape(-1,42,3)
            x,y,z=lumps.mean(axis=1).T
            lumps[:,:,1]-=shift(x,z)[:,None]
        else:
            p[:,1]-=shift(p[:,0],p[:,2])
        me.vertices.foreach_set('co',p.ravel())
        me.update()
    sea=s.objects['Sea | foam and shallows'].data
    x,y,z=read(sea.vertices,'co',3).T
    paint=sea.color_attributes['Paint'].data
    c=read(paint,'color',4)
    u=y+shift(x,-1.5)
    line=-10.94+.37*x-.048*x*x+.16*np.sin(1.31*x)+.05*np.sin(3.8*x)
    shore=u-line+.2*np.sin(.94*x+1.64*u)+.124*np.sin(4*x-2*u)-1.5*np.maximum(0,abs(x-.3)-4.7)**2
    edge=shore+.093*np.sin(x*8+y*6)+.059*np.cos(23*y)
    foam=fade((.31-abs(edge+.18))/.21)*(.82+.17*np.sin(24*x+14*y))
    foam+=.42*fade((.087-abs(edge+.62))/.085)*fade(np.cos(5*x)+.35)
    rgb=[.016,.109,.18]+np.exp(-.86*abs(shore[:,None]))*[.057,.244,.175]
    rgb+=(np.array([.92,.99,1])-rgb)*foam[:,None]
    c[:,:3]+=fade(shift(x,-1.5)*3)[:,None]*(rgb-c[:,:3])
    paint.foreach_set('color',c.ravel())
    cam=s.objects['Shingle strand']
    cam.location=(5.8,-19.1,3.8)
    cam.rotation_euler=(Vector((-.8,-11.75,-.95))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=43
    s.objects['WestCut'].data.set_sharp_from_angle(angle=math.radians(34))
    s.objects['Cliff study'].data.lens*=.88

def finish(s,lane):
    bpy.context.window.scene=s
    s.camera=s.objects['Stone to turf']
    for scene in (s,lane):
        scene.render.filepath='//'+scene.name+'.png'
        scene.cycles.samples=8
        scene.cycles.use_denoising=True
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_perspective='CAMERA'
            view.overlay.show_overlays=False
            view.shading.color_type='VERTEX'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

if __name__=='__main__':
    assert not out.exists()
    s=append('WestCliffGame','Iron coast')
    lane=append('UpperLane','Meadow lane')
    fracture(s)
    beach(s,lane)
    verge(lane)
    widen_strand(s)
    finish(s,lane)
