"""West study 3. Carve the headland along a dipping bedding plane, with an apron of scree."""
import bpy,bmesh,math,json,random,runpy
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[2]
scene=bpy.data.scenes['Village | west cut']
H=json.loads((base/'Temp/village_survey.json').read_text())['heights']
r=random.Random(241)
u=r.uniform
sin=math.sin
def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def ground(x,h):
    row=H[round(81-x)]
    for k in range(51,1,-1):
        if row[k]<=h<row[k-1]:return k-40-(h-row[k])/(row[k-1]-row[k])
    return -19.
def hill(x,h):
    return ground(math.floor(x),h)*(1-x%1)+ground(math.ceil(x),h)*(x%1)
def n(x,y,z):return noise.noise(Vector((x,y,z)))
# A lopsided bluff. The high cap rolls down to the south-west in two grass runs.
bm=bmesh.new()
rows=[]
for j in range(137):
    h=-3+j*.222
    row=[]
    for i in range(161):
        x=-15+i*.1875
        cap=17.7+3.6*sin(x*.227+.92)+.33*sin(x*1.43)
        t=h+.54*sin(.62*x+h*.23)+.105*n(x,h,1.)
        base_d=hill(x,t)
        apron=11.7-t*.81+1.6*sin(.46*x-.24*t)
        cliff=5.6-t*.23+.62*sin(x*.55+.1*t)-5*ease((t-13.-x*.31)*.85)
        shoulder=ease((-x+1.3-t*.14+1.6*sin(t*.47))*.195)
        d=cliff*(1-shoulder)+apron*shoulder
        d+=.35*n(x*.6,t*.43,10)+.14*n(x*2,t*1.9,1)
        d-=3.3*ease((t-cap+1.6)*.55)
        fade=ease((15-abs(x))*.16)*ease((cap+1.5-t)*.29)
        d=base_d-.44+fade*max(.12,d-base_d+.6)
        row.append(bm.verts.new((x,-d,t)))
    if rows:
        prev=rows[-1]
        for i in range(160):bm.faces.new((prev[i],prev[i+1],row[i+1],row[i]))
    rows.append(row)
bm.normal_update()
# Obtain real positions on the sloping mass. Fit the jutting strata into that surface.
print("raycast",len(bm.verts),flush=True)
tree=BVHTree.FromBMesh(bm)
def front(x,h):
    p=tree.ray_cast((x,-22,h),(0,1,0))[0]
    return -p.y if p else hill(x,h)
stone=bmesh.new()
def slab(x,h,d,w,thick,reach,tilt=.245,lean=-.22,yaw=0):
    # Unequal corner cuts with flatter upper and lower cleavage planes.
    ring=[(-.51,-.23),(-.38,-.48),(.26,-.51),(.48,-.38),(.52,.13),(.39,.45),(-.27,.51),(-.48,.34)]
    vs=[]
    for t in [-.86,.27,.5]:
        for a,b in ring:
            cut=1-u(.04,.21) if t==.5 else 1.
            sx=w*(a*cut+u(-.045,.045))
            dz=thick*(b*cut+u(-.052,.052))
            dd=(t+u(-.055,.055))*reach
            vs.append(stone.verts.new((x+sx+lean*dz+.11*dd,-(d+dd+yaw*sx-.14*dz),h+dz+tilt*sx+.075*dd)))
    result=bmesh.ops.convex_hull(stone,input=vs,use_existing_faces=False)
    loose=[v for v in vs if v.is_valid and not v.link_faces]
    if loose:bmesh.ops.delete(stone,geom=loose,context='VERTS')
    edges={e for v in vs if v.is_valid for e in v.link_edges}
    edges=[e for e in edges if e.is_manifold and e.calc_face_angle()>.58]
    if edges and thick>.75:
        bmesh.ops.bevel(stone,geom=edges,offset=min(.105,.054*thick),segments=1,clamp_overlap=True)
# The main buttress, a broken lip over a dark seam, and a leaning detached blade.
for x,h,d,w,t,reach,angle in [
    (-.9,2.1,5.15,5.5,6.5,4,.28),(3.7,2.6,5.2,4.2,7.4,3.7,.32),(7.3,4.4,4.,3.3,8.7,4.1,.27),
    (-.6,5.4,5.35,6.4,1.45,3.5,.29),(5.,7.3,4.6,6.2,1.28,4.6,.33),
    (.6,8.1,4.15,9.,4.65,5.5,.28),(6.9,10.1,3.45,4.65,5.4,4.8,.33),
    (-2.7,9.1,4.4,4.65,2.1,4.2,.29),(2.6,11.05,4.,7.25,1.98,5.3,.33),
    (7.7,12.52,2.,3.88,2.2,4.9,.27),(-1.75,11.02,2.53,6.6,1.3,4.3,.26),
    (2.15,13.72,1.22,8.3,4.4,5.3,.24),(7.2,15.18,.62,4.1,3.9,4.1,.22),
    (-1.6,14.1,-1.9,4.95,3.95,4.8,.22),(3.7,16.3,-2.3,6.6,1.58,4.85,.25),
    (4.8,18.,-4.8,6.7,2.4,4.4,.22),(-7.9,5.1,6.,2.9,6.6,3.4,-.41),
    (-6.3,4.3,7.1,3.4,1.46,3.3,-.62),(-9.5,1.25,7.3,4.9,3.75,4.5,-.44)]:
    slab(x,h,d,w,t,reach,angle,u(-.34,-.09),u(-.17,.17))
