"""Small, isolated Village upper-lane colour and shape trial. Background Blender only."""
from pathlib import Path
import bpy, math, json, struct, random, re
import numpy as np
from mathutils import Vector
from math import sin,cos
root=Path(__file__).resolve().parents[2]
out=root/'SourceAssets/Levels/Village'
scene=bpy.context.scene
for ob in list(scene.objects):
    for col in list(ob.users_collection): col.objects.unlink(ob)
scene.name='Village | Upper lane'
# Local Y heads west. Local X heads north. Survey centre (-16, 24), height 9.
# The Upper lane joins (4,20) to (-16,24) to (-34,36), width 4 m.
def axis(y): return -.2*y-(2/3-.2)*np.maximum(0,y+1.4)**2/5.6+(2/3-.2)*np.maximum(0,y-1.4)**2/5.6
def sat(x): return np.clip(x,0,1)
def smooth(x):
    a=sat(x)
    return a*a*(3-2*a)
def cross(x,y):
    return (x-axis(y))/np.sqrt(1+(.2+(2/3-.2)*sat((y+1.4)/2.8))**2)
rng=np.random.default_rng(524)
r=random.Random(89)
U=r.uniform
def noise(x,y,f):
    data=rng.uniform(-1,1,(512,512))
    a,b=x*f,y*f
    i,j=np.floor(a).astype(int),np.floor(b).astype(int)
    a,b=smooth(a-i),smooth(b-j)
    return (1-a)*((1-b)*data[i,j]+b*data[i,j+1])+a*((1-b)*data[i+1,j]+b*data[i+1,j+1])
def mix(a,b,f):
    f=sat(f)[...,None]
    return np.array(a)*(1-f)+np.array(b)*f
def build(name,v,f,c,mat):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    m.update()
    assert not m.validate()
    attr=m.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.column_stack((c,np.ones(len(c)))).astype('f').ravel())
    m.color_attributes.active_color=attr
    m.materials.append(mat)
    o=bpy.data.objects.new(name,m)
    scene.collection.objects.link(o)
    return o
