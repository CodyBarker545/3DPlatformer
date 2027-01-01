"""Blender study on IronCoveRidge. Tilted bedding, split lips and loose flakes."""
from pathlib import Path
import bpy, bmesh, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
dest=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village/IronCoveStrata.blend'

def read(seq,field,n,dtype='f'):
    a=np.empty((len(seq),n),dtype)
    seq.foreach_get(field,a.ravel())
    return a

def fade(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

# Height at x=0, slope, start and end of exposed run, relief and thickness.
beds=[(14.36,.29,-2.4,4.9,.155,.45),(13.86,.27,-1.55,2.5,.075,.19),
      (13.31,.232,-2.2,6.4,.22,.48),(13.04,.24,2.7,7.9,.096,.19),
      (12.39,.32,4.5,9.6,.205,.38),(9.34,.192,-3.7,3.9,.165,.48),
      (8.61,.27,-2.6,5.3,.24,.49),(8.25,.265,-.4,4.4,.11,.23),
      (7.69,.30,2.6,8.7,.205,.34),(7.23,.29,3.5,9.3,.094,.21),
      (6.92,.225,-2.4,4.9,.16,.32),(4.25,.225,-3.3,4.8,.22,.54),
      (3.78,.21,-3.8,2.6,.082,.24),(3.25,.28,2.3,8.9,.21,.52),
      (2.38,.31,-.4,8.8,.135,.32),(1.95,.34,-3.1,2.4,.084,.26)]

def sculpt(me):
    p=read(me.vertices,'co',3)
    n=read(me.vertices,'normal',3)
    rgb=read(me.color_attributes['Paint'].data,'color',4)
    turf=read(me.color_attributes['Cavity'].data,'color',4)[:,2]
    x,y,z=p.T
    mask=fade((-n[:,1]-.14)/.56)*fade((.42-turf)/.39)*fade((rgb[:,0]-rgb[:,1])/.046)
    mask*=fade((-y-1)/1.6)*fade((.78-abs(n[:,2]))/.39)
    shift=np.zeros(len(p),'f')
    shadow=np.zeros_like(shift)
    for i,(level,slope,left,right,relief,thick) in enumerate(beds):
        js=np.flatnonzero((mask>0)&(x>left)&(x<right)&(np.abs(z-level-slope*x)<1.6))
        u=x[js];v=z[js]
        # Offset adjacent beds together at a pair of faults.
        shift_z=.14*fade((u-.33*v+2.95)/.27)-.21*fade((u+.24*v-6.33)/.32)
        h=v-level-slope*u-shift_z+.072*(y[js]+(4 if level>11 else 7))
        h+=.039*np.sin(2.4*u+.43*i)+.018*np.sin(6*u+3*v)
        t=h/thick
        strength=fade((u-left)/1.05)*fade((right-u)/1.17)*(.78+.22*np.cos(1.26*u+2*i))
        # Short recessed foot and a longer sunlit bevel. Vary the run length.
        profile=np.interp(t,[-.76,-.32,-.08,.29,.91,1.48],[0,.38,.78,-.53,-.14,0])
        shift[js]+=profile*strength*relief
        shadow[js]+=strength*np.interp(t,[-.68,-.11,.05,.34,.69,1.45],[0,.46,.35,-.17,-.07,0])
    dy=shift*mask
    tri=read(me.loops,'vertex_index',1,'i').reshape(-1,3)
    tri=tri[(dy[tri]!=0).any(1)]
    def cross(q):
        return np.cross(q[tri[:,1]]-q[tri[:,0]],q[tri[:,2]]-q[tri[:,0]])
    q=p.copy()
    before=cross(p)
    for _ in range(45):
        q[:,1]=p[:,1]+dy
        bad=(cross(q)*before).sum(1)<.14*(before**2).sum(1)
        if not bad.any():break
        w=np.ones(len(p),'f')
        w[tri[bad].ravel()]=.34
        for k in range(5):
            fall=w[tri].min(1)+.14
            for col in tri.T:np.minimum.at(w,col,fall)
        dy*=w
    assert not bad.any()
    assert np.array_equal(p[mask==0],q[mask==0])
    rgb[:,:3]*=1-(np.clip(shadow,-.16,.54)*mask)[:,None]*[1.02,.98,.76]
    me.vertices.foreach_set('co',q.ravel())
    me.color_attributes['Paint'].data.foreach_set('color',rgb.ravel())
    me.update()
    me.set_sharp_from_angle(angle=.39)
    print('Relief vertices',np.count_nonzero(abs(dy)>.004),'inversions',bad.sum())

def flakes(s):
    wall=s.objects['WestCut']
    rng=random.Random(6294)
    R=rng.uniform
    verts=[];faces=[];colors=[]
    # Broken prisms tapered towards their tips, with split oblique ends.
    def stone(centre,axis,across,up,length,depth,height,paint):
        base=len(verts)
        pts=[(-1,R(-.69,-.15)),(R(-.88,-.44),-1),(R(.19,.67),R(-1.1,-.78)),
             (1,R(-.71,.15)),(R(.47,.95),R(.61,.95)),(R(-.1,.22),1),(-.88,R(.48,.97))]
        edge=R(-.38,.38)
        tilt=R(-.19,.23)
        for scale,lift,light in [(.84,-.92,.52),(1,.29,.9),(.84,.81,1.1)]:
            for a,b in pts:
                u=a*scale+.12*lift
                v=b*scale+.06*lift
                h=lift*(1+edge*a)+tilt*b+R(-.095,.095)
                verts.append(tuple(centre+axis*(u*length)+across*(v*depth)+up*(h*height)))
                colors.append((*[c*light*R(.96,1.04) for c in paint],1))
        faces.append(tuple(range(base+6,base-1,-1)))
        for i in range(2):
            j=base+7*i
            for k in range(7):
                a=j+k;b=j+(k+1)%7
                faces.append((a,b,b+7,a+7))
        faces.append(tuple(range(base+14,base+21)))
    def iron():
        return np.array([.245,.115,.087])*R(.65,1.14)*[1,1,R(.89,1.23)]
    def cast(x,z):
        return wall.ray_cast((x,-31,z),(0,1,0))
    # Short runs only where a seam emerges into open air.
    for i,centres in [(0,[-.86,.08,1.61]),(2,[2.52,3.56,4.15]),(4,[6.7,7.25]),
                      (5,[-1.34,-.84]),(6,[.59,1.55,2.31]),(8,[4.71,5.43,7.21]),
                      (10,[2,2.55]),(11,[.3,1.35]),(13,[6.7,7.47]),(14,[3.2])]:
        level,slope,_,_,_,thick=beds[i]
        for x in centres:
            z=level+x*slope+thick*.41
            hit,p,n,_=cast(x,z)
            if not hit or n.y>-.42 or abs(n.z)>.69:continue
            axis=Vector((1,max(-.46,min(.46,-(n.x+slope*n.z)/n.y)),slope)).normalized()
            across=Vector((-axis.y,axis.x,.095)).normalized()
            up=axis.cross(across).normalized()
            across=up.cross(axis)
            stone(p+across*.085,axis,across,up,R(.34,.69),R(.22,.36),R(.075,.152),iron())
    lips=len(verts)//21
    # Search down from the lip for a supporting shelf, then cluster loose
    # fragments on the upward faces just inside the rim.
    placed=[]
    for cx,level in [(-2,12.4),(.9,12.2),(3.3,12.2),(6.9,11.6),(-3.7,9.4),
            (-2.4,9.1),(.3,9.65),(4.8,9.7),(7.2,8.1),(7.9,6.5),(.6,5.7),
            (-2.6,5.84),(3.4,5.76),(5.3,4.8),(-5.2,6.1),(-5.8,11.7)]:
        count=0
        for j in range(105):
            x=cx+rng.gauss(0,.53)
            z=level+.245*x+R(-.73,.68)
            hit,edge,normal,_=cast(x,z)
            if not hit:continue
            hit,p,n,idx=wall.ray_cast((x,edge.y+R(.035,.64),z+.78),(0,0,-1),distance=1.95)
            if not hit or n.z<.61:continue
            front=cast(x,p.z+.12)[1]
            if p.y-front.y>.79: continue
            l=R(.119,.27) if count<2 else R(.043,.139)
            if any((point-p).length<.75*(length+l) for point,length in placed):continue
            axis=Vector((1,R(-.53,.55),.24))
            across=n.cross(axis).normalized()
            axis=across.cross(n)
            stone(p+n*l*.072,axis,across,n,l,l*R(.45,.84),l*R(.27,.62),iron())
            placed.append((p,l))
            count+=1
            if count>=11:break
    me=bpy.data.meshes.new('Ironstone | fractured shelf edges')
    me.from_pydata(verts,[],faces)
    assert not me.validate()
    for name,data in [('Paint',colors),('Cavity',[(1,.5,0,1)]*len(verts))]:
        attr=me.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
        attr.data.foreach_set('color',np.asarray(data,'f').ravel())
    me.color_attributes.active_color=me.color_attributes['Paint']
    me.materials.append(s.objects['Coastal ledges'].active_material)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and all(f.calc_area()>1e-9 for f in bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob=bpy.data.objects.new('Ironstone | fractured shelf edges',me)
    s.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    surface=BVHTree.FromObject(wall,dg)
    pieces=BVHTree.FromObject(ob,dg)
    touching={me.polygons[j].vertices[0]//21 for _,j in surface.overlap(pieces)}
    assert len(touching)==len(verts)//21,'Detached stone'
    print(lips,'lips',len(placed),'flakes',len(me.polygons),'triangles')

def inspect_shelf(s):
    cam=s.objects['Stone to turf'].copy()
    cam.data=cam.data.copy()
    cam.name='Split shelf'
    cam.location=(-1.85,-14.6,12.1)
    cam.rotation_euler=(Vector((2.6,-6.93,9.12))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=47
    s.collection.objects.link(cam)

def build(s):
    assert Path(bpy.data.filepath).name=='IronCoveRidge.blend' and not dest.exists()
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    sculpt(s.objects['WestCut'].data)
    bpy.context.view_layer.update()
    flakes(s)
    inspect_shelf(s)
    s.camera=s.objects['Stone to turf']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    build(bpy.data.scenes['Iron coast'])
