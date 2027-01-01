"""Fit the Iron Cove study to the playable village's existing terrace and road outlines."""
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
from PIL import Image

root=Path(__file__).resolve().parents[2]
tmp=root/'Temp'
kit=tmp/'VillageScale'
out=tmp/'Outport'
out.mkdir(exist_ok=True)
models,records=json.loads((tmp/'settlement.json').read_text())
refs=json.loads((kit/'index.json').read_text())
files={}
def study(i):
    d=refs[i]
    with (kit/f'{i}.bin').open('rb') as f:
        p,n,c=[np.fromfile(f,'f',d['count']*k).reshape(-1,k) for k in (3,3,4)]
        faces=np.fromfile(f,'i',d['indices']).reshape(-1,3)
    return p,n,c,faces

def emit(name,p,n,c,uv,tri):
    files[name]=[len(p),tri.size]
    assert np.isfinite(p).all() and tri.max()<len(p)
    with (out/(name+'.bin')).open('wb') as f:
        for a in [p,n,c,uv]: a.astype('<f').tofile(f)
        tri.astype('<i').tofile(f)

def smooth(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)

# Sample the study's verges in metre space. Do not repeat its road down the map.
lane=next(i for i,r in enumerate(refs) if r['kind']=='road')
p,n,col,tri=study(lane)
z,x=np.mgrid[:852,:1032]/6.
grow=np.asarray(Image.open(root/'Game/Assets/Props/VillageArt/Village_Grow.png'))/255.
mask=np.asarray(Image.open(root/'Game/Assets/Props/VillageArt/Village_Mask.png'))[::2,::2]/255.
ax=x+.62*z+.85*np.sin(z*.49)
az=z-.62*x+1.1*np.cos(x*.29)
fold=lambda u: 1-np.abs((u%2)-1)
sample=np.column_stack([(fold(ax/19)*19-11).ravel(),(fold(az/21)*21-11).ravel()])
near=cKDTree(p[:,[0,2]]).query(sample)[1]
ridge=p[near,1].reshape(x.shape)
ridge=gaussian_filter(ridge,1.8)
mounds=.5+.23*np.sin(.9*ax+.61*az)+.27*np.cos(.71*az+np.sin(ax))
yard=np.zeros_like(x)
for path,i,t in records:
    if path.startswith('Dressing/') and ('VillageHouse' in models[i][1][0]['shader'] or '/House' in path):
        dx=x-74-t[3]; dz=z-72-t[11]
        q=np.hypot(dx,dz)
        yard=np.maximum(yard,smooth((10-q)/4)*smooth((q-2.2)/1.8))
# Protect folds, structures and landings. The remaining room determines the
# rise available to a frog approaching each bank from any direction.
from scipy.ndimage import maximum_filter,minimum_filter
h=(grow[:,:,2]*65280+grow[:,:,3]*255)/65535*40-4
world_x,world_z=x-74,z-72
edge=maximum_filter(h,5)-minimum_filter(h,5)>.25
keep=(h<2.5)|(h>18.1)|edge|((world_z>22)&(world_x>-48))|((x>135)&(z>61)&(z<78))
for path,i,t in records:
    if not path.startswith('Dressing/') or not models[i][1]: continue
    if 'VillageHouse' in models[i][1][0]['shader'] or '/House' in path or '/Church' in path:
        dx,dz=world_x-t[3],world_z-t[11]
        keep |= (abs(dx*t[0]+dz*t[8])<3.65)&(abs(dx*t[2]+dz*t[10])<3.65)
for name,(a,_,b) in json.loads((tmp/'village_survey.json').read_text())['markers'].items():
    if name.startswith(('Checkpoints/','Stations/')):
        keep|=(world_x-a)**2+(world_z-b)**2<1.65**2
# Keep a flush join at the exposed ends of the terrace strips.
for a,b in [(5.79,-20.27),(10.66,-18.02),(65.79,-17.65),(76.29,-21.02)]:
    keep |= (world_x-a)**2+(world_z-b)**2 < .28**2
# Leave the cellar entrances, road junctions and roof takeoffs at their surveyed elevation.
for cx,cz,rx,rz in [(-25,-1,5.3,3.5),(-26,-47,2.0,1.95),(-30,-30,2.1,2.1),
                    (20,-40,5.7,4.4),(-45,-56,5.5,4.9)]:
    keep |= ((world_x-cx)/rx)**2+((world_z-cz)/rz)**2<1
