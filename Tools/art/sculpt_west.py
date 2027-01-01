"""Build a single editable 15 m wide ironstone study in the measured Village master."""
import bpy, bmesh, math, json, random, runpy
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[2]
scene=bpy.data.scenes['Village | west cut']
assert not scene.objects.get('WestCut'), 'Do not replace an edited study'
r=random.Random(491)
u=r.uniform
H=json.loads((base/'Temp/village_survey.json').read_text())['heights']
bm=bmesh.new()
# Local X follows the outcrop north. Local -Y points seaward.
# Recess every bed into the actual surveyed slope, retaining its undulating crown.
def slope(x,z):
    row=H[round(72+9-x)]
    for i in range(50,0,-1):
        if row[i]<=z<=row[i-1] and row[i-1]>row[i]:
            return i-124-(z-row[i])/(row[i-1]-row[i])
    return -99.
def bed(profile, relief, bevel, rake=0.):
    rings=[]
    cx=sum(a for a,b in profile)/len(profile)
    cz=sum(b for a,b in profile)/len(profile)
    datum=slope(cx,cz)
    for spread,depth in [(1.,-3.4),(1.,-.24),(.91,.0)]:
        vs=[]
        for x,z in profile:
            a=cx+(x-cx)*spread
            h=cz+(z-cz)*spread
            d=datum-.28*(h-cz) + relief+depth+rake*(a-cx)+u(-.16,.16)
            if depth < -3: d=min(d,slope(a,h)-1.3)
            vs.append(bm.verts.new((a,-(d+84),h)))
        rings.append(vs)
    faces=[bm.faces.new(rings[0]),bm.faces.new(rings[-1][::-1])]
    for back,front in zip(rings,rings[1:]):
        for j in range(len(back)):
            faces.append(bm.faces.new([back[j-1],back[j],front[j],front[j-1]]))
    bmesh.ops.recalc_face_normals(bm,faces=faces)
    edges=set(e for f in faces for e in f.edges)
    bmesh.ops.bevel(bm,geom=list(edges)+sum(rings,[]),offset=bevel,segments=2,profile=.58,clamp_overlap=True)
# Inclined strata, crossing a deep fault offset in the middle.
rows=[
(-2.6,2.8,[-7.5,-4.6,-1.,1.6,5.8,7.5]),
(2.65,5.1,[-7.5,-5.6,-.4,3.8,7.5]),
(5.,9.8,[-7.5,-3.9,-1.4,2.6,5.,7.5]),
(9.65,11.1,[-7.5,-4.2,1.8,7.5]),
(11.,16.5,[-7.5,-5.2,-2.6,1.1,5.4,7.5]),
(16.3,19.2,[-7.5,-3.6,.7,4.1,7.5]),
(19.,22.3,[-7.5,-3.1,-.6,3.4,7.5])]
for k,(bottom,top,breaks) in enumerate(rows):
    for a,b in zip(breaks,breaks[1:]):
        w=b-a
        def pt(t,h):
            x=a+w*t
            x+=math.sin((x+1)*.75)*.32*(h-.5)
            x=max(-7.5,min(7.5,x))
            z=bottom+(top-bottom)*h+.15*x+.32*math.sin(x*.88+k*.34)
            if k==6: z-=h*abs(x)*.34
            return x,z
        profile=[pt(.025,.13),pt(.23,-.04),pt(.88,.01),pt(1.025,.17),pt(.96,.76),pt(.79,1.015),pt(.12,1.04),pt(-.02,.83)]
        bed(profile, u(1.15,2.8)-max(0,abs((a+b)/2)-4.2)*.42,.115 if k!=3 else .07,u(-.24,.24))
# Thin fractured brows, loose talus and wedges at the long joints.
def chip(x,z,w,h,d):
    bed([(x+w*a,z+h*b+w*a*.16) for a,b in [(-.5,-.18),(-.25,-.49),(.4,-.4),(.53,.19),(.23,.47),(-.41,.46)]],d,min(.1,h*.14),.12)
