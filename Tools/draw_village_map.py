"""Draws Docs/Images/village-map.jpg, the plan of the outport village. One square is 10 m."""
from PIL import Image, ImageDraw, ImageFont
import math
S = 13  # pixels per metre
W, H, SIDE = 2080, 1800, 1180
im = Image.new('RGB', (W, H + SIDE), (67, 140, 178)); d = ImageDraw.Draw(im)
font = lambda n, b=True: ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf', n)
P = lambda x, y: (W / 2 + x * S, H / 2 - 10 - y * S)
def poly(points, fill, line=(40, 45, 60)): d.polygon([P(*p) for p in points], fill=fill, outline=line, width=3)
def text(x, y, t, n=22, fill=(25, 28, 40), box=None):
    p = P(x, y); f = font(n)
    if box:
        b = d.textbbox(p, t, font=f, anchor='mm'); d.rounded_rectangle((b[0]-7, b[1]-5, b[2]+7, b[3]+5), 7, fill=box)
    d.text(p, t, font=f, fill=fill, anchor='mm')
def house(x, y, w, l, turn, color, name=''):
    a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    q = [(x + u*c - v*s, y + u*s + v*c) for u, v in ((-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))]
    poly(q, color); m = [((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2), ((q[3][0]+q[2][0])/2, (q[3][1]+q[2][1])/2)]
    d.line([P(*m[0]), P(*m[1])], fill=(40, 45, 60), width=3)
def path(points, color, width=9, dash=False):
    pts = []
    for (a, b), (e, f) in zip(points, points[1:]):
        n = max(2, int(math.hypot(e-a, f-b) / 1.2))
        pts += [(a + (e-a)*i/n, b + (f-b)*i/n) for i in range(n)]
    pts.append(points[-1])
    for i in range(0, len(pts)-1):
        if not dash or i % 3 < 2: d.line([P(*pts[i]), P(*pts[i+1])], fill=color, width=width)
    (a, b), (e, f) = points[-2], points[-1]; t = math.atan2(f-b, e-a)
    d.polygon([P(e + 1.6*math.cos(t), f + 1.6*math.sin(t))] + [P(e + 1.3*math.cos(t+k), f + 1.3*math.sin(t+k)) for k in (2.3, -2.3)], fill=color)
def badge(x, y, n, color):
    p = P(x, y); d.ellipse((p[0]-24, p[1]-24, p[0]+24, p[1]+24), fill=color, outline='white', width=4); d.text(p, str(n), font=font(28), fill='white', anchor='mm')
# The land. Its shape follows Open Hall, Bonavista Bay, squeezed to a size he can run across.
poly([(-72,70),(-72,10),(-62,-4),(-66,-16),(-57,-12),(-55,-27),(-48,-16),(-43,-32),(-37,-19),(-30,-13),(-20,-9),(-8,-5),(6,-6),(20,-9),(33,-15),(44,-24),(51,-36),(55,-52),(82,-62),(82,70)], (176,120,108))
poly([(-14,-6),(-8,-5),(6,-6),(20,-9),(33,-15),(44,-24),(51,-36),(55,-52),(62,-50),(58,-34),(51,-19),(39,-8),(24,-1),(6,2),(-12,1)], (214,204,184))
poly([(-68,70),(-66,14),(-54,2),(-46,-7),(-34,-7),(-16,3),(8,4),(26,1),(41,-6),(54,-17),(61,-33),(82,-44),(82,70)], (170,192,120))
poly([(-64,70),(-58,22),(-40,13),(-14,15),(14,14),(36,8),(52,-4),(62,-20),(82,-30),(82,70)], (150,180,104))
poly([(8,70),(10,36),(24,24),(46,20),(60,10),(66,-6),(82,-14),(82,70)], (128,163,92))
poly([(60,-34),(82,-44),(82,-62),(55,-52)], (62,100,66)); text(69,-50,'spruce cliff',19,'white')
for x, y, t in ((-64,-9,'0 m'),(-31,-2,'4 m'),(-52,24,'9 m'),(16,31,'14 m')): text(x, y, t, 19, (60,60,50))
poly([(-66,70),(-60,58),(-38,61),(-16,57),(8,53),(34,52),(60,44),(82,30),(82,70)], (70,108,62)); text(44,57,'THE HILL: spruce and red rock, the edge of the level',20,'white')
import random; random.seed(4)
for x, y in ((-60,30),(-36,30),(-30,22),(4,27),(30,42),(-48,3),(-60,12)):
    poly([(x+random.uniform(2.2,3.6)*math.cos(k*1.05), y+random.uniform(1.6,2.8)*math.sin(k*1.05)) for k in range(6)], (164,92,86))
lane = (222,206,176)
path([(74,2),(62,10),(50,19),(36,16),(22,17),(4,20),(-16,24),(-34,36),(-44,50)], lane, 30)
path([(36,16),(22,7),(4,8),(-14,7),(-27,-2),(-30,-9)], lane, 30); path([(-14,7),(-16,24)], lane, 24); path([(-27,-2),(-42,-4),(-52,-6)], lane, 24)
# Wharf, stage and flakes
poly([(-32,-10),(-26,-6),(-2,-24),(-7,-30)], (176,142,104)); text(-20,-16.5,'WHARF',22)
house(-3.5,-19.5,8,5.5,-37,(170,60,54)); text(8,-20,'fish stage',18,'white')
for i in range(3):
    x = -10 + i*6.4; poly([(x-2.6,-6),(x+2.6,-6),(x+2.6,-1),(x-2.6,-1)], (188,160,116))
    for k in range(5): d.line([P(x-2.6,-5.5+k), P(x+2.6,-5.5+k)], fill=(120,96,70), width=2)
text(37,-13.6,'BEACH',24,(110,96,74))
# Houses, church, cellars, poles
red, yellow, teal, blue, orange, plum = (190,58,52), (224,176,62), (52,140,136), (62,110,176), (222,122,54), (134,84,150)
for h in ((-33,3.5,7.7,7.6,12,red),(-3,13,7.7,7.6,-12,blue),(11,12.5,11,7.6,6,orange),(30,1,11.5,8.2,-16,yellow),(-26,16,8.8,14,-62,teal),(-46,14,7.7,7.6,20,yellow),(-52,40,8.8,13,30,red),(-8,33,11,8,-12,plum),(66,22,7.7,7.6,8,teal)): house(*h)
house(43,31,10,17,-70,(240,240,236)); poly([(33.5,31),(37.5,32.5),(36,36.5),(32,35)], (240,240,236)); text(46,40.5,'Church',22)
for x, y in ((20,40),(-45,56)):
    p = P(x,y); d.ellipse((p[0]-52,p[1]-42,p[0]+52,p[1]+42), fill=(112,150,84), outline=(50,70,40), width=3); d.rectangle((p[0]-13,p[1]+8,p[0]+13,p[1]+40), fill=(90,70,55))
text(20,45,'root cellar',17)
p1, p2 = P(-46,34), P(-18,-0)
q1, q2 = P(-40,56), P(-12,38); d.ellipse((q1[0],q1[1],q2[0],q2[1]), fill=(206,200,120), outline=(120,120,60), width=4); text(-26,54.2,'hayfield',19,(95,95,40))
poles = [(70,6),(54,22),(38,20),(20,21),(2,24),(-18,28)]
for a, b in zip(poles, poles[1:]): d.line([P(*a), P(*b)], fill=(50,46,50), width=2)
for q in poles: p = P(*q); d.ellipse((p[0]-6,p[1]-6,p[0]+6,p[1]+6), fill=(90,66,50))
# Lighthouse island, bridge and sunkers
isle = [(-36,-50),(-30,-41),(-20,-39),(-9,-44),(-5,-54),(-10,-64),(-22,-67),(-33,-62)]
poly(isle, (164,92,86)); poly([(-21+(x+21)*.72, -53+(y+53)*.72) for x, y in isle], (150,170,110))
for x, y in ((-46,-58),(-42,-68),(2,-62),(6,-50),(-2,-40),(-5,-35.5)): poly([(x+random.uniform(1.2,2.2)*math.cos(k*1.05), y+random.uniform(1,1.9)*math.sin(k*1.05)) for k in range(6)], (150,84,80))
text(13,-57,'sunkers',19,'white')
a, b = (-43,-30), (-31,-43)
for k in range(17):
    t = k/16; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
    if k not in (7,8): d.line([P(x-1.1,y-1.0), P(x+1.1,y+1.0)], fill=(196,160,112), width=8)
text(-49.5,-38,'rope bridge',19,'white')
p = P(-21,-53)
for r, c in ((104,(240,240,235)),(78,(196,50,46)),(52,(240,240,235)),(28,(250,214,90))): d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r), fill=c, outline=(40,45,60), width=3)
text(-20,-36.8,'Lighthouse island',22,'white')
C = {1:(196,50,46), 2:(214,42,130), 3:(38,98,190), 4:(120,70,170), 5:(226,120,24)}
path([(-33,5),(-24,9),(-15,8),(-3,11),(5,10),(11,10.5),(20,8),(28,2)], C[2], 10, True)
path([(38,27),(46,22),(54,12),(56,0),(52,-10),(47,-17),(40,-18)], C[3], 16)
path([(-36,47),(-30,51),(-20,50),(-18,43),(-30,42)], C[4], 8)
house(21,-5.5,14,7.5,-10,(150,44,36)); text(21,-5.5,'big red store',18,'white')
house(-57,0,8,7,14,(168,166,160)); text(-57,-5.2,'ruin',18,'white')
for k in range(5): d.line([P(-60.5+k*1.7,-2.5+k*.4), P(-61.3+k*1.7,3+k*.4)], fill=(60,58,60), width=3)
path([(-12,-8.5),(5,-9.5)], C[5], 8)
for n, x, y in ((1,-21,-53),(2,-33,1.5),(3,38,28),(4,-26,46.5),(5,-4,-9)): badge(x, y, n, C[n])
for x, y, t, c in ((-21,-59.5,"The Light's Gone Out",C[1]),(4,4.6,'Mind the Washing',C[2]),(66,-9,'Slippery as a Caplin',C[3]),(-26,38,'Return to Sender',C[4]),(6,-13,'Floaters',C[5])): text(x, y, t, 22, 'white', c)
text(72,-2.5,'START',24,'white',(40,60,90))
d.rectangle((0,0,W,70), fill=(40,60,90)); d.text((26,8), 'Outport village: the plan', font=font(40), fill='white'); d.text((560,18), 'From above, shaped like Open Hall. Numbers are the five squeezeboxes, all open from the start.', font=font(22,False), fill='white')
d.line([(W-190,H-50),(W-190+10*S,H-50)], fill='white', width=6); d.text((W-190+5*S,H-72),'10 m',font=font(22),fill='white',anchor='mm')
# The rooftop chain from the side
y0 = H; CH = 540; d.rectangle((0,y0,W,H+CH), fill=(214,230,238)); ground = H+CH-50; k = 23
X = lambda m: 170 + m*k
Y = lambda m: ground - m*15.5
d.rectangle((0,ground,W,H+CH), fill=(150,180,104)); d.text((26,y0+16),'2  Mind the Washing, from the side',font=font(30),fill=C[2]); d.text((26,y0+54),'Miss anywhere: he lands in the lane, and climbs back up.',font=font(21,False),fill=(40,45,60))
def block(a,b,h,c): d.polygon([(X(a),ground),(X(b),ground),(X(b)+6,Y(h)),(X(a)-6,Y(h))], fill=c, outline=(40,45,60))
block(-6,0,12,red); block(30,32,20,(150,82,66)); block(52,63,12,yellow)
def hook(m,h): d.line([(X(m)-60,Y(h)-22),(X(m)+60,Y(h)-22)],fill=(110,90,70),width=5); d.line([(X(m),Y(h)-22),(X(m),Y(h))],fill=(110,90,70),width=4); d.ellipse((X(m)-13,Y(h)-13,X(m)+13,Y(h)+13),fill=(240,70,160),outline='white',width=3)
hook(5,19); hook(39,22)
for m,h in ((17,15),(23.5,16)): d.rounded_rectangle((X(m)-17,Y(h)-14,X(m)+17,Y(h)+16),8,fill=(105,150,140),outline=(40,45,60),width=3); d.line([(X(m)-20,Y(h)-22),(X(m)+20,Y(h)-22)],fill=(40,45,60),width=4)
arc = [(0,13.4),(3,12.6),(6,12.2),(9,13.2),(12,16),(14.5,16.8),(17,16.2),(20,19),(23.5,17.2),(26.5,19.5),(29.6,18.5),(31,21.2),(34,21.6),(36,17.4),(39,15.4),(42,16.6),(46,19),(49.5,17),(53,13.2)]
d.line([(X(a),Y(b)) for a,b in arc], fill=C[2], width=6, joint='curve')
for m,h,t in ((-3,8,'red house'),(5,24.4,'hook'),(17,12.6,'robot'),(23.5,13.6,'robot'),(31,12,'chimney'),(31,10.4,'on one side'),(39,27.4,'hook'),(57.5,8,'far roof')): d.text((X(m),Y(h)),t,font=font(20),fill='white' if h in (8,12,10.4) else (30,35,50),anchor='mm')
for a,b,t in ((0,5,'5 m'),(5,17,'12 m'),(17,23.5,'6.5 m'),(23.5,30,'6.5 m'),(32,39,'7 m'),(39,52,'13 m')):
    y = ground+24; d.line([(X(a)+3,y),(X(b)-3,y)],fill=(40,45,60),width=3); d.rectangle((X((a+b)/2)-32,y-13,X((a+b)/2)+32,y+13),fill=(150,180,104)); d.text((X((a+b)/2),y),t,font=font(19),fill=(30,35,50),anchor='mm')
