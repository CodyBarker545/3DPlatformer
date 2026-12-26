"""The fish plant's crate: battered corner posts, crooked slats, one of them teal and slipped, rope handles and a brace front and back.
2 m square, its landing 1.80 m up and flat.

    D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/CarvedCrate.py -- [folder for a test]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prop_kit import IRON, PAINT_A, WOOD, X, Y, Z, Prop, look, unit  # noqa: E402

p=Prop("CarvedCrate",39)

# Four piles, battered at the foot.
for a in (-1,1):
    for b in (-1,1):
        p.wood("post1",(.819*a,.819*b,.86),Z,b*Y,(1.78,.268,.279),tone=.22+.09*a*b,both=True)

# Slats with cheap inset back faces for the glimpses into the box.
for face,(along,out) in enumerate(((X,-Y),(X,Y),(Y,-X),(Y,X))):
    for i,(z,w,tilt) in enumerate(((.20,.365,.018),(.62,.335,-.032),(1.04,.35,.026),(1.47,.39,-.018))):
        slip=face==1 and i==2
        axis=unit(along+Z*(.136 if slip else tilt*(-1)**face))
        at=out*(.785+.012*np.sin(i+face))+Z*(z-(.046 if slip else 0))
        if slip: at+=along*.056
        width=np.cross(axis,out)
        p.wood("plank"+str((face+i)%3),at,axis,out,(1.54,.134,w),PAINT_A if slip else WOOD,tone=(.52,.79,.62,.91)[i])
        p.sheet([[at-out*.056+axis*x+width*h for x in (-.74,.74)] for h in (-.46*w,.46*w)],WOOD,.32,shade=.68)
    if face>=2:
        k=(-1)**face
        path=[out*d+along*y+Z*h for d,y,h in ((.79,-.39,1.45),(.91,-.39,1.45),(.945,-.33,1.25),(.94,-.18,1.12),(.929,.03,1.065+k*.04),(.93,.28,1.18),(.915,.38,1.43),(.79,.38,1.46))]
        p.rope(path,.111,pitch=.345,sides=5,step=.042)
        for y in (-.39,.38):
            p.turned(out*.834+along*y+Z*1.45,out,[(.10,0),(.085,.034),(.052,.037)],9,edge=(1,))

# Front batten, one end pulled loose at the head of a crooked spike.
p.wood("frame2",(0,-.891,.842),(1,0,.86),-Y,(1.98,.134,.236),tone=.98)
# The back one leans the other way and is older.
p.wood("frame2",(0,.891,.842),(1,0,-.80),Y,(1.94,.134,.225),tone=.70)
for a in (-1,1): p.nail((a*.626,.952,.842-.80*a*.626),Y,.043)
for a in (-1,1):
    for b in (-1,1):
        for h in (.235,1.443):
            pt=np.array([a*.818,b*.948,h])
            if h>1 and a*b>0:
                p.cord([pt-b*Y*.032,pt+b*Y*.032,pt+b*Y*.041-X*.043-Z*.038],.034,step=.028,code=IRON)
                p.nail(pt+b*Y*.041-X*.043-Z*.038,b*Y-.65*X-Z,.042)
            else: p.nail(pt,b*Y,.038)
    p.nail((a*.626,-.952,.842+.86*a*.626),-Y,.043)

# Bottom and five lid boards. Keep a planar walking surface across the crown.
p.sheet([[(x,y,.08) for x in (-.83,.83)] for y in (-.83,.83)],WOOD,.24)
for i,y in enumerate((-.78,-.39,0,.39,.78)):
    p.wood("plank"+str(i%3),(0,y,1.715),(1,.006*(-1)**i,0),Z,(1.986,.20,.407),tone=.65+.08*(i%3))
    q=p.P[-1]
    q[:,2]=np.minimum(1.8,q[:,2]+.046)
    q[:,0]=np.interp(q[:,0],[q[:,0].min(),-.82,.82,q[:,0].max()],[-.994,-.868,.868,.994])
    q[:,0]=np.interp(q[:,0],[-.994,-.90,0,.994],[-.994,-.958,0,.994])
    q[:,1]=y+np.clip((q[:,1]-y)*1.09,-.195 if i else -.214,.195 if i<4 else .214)

def crook(q):
    x,y,z=q.T
    h=np.clip(z/1.64,0,1)
    x=x+.113*(h-1)+.023*y*(1-h)
    y=y+.061*(1-h)+.04*x*(1-h)
    z=np.clip(z+.034*np.sin(3*x+2*y)*np.sin(np.pi*h),0,1.8)
    def fit(u):
        return np.interp(u,[u.min(),-.942,.942,u.max()],[-.995,-.942,.942,.995])
    return np.c_[fit(x),fit(y),z]
p.solid_box((0,0,.9),(1.88,1.88,1.8))
p.finish(crook,reach=.29,darkest=.29)
look("CarvedCrate",weathered=1.,silver="a49984",under="855e40",wood="79563d",grime="35291e",moss="606441",rust="743922",half_long=.96,nails_at="v-0.818,0.818,99",nails_lean="v-0.113,0.069,0.069",paint_a="427f7b",rope_low="175552",rope_high="79c9ac",iron_edge="706861",worn=.79,salt=.44,damp=.54,damp_height=.42,depth=1.55)