# Small splintered outcrops and fallen material concentrated in gullies.
for i in range(96):
    x=u(-11.9,11.9)
    h=u(-1.6,1.2) if i<52 else u(2.,16.)
    if i>=52 and x>-3.4 and x<8:continue
    w=u(.45,2.6) if i<52 else u(.3,1.6)
    slab(x,h,front(x,h),w,w*u(.36,.95),w*u(.55,1.25),u(-.43,.5),-.23,u(-.26,.26))
# Use the outcrop itself as a contact surface for broken shards.
stone.normal_update()
contact=BVHTree.FromBMesh(stone)
for i in range(126):
    x=r.choice([-9.,-6.1,-3.7,2.5,6.9])+u(-1.75,1.75)
    h=u(-1.65,1.8) if i<72 else u(1.5,7.8)
    hit=contact.ray_cast((x,-22,h),(0,1,0))[0]
    d=max(front(x,h),-hit.y if hit else -20)
    w=u(.28,1.21) if i<72 else u(.22,.87)
    if i>=72 and x>0:continue
    slab(x,h,d-.12*w,w,w*u(.26,.69),w*.94,u(-.6,.59),-.24,u(-.22,.22))
# Thin tilted spalls beneath the main brow and along the two vertical faults.
for x,h,w,t in [(-2.3,8.4,2.2,.38),(-2.6,8.,1.4,.24),(1.3,9.74,2.7,.31),(2.8,10.,2.4,.23),(6.,11.4,2.2,.47),(5.5,10.94,1.3,.26),(-.8,4.67,2.6,.44),(6.,7.32,1.68,.49)]:
    hit=contact.ray_cast((x,-22,h),(0,1,0))[0]
    if hit:slab(x,h,-hit.y-.12,w,t,1.19,.29,-.27,-.05)
print("stones",len(stone.verts),flush=True)
bmesh.ops.triangulate(stone,faces=list(stone.faces))
bmesh.ops.subdivide_edges(stone,edges=[e for e in stone.edges if e.calc_length()>.48],cuts=2,use_grid_fill=True)
for v in stone.verts:
    x,y,z=v.co
    s=z-.29*x+.08*sin(x*1.7+y)+.05*n(x*2,y,z*2)
    v.co.y+=.14*n(x*.82,y*.58,z*.94)+.09*n(2*x,y,2*z)+.092*abs(sin(s*5.7))+.048*n(x*5,y*4,z*6)
    v.co.y+=.19*max(0.,1.-abs(sin(2.2*x+.52*z+.3*n(x,y,z)))*3.1)
    v.co.z+=.064*n(x*1.4,y*1.5,z*.7)+.032*n(x*5,y*5,z*5)
tmp=bpy.data.meshes.new('Fractures')
stone.to_mesh(tmp)
stone.free()
count=len(bm.verts)
bm.from_mesh(tmp)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.normal_update()
bm.verts.index_update()
for f in bm.faces:f.smooth=True
for e in bm.edges:
    if e.is_manifold and e.calc_face_angle()>.71:e.smooth=False
print("raycast",len(bm.verts),flush=True)
tree=BVHTree.FromBMesh(bm)
# Horizon occlusion, mineral variation and turf mask.
attr=bm.verts.layers.float_color.new('Cavity')
rays=[Vector((math.cos(j*2.4)*math.sqrt(1-a*a),sin(j*2.4)*math.sqrt(1-a*a),a)) for j in range(18) for a in [(j+.5)/9-1]]
for v in bm.verts:
    x,y,z=v.co
    total=blocked=0.
    for ray in rays:
        weight=ray.dot(v.normal)
        if weight<=0:continue
        total+=weight
        dist=tree.ray_cast(v.co+v.normal*.014,ray,2.7)[3]
        if dist!=None:blocked+=weight*(1-dist/2.7)
    mask=.5+.24*n(x*.52,y*.85,z*.74)+.16*n(x*2,y*2,z*2)
    turf=ease((z-1.2)*.58)*ease((v.normal.z+mask*.33-(.42 if v.index<count else .87))*3.4)
    v[attr]=(1-blocked/max(.01,total),.51+.27*n(x*.44,y*.5,z*.6)+.11*sin((z-.3*x)*3.),turf,1)
mesh=bpy.data.meshes.new('West | dipping beds and grass shoulder')
bm.to_mesh(mesh)
bm.free()
mesh.validate()
mesh.update()
assert not mesh.validate()
old=scene.objects['WestCut']
if not scene.objects.get('WestCut | split trial'):
    backup=old.copy()
    backup.name='WestCut | split trial'
    scene.collection.children['20_Cliffs'].objects.link(backup)
    backup.hide_render=backup.hide_viewport=True
old.data=mesh
dest=base/'SourceAssets/Levels/Village/VillageBluff.blend'
assert bpy.data.filepath!=str(dest)
bpy.data.libraries.write(str(dest),{scene},compress=True)
print(len(mesh.polygons),'triangles')
for fn in ['export_west.py','west_roots.py']:
    runpy.run_path(str(base/'Tools/art'/fn),run_name='__main__')