# The lighthouse, cut open
y0 = H + 540; d.rectangle((0,y0,W,H+SIDE), fill=(188,216,230)); base = H+SIDE-70; m = 13; cx = 760
d.rectangle((0,base+20,W,H+SIDE), fill=(67,140,178)); d.text((26,y0+16),"1  The Light's Gone Out, cut open",font=font(30),fill=C[1]); d.text((26,y0+54),'Outside, inside, outside, inside, top. 40 m high, 16 m wide inside.',font=font(21,False),fill=(40,45,60))
d.polygon([(cx-330,base+30),(cx-230,base-20),(cx+230,base-20),(cx+330,base+30)], fill=(164,92,86), outline=(40,45,60))
L = lambda x,h: (cx+x*m, base-20-h*m)
wall = lambda h: 9.6 - h*0.055
d.polygon([L(-wall(0),0),L(wall(0),0),L(wall(36),33),L(-wall(36),33)], fill=(250,246,236), outline=(40,45,60))
for h in range(0,33,8):
    for sgn in (-1,1): d.polygon([L(sgn*wall(h),h),L(sgn*(wall(h)-1.3),h),L(sgn*(wall(h+4)-1.3),min(h+4,33)),L(sgn*wall(h+4),min(h+4,33))], fill=(196,50,46))
