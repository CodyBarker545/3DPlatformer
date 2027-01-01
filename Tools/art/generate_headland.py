"""Offline seeded variants of the village studies. Requires Python and numpy."""
import argparse
import json
from pathlib import Path
import struct
import numpy as np


BASE = Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
TYPES = {5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}

def load(path):
    data=path.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4s4I',data)
    assert magic==b'glTF' and version==2 and total==len(data) and kind==0x4E4F534A
    doc=json.loads(data[20:20+n])
    def access(i):
        a=doc['accessors'][i]
        view=doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in view
        dim={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        start=28+n+view.get('byteOffset',0)+a.get('byteOffset',0)
        raw=np.frombuffer(data,TYPES[a['componentType']],dim*a['count'],start).reshape(-1,dim)
        if a.get('normalized'):
            assert a['componentType']==5121
            return raw[:,:3].astype('f')/255.
        return raw
    def read(mesh):
        p,=mesh['primitives']
        v=np.column_stack([access(p['attributes'][k]) for k in ('POSITION','NORMAL','COLOR_0')])
        return v,access(p['indices']).reshape(-1,3)
    return doc,read

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-7)

def reduce_surface(v,tri,cell,axes):
    # Shared spatial bins also weld coincident seams. Skip the collapsed faces.
    key=np.floor(v[:,axes]/cell+.5).astype(np.int64)
    key-=key.min(axis=0)
    ids=np.ravel_multi_index(key.T,key.max(axis=0)+1)
    _,remap,count=np.unique(ids,return_inverse=True,return_counts=True)
    remap=remap.ravel()
    rows=np.column_stack([np.bincount(remap,weights=q)/count for q in v.T]).astype('f')
    a,b,c=remap[tri].T
    faces=np.stack([a,b,c],axis=1)[(a!=b)&(b!=c)&(a!=c)]
    # Keep one face when a narrow fold collapses onto the neighbouring plane.
    _,first=np.unique(np.sort(faces,axis=1),axis=0,return_index=True)
    return rows,faces[np.sort(first)]

def blades(v,tri):
    # Original ribbons have five quads each. Keep both roots, a curved midrib and tip.
    q=tri.reshape(-1,5,6)
    assert np.allclose(v[q[:,0,1],:3],v[q[:,1,0],:3])
    idx=np.stack([q[:,0,0],q[:,0,5],q[:,2,0],q[:,2,5],q[:,4,1]],axis=1)
    out=v[idx].copy()
    out[:,4,:3]=(v[q[:,4,1],:3]+v[q[:,4,2],:3])*.5
    faces=np.array([[0,2,3],[0,3,1],[2,4,3]])+np.arange(len(out))[:,None,None]*5
    return out.reshape(-1,9),faces.reshape(-1,3)

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def lane_distance(p):
    x,_,z=p.T
    y=-z
    axis=-.2*y-(2/3-.2)*(np.maximum(0,y+1.4)**2-np.maximum(0,y-1.4)**2)/5.6
    return np.abs(x-axis)/np.hypot(1,.2+(2/3-.2)*np.clip((y+1.4)/2.8,0,1))

GRASSES = ('Wind grass','Bank | bent grass','Straw','Wrack')

class Terrain:
    def __init__(self,seed,lane):
        self.lane=lane
        self.phase=np.random.default_rng(seed).uniform(0,2*np.pi,8)
    def field(self,p):
        x,h,z=p.T
        a,b,c,d,e,f,g,k=self.phase
        if self.lane:
            # Preserve the builder's Upper bend and vary only the ground beside it.
            y=-z
            t=smooth((lane_distance(p)-2.1)/1.9)
            roll=.18*np.sin(.81*x+.28*y+a)+.11*np.cos(.7*y+b)+.037*np.sin(1.9*x+.7*y+c)
            return np.column_stack((0*t,t*roll,0*t))
        return np.zeros_like(p)
    def shape(self,v):
        p=v[:,:3].copy()
        delta=self.field(p)
        # Transform shading normals by the inverse transpose of the deformation.
        a,b,c=[u+(self.field(p+.005*u)-delta)/.005 for u in np.eye(3,dtype='f')]
        n=v[:,3:6]
        v[:,3:6]=unit(np.cross(b,c)*n[:,0:1]+np.cross(c,a)*n[:,1:2]+np.cross(a,b)*n[:,2:3])
        v[:,:3]+=delta
        zone=np.sin(p[:,0]*.99+self.phase[5])*np.cos(.73*p[:,2]+self.phase[4])
        v[:,6:]*=1+.09*zone[:,None]
        assert np.max(abs(delta[:,1]))<=.33