for x,z,w,h,d in [(-4,6.1,3.6,2.7,3.3),(-1.1,8.8,4.3,.72,3.2),(2.6,11,3.2,.55,2.5),(4.7,4,2.6,3.2,3.6),(-3.4,15.1,3.3,1.2,2.7),(-2,16,2.8,.55,2.83),(.45,13,1.3,4.5,2.4),(3,17.6,4.1,.7,2.9)]:
    chip(x,z,w,h,d)
# Thin shelves die out against the fracture rather than continuing across it.
for a,h,w,d in [(-5.5,9.9,2.5,2.45),(-4.4,13.5,3.2,2.26),(-2.1,4.7,3.1,2.6),(-1.1,18.5,3.4,2.1),(2.3,7.4,3.8,2.35),(3.5,8.,2.1,2.25),(4.6,14.7,3.8,2.7),(4.1,15.35,3.2,2.55),(5.9,5.5,2.3,2.4),(-4.4,2.1,4.3,3.2)]:
    chip(a,h,w,u(.28,.53),d)
    chip(a-.15*w,h-.44,w*.61,.55,d-.16)
for i in range(25):
    x=u(-6.3,6.3)
    size=u(.6,2.2)
    chip(x,u(-1.9,.35),size,size*u(.58,1.3),u(1.6,4.1))
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.76],cuts=2,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
for v in bm.verts:
    q=v.co
    q.y+=.155*noise.noise(q*1.35)+.055*noise.noise(q*4)+.077*math.sin(4.3*q.z-q.x*.62)
    q.z+=.125*noise.noise(q*.87)
    # Flare the foot, taper at the crest and give the joint a lateral lean.
    q.x+=max(0,1-abs(q.x)/7.5)*(.65*math.sin(q.z*.59)+.14*q.z-1.4)
    q.y+=max(0,abs(q.x)-5.55)**1.5*(.66+.49*math.sin(.73*q.z))
    q.z+=.39*math.sin(.48*q.x+q.z*.29)+.13*q.x
bm.normal_update()
tree=BVHTree.FromBMesh(bm)
col=bm.verts.layers.float_color.new('Cavity')
rays=[Vector((math.cos(i*2.4)*math.sqrt(1-t*t),math.sin(i*2.4)*math.sqrt(1-t*t),t)) for i in range(22) for t in [(i+.5)/11-1]]
for v in bm.verts:
    w=blocked=0.
    for ray in rays:
        c=v.normal.dot(ray)
        if c<=0: continue
        w+=c
        hit=tree.ray_cast(v.co+v.normal*.012,ray,2.4)[3]
        if hit is not None: blocked+=c*(1-hit/2.4)
    q=v.co
    v[col]=(1.-blocked/max(w,.01),.49+.36*noise.noise(q*.45)+.115*math.sin(q.z*2.-q.x*.32),.5+.33*noise.noise(q*1.3),1)
for f in bm.faces: f.smooth=True
for e in bm.edges:
    if e.is_manifold and e.calc_face_angle()>.78: e.smooth=False
mesh=bpy.data.meshes.new('Ironstone | west face')
bm.to_mesh(mesh)
bm.free()
mesh.update()
ob=bpy.data.objects.new('WestCut',mesh)
scene.collection.children['20_Cliffs'].objects.link(ob)
ob.location=(-84,-9,0)
ob.rotation_euler.z=math.pi/2
print(len(mesh.polygons),'triangles')
# Write only this scene, never save the user's open Blender file.
dest=base/'SourceAssets/Levels/Village/VillageMaster.blend'
assert bpy.data.filepath != str(dest)
bpy.data.libraries.write(str(dest),{scene},compress=True)
runpy.run_path(str(base/'Tools/art/export_west.py'),run_name='__main__')

