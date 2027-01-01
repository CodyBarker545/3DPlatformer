"""Bake plant contacts against the editable face in Blender local metres."""
import bpy, random
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[2]
obj=bpy.data.scenes['Village | west cut'].objects['WestCut']
mesh=obj.data
tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
r=random.Random(634)
beds=[[],[],[]]
for x,y,spread in [(-8,3.,2.5),(-6.,5.6,2.),(-7,-1.,2.),(-4,-3.,2.4),(2,-5.4,1.9),(4.,-5.6,1.7),(8.,-2.7,1.6),(9.6,1.7,1.6),(1.3,5.3,1.4),(5.,4.,1.3),(-2.,5.,1.)]:
    for i in range(105):
        a=x+r.uniform(-spread,spread)
        b=y+r.uniform(-spread*.62,spread*.62)
        p,n,_,_=tree.ray_cast((a,-b,30),(0,0,-1))
        if p is None or n.z<.72 or p.z<1.2: continue
        kind=2 if i<3 and p.z>18 else (1 if i<11 and p.z>4 else 0)
        if any((q-p).length<[.14,.6,2.6][kind] for q in beds[kind]): continue
        beds[kind].append(p)
lines=['[gd_resource type="Resource" format=3]','','[resource]']
for label,bed in zip(['grass','scrub','spruce'],beds):
    lines.append('metadata/'+label+' = PackedVector3Array('+', '.join(str(round(v,4)) for p in bed for v in (p.x,p.z,-p.y))+')')
(root/'Game/Assets/Props/OpenHall/WestRoots.tres').write_text('\n'.join(lines)+'\n')
print([len(t) for t in beds])
