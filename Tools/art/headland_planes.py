"""Refine bare stone in IronCoveFlowers using the existing connected mesh.
Normal filtering follows west_planes.py, restricted to exposed coastal faces.
"""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
dest=base/'IronCoveHeadland.blend'

def read(seq,field,num,dtype='f'):
    a=np.empty((len(seq),num),dtype)
    seq.foreach_get(field,a.ravel())
    return a

def ramp(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)

def cut(s):
    ob=s.objects['WestCut']
    me=ob.data
    paint=me.color_attributes['Paint'].data
    rgb=read(paint,'color',4)
    cav=read(me.color_attributes['Cavity'].data,'color',4)
    original=read(me.vertices,'co',3)
    x,y,z=original.T
    norm=read(me.vertices,'normal',3)
    # Zero movement on the cap, green shelves, beach and the rear survey edge.
    rock=(1-ramp((cav[:,2]-.07)/.31))*ramp((rgb[:,0]-rgb[:,1]+.004)/.045)
    mask=rock*ramp((z-.45)/1.3)*ramp((18.4-z)/1.8)*ramp((3-y)/2)*ramp((.72-norm[:,2])/.42)
    tri=read(me.loops,'vertex_index',1,'i').reshape(-1,3)
    vtx,inv=np.unique(tri[(mask[tri]>0).any(1)].ravel(),return_inverse=True)
    f=inv.reshape(-1,3)
    p0=original[vtx].copy()
    p=p0.copy()
    nv,nf=len(p),len(f)
    print(nv,nf,flush=True)
    def cross(pos):
        return np.cross(pos[f[:,1]]-pos[f[:,0]],pos[f[:,2]]-pos[f[:,0]])
    initial=cross(p)
    x,y,z=p0.T
    m=mask[vtx]
    # Three eroded undercuts wrapping the seaward shoulder. Return planes
    # rise rapidly up to a lip, then merge with the bed above.
    h=z-.24*x+.088*y
    side=ramp((x-6.3)/3.7)*ramp((2.4-y)/3.7)
    profile=np.interp(h,[-4,1.25,1.8,2.1,3.1,4.8,5.32,5.64,6.27,7.95,8.31,8.6,9.1,10.6,11.1,11.46,12.16,13.4,14.5,16],
        [0,.05,.38,-.13,-.06,.14,.59,-.15,-.05,.21,.48,-.14,0,.13,.6,-.19,-.06,.27,0,0])
    p[:,0]-=m*side*profile
    p[:,1]+=m*side*profile*.37
    # Local cross-joints terminate against the dipping beds.
    shadow=np.zeros(nv)
    for cx,level,lean,extent,width,depth in [
        (-.72,13.6,.31,1.78,.21,.20),(1.83,13.7,-.46,1.54,.27,.24),
        (5.8,12.9,.36,1.73,.35,.32),(7.95,11.85,.31,2.15,.28,.27),
        (-1.36,7.94,-.42,1.66,.22,.22),(2.92,7.24,.38,2.55,.3,.3),
        (6.32,6.97,.42,1.64,.26,.27),(8.55,6.52,-.16,2.63,.42,.37),
        (.52,3.42,.36,2.48,.31,.31),(4.08,3.44,-.22,2.1,.26,.27),
        (-7.4,4.52,.41,2.34,.24,.22)]:
        t=h-level
        u=x-cx-t*lean+.093*(y+5)+.063*abs(t+.24)
        w=width*(.84+.24*np.sin(t*3+cx))
        wedge=np.maximum(0,1-np.maximum(u/w,-u/(.6*w)))*ramp((extent-abs(t))/.67)
        p[:,1]+=m*wedge*depth
        shadow=np.maximum(shadow,wedge)
    # Match neighbouring triangle directions without smoothing across corners.
    keys=np.sort(f[:,[[0,1],[1,2],[2,0]]],axis=2)
    code=(keys[:,:,0].astype('int64')*nv+keys[:,:,1]).ravel()
    order=code.argsort()
    match=np.flatnonzero(np.diff(code[order])==0)
    adj=np.repeat(np.arange(nf,dtype='i'),3)
    a,b=order[match],order[match+1]
    adj[a]=b//3
    adj[b]=a//3
    adj=adj.reshape(-1,3)
    first=unit(cross(p))
    n=first.copy()
    for sigma,steps in [(.49,9),(.31,15),(.185,16),(.085,12)]:
        for k in range(steps):
            total=n.copy()
            for ix in adj.T:
                other=n[ix]
                sim=np.einsum('ij,ij->i',other,n)
                total+=other*np.exp((sim-1)/(sigma*sigma))[:,None]
            n=unit(total)
    n=unit(.94*n+.06*first)
    count=np.maximum(np.bincount(f.ravel(),minlength=nv),1)
    for _ in range(24):
        centre=(p[f[:,0]]+p[f[:,1]]+p[f[:,2]])/3
        delta=np.zeros_like(p)
        for j in f.T:
            move=np.einsum('ij,ij->i',centre-p[j],n)[:,None]*n
            for dim in range(3):
                delta[:,dim]+=np.bincount(j,move[:,dim],nv)
        p+=delta*(m/count)[:,None]
    # Fade back the full local edit around inversions and sliver triangles.
    shift=p-p0
    keep=np.ones(nv,'f')
    for k in range(48):
        bad=np.einsum('ij,ij->i',cross(p),initial)<.11*np.einsum('ij,ij->i',initial,initial)
        if not bad.any():break
        factor=np.ones(nv,'f')
        factor[f[bad].ravel()]=.42
        for _ in range(10):
            around=factor[f].min(1)+.055
            for col in f.T:
                np.minimum.at(factor,col,around)
        keep*=factor
        p=p0+shift*keep[:,None]
    assert not bad.any(),int(bad.sum())
    assert np.isfinite(p).all() and np.array_equal(p[m==0],p0[m==0])
    # Painted iron oxide, with cooler broken edges in sheltered areas.
    shade=ramp((.54-cav[vtx,0])/.46)
    tone=1-m*(.35*shadow+.19*shade+.22*side*np.maximum(profile,0))
    rgb[vtx,:3]*=tone[:,None]*(1+(m[:,None]*np.array([-.045,-.025,.085])))
    original[vtx]=p
    me.vertices.foreach_set('co',original.ravel())
    paint.foreach_set('color',rgb.ravel())
    me.update()
    me.set_sharp_from_angle(angle=.39)
    print('changed',sum(np.linalg.norm(p-p0,axis=1)>.001),'max',np.linalg.norm(p-p0,axis=1).max(),'flips',bad.sum())
    cam=s.objects['Stone to turf'].copy()
    cam.name='Outer shoulder'
    cam.data=cam.data.copy()
    s.collection.objects.link(cam)
    cam.location=(19,-20,10.8)
    cam.rotation_euler=(Vector((5,-4,9.7))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=42

def build(s):
    assert not dest.exists() and Path(bpy.data.filepath).name=='IronCoveFlowers.blend'
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    cut(s)
    s.camera=s.objects['Stone to turf']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
