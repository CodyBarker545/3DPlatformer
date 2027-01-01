"""Verify two generated GLB kits and the fixed four-metre running surface."""
import json
import numpy as np
from generate_headland import BASE, Terrain, load

def distance(p):
    x,_,z=p.T
    y=-z
    axis=-.2*y-(2/3-.2)*(np.maximum(0,y+1.4)**2-np.maximum(0,y-1.4)**2)/5.6
    return np.abs(x-axis)/np.hypot(1,.2+(2/3-.2)*np.clip((y+1.4)/2.8,0,1))

def check(seed):
    folder=BASE/'Generated'/str(seed)
    meta=json.loads((folder/'manifest.json').read_text())
    assert meta['seed']==seed
    source,original=load(BASE/'CoastGame/all_visible.glb')
    rocks={'WestCut','Bank | outcrops','Scree and flakes','Stone chips | slope pockets','Coastal ledges'}
    for name in ('all_visible.glb','LaneBase.glb'):
        doc,read=load(folder/name)
        for mid,item in enumerate(doc['meshes']):
            data,faces=read(item)
            assert np.isfinite(data).all() and faces.max()<len(data)
            # The original linear paint includes flower highlights above 1
            # and tiny negative channels in the deepest cracks.
            if name=='all_visible.glb':
                node=next(n for n in doc['nodes'] if n['mesh']==mid)
                if node['name'] in rocks:
                    assert node in source['nodes']
                    sculpt,indices=original(source['meshes'][mid])
                    assert np.array_equal(data,sculpt) and np.array_equal(faces,indices),node['name']
                    rocks.remove(node['name'])
                    continue
                if node['name']=='Wind grass':
                    grass=data[:,6:].copy()
            if item['primitives'][0]['attributes'].get('COLOR_0') is not None:
                color=doc['accessors'][item['primitives'][0]['attributes']['COLOR_0']]
                if color['componentType']==5126:
                    assert name=='all_visible.glb' and np.array_equal(data,original(source['meshes'][mid])[0])
                else:
                    assert np.all((data[:,6:]>=0)&(data[:,6:]<=1))
            if item['name'].startswith('Upper lane'):
                path=data[distance(data[:,:3])<2.,:3]
                assert len(path)>1000 and np.abs(path[:,1]).max()<.025
                assert not Terrain(seed,True).field(path).any()
                print('Seed',seed,'maximum lane offset',np.abs(path[:,1]).max())
    assert not rocks
    planting=json.loads((folder/'LanePlants.json').read_text())
    for name,locations in planting.items():
        assert distance(np.array(locations)[:,:3]).min()>2
    assert len(planting)==6 and len(meta['cameras'])==5
    for counts in meta['triangles_source_and_generated'].values():
        assert sum(x[1] for x in counts.values()) < sum(x[0] for x in counts.values())
    return grass

if __name__=='__main__':
    assert not np.array_equal(check(47),check(81))
    print('Both generated kits checked')