# Wide shoulders under the meadow, tighter rolling folds in front of cottages.
room=distance_transform_edt(~keep)/6
lane_dist=distance_transform_edt(mask[:,:,0]<.58)/6
swell=.56+.25*np.sin(.29*ax+.14*az)+.19*np.sin(.33*az-.12*ax)
relief=.17+.32*swell+.22*mounds+.58*np.clip(ridge,0,1)
for xx,zz,width,depth,peak,angle in [
    (-19,-43,9,5,2.45,.32),(-39,-29,5,8,2.05,.55),(-42,-50,8,5,1.74,-.65),
    (-2,-27,5,4,1.34,-.6),(11,-34,6,9,2.5,-.55),(32,-40,10,6,2.12,.5),
    (54,-29,6,8,2.6,.6),(-35,-8,5,3,1.05,-.4),(-15,-11,6,3,1.1,.4),
    (24,-19,6,4,1.15,.25),(4,-13,4,4,.94,-.3),(-50,-21,8,5,1.85,.42)]:
    u=(world_x-xx)*np.cos(angle)+(world_z-zz)*np.sin(angle)
    v=(world_z-zz)*np.cos(angle)-(world_x-xx)*np.sin(angle)
    relief+=peak*np.exp(-(u/width)**2-(v/depth)**2)
# The crown of the road itself rolls gently through the grass.
relief=np.minimum(relief,.16+.44*lane_dist+.23*swell)
relief=np.minimum(relief,.51*np.maximum(room-.45,0))
relief=gaussian_filter(relief,5.4)*smooth((room-.18)/1.35)
relief=gaussian_filter(relief,1.5)
relief[room<.25]=0
print('Rise percentiles',np.percentile(relief[relief>.03],[25,50,80,95,100]))
relief.astype('f').tofile(out/'banks.bin')
def height(a,b):
    return map_coordinates(relief,[(b+72)*6-.5,(a+74)*6-.5],order=1)

def refine(v,t):
    # Bisect all long edges, with identical midpoints in adjoining cells.
    for _ in range(10):
        a=v[t,:3]
        flags=np.linalg.norm(a-np.roll(a,-1,axis=1),axis=2)>.59
        count=flags.sum(1)
        if not np.any(count):break
        result=[t[count==0]]
        new=[v]
        offset=len(v)
        for k in (1,2,3):
            rows=t[count==k]
            if not len(rows):continue
            start=np.argmax(flags[count==k] if k==1 else ~flags[count==k],axis=1)
            if k==2:start+=1
            i,j,l=rows[np.arange(len(rows))[:,None],(start[:,None]+np.arange(3))%3].T
            def mid(a,b):
                nonlocal offset
                new.append((v[a]+v[b])*.5)
                offset+=len(a)
                return np.arange(offset-len(a),offset)
            ab=mid(i,j)
            def face(a,b,c):result.append(np.stack([a,b,c],1))
            if k==1:
                face(i,ab,l);face(ab,j,l)
            else:
                bc=mid(j,l)
                face(ab,j,bc)
                if k==2:
                    face(i,ab,bc);face(i,bc,l)
                else:
                    ca=mid(l,i)
                    face(i,ab,ca);face(ab,bc,ca);face(ca,bc,l)
        v,t=np.vstack(new),np.vstack(result)
    v,inv=np.unique(v,axis=0,return_inverse=True)
    return v,inv.ravel()[t]

tiles={i:(path.split('/')[-1],t) for path,i,t in records if path.startswith('Ground/Land/Ground/')}
with (tmp/'settlement.bin').open('rb') as f:
    for i,(_,parts) in enumerate(models):
        for q in parts:
            data=[np.frombuffer(f.read(size),d) for size,d in zip(q['sizes'],'fffi')]
            if i not in tiles:continue
            name,t=tiles[i]
            assert np.allclose(np.array(t).reshape(3,4)[:,:3],np.eye(3))
            p,c,uv,tri=[a.reshape(-1,k) for a,k in zip(data,[3,4,2,3])]
            v,tri=refine(np.column_stack([p,c,uv]),tri)
            a,b=v[:,0]+t[3],v[:,2]+t[11]
            lift=height(a,b)
            # Limit lift to the matching terrace. Aprons often share x/z
            # with a road overhead and must stay at the foot of the wall.
            base=v[:,1]+t[7]
            surface=map_coordinates(h,[(b+72)*6-.5,(a+74)*6-.5],order=1)
            lift*=1-smooth((np.abs(surface-base)-.05)/.19)
            lift[base<2]=0
            v[:,1]+=lift
            # Sink the taper by a few mm where the new and old floors meet.
            v[:,1]-=.011*smooth(lift/.03)
            # Store just the changed upward surface, in local tile space.
            pts=v[tri,:3]
            normal=np.cross(pts[:,2]-pts[:,0],pts[:,1]-pts[:,0])
            raised=(lift[tri].max(1)>.0005)&(normal[:,1]>1e-7)
            pts[raised].astype('<f').tofile(out/(name+'.solid'))
            n=np.stack([height(a-.16,b)-height(a+.16,b),np.full_like(a,.32),height(a,b-.16)-height(a,b+.16)],1)
            n/=np.linalg.norm(n,axis=1)[:,None]
            # Give the small vertical infill strips their geometric normals
            # rather than lighting all of them like horizontal walking ground.
            summed=np.zeros_like(n)
            for side in tri.T:np.add.at(summed,side,normal)
            slope=np.linalg.norm(summed,axis=1)
            steep=(slope>1e-7)&(summed[:,1]<slope*.98)
            n[steep]=summed[steep]/slope[steep,None]
            emit(name,v[:,:3],n,v[:,3:7],v[:,7:],tri)
