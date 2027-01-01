"""Run in Blender via MCP. Bake the exported data with bake_village_face.gd."""
import bpy,bmesh,random,math,json
from pathlib import Path
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
root=Path('D:/SoftwareEng/Platformer')
R=random.Random(158)
u=R.uniform
scene=bpy.data.scenes.new('Open Hall | ten metre cut')
mesh=bpy.data.meshes.new('Rose ledge')
obj=bpy.data.objects.new('Village | Rose ledge',mesh)
scene.collection.objects.link(obj)
bm=bmesh.new()

def stone(poly,depth,bevel=.066,back=-.48,drift=.1):
    v=[]
    u(.12,.93) # preserve seeded offsets
    tilt=u(-.18,.18)
    cx=sum(x for x,z in poly)/len(poly)
    cz=sum(z for x,z in poly)/len(poly)
    for i,(x,z) in enumerate(poly):
        d=depth+tilt*(x-cx)+u(-.105,.105)
        v.append(bm.verts.new((x,-d,z)))
    for x,z in poly:
        v.append(bm.verts.new((x+drift, -back,z+u(-.045,.045))))
    n=len(poly)
    faces=[bm.faces.new(v[:n]),bm.faces.new(v[n:][::-1])]
    for i in range(n):
        j=(i+1)%n
        faces.append(bm.faces.new((v[i],v[n+i],v[n+j],v[j])))
    bmesh.ops.recalc_face_normals(bm,faces=faces)
    edges=set(e for f in faces for e in f.edges)
    bmesh.ops.bevel(bm,geom=list(edges)+v,offset=bevel,segments=2,profile=.57,clamp_overlap=True)
# Contours in elevation. The principal joint climbs toward the right.
for d,poly in [
(.69,[(0,-.3),(2.55,-.25),(2.37,.76),(1.65,1.15),(.4,.99),(0,.6)]),
(.83,[(0,.61),(.48,.91),(1.71,1.06),(1.44,2.54),(.62,2.84),(0,2.62)]),
(.52,[(0,2.51),(1.41,2.25),(2,3.08),(1.68,3.82),(0,3.84)]),
(.46,[(1.57,1),(2.26,.52),(3.44,.77),(3.2,1.89),(2.32,2.35),(1.37,2.56)]),
(.92,[(1.45,2.45),(2.24,2.23),(3.84,2.54),(3.64,3.16),(1.65,3.13)]),
(.69,[(1.62,3.09),(3.61,3.04),(4.2,3.86),(1.46,3.83)]),
(.76,[(2.33,-.23),(4.15,-.33),(4.1,.87),(3.25,1.02),(2.29,.72)]),
(.58,[(3.2,.86),(4.2,.69),(5.49,1.24),(5.67,1.88),(3.2,1.81)]),
(.48,[(3.19,1.74),(5.67,1.77),(5.24,2.53),(3.68,2.63)]),
(.81,[(3.65,2.48),(5.32,2.39),(6.34,2.87),(6.18,3.88),(4.05,3.81)]),
(.97,[(4,-.3),(5.58,-.3),(5.39,1.33),(4.06,.84)]),
(1.01,[(5.44,-.3),(6.54,-.25),(6.28,1.53),(5.84,2.09),(5.34,1.59)]),
(.64,[(5.29,1.52),(6.37,1.34),(7.07,2.2),(6.46,3.16),(5.36,2.62)]),
(.94,[(6.1,2.74),(6.85,2.16),(8.69,2.56),(8.24,3.76),(6.04,3.84)]),
(.52,[(6.37,-.25),(8.48,-.31),(8.41,1.58),(6.1,1.27)]),
(.73,[(6.1,1.2),(8.72,1.38),(8.6,2.64),(6.82,2.26)]),
(.85,[(8.26,-.27),(10,-.32),(10,1.33),(9.21,1.92),(8.37,1.53)]),
(.56,[(8.25,1.43),(9.26,1.78),(10,1.23),(10,3.87),(8.17,3.8),(8.55,2.54)])]:
    stone(poly,d)
def chip(x,z,w,h,d,b):
    stone([(x+w*a,z+h*c) for a,c in [(-.51,-.49),(.42,-.51),(.54,.1),(.23,.47),(-.31,.39),(-.53,.13)]],d,min(.054,h*.155),b,.03)
