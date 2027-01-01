"""Non-destructive shape keys on the weathered cliff. Units in metres."""
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
dest=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/IronCoveFractures.blend'
names=['01 | Planar breaks','02 | Directional joints','03 | Differential erosion']

def read(seq,field,n,dtype='f'):
    a=np.empty((len(seq),n),dtype)
    seq.foreach_get(field,a.ravel())
    return a

def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def shape(p):
    x,y,z=p.T
    h=z-.245*x
    flat,joint,wash=np.zeros((3,len(p)),'f')
    # Cross-sections of individual faces. Fold back the ends, retaining
    # some source relief and letting cracks pass through adjacent faces.
    for cx,level,depth,w,r,lean,tilt,rake in [
        (-.48,14.07,4.17,1.49,1.12,.32,-.21,.13),
        (1.76,13.72,3.86,1.02,1.04,-.23,.14,-.19),
        (4.63,13.37,3.37,1.12,1.32,.36,-.28,.08),
        (-.68,8.24,6.86,1.12,1.44,-.37,.16,-.12),
        (1.69,7.66,7.16,1.41,1.24,.41,-.23,.14),
        (3.94,7.95,7.12,1.17,1.09,.41,.21,-.16),
        (7.39,7.96,5.83,1.35,1.31,-.23,-.21,.1),
        (1.98,3.51,6.81,1.52,1.76,.32,-.14,.08),
        (6.95,4.08,5.67,1.02,1.44,-.22,.2,-.16)]:
        v=h-level
        u=x-cx-lean*v
        a=u/w;b=v/r
        bound=np.minimum.reduce([1-abs(a),1-abs(b),1.47-abs(a+.08)-abs(b-.17)])
        target=depth+tilt*u+rake*v-.53*np.maximum(0,a-.39*b-.56)-.37*np.maximum(0,-a-.22*b-.65)
        strength=ease((bound+.21)/.41)*ease((.86-abs(y+depth))/.43)
        delta=np.clip(-target-y,-.29,.33)*strength*.87
        flat=np.where(abs(delta)>abs(flat),delta,flat)
    # Joints terminate at planes of weakness. A chipped side and an abrupt
    # return give the two sides different highlights under the same sun.
    for anchor,level,lean,extent,width,deep in [
        (-.88,13.93,.35,1.39,.157,.21),(.48,13.91,.36,1.17,.225,.34),
        (.85,14.13,.36,.81,.105,.11),(3.61,13.67,-.27,1.43,.19,.27),
        (5.87,13.15,.37,1.52,.24,.31),(-1.09,8,-.31,1.51,.19,.25),
        (1.03,7.89,.43,1.67,.205,.29),(2.73,7.71,.44,1.68,.26,.39),
        (3.19,7.49,.43,1.06,.13,.14),(5.16,8.36,-.28,1.18,.22,.31),
        (7.63,7.94,-.24,1.39,.18,.25),(.28,3.05,.33,2.1,.24,.28),
        (2.89,3.35,.32,1.94,.26,.35),(7.21,3.62,-.22,1.82,.22,.28)]:
        t=h-level
        u=x-anchor-lean*t+.083*abs(t-.29)+.029*np.sin(6.8*t+anchor)+.015*np.cos(15*t)
        w=width*(1+.19*np.sin(4*t+.72*anchor))
        chisel=np.interp(u/w,[-1.35,-.55,-.07,.19,1.22,2.1],[0,-.07,.95,.82,.11,0])
        joint+=deep*chisel*ease((extent-abs(t))/.52)
    # Soft seams retreat while the resistant beds stand slightly proud.
    for level,slope,left,right,thick,depth in [
        (13.42,.227,-1.95,3.32,.41,.31),(13.07,.266,3.43,7.2,.32,.28),
        (8.35,.286,-1.54,4.33,.33,.33),(7.45,.28,3.1,8.29,.38,.29),
        (6.89,.214,-.76,3.44,.28,.19),(4.14,.227,-2.5,3.99,.41,.32),
        (3.33,.285,4.7,8.68,.32,.26)]:
        t=z-level-slope*x+.068*np.sin(1.83*x)+.024*np.sin(6.24*x)-.13*ease((x-.4*z+1)/.32)
        strength=ease((x-left)/.85)*ease((right-x)/.84)*(.79+.21*np.cos(x*1.57+level))
        wash+=depth*strength*np.interp(t/thick,[-1.35,-.76,-.23,.18,.49,.98,1.42],[0,.24,.98,.74,-.38,-.14,0])
    return np.stack([flat,joint,wash])