def paint(name,glow,rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Paint'
    vc.location=(-480,310)
    bs.inputs['Roughness'].default_value=rough
    link(vc.outputs[0],bs.inputs['Base Color'])
    if glow:
        link(vc.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=glow
    return m
earth=paint('Lane | turf, peat and fine gravel',0,.91)
sprig=paint('Village foliage',.23,.83)
stones=paint('Worn ironstone',0,.83)
def relief(m,scale,depth):
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    coord=nt.nodes.new('ShaderNodeTexCoord')
    tex=nt.nodes.new('ShaderNodeTexNoise')
    bump=nt.nodes.new('ShaderNodeBump')
    coord.location=(-820,-150)
    tex.location=(-580,-150)
    bump.location=(-300,-180)
    tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=3.4
    bump.inputs['Distance'].default_value=depth
    bump.inputs['Strength'].default_value=.49
    nt.links.new(coord.outputs['Object'],tex.inputs[0])
    nt.links.new(tex.outputs[0],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
relief(earth,14,.044)
relief(stones,10,.055)
ny,nx=385,353
y,x=np.mgrid[-11:13:complex(ny),-13:9:complex(nx)]
d=cross(x,y)
a=abs(d)
large=noise(x,y,.32)
mid=noise(x,y,1.28)
small=noise(x,y,4.51)
fine=noise(x,y,9)
edge=a-1.96+.14*large+.17*mid+.09*small+.05*fine
turf=smooth((edge+.23)/.43)
rise=smooth((a-2.)/1.08)
height=rise*(.19+.108*large+.029*mid+.061*np.sin(y*.77+x*.66))
height+=smooth((a-3)/2.3)*(.18*np.sin(y*.39+x*.91)+.1*large+.07*mid)
height+=smooth((a-5)/3)*(.38+.26*np.cos(y*.71+x*.36))
height+=.007*small+.006*mid+.003*fine
assert abs(height[a<2]).max()<.019
wheel=np.exp(-((a-.81+.08*np.sin(.74*y))/.42)**2)
soil=mix((.276,.123,.054),(.76,.476,.229),.51+.24*large+.13*mid+.105*small+.08*fine+.16*wheel)
peat=mix((.121,.062,.027),(.40,.239,.078),.54+.29*mid+.17*fine)
soil=mix(soil,peat,smooth((edge+.62)/.58)*(.8+.2*small))
moss=mix((.031,.097,.022),(.324,.402,.069),.54+.32*large+.17*mid+.131*small+.091*fine)
moss=mix(moss,(.51,.422,.087),smooth((large+.24*small-.31)*1.4)*.64)
rgb=mix(soil,moss,turf)
idx=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
faces=np.stack([idx,idx+1,idx+nx+1,idx+nx],axis=1)
ground=build('Upper lane | 4 m running surface',np.stack([x,y,height],axis=2).reshape(-1,3).tolist(),faces.tolist(),rgb.reshape(-1,3),earth)
ground.data.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
ground['survey']='Upper lane (-16,24), H=9. Local (x,y,z) to Godot (-16-y,9+z,24-x)'
def at(x,y):
    i,j=int((y+11)*16),int((x+13)*16)
    return height[i,j],turf[i,j],large[i,j],d[i,j]
# Thin, broken stone spills along the verge, embedded grit on the running line.
verts,polys,cols=[],[],[]
def chip(x,y,size):
    z,g,_,offset=at(x,y)
    deep=min(.018,size*.25) if abs(offset)<2.05 else size*U(.26,.6)
    start=len(verts)
    color=np.array(r.choice([(.38,.199,.142),(.55,.31,.185),(.246,.137,.108),(.55,.392,.26)]))
    n=r.randint(5,8)
    angle=U(0,6.28)
    ring=[(cos(angle+j*math.tau/n)*U(.8,1.15),sin(angle+j*math.tau/n)*U(.52,.91)) for j in range(n)]
    for k,(scale,h,lum) in enumerate([(1,-1,.5),(.93,.34,.79),(.73,.83,1.13)]):
        for j,(u,v) in enumerate(ring):
            verts.append((x+u*size*scale,y+v*size*scale,z+deep*(h+u*.15+U(-.12,.12))))
            cols.append(color*lum*U(.9,1.1))
            if k:
                b=start+k*n+j
                q=start+k*n+(j+1)%n
                polys.append((b-n,q-n,q,b))
    polys.append(tuple(range(start+2*n,start+3*n)))
for _ in range(1200):
    t=U(-10.8,12.7)
    side=r.choice([-1,1])
    w=U(.03,1.65) if r.random()<.22 else r.gauss(1.94,.27)
    chip(float(axis(t))+side*w,t,.018+.083*r.random()**3)
for t,side in [(-5,-1),(-.5,1),(4,-1),(8,1),(9,-1)]:
    for _ in range(26):
        u=t+U(-1.6,1.6)
        chip(float(axis(u))+side*U(2.88,4.45),u,U(.09,.6))
build('Buried gravel and verge stones',verts,polys,cols,stones)

# Source mesh colour channels carry height, plant part and tone.
def species(name):
    path=root/'Game/Assets/Props/VillageArt'/(name+'.glb')
    raw=path.read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    assert len(doc['bufferViews'])>=4
    def buf(i,dtype,n):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,dtype,a['count']*(1 if i==3 else n),28+length+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    pos=buf(0,'<f4',3)[:,[0,2,1]].copy()
    pos[:,1]*=-1
    norm=buf(1,'<f4',3)[:,[0,2,1]].copy()
    norm[:,1]*=-1
    tri=buf(3,'<u2',3).astype(int)
    p,q,s=pos[tri].transpose(1,0,2)
    flip=(np.cross(q-p,s-p)*norm[tri].mean(axis=1)).sum(axis=1)<0
    tri[flip]=tri[flip,::-1]
    h,g,b,_=buf(2,'<u2',4).T/65535.
    key='Grass' if name.startswith('Clump') else name
    palette=(root/'Game/Assets/Materials/VillageArt'/('Village'+key+'Natural.tres')).read_text()
    def color(k):
        v=re.search(r'/'+k+r' = Color\((.*?)\)',palette).group(1)
        return ((np.array([float(a) for a in v.split(',')[:3]])+.055)/1.055)**2.4
    c=mix(color('root'),color('tip'),h*(.7+.3*b))
    c[g>.25]=mix(color('petal_low'),color('petal_high'),b)[g>.25]
    c[g>.75]=color('heart')
    return pos,tri,c
placements={k:[] for k in ['Clump1','Clump2','Clump3','Lupin','Buttercup','Daisy']}
for i in range(7800):
    y=U(-10.8,12.7)
    x=U(-12.85,8.85)
    z,g,a,w=at(x,y)
    if abs(w)<2.05 or g<.68: continue
    if r.random()>.54+.34*a+.2*sin(2*y+.93*x): continue
    scale=U(.51,1.24)*min(1.,.42+abs(w)-2.05)
    k=r.choice(['Clump1','Clump2','Clump3'])
    placements[k].append((x,y,z,scale))
for y0,side,count in [(-5.6,-1,50),(-2,1,41),(.3,-1,36),(3.7,1,63),(5,-1,58),(8.6,1,43),(10.6,-1,50)]:
    for i in range(count):
        y=y0+r.gauss(0,.86)
        if abs(y)>10.9: continue
        x=float(axis(y))+side*r.uniform(2.35,5.05)
        if x< -12.75 or x>8.75: continue
        z,g,a,w=at(x,y)
        if abs(w)<2.21 or g<.7: continue
        k=r.choice(['Daisy','Buttercup'] if abs(w)<2.9 else ['Lupin','Lupin','Buttercup','Daisy'])
        placements[k].append((x,y,z,U(.7,1.43)))
scatter={}
for name,points in placements.items():
    v,f,c=species(name)
    vv,ff,cc=[],[],[]
    for j,(x,y,z,scale) in enumerate(points):
        theta=U(0,math.tau)
        t=np.array([[cos(theta),sin(theta),0],[-sin(theta),cos(theta),0],[.09,.035,1]])
        vv.append((v@t)*scale+(x,y,z-.012))
        ff.append(f+len(v)*j)
        tone=U(.87,1.32)
        cc.append(c*tone)
        scatter.setdefault(name,[]).append([round(float(v),5) for v in (x,z-.012,-y,theta,scale,tone)])
    o=build(name,np.concatenate(vv).tolist(),np.concatenate(ff).tolist(),np.concatenate(cc),sprig)
    o['instances']=len(points)
    print(name,len(points),flush=True)
import sys
sys.path.insert(0,str(Path(__file__).parent))
from west_game_light import apply
from west_clean_shrubs import make
for kind,clumps in [('Crowberry',[(-5,-1),(-.7,1),(4,-1),(8,1)]),('Juniper',[(1,-1),(6,1),(8,-1)])]:
    shrub=make(kind)
    for t,side in clumps:
        for j in range(3):
            y=t+U(-.91,.91)
            x=float(axis(y))+side*U(3.8,5.35)
            z=at(x,y)[0]
            ob=bpy.data.objects.new(kind,shrub)
            scene.collection.objects.link(ob)
            ob.location=(x,y,z-.035)
            ob.rotation_euler.z=U(-1,1)
            ob.scale=(U(.54,1.08),)*3
apply(scene)
scene.view_settings.exposure=1.18
cam=bpy.data.objects.new('Lane bend',bpy.data.cameras.new('Lane'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.location=(.36,-8.5,4.55)
cam.rotation_euler=(Vector((-.07,-1.45,.14))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=32
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.resolution_x=1280
scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.filepath='//UpperLane.png'
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.shading.color_type='VERTEX'
        space.region_3d.view_perspective='CAMERA'
print('Path relief metres',abs(height[abs(d)<2]).max(),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'UpperLane.blend'),compress=True)
for ob in scene.objects:
    ob.select_set(ob.type=='MESH')
bpy.ops.export_scene.gltf(filepath=str(out/'UpperLane.glb'),use_selection=True,
    export_format='GLB',export_yup=True,export_all_vertex_colors=True)
# The game preview reuses native plant GLBs with MultiMesh and the wind shader.
for ob in scene.objects:
    if ob.name in scatter: ob.select_set(False)
bpy.ops.export_scene.gltf(filepath=str(out/'LaneBase.glb'),use_selection=True,
    export_format='GLB',export_yup=True,export_all_vertex_colors=True)
(out/'LanePlants.json').write_text(json.dumps(scatter,separators=(',',':')))
scene.render.filepath=str(root/'Docs/Images/upper-lane.png')
bpy.ops.render.render(write_still=True)


