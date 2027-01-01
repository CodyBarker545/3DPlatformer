"""Rebuild shrub crowns on their measured branch bases in the cliff review."""
import bpy, math, random
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'SourceAssets/Levels/Village/CoastClean'
def make(name):
    rng=random.Random(name)
    points,faces,colors=[],[],[]
    def ring(p,d,r,w,c):
        a=d.cross(Vector((.11,.19,1))).normalized()
        b=d.cross(a).normalized()
        first=len(points)
        for j in range(4):
            t=j*math.tau/4
            points.append(p+a*(r*math.cos(t))+b*(w*math.sin(t)))
            colors.append((*[v*(.94+.06*math.sin(t)) for v in c],1))
        return first
    def shoot(path,radii,widths,palette):
        last=None
        for i,p in enumerate(path):
            d=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            first=ring(p,d,radii[i],widths[i],palette[i])
            if last is None: faces.append(tuple(reversed(range(first,first+4))))
            else:
                for j in range(4):
                    k=(j+1)%4
                    faces.append((last+j,last+k,first+k,first+j))
            last=first
        faces.append(tuple(range(last,last+4)))
    evergreen=name=='Juniper'
    up=Vector((0,0,1))
    for i in range(10):
        t=i*2.4+rng.uniform(-.24,.24)
        d=Vector((math.cos(t),math.sin(t),0))
        side=Vector((-d.y,d.x,0))
        length=rng.uniform(.24,.46) if i%3==0 else rng.uniform(.43,.72)
        h=rng.uniform(.48,.64) if i%3==0 else rng.uniform(.27,.45)
        base=-up*.055+d*.026
        mid=d*length*.39+up*h*.73
        end=d*length+up*h+Vector((.14,0,0))
        shoot([base,mid,end],[.037,.028,.009],[.031,.024,.006],[(.089,.048,.024),(.18,.095,.04),(.24,.134,.061)])
        for j in range(5):
            p=mid.lerp(end,j*.17)
            direction=(d*.58+side*((-1)**j)*.85+up*.40).normalized()
            if evergreen:
                dark=(.035,.109,.079);light=(.135,.252,.148)
            else:
                dark=(.053,.137,.036);light=(.208,.318,.077)
            tip=p+direction*rng.uniform(.2,.34)+up*.095
            shoot([p,p.lerp(tip,.49)+up*.027,tip],[.016,.057,.005],[.014,.028,.004],[dark,dark,light])
            for k in range(4):
                start=p.lerp(tip,.21*k+.13)
                axis=(direction+d*((-1)**k)*.91+up*rng.uniform(-.2,.63)).normalized()
                leaf=start+axis*rng.uniform(.16,.26)
                tint=tuple(c*rng.uniform(.98,1.27) for c in light)
                shoot([start,start.lerp(leaf,.53)+up*.031,leaf],[.014,.054 if evergreen else .082,.006],[.01,.031,.003],[dark,light,tint])
    me=bpy.data.meshes.new(name)
    me.from_pydata(points,[],faces);me.update()
    assert not me.validate()
    attr=me.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',[v for c in colors for v in c])
    mat=bpy.data.materials.new(name+' painted foliage')
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Paint'
    bs=mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(node.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.83
    me.materials.append(mat)
    for face in me.polygons: face.use_smooth=True
    return me

def install(scene):
    OUT.mkdir(parents=True,exist_ok=True)
    added=[]
    models={}
    for name in ['Crowberry','Juniper']:
        mesh=make(name);models[name]=mesh
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),use_selection=True,export_format='GLB',export_yup=True)
        bpy.data.objects.remove(obj,do_unlink=True)
    for foliage,stem,name,step in [('Crowberry','Woody roots','Crowberry',13*28*5),('Bank | scrub','Bank | stems','Crowberry',13*28*5),('Wind pruned juniper',None,'Juniper',24*(10+28*5))]:
        old=scene.objects[foliage]
        verts=old.data.vertices
        assert len(verts)%step==0
        for i in range(0,len(verts),step):
            cloud=[verts[k].co.copy() for k in range(i,i+step,5)]
            if stem:
                # The first leaf of each whorl starts at the branch tip.
                tips=cloud[::28]
                center=sum(tips,Vector())/len(tips)
                width=max(v.x for v in cloud)-min(v.x for v in cloud)
                scale=max(.45,width/1.73)
                center-=Vector((.17*scale,0,.39*scale))
            else:
                center=sum((verts[i+k].co for k in range(5)),Vector())/5+Vector((0,0,.12))
                scale=1.

            hit,loc,n,_=scene.objects['WestCut'].closest_point_on_mesh(center)
            if hit:center=loc-n*.025
            obj=bpy.data.objects.new(name+' clean',models[name]);scene.collection.objects.link(obj)
            obj.location=center;obj.scale=(scale,)*3;obj.rotation_euler.z=.41*math.sin(i+center.x)
            added.append(obj)
        old.hide_render=True;old.hide_viewport=True
        if stem:
            scene.objects[stem].hide_render=True;scene.objects[stem].hide_viewport=True
    return added
if __name__=='__main__':
    print('PLACED',len(install(bpy.context.scene)),flush=True)


