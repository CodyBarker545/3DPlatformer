"""Build a separate art master from the visible Godot village and Iron Cove."""
from pathlib import Path
import bpy, json, math, sys
import numpy as np
from mathutils import Matrix,Vector
from collections import defaultdict

root=Path(__file__).resolve().parents[2]
tmp=root/'Temp'
out=root/'SourceAssets/Levels/Village/VillageCoast.blend'
if out.exists() and '--replace-preview' not in sys.argv:
    raise FileExistsError('Keep the editable master. Use another output name.')
source=bpy.data.scenes['Iron coast']
s=bpy.data.scenes.new('Village | Newfoundland')
bpy.context.window.scene=s
s.unit_settings.system='METRIC'
B=Matrix.Rotation(math.pi/2,4,'X')
rng=np.random.default_rng(640)
cols={}
def col(name):
    if name not in cols:
        c=cols[name]=bpy.data.collections.new(name)
        s.collection.children.link(c)
    return cols[name]

def add(name,me,group,mat=Matrix.Identity(4)):
    o=bpy.data.objects.new(name,me)
    (col(group) if isinstance(group,str) else group).objects.link(o)
    o.matrix_world=mat
    return o

def mesh(name,p,f,c=None,material=None):
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(p))
    m.vertices.foreach_set('co',np.asarray(p,'f').ravel())
    m.loops.add(f.size)
    m.loops.foreach_set('vertex_index',np.asarray(f,'i').ravel())
    m.polygons.add(len(f))
    m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    m.update()
    if c is not None:
        attr=m.color_attributes.new('Paint','FLOAT_COLOR','POINT')
        a=np.ones((len(p),4),'f')
        a[:,:3]=c
        attr.data.foreach_set('color',a.ravel())
        m.color_attributes.active_color=attr
    if material:m.materials.append(material)
    return m