for h in (0,33): d.line([L(-11 if h else -9.6,h),L(11 if h else 9.6,h)], fill=(70,60,60), width=9)
d.rectangle((*L(-5,38.5),*L(5,33.3)), fill=(255,236,150), outline=(40,45,60), width=4); d.polygon([L(-6.2,38.5),L(6.2,38.5),L(0,41.8)], fill=(196,50,46), outline=(40,45,60))
def slab(x1,x2,h,c=(140,110,80)): d.rectangle((*L(x1,h),*L(x2,h-0.8)), fill=c, outline=(40,45,60), width=2)
slab(9.6,13,2.2); slab(9.2,12.5,8.6); slab(9,12.6,10.6)
for x,h in ((-3.2,14),(3.0,17)): d.line([L(x,33),L(x,h+4)],fill=(60,60,60),width=4); d.rectangle((*L(x-1.6,h+4),*L(x+1.6,h)),fill=(92,150,92),outline=(40,45,60),width=3)
slab(-8.2,-4.6,21); slab(-12.8,-8.4,21.5)
d.line([L(-14.5,31),L(-8,31)],fill=(110,90,70),width=6)
q = L(-13.8,29); d.line([q,L(-13.8,31)],fill=(110,90,70),width=4); d.ellipse((q[0]-13,q[1]-13,q[0]+13,q[1]+13),fill=(240,70,160),outline='white',width=3)
slab(-12.4,-8,26.5); 
for x,h,r in ((-2.4,28,3.1),(3.2,29.6,2.4)):
    q = L(x,h); d.ellipse((q[0]-r*m,q[1]-r*m,q[0]+r*m,q[1]+r*m),fill=(92,150,92),outline=(40,45,60),width=4); d.ellipse((q[0]-8,q[1]-8,q[0]+8,q[1]+8),fill=(40,45,60))