for x,z,w,h,d in [(1,.21,1.5,.95,1.22),(2.1,.05,1.18,.72,1.06),(3.84,1.04,1.33,.26,.87),(4.83,2.51,1.84,.28,1.01),(5.8,.28,1.38,1.13,1.26),(6.63,.1,1.03,.77,1.1),(8.32,.31,1.35,1.08,1.13),(9.35,.18,1.23,.69,1.07),(7.36,2.28,1.42,.26,1.02)]:
    chip(x,z,w,h,d,-.04)
for i in range(40):
    x=R.choice([1.25,2.1,5.89,8.66])+u(-.92,.92)
    w=u(.13,.51)
    d=u(.96,1.67)
    chip(x,.015,w,w*u(.42,.98),d,d-w*.84)
# Fractured lips and spalls below the main overhangs.
for x,z,w,h,d in [(1.33,1.03,1.55,.28,1.0),(1.97,1.17,.7,.23,.91),(2.74,2.38,1.55,.23,1.13),(3.65,2.54,.72,.26,1.02),(5.5,1.42,.58,.62,1.13),(6.42,1.36,.82,.26,.99),(7.88,2.52,1.35,.32,1.13),(8.53,1.56,.75,.47,.84),(3.84,.65,1.13,.42,.92),(6.23,3.22,.55,1.01,.97)]:
    chip(x,z,w,h,d,.14)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.39],cuts=3,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
for v in bm.verts:
    x,y,z=v.co
    v.co+=noise.noise_vector(v.co*2.87)*.091 + noise.noise_vector(v.co*6.4)*.035
    v.co.x=max(0,min(10,v.co.x)) - 5
    v.co.z=min(3.89,v.co.z+.083*math.sin(x*1.75)+.09*math.sin(x*.86+z)*math.sin(z*.8))
    v.co.y+=.073*math.sin(z*7.3+x*1.64)+.045*noise.noise(v.co*11)
    v.co.y*=max(.01,min(1.,(min(x,10-x)-.15+.16*math.sin(z*3.))*.95))
    v.co.y+=.65*max(0.,1.-min(x,10-x)*1.33)**2
    v.co.y*=1.-.46*max(0.,(z-3.28)/.62)
bm.normal_update()
bm.verts.index_update()
tree=BVHTree.FromBMesh(bm)
col=bm.verts.layers.float_color.new('Cavity')
dirs=[Vector((math.cos(i*2.4)*math.sqrt(1-t*t),math.sin(i*2.4)*math.sqrt(1-t*t),t)) for i in range(32) for t in [(i+.5)/16-1]]
for v in bm.verts:
    q=v.co
    weight=total=0
    for ray in dirs:
        c=v.normal.dot(ray)
        if c<=0: continue
        total+=c
        hit=tree.ray_cast(q+v.normal*.009,ray,1.1)[3]
        if hit!=None: weight+=c*(1-hit/1.1)
    ao=1-weight/max(.01,total)
    v[col]=(ao, .5+noise.noise(q*1.7)*.47, max(0,min(1,-q.y)),1)
for f in bm.faces: f.smooth=True
for e in bm.edges:
    if e.is_manifold and e.calc_face_angle()>.85: e.smooth=False
bm.to_mesh(mesh)
bm.free()
mesh.update()
bpy.data.libraries.write(str(root/'SourceAssets/Props/RoseLedge.blend'),{scene},compress=True)
# Bake planting contacts against the visible surface.
sites=[]
for i in range(3000):
    x=u(-4.5,4.5)
    loc,norm,idx,dep=tree.ray_cast(Vector((x,-3,u(.48,3.65))),Vector((0,1,0)),2.72)
    if loc is not None and norm.z>.62 and noise.noise(loc*1.85)>.025 and all((loc-Vector(a)).length>.095 for a in sites):
        sites.append(list(loc))
data=dict(sites=sites,v=[list(v.co) for v in mesh.vertices],n=[list(v.normal) for v in mesh.vertices],c=[list(a.color) for a in mesh.color_attributes['Cavity'].data],f=[i for p in mesh.polygons for i in p.vertices])
(root/'Temp/rose_ledge.json').write_text(json.dumps(data))
print(len(sites),len(data['v']),len(data['f'])//3, min(p[0] for p in data['v']),max(p[0] for p in data['v']))
