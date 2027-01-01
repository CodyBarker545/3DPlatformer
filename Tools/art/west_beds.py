"""Continuous western headland. Run through Blender MCP in VillageMaster after the survey."""
import bpy, math, runpy, json
from pathlib import Path
import numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[2]
scene=bpy.data.scenes['Village | west cut']
rng=np.random.default_rng(415)
ny,nx=226,137
h,x=np.mgrid[-3.:25.:complex(ny),-7.5:7.5:complex(nx)]
def sat(a): return a.clip(0,1)
def smooth(a):
    a=sat(a)
    return a*a*(3-2*a)
def value(x,y,scale):
    u=x*scale
    v=y*scale
    i=np.floor(u).astype(int)
    j=np.floor(v).astype(int)
    a,b=smooth(u-i),smooth(v-j)
    data=rng.uniform(-1,1,(512,512))
    return (1-a)*((1-b)*data[i,j]+b*data[i,j+1])+a*((1-b)*data[i+1,j]+b*data[i+1,j+1])
# Dip varies across the wall. Broken joints offset several beds at once.
wide=value(x,h,.41)
rough=value(x,h,1.64)
fine=value(x,h,4.8)
t=x-.16*(h-10)+.37*wide+.11*rough+.07*fine
s=h-.215*x+.44*np.sin(.53*x+.22*h)+.18*wide+.09*rough+.035*fine
s+=.72*smooth((t+2.4)*4)-.42*smooth((t-3.6)*5)
# Shelves are eroded into the mass, including slanted splits and a wave-cut toe.
depth=4.2-.24*h-.025*np.maximum(0,h-9)**1.88
depth+=1.35*np.cos(x*.54+h*.135)+.8*wide+.28*rough+.14*fine
depth+=2.1*np.exp(-((x-2.1)/3.7)**2-((h-12)/6.3)**2)
depth-=1.42*np.exp(-((x+2.)/2.5)**2-((h-1.25)/1.75)**2)
shade=np.ones_like(h)
for i,(height,width,power) in enumerate([(1.5,.45,.82),(3.35,.26,.51),(5.2,.64,1.58),(5.92,.18,.53),(8.8,.27,.62),(11.85,.64,1.94),(12.67,.24,.63),(14.62,.23,.43),(17.3,.51,1.41),(20.25,.46,1.05),(21.5,.14,.35)]):
    u=s-height+.15*np.sin(x*1.5+i*1.8)
    k=.65+.35*np.cos(x*.48+i*4.)
    dent=sat(1-np.abs(u)/width)*k
    depth+=power*(.53*np.tanh(u*5.)-.55*np.tanh((u-.94)*1.7)-dent)
    shade*=1-.48*dent
for i,(offset,width,power,tilt) in enumerate([(-6,.38,1.2,.16),(-4.65,.21,.68,-.13),(-2.35,.46,1.48,0),(-1.7,.17,.64,.01),(.2,.25,.94,-.3),(1.4,.21,.87,-.28),(3.62,.43,1.38,0),(5.9,.32,1.,.11)]):
    u=t-offset+tilt*(h-11)
    k=.62+.38*np.sin(.43*h+2.42*i)
    crack=sat(1-np.abs(u)/width)*k
    depth+=power*(.35*np.tanh(u*5)*k-crack)
    shade*=1-.62*crack
# Meet the measured Terrain3D surface along the flanks and crown.
H=np.asarray(json.loads((base/'Temp/village_survey.json').read_text())['heights'])
guide=np.empty_like(x)
for i in range(nx):
    row=H[round(81-x[0,i])]
    guide[:,i]=np.interp(h[:,i],row[46:23:-1],np.arange(6,-17,-1))
rim=22.9+.72*np.sin(x*.9)+.52*wide+.35*rough
fall=smooth((7.5-np.abs(x))/(1.6+.56*wide+.55*np.sin(h*.65))) * smooth((rim-h)/1.35)
depth=guide-.55+fall*np.maximum(.45,depth-guide+.55)
depth+=fall*(1.65*np.exp(-((s-4)/2.5)**2)+.6*np.exp(-((s-15)/4.)**2))
# Baked directional horizon shade on the continuous relief.
ao=np.zeros_like(h)
for i in range(12):
    slope=np.zeros_like(h)
    for radius in [1,3,6,10,17]:
        dy,dx=round(math.sin(i*math.pi/6)*radius),round(math.cos(i*math.pi/6)*radius)
        other=np.roll(depth,(dy,dx),axis=(0,1))
        slope=np.maximum(slope,(other-depth)/(.12*radius))
    ao+=np.arctan(slope)/12
oc=sat(shade*(1.18-.78*ao))
tones=sat(.52+.16*wide+.11*rough+.08*fine+.085*np.sin(.94*s))
verts=np.stack([x,-depth,h],axis=-1).reshape(-1,3).tolist()
colors=np.stack([oc,tones,sat(.5+.32*wide-.23*rough),np.ones_like(h)],axis=-1).reshape(-1,4).tolist()
faces=[]
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i
        b,c,d=a+1,a+nx+1,a+nx
        if abs(verts[a][1]-verts[c][1]) < abs(verts[b][1]-verts[d][1]):
            faces.extend([(a,b,c),(a,c,d)])
        else: faces.extend([(a,b,d),(b,c,d)])
mesh=bpy.data.meshes.new('West | wave-cut ironstone')
mesh.from_pydata(verts,[],faces)
mesh.update()
mesh.polygons.foreach_set("use_smooth",[True]*len(faces))
attr=mesh.color_attributes.new(name='Cavity',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel())
old=scene.objects['WestCut']
if not scene.objects.get('WestCut | jointed trial'):
    backup=old.copy()
    backup.name='WestCut | jointed trial'
    scene.collection.children['20_Cliffs'].objects.link(backup)
    backup.hide_render=backup.hide_viewport=True
old.data=mesh
dest=base/'SourceAssets/Levels/Village/VillageMaster.blend'
assert bpy.data.filepath!=str(dest)
bpy.data.libraries.write(str(dest),{scene},compress=True)
print(len(faces),'triangles')
for fn in ['export_west.py','west_roots.py']:
    runpy.run_path(str(base/'Tools/art'/fn),run_name='__main__')
