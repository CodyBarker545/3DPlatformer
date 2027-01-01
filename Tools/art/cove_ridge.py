"""Refine the front and skyline of the isolated Blender headland."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
dest=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/IronCoveRidge.blend'

def read(seq,field,n,dtype='f'):
    a=np.empty((len(seq),n),dtype)
    seq.foreach_get(field,a.ravel())
    return a

def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def ridge(p):
    # A higher western knoll, a saddle, then a smaller exposed shoulder.
    x,y,z=p.T
    u=x+.16*(y-16)
    height=np.interp(u,[-19,-15,-12,-10.4,-9.1,-6.4,-4.8,-3.3,-1.5,1.3,3.4,5.7,7.1,9.8,11.6,13.9,18],
        [-4.4,-3.7,-1.6,-1.32,.04,.86,1.02,.6,.29,-1.76,-2.44,-1.73,-.54,-.93,-2.65,-3.41,-4.7])
    h=height*ease((z-16)/10)*ease((y-1)/10)
    # Step back the old straight section ends, leaving the tide line fixed.
    a=z-.26*y
    left=np.interp(a,[-10,1,4,6.4,8.3,10.8,12,15.2,17,19.3,21,26],
        [0,0,.52,1.65,1.1,1.65,2.4,2.75,2.45,3.76,3.51,4.78])
    right=np.interp(a,[-8,1,4,6,7.4,9.6,11.6,13.4,14.6,16,17.4,20,24],
        [0,0,.26,.05,.85,.49,.42,1.25,.75,1.24,2.48,2.94,3.4])
    dx=left*ease((-x-9.5)/8.7)-right*ease((x-6.5)/10)
    return np.stack([dx*ease((z-.5)/4),np.zeros_like(x),h],axis=1).astype('f')

def plane_edit(me,p,tri):
    col=me.color_attributes['Paint'].data
    rgb=read(col,'color',4)
    cav=read(me.color_attributes['Cavity'].data,'color',4)
    n=read(me.vertices,'normal',3)
    x,y,z=p.T
    weight=ease((-n[:,1]-.22)/.5)*ease((.43-cav[:,2])/.38)*ease((rgb[:,0]-rgb[:,1])/.05)
    h=z-.245*x
    # Each front is defined by a central fracture and sloping returns. Only
    # trim proud rock. Preserve recessed faces, open seams and the planted lips.
    depth=np.zeros_like(y)
    for cx,level,front,w,r,lean,slope,rake in [
        (-.34,14.1,4.04,1.72,1.38,.38,-.22,.11),
        (2.28,13.77,3.59,1.38,1.27,-.41,-.21,-.12),
        (4.74,13.69,3.03,1.02,1.46,.32,.15,-.22),
        (6.38,13.16,2.94,1.13,1.63,.3,-.35,.13),
        (-1.18,8.17,6.76,1.29,1.35,-.46,-.19,.1),
        (1.33,7.91,6.98,1.5,1.51,.41,.18,-.09),
        (3.87,7.67,6.83,1.18,1.56,.36,-.22,.13),
        (7.72,7.63,5.67,1.16,1.67,-.19,.24,-.16),
        (-.75,3.52,6.61,1.26,1.94,.38,.23,.08),
        (1.74,3.1,6.68,1.3,2.03,.32,-.17,-.16),
        (3.34,2.86,6.77,1.03,1.68,-.21,.13,-.15),
        (7.54,3.6,5.67,1.03,1.69,.25,.31,.03)]:
        v=h-level
        u=x-cx-lean*v
        ids=np.flatnonzero((abs(u)<w+.38)&(abs(v)<r+.38)&(abs(-y-front)<1.05)&(weight>0))
        a,b=u[ids],v[ids]
        # A chipped corner at the meeting of two intersecting planes.
        edge=np.minimum.reduce([w-abs(a),r-abs(b),w+.31-a+.62*b,r+.31+b+.59*a])
        plane=front+slope*a+rake*b-.41*np.maximum(0,-a-.37*b-.45*w)
        proud=np.maximum(0,-y[ids]-plane)
        depth[ids]=np.maximum(depth[ids],np.minimum(.42,proud*.92)*ease((edge+.26)/.52))
    cut=depth*weight
    active=tri[(cut[tri]>0).any(1)]
    def cross(q):
        return np.cross(q[active[:,1]]-q[active[:,0]],q[active[:,2]]-q[active[:,0]])
    before=cross(p)
    q=p.copy()
    for _ in range(60):
        q[:,1]=p[:,1]+cut
        bad=np.einsum('ij,ij->i',before,cross(q))<.15*np.einsum('ij,ij->i',before,before)
        if not bad.any():break
        factor=np.ones(len(q),'f')
        factor[active[bad].ravel()]=.36
        for k in range(8):
            fall=factor[active].min(1)+.078
            for i in active.T:np.minimum.at(factor,i,fall)
        cut*=factor
    assert not bad.any()
    # Fresh cleavage planes catch cooler pink light than weathered edges.
    rgb[:,:3]*=1+cut[:,None]*[.045,.13,.24]
    print('cut vertices',int((cut>.01).sum()),float(cut.max()))
    return q,rgb

def build(s):
    assert Path(bpy.data.filepath).name=='IronCoveHeadland.blend' and not dest.exists()
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    me=s.objects['WestCut'].data
    tri=read(me.loops,'vertex_index',1,'i').reshape(-1,3)
    p=read(me.vertices,'co',3)
    q,rgb=plane_edit(me,p,tri)
    final=q+ridge(q)
    def faces(v):
        return np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])
    initial=faces(p)
    valid=initial.any(1)
    # At a bend a very narrow triangle may span two slopes. Fit its middle
    # point to the linearly interpolated displacement of the long edge.
    for _ in range(10):
        bad=valid & (np.einsum('ij,ij->i',initial,faces(final))<=0)
        if not bad.any():break
        for face in tri[bad]:
            a,b,c=np.roll(face,-int(np.argmax(np.linalg.norm(p[face]-p[np.roll(face,-1)],axis=1))))
            t=np.dot(p[c]-p[a],p[b]-p[a])/np.dot(p[b]-p[a],p[b]-p[a])
            final[c]=p[c]+(1-t)*(final[a]-p[a])+t*(final[b]-p[b])
    assert not bad.any(),(int(bad.sum()),p[tri[bad][:2]])
    assert np.array_equal(valid,faces(final).any(1))
    assert np.array_equal(final[p[:,2]<.5],p[p[:,2]<.5])
    me.vertices.foreach_set('co',final.ravel())
    me.color_attributes['Paint'].data.foreach_set('color',rgb.ravel())
    me.update()
    me.set_sharp_from_angle(angle=.39)
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render or ob.name.startswith(('WestCut','Cove |','Sea |','Wrack')):continue
        if ob.name.startswith(('Bloom |','Crowberry clean','Juniper clean')):
            # Rigidly carry each planting by its root, preserving the flower model.
            root=ob.location.copy()
            if ob.name.startswith('Bloom |'):
                daisy=ob.material_slots[0].material.name.split(' | ')[-1] in ['White','Lavender']
                root=ob.matrix_world@Vector((0,.13 if daisy else 0,-.95))
            ob.location+=Vector(ridge(np.array([tuple(root)]))[0])
        else:
            assert ob.data.users==1 and ob.location.length<.001,ob.name
            v=read(ob.data.vertices,'co',3)
            ob.data.vertices.foreach_set('co',(v+ridge(v)).ravel())
            ob.data.update()
    s.camera=s.objects['Cliff study']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