way = [(14.5,0.6),(12,3.4),(11,5.5),(11.2,9),(10.8,11.6),(6,11.8),(-1,13.2),(-3.2,18.8),(0.6,20.6),(3,21.8),(-1,23.4),(-6,22.2),(-10.5,22.8),(-14.6,24.2),(-13.8,26.2),(-10,27.8),(-7,28.6),(-2.4,31.4),(3.2,32.3),(6.5,33.6),(8.5,34.8),(4,35.4),(0,35.6)]
d.line([L(*w) for w in way], fill=C[1], width=6, joint='curve'); q = L(0,35.8); d.ellipse((q[0]-20,q[1]-20,q[0]+20,q[1]+20), fill=C[1], outline='white', width=4)
for i,(h,t,u) in enumerate(((3,'A  Outside, 0 to 11 m','Stairs are smashed. Tongue pull and ledges to the door.'),(15.5,'B  Inside, 11 to 21 m','The clock weights go up and down. Ride one, kick off the wall, catch the next.'),(23.5,'C  Outside, 21 to 27 m','Out a window. Swing round the tower on the painter\'s hook, over the sea.'),(30,'D  Inside, 27 to 33 m','The big gears that turn the lamp. Hop them as they roll.'),(37.5,'E  The lamp, 33 to 40 m','Light it. Then ride the rescue line down to the wharf.'))):
    y = L(0,h)[1]; d.line([(L(15,0)[0]+20,y),(1010,y)],fill=(120,130,140),width=2); d.text((1030,y-24),t,font=font(25),fill=C[1]); d.text((1030,y+6),u,font=font(21,False),fill=(35,40,55))
d.line([L(5,37),L(16,33.5)],fill=(60,60,60),width=4)
im.save('Docs/Images/village-map.jpg', quality=90)
