"""Extract the evaluated Blender studies for the read-only village viewer."""
from pathlib import Path
import bpy
import numpy as np
import json

dest = Path(__file__).resolve().parents[2] / 'Temp/VillageScale'
dest.mkdir(exist_ok=True, parents=True)
manifest = []
basis = np.array([[1,0,0],[0,0,1],[0,-1,0]],dtype='f')


def read(seq, field, width, dtype='f'):
    data = np.empty((len(seq),width),dtype)
    seq.foreach_get(field,data.ravel())
    return data


def simplify(points, faces, cell):
    # Retain actual sculpt vertices and their normals at every distance.
    bins = np.floor((points-points.min(0))/cell).astype('i')
    keys = np.ravel_multi_index(bins.T,bins.max(0)+1)
    _, first, inv = np.unique(keys, return_index=True, return_inverse=True)
    reduced = first[inv.ravel()][faces]
    a,b,c = reduced.T
    return reduced[(a!=b)&(b!=c)&(c!=a)]


def sample(me, ob):
    if 'Paint' in me.color_attributes:
        return read(me.color_attributes['Paint'].data,'color',4)
    # Bake the existing flower texture onto the reduced linked mesh.
    mat = ob.active_material
    image = next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB')
    w,h = image.size
    pixels = np.empty(w*h*4,'f')
    image.pixels.foreach_get(pixels)
    uv = read(me.uv_layers.active.data,'uv',2)
    idx = read(me.loops,'vertex_index',1,'i').ravel()
    c = np.ones((len(me.vertices),4),'f')
    x,y = ((uv%1)*[w,h]).astype(int).T
    c[idx] = pixels.reshape(h,w,4)[y,x]
    tint = {'Rose':[2.8,.65,.61],'Lilac':[1.65,1.22,1.2],'Lavender':[.58,.32,.96]}
    c[c[:,2]>.085,:3] *= tint.get(mat.name.split()[-1],[1,1,1])
    c[:,3] = 1
    return c


def emit(tag, kind, p, n, c, faces, poses):
    lod = []
    if kind in ('wall','road','rock','shingle'):
        for cell in (.085,.19,.42,.85):
            tri = simplify(p,faces,cell)
            if len(tri)>20 and len(tri)<.82*len(lod[-1][1] if lod else faces):
                lod.append((cell*.32,tri))
    with (dest/(str(len(manifest))+'.bin')).open('wb') as f:
        for arr in [p,n,c]:
            arr.astype('<f4').tofile(f)
        for _,tri in [(0,faces)]+lod:
            tri[:,[0,2,1]].astype('<i4').tofile(f)
    manifest.append(dict(tag=tag,kind=kind,count=len(p),indices=faces.size,
                         lod=[[d,t.size] for d,t in lod],poses=poses))


for tag,name in [('west','Iron coast'),('lane','Meadow lane')]:
    s=bpy.data.scenes[name]
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    groups={}
    for o in s.objects:
        if o.type!='MESH' or o.hide_render or o.name.startswith(('Tide |','Sea |','SimpleGrass')): continue
        groups.setdefault((o.data,o.active_material),[]).append(o)
    for objects in groups.values():
        ob=objects[0]
        kind='rock'
        for prefix,label in [('WestCut','wall'),('Upper lane','road'),('Bloom','flower'),
                             ('Crowberry','bush'),('Juniper','bush'),('Wind grass','grass'),
                             ('Bank | bent','grass'),('Straw','grass'),('Bent grass','grass'),
                             ('Strand','shingle'),('Cove |','shingle')]:
            if ob.name.startswith(prefix): kind=label
        poses=[]
        for item in objects:
            m=np.asarray(item.matrix_world)
            poses.append(np.column_stack((basis@m[:3,:3]@basis.T,basis@m[:3,3])).ravel().tolist())
        if kind=='flower':
            mod=ob.modifiers.new('Viewer only','DECIMATE')
            mod.ratio=.065
            bpy.context.view_layer.update()
        me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if kind in ('wall','flower') else ob.data
        p=read(me.vertices,'co',3)@basis.T
        n=read(me.vertices,'normal',3)@basis.T
        c=sample(me,ob)
        me.calc_loop_triangles()
        tri=read(me.loop_triangles,'vertices',3,'i')
        print(tag,ob.name,len(tri),len(poses),p.min(0),p.max(0),flush=True)
        if tag=='lane':
            # Fit the upper terrace and leave the descending wharf turn open.
            def margin(x,z):
                return np.minimum.reduce([x+8.25,8.9-x,z+12.9,10.9-z,
                                          np.maximum(abs(z-1)-2.85,x+1.95)])
            if kind in ('flower','bush'):
                poses=[t for t in poses if margin(t[3],t[11])>.32]
            else:
                edge=margin(p[:,0],p[:,2])
                tri=tri[edge[tri].min(1)>0]
                if kind=='road':
                    p[:,1]-=.92*np.clip(1-edge/1.7,0,1)**2
                else:
                    tri=tri[edge[tri].min(1)>1.2]
        if kind=='grass':
            if tag=='west':
                # Five ribbon segments become two, retaining every blade and tip.
                assert len(p)%12==0 and len(tri)==len(p)//12*10
                tri=(np.arange(len(p)//12)[:,None,None]*12+
                     np.array([[0,6,7],[0,7,1],[6,10,11],[6,11,7]])).reshape(-1,3)
            # Group nearby blades for frustum culling and a soft distance fade.
            buckets=np.floor(p[tri[:,0]][:,[0,2]]/7).astype(int)
            keys=buckets[:,0]*100+buckets[:,1]
            for key in np.unique(keys):
                ids,inv=np.unique(tri[keys==key],return_inverse=True)
                emit(tag,kind,p[ids],n[ids],c[ids],inv.reshape(-1,3),poses)
        elif kind in ('flower','bush'):
            # Keep one mesh buffer and divide its placements into local patches.
            emit(tag,kind,p,n,c,tri,poses)
            batches={}
            for t in poses:
                batches.setdefault((int(t[3]//9),int(t[11]//9)),[]).append(t)
            manifest[-1]['batches']=list(batches.values())
            manifest[-1].pop('poses')
        else:
            emit(tag,kind,p,n,c,tri,poses)
(dest/'index.json').write_text(json.dumps(manifest))
