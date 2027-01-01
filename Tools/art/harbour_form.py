from pathlib import Path
import bpy, numpy as np, json, sys, math
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
dest=root/'SourceAssets/Levels/Village/HarbourOutcrop.blend'
pics=root/'Docs/Images'
s=bpy.context.scene
s.name='Outport | landform study'
for o in list(s.objects):s.collection.objects.unlink(o) if o.name in s.collection.objects else o.hide_set(True)
for o in list(s.objects):o.hide_render=True
def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
land=collection('01    Continuous coast and inland road')
houses=collection('02    Village scale references')
camera=collection('03    Views and daylight')
def material(name,color=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree;bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.86
    if color:bs.inputs[0].default_value=(*color,1)
    else:
        v=tree.nodes.new('ShaderNodeVertexColor');v.layer_name='Paint';v.location=(-350,300);tree.links.new(v.outputs[0],bs.inputs[0])
    return m
paint=material('Paint | local colour')
earth=material('Stratified ironstone and heath')
nt=earth.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
vc=next(n for n in nt.nodes if n.type=='VERTEX_COLOR')
geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(-1280,0)
last=vc.outputs[0]
for j,(sc,weight) in enumerate([(.66,.47),(6,.44)]):
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-990,-j*380)
    noise.inputs['Scale'].default_value=sc;noise.inputs['Detail'].default_value=5
    nt.links.new(geo.outputs['Position'],noise.inputs[0])
    tone=nt.nodes.new('ShaderNodeValToRGB');tone.location=(-730,-380*j)
    tone.color_ramp.elements[0].position=.26;tone.color_ramp.elements[0].color=(.14,.1,.085,1)
    tone.color_ramp.elements[1].position=.69;tone.color_ramp.elements[1].color=(1.36,1.31,1.23,1)
    nt.links.new(noise.outputs[0],tone.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-320+j*170,-150)
    mix.inputs[0].default_value=weight;nt.links.new(last,mix.inputs[1]);nt.links.new(tone.outputs[0],mix.inputs[2]);last=mix.outputs[0]
nt.links.new(last,bs.inputs[0])
bump=nt.nodes.new('ShaderNodeBump');bump.location=(-175,-500);bump.inputs['Strength'].default_value=.55;bump.inputs['Distance'].default_value=.09
nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
clay=material('Warm limestone | form check',(.56,.51,.43))
sea=material('Depth | sea',(.036,.215,.308))
def mesh(name,verts,faces,colors,mat,col,smooth=True):
    m=bpy.data.meshes.new(name);o=bpy.data.objects.new(name,m);col.objects.link(o)
    m.vertices.add(len(verts));m.vertices.foreach_set('co',np.asarray(verts,'f').ravel())
    m.loops.add(faces.size);m.loops.foreach_set('vertex_index',np.asarray(faces,'i').ravel())
    m.polygons.add(len(faces));m.polygons.foreach_set('loop_start',np.arange(0,faces.size,faces.shape[1],dtype='i'))
    m.polygons.foreach_set('use_smooth',np.full(len(faces),smooth))
    m.update()
    if colors is not None:
        attr=m.color_attributes.new('Paint','FLOAT_COLOR','POINT')
        c=np.ones((len(verts),4),'f');c[:,:3]=colors.reshape(-1,3);attr.data.foreach_set('color',c.ravel())
    m.materials.append(mat)
    return o
def grid(name,x,y,z,c,mat):
    ids=np.arange(x.size,dtype='i').reshape(x.shape)[:-1,:-1].ravel()
    w=x.shape[1]
    return mesh(name,np.stack([x,y,z],-1).reshape(-1,3),ids[:,None]+[0,1,w+1,w],c,mat,land)
from numpy import sin,cos,exp,abs,minimum,maximum
def ramp(v):
    u=np.clip(v,0,1);return u*u*(3-2*u)