def build(s):
    assert Path(bpy.data.filepath).name=='IronCoveWeather.blend' and not dest.exists()
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    wall=s.objects['WestCut']
    me=wall.data
    assert me.shape_keys is None
    p=read(me.vertices,'co',3)
    x,y,z=p.T
    n=read(me.vertices,'normal',3)
    turf=read(me.color_attributes['Cavity'].data,'color',4)[:,2]
    rgb=read(me.color_attributes['Paint'].data,'color',4)
    mask=ease((.42-turf)/.38)*ease((rgb[:,0]-rgb[:,1])/.046)*ease((-y-1.55)/1.38)
    mask*=ease((-n[:,1]-.025)/.49)*ease((.85-abs(n[:,2]))/.35)
    mask*=ease((z-1.4)/1.4)*ease((17-z)/1.1)*ease((x+3)/1.1)*ease((9.2-x)/1.15)
    tri=read(me.loops,'vertex_index',1,'i').reshape(-1,3)
    dg=bpy.context.evaluated_depsgraph_get()
    chips=s.objects['Ironstone | fractured shelf edges']
    stones=BVHTree.FromObject(chips,dg)
    hits=BVHTree.FromObject(wall,dg).overlap(stones)
    # Retain one anchor triangle per piece, with a feathered border.
    anchors={chips.data.polygons[j].vertices[0]//21:i for i,j in hits}
    assert len(anchors)==186
    mask[tri[list(anchors.values())].ravel()]=0
    ids=np.flatnonzero(mask)
    d=np.zeros((3,len(p)),'f')
    d[:,ids]=shape(p[ids])*mask[ids]
    d/=np.maximum(1,np.abs(d).sum(0)/.49)
    f=tri[(d[:,tri].any(0)).any(1)]
    def cross(q):
        return np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]])
    before=cross(p)
    # All three edits act along Y. Oriented area is affine in their
    # weights, so its minimum across all slider settings occurs at a corner.
    keys=np.arange(1,8)[:,None]>>np.arange(3)&1
    q=p.copy()
    for k in range(50):
        bad=np.zeros(len(f),bool)
        for key in keys:
            q[:,1]=p[:,1]+d[key.astype(bool)].sum(0)
            bad|=(cross(q)*before).sum(1)<.15*(before**2).sum(1)
        if not bad.any():break
        w=np.ones(len(p),'f')
        w[f[bad].ravel()]=.41
        for _ in range(7):
            fall=w[f].min(1)+.102
            for col in f.T:np.minimum.at(w,col,fall)
        d*=w
    assert not bad.any() and np.isfinite(d).all()
    wall.shape_key_add(name='Original weathered cliff',from_mix=False)
    for name,shift in zip(names,d):
        key=wall.shape_key_add(name=name,from_mix=False)
        q[:,1]=p[:,1]+shift
        key.data.foreach_set('co',q.ravel())
        key.value=1
        print(name,(abs(shift)>.01).sum(),abs(shift).max())
    bpy.context.view_layer.update()
    hits=BVHTree.FromObject(wall,dg).overlap(stones)
    assert len({chips.data.polygons[j].vertices[0]//21 for i,j in hits})==186
    print('checked',len(f),'faces, all slider combinations and 186 contacts')
    s.camera=s.objects['Split shelf']
    bpy.context.view_layer.objects.active=wall
    wall.select_set(True)
    wall.active_shape_key_index=1
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