print(len(files),'tiles',sum(v[1]//3 for v in files.values()),'faces',relief.max(),'m')
# Four separate windows of the actual sculpt. Remove the overall rake before
# fitting the surface to the existing shallow playable and deep coastal runs.
p,n,c,tri=study(0)
for k,(cx,cy) in enumerate([(-2,6),(2,9),(-1,11.8),(1,4.3)]):
    v=p.copy()
    v[:,0]-=cx
    v[:,1]=(v[:,1]-cy)*.72+1.85
    v[:,2]+=.46*(p[:,1]-cy)
    keep=(abs(v[:,0])<5.18)&(v[:,1]>-.5)&(v[:,1]<3.95)
    front=np.percentile(v[keep,2],65)
    keep &= v[:,2]>front-2.25
    ids,remap=np.unique(tri[keep[tri].all(1)],return_inverse=True)
    v=v[ids]
    v[:,2]=.91+.40*(v[:,2]-front)
    v[:,2]-=1.22*(1-smooth((5.17-abs(v[:,0]))/.5))
    v[:,2]-=1.24*smooth((v[:,1]-3.31)/.55)
    ns=n[ids].copy()
    ns[:,1]=(ns[:,1]-.46*ns[:,2])/.72
    ns[:,2]/=.4
    ns/=np.maximum(.001,np.linalg.norm(ns,axis=1)[:,None])
    colors=c[ids].copy()
    colors[:,:3]*=[.64,.63,.67]
    emit('Bed'+str(k),v,ns,colors,v[:,:2],remap.reshape(-1,3))
    print('Bed',k,len(v),remap.size//3)

# Retain an intermediate WestCut mesh for the remote bank across the water.
with (kit/'0.bin').open('rb') as f:
    f.seek((refs[0]['count']*10+refs[0]['indices']+refs[0]['lod'][0][1])*4)
    idx=np.fromfile(f,'i',refs[0]['lod'][1][1])
ids,t=np.unique(idx,return_inverse=True)
colors=c[ids].copy()
colors[:,:3]*=[.64,.63,.67]
emit('Headland',p[ids],n[ids],colors,p[ids,:2],t.reshape(-1,3))

# Extract loose stone from the outcrops, retaining the sculpt's chipped edges.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for label,source in [('Flake','Bank | outcrops'),('Gravel','Buried gravel and verge stones')]:
    # Find the two meshes by scene and size in the Blender manifest.
    j=next(i for i,d in enumerate(refs) if d['kind']=='rock' and d['count']==(15424 if label=='Flake' else 26067))
    v,n,c,t=study(j)
    graph=coo_matrix((np.ones(t.size),(t.ravel(),t[:,[1,2,0]].ravel())),shape=(len(v),len(v)))
    total,labels=connected_components(graph,directed=False)
    chosen=0
    for k in np.argsort(-np.bincount(labels)):
        ids,remap=np.unique(t[labels[t[:,0]]==k],return_inverse=True)
        q=v[ids]
        span=np.ptp(q,axis=0)
        if span[1]<.007 or max(span[0],span[2])<span[1]*1.15:continue
        q=(q-(q.min(0)+q.max(0))*.5)/max(span[0],span[2])
        emit(label+str(chosen),q,n[ids],c[ids],q[:,:2],remap.reshape(-1,3))
        chosen+=1
        if chosen==6:break
    assert chosen==6
for j,d in enumerate([r for r in refs if r['kind']=='flower' and r['tag']=='west']):
    p,n,c,t=study(refs.index(d))
    ids,remap=np.unique(t,return_inverse=True)
    p=p[ids]
    p[:,1]-=p[:,1].min()
    p/=p[:,1].max()
    emit('Wild'+str(j),p,n[ids],c[ids],p[:,:2],remap.reshape(-1,3))
(out/'files.json').write_text(json.dumps(files))