def hill(x,y,w,d):return exp(-(x/w)**2-(y/d)**2)
def blend(a,b,w):return a+(b-a)*w
# North is inland. Each line is an art-directed cut across the bay.
def profile(t,pairs):return np.interp(t,*zip(*pairs))
def road(y):return -13+4.6*sin((y-10)*.125)+.11*(y-15)
def shore(x):return 1.5+4*cos(.068*x)+1.4*sin(.22*x)-15*hill(x+42,0,13,1)-12*hill(x-43,0,15,1)
pads=[('RedLong',-1,44,10,8,8),('Red',-31,5,4,5,5),('Blue',-3,13,4,5.8,5.3),('Orange',11,15,4.7,6.5,5.5),('TealLong',-31,28,7.4,8,9),('YellowSmall',35,30,8,7.5,5.5)]
def ground(x,y):
    d=y-shore(x)
    lane=abs(x-road(y))
    grade=3.5+6.8*ramp((y-9)/35)+2.8*ramp((y-46)/21)
    roll=2.4*hill(x+24,y-41,11,12)+5.4*hill(x-23,y-38,13,15)+2.9*hill(x-36,y-14,12,11)+1.6*hill(x+35,y-14,11,7)-1.35*hill(x-9,y-28,9,7)
    z=grade+(roll+.5*sin(.32*x+.12*y)+.35*cos(.43*y-.07*x)+.16*sin(.7*x+.4*y))*ramp((lane-1.5)/5)
    z=blend(-1.7+.20*d+.3*sin(x*.42),z,ramp((d+7)/12))
    for _,a,b,h,w,l in pads:
        u=maximum(abs(x-a)-w,0);v=maximum(abs(y-b)-l,0)
        z=blend(z,h,1-ramp(np.hypot(u,v)/5))
    return z
# Fold one intact surface up the cliff and back across the skyline.
# Spacing is densest through the two steep breaks in section.
x,t=np.meshgrid(np.linspace(-96,96,1281),np.r_[np.linspace(-48,-8,90,endpoint=False),np.linspace(-8,47,300,endpoint=False),np.linspace(47,76,560,endpoint=False),np.linspace(76,146,131)])
front=profile(x,[(-96,8),(-74,12),(-60,5),(-51,8),(-43,25),(-35,46),(-27,49),(-21,53),(-12,60),(0,63),(14,53),(21,45),(31,52),(43,45),(54,23),(61,3),(78,-4),(96,2)])
front+=2.2*sin(x*.21)+.64*cos(x*.49)
# Low saddle above the road and a long blade of stone dropping to the water.
rise=profile(x,[(-96,12),(-75,20),(-64,27),(-56,32),(-51,31),(-43,26),(-38,17),(-34,19),(-32,21),(-29,20.8),(-27,23),(-21,24),(-20,19),(-18,18.4),(-17,12),(-12,8),(-6,3),(2,4),(11,12),(20,18),(26,19),(32,14),(39,10),(44,7),(56,13),(63,19),(76,13),(96,6)])
rise+=.72*sin(.43*x)+.36*cos(.69*x)
u=(t-47)/29
y=blend(-48,front-7,(t+48)/95)
y=np.where(t>=47,front+profile(u,[(0,-7),(.14,-2.4),(.24,-.65),(.39,.14),(.45,-.76),(.49,-.52),(.54,2.1),(.67,2.67),(.79,1.46),(.82,1.49),(.89,4.2),(1,9)]),y)
y+=maximum(0,t-76)
h=profile(u,[(0,0),(.14,.09),(.24,.19),(.39,.39),(.45,.47),(.49,.51),(.54,.53),(.67,.69),(.79,.87),(.82,.9),(.89,.946),(1,1)])
wall=ramp((u-.05)/.22)*ramp((.99-u)/.18)
z=ground(x,y)+rise*h
# Shared bedding direction, offset buttresses, and three major fault valleys.
along=x-z*.21+.34*sin(z*.63)+.1*sin(1.25*x+.7*z)
bed=z-.25*x-.5*sin(.27*x)+.18*cos(.81*x+.33*z)
form=profile(along,[(-86,0),(-59,0),(-57,2),(-54,-1),(-51,-2),(-49,-1.5),(-48,1),(-46,1),(-45,-1.1),(-39,.5),(-36,-2.4),(-34,-3.3),(-30,-2.7),(-28,1.6),(-27,2.6),(-26,-.1),(-23,-1.5),(-17,-.2),(-10,0),(2,0),(10,-.8),(14,2.4),(16,-1),(21,-2.1),(24,-1),(26,2.1),(29,1),(34,0),(55,-1),(80,1)])
# A field of planar chisel marks. Neighbouring triangles share their corners.
def planes(a,b,seed):
    i=np.floor(a);j=np.floor(b);f=a-i;g=b-j
    def H(x,y):
        v=sin(x*12.178+y*67.343+seed)*43513.51
        return v-np.floor(v)-.5
    return H(i,j)*(1-maximum(f,g))+H(i+1,j)*maximum(f-g,0)+H(i,j+1)*maximum(g-f,0)+H(i+1,j+1)*minimum(f,g)
