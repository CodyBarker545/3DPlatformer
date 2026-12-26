"""The wheelbarrow: one iron-shod wheel, shafts that part, a flared tray and two feet. Turnips and potatoes.
Its size, foot and solid shape are read from the older Pieces/Wheelbarrow.glb, so keep that file.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedBarrow.py -- [folder for a test]
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'Tools/art'))
from prop_kit import Prop,X,Y,Z,WOOD,IRON,ROPE,CLOTH,PAINT_A,PAINT_B,PAINT_C,look,unit
def read(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+n])
    for node in j['nodes']:
        a=j['accessors'][j['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION']]
        v=j['bufferViews'][a['bufferView']]
        yield node['name'],[struct.unpack_from('<fff',b,28+n+v.get('byteOffset',0)+a.get('byteOffset',0)+i*v.get('byteStride',12)) for i in range(a['count'])]
old=dict(read(ROOT/'Game/Assets/Props/Pieces/Wheelbarrow.glb'))
name='CarvedBarrow'
p=Prop(name,67)
p.solids.append([(x,-z,y) for x,y,z in sorted(set(old['Solid0-convcolonly']))])
# The wheel and its iron are beaten out of true together.
hub=np.array([0,-.925,.331])
p.turned(hub,X,[(.01,-.105),(.266,-.105),(.30,-.087),(.30,.087),(.266,.105),(.01,.105)],24,WOOD,tone=.32,label='wheel')
p.turned(hub,X,[(.279,-.105),(.313,-.104),(.33,-.087),(.33,.085),(.315,.105),(.279,.105)],24,IRON,(1,4),.38,'tire')
for pts in p.P:
    x,y,z=(pts-hub).T
    t=np.arctan2(z,y)
    d=.027*np.sin(3*t+.4)+.021*np.sin(5*t)
    pts[:,1:]+=np.c_[d*y,d*z]
    pts[:,0]+=.018*y
for k in (-1,1):
    for side in (-1,1):
        p.wood('plank1',hub+k*.114*X+side*(.156*Y+.055*Z),(0,-.34,1),k*X,(.363,.042,.069),tone=.26)
    p.turned(hub,k*X,[(.112,.087),(.096,.133),(.092,.145),(.078,.22)],10,PAINT_A,label='boss')
    # Each shaft is one continuous stave with a different kick at the grip.
    def shaft(t):
        y=-1.016+t*(2.24+.03*k)
        x=k*(.188+.124*(y+1)+.026*np.sin(4*y+k))
        z=.318+.074*(y+1)+(-.165+.19*k)*np.maximum(0,y-.43)**1.6+.025*np.sin(5*y+k)*t
        return np.c_[x,y,z],np.tile(k*X,(len(y),1))
    p.wood('frame2',None,None,None,(2.27,.118,.144),tone=.29,path=shaft,cut=.24,both=True)
    x,y,z=shaft(np.array([.04]))[0][0]
    p.turned((x,-.925,.331),k*X,[(.062,.025),(.058,.068),(.042,.078),(.001,.082)],10,IRON,(1,),label='pin')
    p.wood('post1',(k*.354,.275,.228),(k*-.27,-.34,.98),k*X,(.50,.136,.152),tone=.18,both=True)
    # Two courses, flaring towards the lip.
    for j,h in enumerate((.554,.768)):
        w=.395+.083*j
        p.wood('plank'+str((j+k)%3),(k*w,-.066,h),(.022*k,1,.016*k-.01),(k,0,-.36),(1.16+.18*j,.086,.232),tone=.27+.32*j+.065*k,both=True)
        p.wood('plank'+str(j),(0,-.066+k*(.545+.09*j),h),(1,0,.024*k),(0,k,-.41),(.807+.16*j,.086,.225),tone=.68-.19*j,both=True)
        for sign in (-1,1):
            p.nail((sign*(w-.097),-.066+k*(.579+.09*j),h+.012*k*sign),(0,k,-.4),.026,5)
    p.wood('plank2',(k*.179,-.06,.45),Y,Z,(1.09,.083,.36),tone=.32,both=True)
    p.nail((k*.52,-.605,.776),(k,0,-.36),.03)
# Teal scrap bridging the split in the near board.
p.wood('plank0',(-.492,.124,.704),(-.20,1,.49),(-1,0,-.36),(.49,.057,.151),PAINT_A,.68)
for s in (-1,1):
    p.nail((-.517-.034*s,.124+.17*s,.695+.083*s),(-1,0,-.36),.026)
# Garden load. Broad shoulders fade from violet to cream.
for x,y,z,r in [(-.2,.285,.839,.212),(.209,.19,.825,.20)]:
    a=unit((x*1.45,.1,1))
    p.turned((x,y,z),a,[(r*u,r*h) for u,h in [(.1,-1),(.76,-.69),(1,0),(.93,.47),(.6,.82),(.08,.91)]],10,PAINT_C,label='turnip')
    p.C[-1][:,0]=np.repeat([0,.04,.35,.91,1,.84],10)
    for i in range(4):
        t=i*2.4
        direction=unit(a+np.array([np.cos(t),np.sin(t),0])*(.12+.24*i))
        p.turned(np.array([x,y,z])+a*r*.74,direction,[(.018,0),(.038,.14),(.035,.205),(.001,.24-.014*i)],6,ROPE,tone=i*.23,label='tops')
for i,(x,y,z,r) in enumerate([(-.22,-.37,.767,.188),(.18,-.38,.795,.19),(.01,-.17,.84,.185),(-.246,-.075,.86,.167),(.246,-.061,.862,.165),(.02,.28,.716,.141)]):
    p.turned((x,y,z),(.3*(-1)**i,1,.47*np.cos(i*2)),[(u*r,h*r) for u,h in [(.001,-1.23),(.72,-.89),(1,-.2),(.91,.64),(.58,1.04),(.001,1.19)]],8,CLOTH,tone=i/6,label='potatoes')
    q=p.P[-1]
    q[:,2]+=.017*np.sin(q[:,0]*19+i)*np.cos(q[:,1]*12)
def warp(q):
    x,y,z=q.T
    h=np.clip((z-.4)/.5,0,1)
    q=np.c_[x+h*(.043*y-.026),y+h*.039*x,z+h*(.05*x*y-.034*np.cos(5*y)+.024*x)]
    q[:,2]=np.maximum(q[:,2],.00225)
    lo,hi=np.array(old['Wheelbarrow']).min(0),np.array(old['Wheelbarrow']).max(0)
    return [lo[0],-hi[2],lo[1]]+(q-q.min(0))/np.ptp(q,axis=0)*(hi-lo)[[0,2,1]]
p.finish(warp,reach=.31)
look(name,weathered=1.,silver='978d7a',under='765239',wood='995b2c',grey_wood='bf935e',grime='392822',moss='686449',rust='703e25',half_long=.49,nails_at='v-0.39, 0.39, 0.39',paint_a='198a87',paint_b='739938',paint_c='863568',rope_low='41612a',rope_high='94bc40',cloth='ba8653',iron_edge='888481',worn=.19,salt=.46,damp=.46,depth=1.45)
