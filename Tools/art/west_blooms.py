"""Run with Blender on WestCliffTransition.blend. Reuse the village flower GLBs."""
import bpy, random, re, math
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
src=Path(bpy.data.filepath)
assert src.name=='WestCliffTransition.blend'
root=Path(__file__).resolve().parents[2]
scene=bpy.context.scene
land=scene.objects['WestCut']
rng=random.Random(368)
def read(items,key,n,dtype='f'):
    a=np.empty(len(items)*n,dtype)
    items.foreach_get(key,a)
    return a.reshape(-1,n)
def tint(mesh,rgb,domain='POINT'):
    attr=mesh.color_attributes.new(name='Paint',domain=domain,type='FLOAT_COLOR')
    attr.data.foreach_set('color',np.asarray(rgb,'f').ravel())
    mesh.color_attributes.active_color=attr
def flower_mesh(name):
    path=root/'Game/Assets/Props/VillageArt'/(name+'.glb')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    ob,=bpy.context.selected_objects
    me=ob.data
    assert len(me.polygons)=={'Daisy':296,'Lupin':562}[name]
    colors=me.color_attributes[0]
    domain=colors.domain
    h,g,t,_=read(colors.data,'color',4).T
    # VillagePlant.gdshader uses the GLB colours as height, part ID and tone.
    palette=(root/'Game/Assets/Materials/VillageArt'/('Village'+name+'Natural.tres')).read_text()
    def color(k):
        v=re.search(r'/'+k+r' = Color\((.*?)\)',palette).group(1)
        c=np.array([float(a) for a in v.split(',')[:3]])
        return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    def mix(a,b,w):
        return color(a)+(color(b)-color(a))*w[:,None]
    out=mix('root','tip',h*(.7+.3*t))
    out[g>=.25]=mix('petal_low','petal_high',t)[g>=.25]
    out[g>=.75]=color('heart')
    assert np.any(g>=.25) and np.any(g<.25)
    tint(me,np.column_stack((out,np.ones(len(out)))),domain)
    me.materials.clear()
    # Godot lights both sides using the authored normal. Give thin petals a
    # translucent back and correct reversed winding in this preview only.
    if name=='Daisy':
        me.flip_normals()
        me.update()
    mat=scene.objects['Wind grass'].active_material.copy()
    mat.name='Village | '+name+' Natural'
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    paint=bs.inputs[0].links[0].from_socket
    nt.links.new(paint,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.28
    me.materials.append(mat)
    me.name='Village | '+name
    me['source']=str(path.relative_to(root))
    print(name,len(me.vertices),len(me.polygons),ob.dimensions[:],flush=True)
    for col in list(ob.users_collection): col.objects.unlink(ob)
    return me
models={k:flower_mesh(k) for k in ('Lupin','Daisy')}
deps=bpy.context.evaluated_depsgraph_get()
tree=BVHTree.FromObject(land,deps)
obstacles=[BVHTree.FromObject(scene.objects[n],deps) for n in
           ('Bank | outcrops','Coastal ledges','Stone chips | slope pockets','Scree and flakes')]
turf=read(land.data.color_attributes['Cavity'].data,'color',4)[:,2]
faces=read(land.data.polygons,'vertices',3,'i')
green=turf[faces].mean(axis=1)
def anchor(p,limit=.19):
    q,n,i,d=tree.find_nearest(p,limit)
    if q is None or n.z<.36 or green[i]<.41: return None
    for rock in obstacles:
        if rock.ray_cast(q+V((0,0,.24)),(0,0,-1),.26)[0] is not None: return None
    return q,n,float(green[i])

# Recover centres from the original five-sided stems. Retain the other species.
collections={}
counts={k:0 for k in models}
for k in models:
    col=bpy.data.collections.new('Village | '+k)
    scene.collection.children.link(col)
    collections[k]=col
positions=[]
def plant(name,p,h):
    hit=anchor(p)
    if not hit: return
    q,n,g=hit
    if any((q-a).length_squared<.036 for a in positions): return
    positions.append(q)
    obj=bpy.data.objects.new(name,models[name])
    collections[name].objects.link(obj)
    obj.location=q-V((0,0,.025))
    obj.rotation_euler=(rng.uniform(-.085,.085),rng.uniform(-.10,.14),rng.uniform(0,6.283))
    s=max(.77,min(1.54,h/(.65 if name=='Lupin' else .32)))
    obj.scale=(s,s,s)
    counts[name]+=1
for key in ['Lupins and daisies','Bank | wildflowers','Coastal flowers']:
    obj=scene.objects[key]
    me=obj.data
    pts=read(me.vertices,'co',3)
    col=read(me.color_attributes['Paint'].data,'color',4)
    active=np.ones(len(pts),bool)
    # Lupin stem followed by 45 five-vertex florets, daisy by 9 petals and a centre.
    starts={min(f.vertices) for f in me.polygons if len(f.vertices)==4}
    for i in sorted(starts):
        if not active[i] or i+10>=len(pts): continue
        # The first floret and petal each carry a unique paint value.
        if np.allclose(col[i+10,:3],np.array([.71,.42,.93])*.31): name='Lupin'
        elif np.allclose(col[i+10,:3],np.array([.98,.92,.76])*.31): name='Daisy'
        else: continue
        end=i+(235 if name=='Lupin' else 70)+(35 if key=='Bank | wildflowers' else 0)
        assert end<=len(pts)
        p=pts[i:i+5].mean(axis=0)
        plant(name,p+[0,0,.07],pts[i+5:i+10,2].mean()-p[2]-.07)
        active[i:end]=False

    if not active.any():
        obj.hide_render=True
        obj.hide_viewport=True
    else:
        assert key=='Coastal flowers'
        remap=active.cumsum()-1
        polys=[tuple(remap[list(f.vertices)]) for f in me.polygons if active[f.vertices[0]]]
        new=bpy.data.meshes.new('Irises, pitchers and yellow flowers')
        new.from_pydata(pts[active].tolist(),[],polys)
        assert not new.validate()
        tint(new,col[active])
        new.materials.append(me.materials[0])
        obj.data=new
    print(key,'replaced vertices',int((~active).sum()),counts,flush=True)
assert min(counts.values())>10

# Rebuild ribbons upward from the actual turf. A sheltered ledge gets shorter grass.
for key in ['Wind grass','Bank | bent grass','Straw']:
    ob=scene.objects[key]
    me=ob.data
    blades=read(me.vertices,'co',3).reshape(-1,6,2,3)
    colors=read(me.color_attributes['Paint'].data,'color',4).reshape(-1,6,2,4)
    assert len(blades)*5==len(me.polygons)
    kept=[]
    for i,blade in enumerate(blades):
        start=blade[0].mean(axis=0)
        tip=blade[-1].mean(axis=0)
        hit=anchor(start)
        if not hit: continue
        q,n,g=hit
        if n.z<.48 and g<.68: continue
        if key=='Wind grass' or tip[2]-start[2]<.06 or n.z<.5:
            size=rng.uniform(.16,.35)*min(1.,n.z*1.3)*(.62+.38*g)
            a=rng.uniform(0,math.tau)
            d=V((math.cos(a),math.sin(a),0))
            side=V((-d.y,d.x,0))
            bend=d*rng.uniform(.29,.85)+V((.24,-.06,0))
            width=rng.uniform(.033,.077)*size
            for j in range(6):
                t=j/5
                mid=q-n*.021+size*(V((0,0,t*(1.44-.44*t)))+bend*t**1.62+n*.29*t)
                w=side*width*(1.-.98*t**1.45)
                blade[j,0]=mid-w
                blade[j,1]=mid+w
        else:
            blade+=np.array(q-n*.028)-start
        kept.append(i)
    ribbon=np.array([[j,j+2,j+3,j+1] for j in range(0,10,2)])
    polys=(ribbon[None,:,:]+12*np.arange(len(kept))[:,None,None]).reshape(-1,4)
    new=bpy.data.meshes.new(key+' | rooted')
    new.from_pydata(blades[kept].reshape(-1,3).tolist(),[],polys.tolist())
    assert not new.validate()
    tint(new,colors[kept].reshape(-1,4))
    new.materials.append(me.materials[0])
    ob.data=new
    print(key,len(kept),'of',len(blades),flush=True)
scene.render.filepath='//WestCliffBlooms.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name('WestCliffBlooms.blend')),compress=True)
for cam,label in [(scene.objects['Stone to turf'],'flowers-ledge'),(scene.objects['Upper meadow'],'flowers-bank'),(scene.camera,'flowers')]:
    scene.camera=cam
    scene.render.filepath=str(root/'Docs/Images'/('bluff-'+label+'.png'))
    bpy.ops.render.render(write_still=True)