def cut(q,points):
    return profile(q,points)
rough=planes(.84*x+.16*z,1.24*z-.3*x,16)*.48+planes(2.6*x,3.7*z-.85*x,2)*.22+planes(6*x,7*z,5)*.085
v=z-.31*x+.26*planes(x*.42,z*.53,13)+rough*.33
a=x+.29*z+.2*planes(x*.46,z*.44,12)+rough*.42
# Long slanting beds with individual wedge-shaped ends. Recessed rock underneath.
ledge=np.zeros_like(x);incision=np.zeros_like(x)
for height,start,end,step,dip in [(2,-64,-38,1.3,-.12),(9,-59,-31,1.6,-.08),(15,-47,19,1.55,.04),(17,-40,-12,.79,.03),(21,-36,32,2.7,-.028),(27,-54,-13,1.85,.04),(30,-37,-18,.87,.0),(33,-27,-16,1.2,.06),(9,6,41,1.1,.02),(5,10,26,.95,-.075),(12,16,54,1.65,.035)]:
    h=v-height+dip*x
    fade=ramp((x-start)/4)*ramp((end-x)/5)
    ledge+=fade*step*cut(h,[(-3,0),(-.64,.12),(-.13,.41),(.03,-.39),(.22,-.65),(.68,-.59),(.85,-.04),(1.1,0)])
    incision+=fade*ramp(1-abs(h+.12)/.24)
for pos,lo,hi,tilt,width in [(-48,8,24,.14,1.6),(-36,15,33,-.36,.57),(-28,10,24,.13,1.4),(-24,16,30,-.54,1.75),(-19,24,37,-.12,.64),(-15,13,38,-.35,.71),(-12,12,35,.045,1.24),(18,4,27,.16,1.32),(26,8,29,-.44,1.53),(32,8,25,-.2,.64),(47,1,30,-.3,.93)]:
    q=a-pos+tilt*(z-19)
    fade=ramp((z-lo)/2)*ramp((hi-z)/2)
    ledge+=fade*width*cut(q,[(-3,0),(-1.4,-.55),(-.42,-.52),(-.12,-.35),(.06,1.22),(.23,.95),(.56,.29),(2.6,0)])
    incision+=fade*ramp(1-abs(q-.09)/.24)
