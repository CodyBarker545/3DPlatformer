import json, struct
from pathlib import Path

def read_glb(path):
    raw=Path(path).read_bytes();length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length]);offset=20+length
    size=struct.unpack_from('<I',raw,offset)[0]
    return doc,raw[offset+8:offset+8+size]

if __name__=='__main__':
    import sys
    for path in sys.argv[1:]:
        doc,_=read_glb(path)
        print(path)
        print('animations',[(a['name'],len(a['channels'])) for a in doc.get('animations',[])])
        print('nodes',[(i,n.get('name'),n.get('mesh'),n.get('skin'),n.get('children')) for i,n in enumerate(doc['nodes'])])
        print('meshes',[(m.get('name'),len(m['primitives'])) for m in doc['meshes']])
