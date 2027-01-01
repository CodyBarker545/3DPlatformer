"""Run through Blender MCP. Bake with Tools/art/bake_spruce.gd from the project root."""
import bpy, math, random, json
from mathutils import Vector as V
from math import sin, cos, pi
from pathlib import Path
root=Path('D:/SoftwareEng/Platformer')
scene=bpy.data.scenes.new("Ridge spruce | Open Hall")
Z=V((0,0,1))
X=V((1,0,0))
def radial(a): return V((cos(a),sin(a),0))
def rgb(h): return V(tuple(i/255 for i in bytes.fromhex(h)))
def tree(name,seed,lean):
    r=random.Random(seed)
    u=r.uniform
    verts,faces,colors=[],[],[]
    def v(p,color,wind):
        verts.append(tuple(p))
        colors.append([min(1,max(.0,x)) for x in color]+[wind])
        return len(verts)-1
    def join(a,b):
        for j in range(len(a)):
            k=(j+1)%len(a)
            faces.extend([(a[j],a[k],b[k]),(a[j],b[k],b[j])])
    def trunk(t):
        return V((lean*(max(0,t)**1.65)+.104*sin(9*t),.075*sin(10*t),5.25*t))
    def wood(path,widths,n):
        last=None
        phase=u(0,6)
        axis=(path[-1]-path[0]).normalized()
        a=axis.cross(Z if abs(axis.z)<.9 else X).normalized()
        b=axis.cross(a)
        for i,p in enumerate(path):
            ring=[]
            for j in range(n):
                theta=2*pi*j/n
                q=theta+.08*sin(i*.91+phase)
                f=.5+.22*cos(theta*3+phase)+.17*sin(theta*5+.25*i)+.09*sin(i)
                color=rgb('4e2931').lerp(rgb('bb6b41'),f)*(.69+.31*min(1,max(0,p.z*2)))
                ring.append(v(p+(cos(q)*a+sin(q)*b)*widths[i]*(.87+.26*f),color,0))
            if last: join(last,ring)
            last=ring
    wood([trunk(t) for t in [-.03,0,.038,.082,.18,.25,.34,.45,.55,.64,.75,.85,.93,1]],
          [.38,.35,.255,.185,.158,.15,.131,.118,.092,.082,.064,.045,.029,.008],13)
    for j in range(7):
        a=j*2.4
        d=radial(a)
        wood([trunk(.082),d*.23+Z*.19,d*.41+Z*.077,radial(a+.18)*u(.57,.8)-Z*.045],[.1,.132,.081,.018],7)
    # Each fan has a drooping rib, a ridged upper surface and smaller swept tips.
    def fan(start,d,L,W,H,fall,lift,tone,shade,small=False):
        side=Z.cross(d)
        last=None
        bend=u(-.09,.09)*L
        for t,width,thick in [(0,.16,.19),(.32,.92,.96),(.65,1,.83),(.87,.55,.4),(1,.018,.018)]:
            mid=start+d*(L*t)+Z*(lift*t**4-fall*t)+side*(bend*t*t)
            ring=[]
            for lateral,height in [(1,-.27),(.53,.53),(0,1),(-.53,.53),(-1,-.27),(0,-.68)]:
                p=mid+side*(W*width*lateral)+Z*(H*thick*height*.63)
                p+=d*(width*L*.054*sin(8*lateral+t*7))
                light=max(0,min(1,.04+.31*height+.31*t+.32*tone+(.06 if small else 0)))
                color=rgb('183d38').lerp(rgb('448053'),min(1,light*1.75))
                color=color.lerp(rgb('a2be59'),max(0,(light-.49)*1.75))
                color*=shade*(.73+.27*t)
                ring.append(v(p,color,.26+.71*t if small else .09+.81*t))
            if last: join(last,ring)
            last=ring
        # Flecks along the margins of each spray. Fold pairs around the central spine.
        for sign in [-1,1]:
            for step in range(3 if small else 5):
                t=.26+step*(.207 if small else .14)
                mid=start+d*(L*t)+Z*(lift*t**4-fall*t)+side*(bend*t*t)
                spread=side*sign*W*(1.-abs(t-.56))
                arm=mid+spread*.49
                end=mid+spread*1.36+d*(L*.23)-Z*(.55*H+fall*.14)
                color=rgb('1d533e').lerp(rgb('8fb84d'),.46*tone+.25*t)*shade
                ix=[v(arm-d*(L*.072),color*.65,t),v(mid+spread*.69+Z*H*.31,color*1.07,t),
                    v(arm+d*(L*.13),color*.84,t),v(end,color*.91,.94)]
                for a,b,c in [(0,1,3),(1,2,3)]:
                    faces.append((ix[a],ix[b],ix[c]) if sign<0 else (ix[c],ix[b],ix[a]))
    for tier in range(8):
        t=.268+tier*.091
        count=[6,8,7,8,7,6,5,4][tier]
        for j in range(count):
            a=j*2*pi/count+tier*2.39+u(-.16,.16)
            d=radial(a)
            b=t+u(-.026,.026)
            p=trunk(b)
            extent=(1.83-1.48*t)*u(.79,1.17)*(1+.22*d.x)
            if tier==0 and d.x<-.2: extent*=.6
            drop=extent*u(.29,.51)
            lift=extent*u(.08,.20)+t**4*.17
            shade=u(.84,1.06)
            width=extent*u(.24,.37)
            if tier<5:
                wood([p,p+d*extent*.31-Z*drop*.38,p+d*extent*.78-Z*drop*.76+Z*lift*.3],[.057,.038,.013],5)
            fan(p,d,extent,width,.24*extent+.045,drop,lift,b,shade)
            for k in [-1,1]:
                f=u(.31,.49)
                q=p+d*extent*f-Z*drop*f
                fan(q,radial(a+k*u(.39,.73)),extent*u(.44,.73),width*.47,.14*extent,drop*.81,lift*.61,b,shade,True)
    for j in range(6):
        fan(trunk(.91),radial(j*2.4),u(.17,.36),.13,.084,-.21,u(.1,.33),.97,1.)
    # Young growth around the leader keeps the bent crown intact.
    for j in range(9):
        fan(trunk(.91+j*.008),radial(j*2.4),.28-j*.024,.12,.095,-.16,.095,.88,.96)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    col=mesh.color_attributes.new(name='Spruce',type='FLOAT_COLOR',domain='POINT')
    for c,rgba in zip(col.data,colors): c.color_srgb=rgba
    for f in mesh.polygons: f.use_smooth=True
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    obj.location.x=0 if lean>.6 else 5
    mat=bpy.data.materials.new(name+' | needles and bark')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Spruce'
    bsdf=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    mat.node_tree.links.new(vc.outputs[0],bsdf.inputs[0])
    mesh.materials.append(mat)
    data=dict(v=verts,n=[list(p.normal) for p in mesh.vertices],c=colors,f=[i for f in faces for i in f])
    (root/'Temp'/(name+'.json')).write_text(json.dumps(data))
    print(name,len(faces),tuple(obj.dimensions))
tree('SaltSpruce',251,.94)
tree('GlenSpruce',738,.32)
bpy.data.libraries.write(str(root/'SourceAssets/Props/RidgeSpruce.blend'),{scene},compress=True)