def bake(seed,lane,out):
    name='LaneBase.glb' if lane else 'all_visible.glb'
    folder=BASE if lane else BASE/'CoastGame'
    doc,read=load(folder/name)
    terrain=Terrain(seed,lane)
    rng=np.random.default_rng(seed)
    binary=bytearray()
    views=[]
    accessors=[]
    def put(data,typ,indices=False,position=False):
        flat=data.astype(TYPES[typ])
        entry=dict(bufferView=len(views),componentType=typ,count=len(flat),type='SCALAR' if indices else 'VEC3')
        if position:
            entry.update(min=flat.min(0).tolist(),max=flat.max(0).tolist())
        if typ==5121:
            entry.update(normalized=True,type='VEC4')
            flat=np.column_stack((flat,np.full(len(flat),255,'u1')))
        views.append(dict(buffer=0,byteLength=flat.nbytes,byteOffset=len(binary),target=34963 if indices else 34962))
        binary.extend(flat.tobytes())
        binary.extend(bytes(-len(binary)%4))
        accessors.append(entry)
        return len(accessors)-1
    total=0
    stats={}
    for mid,mesh in enumerate(doc['meshes']):
        v,tri=read(mesh)
        nodes=[node for node in doc['nodes'] if node['mesh']==mid]
        key=nodes[0]['name']
        before=len(tri)*len(nodes)
        if 'translation' in nodes[0]:
            for node in nodes:
                pos=np.asarray(node['translation'])
                node['translation']=(pos+terrain.field(pos[None,:])[0]).tolist()
                if key.startswith(('Lupin','Daisy')):
                    node['scale']=(np.array(node['scale'])*rng.uniform(.89,1.09)).tolist()
        else:
            if key.startswith('Upper lane'):
                v,tri=reduce_surface(v,tri,.128,[0,2])
            elif key.startswith('Sea |'):
                v,tri=reduce_surface(v,tri,.17,[0,2])
            elif key in GRASSES:
                v,tri=blades(v,tri)
                if not lane and key in ('Wind grass','Bank | bent grass'):
                    # Vary the sun-bleached patches without moving the roots.
                    roots=v[::5,:3]
                    a,b=terrain.phase[:2]
                    warmth=np.sin(.81*roots[:,0]+a)*np.cos(.56*roots[:,2]+b)
                    v.reshape(-1,5,9)[:,:,6:9]*=1+warmth[:,None,None]*np.array([.12,.04,-.06])
            if lane:
                terrain.shape(v)
        assert np.isfinite(v).all() and tri.min()>=0 and tri.max()<len(v)
        if lane:
            v[:,3:6]=unit(v[:,3:6])
        preserve=not lane and key not in GRASSES and not key.startswith('Sea |')
        primitive=mesh['primitives'][0]
        primitive['attributes']={'POSITION':put(v[:,:3],5126,position=True),
            'NORMAL':put(v[:,3:6],5126),'COLOR_0':put(v[:,6:],5126) if preserve else put(np.rint(np.clip(v[:,6:],0,1)*255),5121)}
        primitive['indices']=put(tri.ravel(),5123 if len(v)<65536 else 5125,True)
        total+=len(nodes)*len(tri)
        stats[key]=[before,len(nodes)*len(tri)]
    doc.update(accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    meta=json.dumps(doc,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    with (out/name).open('wb') as stream:
        stream.write(struct.pack('<4s4I',b'glTF',2,28+len(binary)+len(meta),len(meta),0x4e4f534a))
        stream.write(meta)
        stream.write(struct.pack('<I4s',len(binary),b'BIN\0'))
        stream.write(binary)
    if lane:
        plants=json.loads((BASE/'LanePlants.json').read_text())
        for kind,placements in plants.items():
            p=np.array(placements)
            p[:,:3]+=terrain.field(p[:,:3])
            p[:,3]+=rng.uniform(-.45,.45,len(p))
            p[:,4]*=rng.uniform(.88,1.1,len(p))
            if kind.startswith('Clump'):
                # Thin whole clumps by wind exposure, leaving continuous shelter.
                exposure=np.sin(.78*p[:,0]+terrain.phase[3])+.75*np.cos(.65*p[:,2]+terrain.phase[4])
                p=p[rng.random(len(p))>.27*smooth((exposure+.12)/1.53)]
            plants[kind]=p[lane_distance(p[:,:3])>2.04].round(5).tolist()
        (out/'LanePlants.json').write_text(json.dumps(plants,separators=(',',':')))
    print(name,seed,total,'triangles before runtime LOD,', (out/name).stat().st_size,'bytes')
    return stats

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',type=int,default=47)
    args=parser.parse_args()
    if not 0<=args.seed<2**32: parser.error('seed must be an unsigned 32-bit integer')
    out=BASE/'Generated'/str(args.seed)
    out.mkdir(parents=True,exist_ok=True)
    meta=json.loads((BASE/'CoastGame/manifest.json').read_text())
    stats={key:bake(args.seed,lane,out) for key,lane in [('cliff',False),('lane',True)]}
    (out/'manifest.json').write_text(json.dumps(dict(seed=args.seed,cameras=meta['cameras'],
        triangles_source_and_generated=stats),indent=2))

if __name__=='__main__':
    main()