def base(name,color=None,grain=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.82
    if color:
        bs.inputs[0].default_value=(*color,1)
    else:
        v=nt.nodes.new('ShaderNodeVertexColor')
        v.layer_name='Paint'
        v.location=(-410,300)
        nt.links.new(v.outputs[0],bs.inputs[0])
    if grain:
        node=nt.nodes.new('ShaderNodeTexNoise')
        node.inputs['Scale'].default_value=grain
        node.inputs['Detail'].default_value=4
        node.location=(-600,-140)
        bump=nt.nodes.new('ShaderNodeBump')
        bump.location=(-280,-130)
        bump.inputs['Strength'].default_value=.36
        bump.inputs['Distance'].default_value=.06
        nt.links.new(node.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return mat

paint=base('Village | painted surfaces')
stone=base('Ironstone | joints',grain=21)
turf=base('Banks | peat and turf',grain=55)
sea=base('Sea | level reference',(.028,.185,.255),120)
sea.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.28
# The same mask that drives the in-game roads, beach, hay and grass.
im=bpy.data.images.load(str(root/'Game/Assets/Props/VillageArt/Village_Mask.png'))
im.colorspace_settings.name='Non-Color'
im.alpha_mode='CHANNEL_PACKED'
im.pack()
nt=turf.node_tree
def linknode(kind,x,y):
    node=nt.nodes.new(kind)
    node.location=(x,y)
    return node
tex=linknode('ShaderNodeTexImage',-1420,460)
tex.image=im
sep=linknode('ShaderNodeSeparateColor',-1100,470)
nt.links.new(tex.outputs[0],sep.inputs[0])
noise=linknode('ShaderNodeTexNoise',-1440,880)
noise.inputs['Scale'].default_value=34
noise.inputs['Detail'].default_value=6
def mix(f,a,b,x):
    m=linknode('ShaderNodeMixRGB',x,620)
    nt.links.new(f,m.inputs[0])
    for v,k in [(a,1),(b,2)]:
        if isinstance(v,tuple):m.inputs[k].default_value=(*v,1)
        else:nt.links.new(v,m.inputs[k])
    return m.outputs[0]
grass=mix(noise.outputs[0],(.036,.105,.034),(.34,.436,.078),-1130)
gold=mix(sep.outputs[2],grass,(.48,.354,.086),-920)
earth=mix(tex.outputs[1],(.406,.218,.107),(.6,.424,.26),-735)
land=mix(sep.outputs[0],gold,earth,-490)
# Drive large and small grain from world position so terrain tiles meet.
geo=linknode('ShaderNodeNewGeometry',-1890,850)
nt.links.new(geo.outputs['Position'],noise.inputs[0])
noise.inputs['Scale'].default_value=.39
grain=linknode('ShaderNodeTexNoise',-900,-550)
nt.links.new(geo.outputs['Position'],grain.inputs[0])
grain.inputs['Scale'].default_value=7.2
grain.inputs['Detail'].default_value=4
tone=linknode('ShaderNodeValToRGB',-630,-510)
tone.color_ramp.elements[0].position=.24
tone.color_ramp.elements[0].color=(.33,.42,.26,1)
tone.color_ramp.elements[1].position=.73
nt.links.new(grain.outputs[0],tone.inputs[0])
mul=linknode('ShaderNodeMixRGB',-250,560)
mul.blend_type='MULTIPLY'
mul.inputs[0].default_value=.79
nt.links.new(land,mul.inputs[1])
nt.links.new(tone.outputs[0],mul.inputs[2])
nt.links.new(mul.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
nt.links.new(grain.outputs[0],nt.nodes.get('Bump').inputs['Height'])
# Use the original weathered stone surface across the smaller ledges.
iron=source.objects['Coastal ledges'].active_material
shelf=source.objects['Ironstone | fractured shelf edges'].data

# Read back visible mesh resources once. Retain instance transforms.
models,records=json.loads((tmp/'settlement.json').read_text())
groups=defaultdict(list)
for path,i,t in records:
    if path.split('/')[0] in ['Goals','Checkpoints','Motes','Player','Beacons'] or 'MouseViewport' in path:continue
    groups[i].append((path,t))
assert len(set(tuple(t) for a,b,t in records if a.endswith('@batch')))>1000,'Use a rendered Godot export'
def matrix(t):
    return B@Matrix([t[:4],t[4:8],t[8:12],[0,0,0,1]])
def uvmap(me,uv,tri):
    layer=me.uv_layers.new()
    layer.data.foreach_set('uv',np.asarray(uv[tri],'f').ravel())

def bake():
    with (tmp/'settlement.bin').open('rb') as f:
        for i,(name,parts) in enumerate(models):
            for q in parts:
                p,c,uv,tri=[np.frombuffer(f.read(n),d) for n,d in zip(q['sizes'],'fffi')]
                if not groups[i] or not len(p):continue
                path,t=groups[i][0]
                key=q['shader'].split('/')[-1].split('.')[0]
                if key in ('CornerContact','FootShade','VillageSea') or 'Gulls' in path:continue
                p=p.reshape(-1,3)
                if not len(tri):tri=np.arange(len(p))
                tri=tri.reshape(-1,3)[:,::-1]
                c=c.reshape(-1,4) if len(c) else np.ones((len(p),4))
                material=paint
                group='50 | Village and stages'
                color=np.array(q['tint'])
                if key=='Turf':
                    material=turf
                    group='10 | Turf and roads'
                    m=mesh(path,p,tri,c[:,:3],material)
                    w=p@np.array(t).reshape(3,4)[:,:3].T+np.array(t[3::4])
                    uvmap(m,np.stack([(w[:,0]+74)/172,1-(w[:,2]+72)/142],1),tri)
                    add(path,m,group,matrix(t))
                    continue
                if key in ['Bedding','RoseLedge','Strata','VillageStone'] or path=='Lighthouse/Rock':
                    group='20 | Ironstone terraces'
                    material=iron
                    color=(.55+.68*c[:,0:1])*(np.array([.174,.060,.055])+c[:,1:2]*[.235,.116,.088])
                    if key=='RoseLedge':
                        # Split the bed lines in the existing walls, keeping the terrace lip.
                        x,h,z=p.T
                        bed=h+.18*x+.11*np.sin(x*2)
                        cuts=np.exp(-np.square(np.sin(bed*4.6)/.18))
                        fault=np.exp(-np.square(np.sin(x*1.49-h*.48)/.14))
                        p=p.copy()
                        p[:,2]+=(.09*np.sin(bed*4.5)-.155*cuts-.16*fault)*np.clip(z*2,0,1)
                        color*=1-.29*cuts[:,None]-.2*fault[:,None]
                        color[h>3.76]*=[.61,1.23,.38]
                elif key=='VillageFar':
                    color=(.116,.21,.082)
                    group='05 | Distant slopes'
                elif key=='Spruce' or 'Spruce.res' in name or 'Pine_' in name:
                    group='30 | Spruce woods'
                    color=np.maximum(c[:,:3],.06)*[.36,.62,.49]
                elif key=='CoastalPlant':
                    group='31 | Scrub and ferns'
                    color=np.array([.093,.219,.042])*(.45+c[:,:1])
                elif key in ('VillagePlant','grass'):
                    group='32 | Meadow grasses'
                    color=np.array([.158,.298,.046])*(.62+c[:,:1]*.68)
                    if any(x in name for x in ['Daisy','Lupin','Buttercup']) or len(p)==198:
                        group='33 | Wildflower banks'
                        color[p[:,1]>p[:,1].max()*.53]=(.38,.125,.74) if 'Lupin' in name or len(p)==198 else ((.97,.71,.04) if 'Buttercup' in name else (.95,.91,.79))
                elif key=='VillageHouse':
                    wall=(.56,.086,.048)
                    for word,rgb in [('Blue',(.082,.23,.34)),('Store',(.37,.075,.043)),('Yellow',(.81,.47,.082)),('Teal',(.04,.34,.29)),('Orange',(.68,.182,.065)),('Church',(.82,.75,.61))]:
                        if word in path:wall=rgb
                    palette=[wall,(.92,.84,.72),(.094,.105,.128),(.25,.132,.067),(.065,.115,.16),(.34,.103,.046),(.26,.217,.18),(.99,.57,.12),(.082,.206,.223),(.25,.18,.11)]
                    color=np.array(palette)[np.clip((c[:,1]*10).astype(int),0,9)]*(.46+.6*c[:,2:3])
                elif path.startswith('Lighthouse/'):
                    group='51 | Lighthouse'
                    color=(.68,.054,.026) if any(x in path for x in ['Cap','Base','Seam','Skirt']) else ((.087,.064,.052) if 'Rail' in path or 'Post' in path else (.81,.763,.652))
                elif key in ['VillageTimber','Lightstation','CarvedProp','CornerCarved']:
                    color=(.32,.171,.082)
                elif key=='VillageMetal':color=(.21,.24,.25)
                elif key=='VillageProp' and q['tex'].endswith('_Color.png') and len(uv):
                    material=base(name)
                    tr=material.node_tree
                    tx=tr.nodes.new('ShaderNodeTexImage')
                    tx.image=bpy.data.images.load(str(root/'Game'/q['tex'][6:]),check_existing=True)
                    tx.image.pack()
                    tr.links.new(tx.outputs[0],tr.nodes['Principled BSDF'].inputs[0])
                elif np.min(color)>.95:color=(.39,.265,.153)
                if path=='Lighthouse/Wall':
                    material=base('Station | painted daymark',(.81,.75,.64))
                    tr=material.node_tree
                    sepz=tr.nodes.new('ShaderNodeSeparateXYZ')
                    tr.links.new(tr.nodes.new('ShaderNodeTexCoord').outputs['Object'],sepz.inputs[0])
                    ramp=tr.nodes.new('ShaderNodeValToRGB')
                    ramp.color_ramp.interpolation='CONSTANT'
                    red=(.67,.047,.019,1)
                    milk=(.87,.82,.71,1)
                    ramp.color_ramp.elements[0].color=red
                    ramp.color_ramp.elements[1].color=milk
                    for h,co in [(3,milk),(17.6,red),(23.4,milk)]:
                        ramp.color_ramp.elements.new(h/40).color=co
                    ratio=tr.nodes.new('ShaderNodeMath')
                    ratio.operation='MULTIPLY'
                    ratio.inputs[1].default_value=.025
                    tr.links.new(sepz.outputs[1],ratio.inputs[0])
                    tr.links.new(ratio.outputs[0],ramp.inputs[0])
                    tr.links.new(ramp.outputs[0],tr.nodes['Principled BSDF'].inputs[0])
                if len(groups[i])>200 and path.endswith('@batch'):
                    # Compact static cells for the viewport. No per-blade objects.
                    cells=defaultdict(list)
                    for a,u in groups[i]:
                        cells[(int(u[3]//20),int(u[11]//20))].append(u)
                    for cell,rows in cells.items():
                        if group.startswith('32'):
                            pscale=1.38
                        else:pscale=1.
                        tform=np.array(rows).reshape(-1,3,4)
                        points=(p*pscale)@tform[:,:,:3].transpose(0,2,1)+tform[:,None,:,3]
                        colors=np.broadcast_to(color,points.shape)*rng.uniform(.68,1.26,(len(rows),1,1))
                        faces=tri[None,:,:]+len(p)*np.arange(len(rows))[:,None,None]
                        m=mesh(group+str(cell),points.reshape(-1,3),faces.reshape(-1,3),colors.reshape(-1,3),material)
                        add(m.name,m,group,B)
                    continue
                m=mesh(name or path,p,tri,color,material)
                if key=='VillageProp' and material!=paint and len(uv):uvmap(m,uv.reshape(-1,2)*[1,-1]+[0,1],tri)
                for a,u in groups[i]:
                    if key=='Strata' and u[3]<-70:continue
                    add(a,m,group,matrix(u))
                    if key=='RoseLedge':
                        # Map the original shelf chips onto the local +Z cliff face.
                        xscale=rng.choice([-1.,1.])*rng.uniform(.48,.625)
                        offset=Matrix.Translation((rng.uniform(-.26,.26),-.72,.26))
                        scale=Matrix.Diagonal((xscale,.293,.14,1))
                        add('Bed fractures',shelf,'22 | Broken shelf lips',matrix(u)@offset@scale@B.inverted())
    print('Settlement built',len(s.objects),flush=True)
bake()

# The study is kept as linked geometry. The evaluated rock mesh includes the
# fracture shape keys. Reuse vertex paint and the original mineral material.
kit=tmp/'VillageScale'
coast=bpy.data.collections.new('West | outcrop master')
lane=col('11 | Upper meadow')
turn=Matrix.Rotation(math.pi/2,4,'Z')
lane_base=Matrix.Translation((-16,24,9.1))@turn@Matrix.Diagonal((-1,1,1,1))
for i,d in enumerate(json.loads((kit/'index.json').read_text())):
    west=d['tag']=='west'
    k=d['kind']
    with (kit/f'{i}.bin').open('rb') as f:
        p=np.fromfile(f,'f',3*d['count']).reshape(-1,3)
        f.seek(p.nbytes,1)
        c=np.fromfile(f,'f',4*d['count']).reshape(-1,4)
        faces=np.fromfile(f,'i',d['indices']).reshape(-1,3)[:,::-1]
    if k=='wall':
        # Keep a shared full-resolution, editable sculpt in the terrain master.
        m=source.objects['WestCut'].data
    else:
        mat=stone if k in ['rock','shingle','road'] else paint
        m=mesh(k,p,faces,c[:,:3],mat)
    for batch in d.get('batches',[d.get('poses')]):
        for t in batch:
            transform=Matrix.Identity(4) if k=='wall' else matrix(t)
            add('Cove | '+k,m,coast if west else lane,transform if west else lane_base@transform)
# Reuse the original textured grass, retaining its UVs and wind-bent cards.
import bmesh
cards=bpy.data.scenes['Meadow lane'].objects['SimpleGrassTextured | coastal grass'].data.copy()
bm=bmesh.new()
bm.from_mesh(cards)
remove=[]
for v in bm.verts:
    x,y,z=v.co
    if min(x+7,7.6-x,y+9.6,11.6-y,max(abs(y+1)-3.5,x+1))<0:remove.append(v)
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(cards)
bm.free()
add('Upper road | bent grass',cards,lane,lane_base)
for j,(x,z,w,h,depth,yaw) in enumerate([(-84,9,1,1,1,0),(-83,-15,1.08,1.08,.87,-.1),(-85,-40,.92,.72,.71,.11),(-88,-57,.57,.38,.7,.17),(-84,33,.99,.83,.92,-.14),(-87,53,.66,.42,.72,-.25)]):
    o=add('Iron coast %02d'%j,None,'21 | Western headlands',Matrix.Translation((x,-z,0))@Matrix.Rotation(math.pi/2+yaw,4,'Z')@Matrix.Diagonal((w,depth,h,1)))
    o.instance_type='COLLECTION'
    o.instance_collection=coast
    o.empty_display_size=.4

survey=json.loads((tmp/'village_survey.json').read_text())
heights=np.fromfile(tmp/'settlement.height','f').reshape(401,401)
z,x=np.indices(heights.shape)
p=np.stack((x-200,200-z,heights),axis=2).reshape(-1,3)
ids=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
f=np.vstack([ids[:,None]+[0,401,402],ids[:,None]+[0,402,1]])
shade=(np.sin(p[:,0]*.24)+np.cos(p[:,1]*.31)+rng.random(len(p)))*.16
c=np.array([.165,.254,.056])+shade[:,None]*[.19,.15,.045]
steep=np.hypot(*np.gradient(heights)).ravel()
exposed=(p[:,2]<2)|(steep>.77+.45*shade)
c[exposed]=[.238,.108,.089]+shade[exposed,None]*[.19,.085,.064]
add('Headland | surveyed relief',mesh('Western terrain',p,f,c,stone),'05 | Distant slopes')
for key,(x,y,z) in survey['markers'].items():
    o=add(key,None,'00 | Gameplay anchors')
    o.location=(x,-z,y)
    o.empty_display_size=.35
col('00 | Gameplay anchors').hide_viewport=True
add('Harbour waterline',mesh('Water reference',np.array([[-700,-700,-1.55],[700,-700,-1.55],[700,700,-1.55],[-700,700,-1.55]]),np.array([[0,1,2],[0,2,3]]),None,sea),'04 | Sea level')

def aim(o,xyz,target):
    o.location=xyz
    o.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('Coastal sun','SUN')
sun.energy=3.75
sun.color=(1,.855,.708)
sun.angle=.09
aim(add('Afternoon sun',sun,'90 | Review'),(58,-40,66),(0,0,0))
world=s.world=bpy.data.worlds.new('Atlantic sky')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.44,.652,1,1)
bg.inputs[1].default_value=.69
views=[('Harbour',(27,-43,31),(-25,7,6),31),('Upper road',(-9,22,10.8),(-23,28,10),25),('Headland',(-46,-22,18),(-86,4,10),32),('Village plan',(80,-166,151),(-8,2,6),31),('Island',(-41,38,34),(-54,-14,10),26)]
cameras=[]
for i,(name,pos,at,lens) in enumerate(views):
    cam=add(name,bpy.data.cameras.new(name),'90 | Review')
    aim(cam,pos,at)
    cam.data.lens=lens
    cam.data.clip_end=1800
    cameras.append(cam)
    s.timeline_markers.new(name,frame=i*30+1).camera=cam
s.frame_end=150
s.camera=cameras[0]
s.render.engine='CYCLES'
s.cycles.samples=8
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG'
s.render.filepath='//VillageReview.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_end=2000
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False
            sp.shading.color_type='VERTEX'
            sp.shading.show_cavity=True
bpy.context.view_layer.update()
print('Built',len(s.objects),len(coast.objects),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