chip=planes(.32*x+.115*z,.38*z-.08*x,43)+rough
y+=wall*(form+ledge+chip)
z+=wall*(.52*planes(.42*along,.25*bed,11)+.38*rough-.11*incision)
# Let the larger planes run into the toe and break through the grass.
z+=ramp((u+.39)/.4)*(1-ramp((u-.06)/.18))*(.55*planes(x*.38,y*.42,1)+.18*planes(x*1.5,y*1.5,5))
z+=ramp((t-74)/14)*(4.5*sin(.095*x+.045*y)+2.2*cos(.22*x-.15*y)-.17*(t-76))
# Use the local slope and depth of the fissures as the material boundaries.
dy=np.gradient(y,axis=0);dz=np.gradient(z,axis=0)
nz=dy/np.maximum(.0001,np.sqrt(dy**2+dz**2+(np.gradient(z,axis=1)*dy/np.gradient(x,axis=1)-np.gradient(y,axis=1)*dz/np.gradient(x,axis=1))**2))
vein=.5+.24*sin(x*.38+y*.22)+.16*sin(x*.8-.3*y)+.09*sin(1.9*x+2*y)
stone=(nz<.74).astype(float)
rock=np.array([.36,.153,.122])*(1.+.13*planes(x*.74,v*.77,12)+.24*vein-.44*incision*wall)[...,None]
grass=blend(np.array([.096,.188,.05]),np.array([.39,.495,.105]),vein[...,None])
c=blend(rock,grass,ramp((nz-.59+.13*(vein-.5))/.25)[...,None])
path=1-ramp((abs(x-road(y))-1.45-.17*sin(y*.7)-.12*sin(x*3))/1.2)
path*=ramp((y+2)/7)*ramp((54-y)/10)
c=blend(c,np.array([.595,.35,.165]),path[...,None])
c=blend(c,rock*.58,(1-ramp((z-.5)/1.7))[...,None])
coast=grid('Harbour | continuous sculpt',x,y,z,c,earth)
grid('North Atlantic',*np.meshgrid([-1500,1500],[-1500,1500]),np.zeros((2,2)),None,sea)
models,records=json.load(open(root/'Temp/settlement.json'))
with (root/'Temp/settlement.bin').open('rb') as f:
    for i,(n,parts) in enumerate(models):
        for q in parts:
            found=[(a,t) for a,j,t in records if j==i and 'VillageHouse' in q['shader'] and a.split('/')[1] in {v[0] for v in pads}]
            if not found:f.seek(sum(q['sizes']),1);continue
            p,c,uv,idx=[np.frombuffer(f.read(n),d) for n,d in zip(q['sizes'],'fffi')]
            for a,tr in found:
                name=a.split('/')[1];_,cx,cy,cz,_,_=next(r for r in pads if r[0]==name)
                v=p.reshape(-1,3)@np.array(tr).reshape(3,4)[:,:3].T+np.array(tr[3::4])
                v=v[:,[0,2,1]]*[1,-1,1]
                v[:,:2]+=[cx,cy]-(v.min(0)[:2]+v.max(0)[:2])*.5
                v[:,2]+=cz-.35-v[:,2].min()
                wall={'Blue':(.07,.19,.32),'Orange':(.8,.28,.064),'YellowSmall':(.84,.53,.065),'TealLong':(.028,.3,.28)}.get(name,(.57,.072,.039))
                palette=[wall,(.92,.84,.72),(.094,.105,.128),(.25,.132,.067),(.065,.115,.16),(.34,.103,.046),(.26,.217,.18),(.99,.57,.12),(.082,.206,.223),(.25,.18,.11)]
                c=c.reshape(-1,4)
                co=np.array(palette)[np.clip((c[:,1]*10).astype(int),0,9)]*(.46+.6*c[:,2:3])
                mesh(name,v,idx.reshape(-1,3)[:,::-1],co,paint,houses,False)
def add(name,d,at,look):
    o=bpy.data.objects.new(name,d);camera.objects.link(o);o.location=at
    o.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return o
sun=bpy.data.lights.new('Afternoon','SUN');sun.energy=4.1;sun.angle=.11;sun.color=(1,.86,.7)
add('Afternoon',sun,(-80,-25,55),(0,0,0))
s.world=bpy.data.worlds.new('Cool skylight');s.world.use_nodes=True
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.48,.70,1.,1);bg.inputs[1].default_value=.64
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.max_bounces=2;s.cycles.use_denoising=True
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
views={}
for name,a,b,l in [('road',(-13,29,11),(-18,48,16),25),('bay',(29,-84,30),(-7,24,12),35),('lane',(-14,10,6.8),(-14,43,13),24),('bank',(-13,24,11.5),(-23,49,21),29),('high',(62,-67,81),(-4,26,9),38)]:
    d=bpy.data.cameras.new(name);d.lens=l;d.clip_end=3500
    views[name]=add(name,d,a,b)
s.camera=views['bay']
for o in s.objects:o.select_set(False)
coast.select_set(True);bpy.context.view_layer.objects.active=coast
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.shading.color_type='VERTEX';sp.clip_end=4000
        sp.overlay.show_overlays=False
s.render.filepath='//harbour.png'

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
for name in ['bank','lane','bay','high','road']:
    s.camera=views[name]
    s.view_layers[0].material_override=clay if name in ('bay','bank') else None
    s.render.filepath=str(pics/('outcrop-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
