"""Prebuilt shore assets only. Open IronCoveShingle before running in Blender."""
from pathlib import Path
import bpy, math, json, struct, numpy as np
from mathutils import Vector, Quaternion, Matrix
base=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
dest=base/'IronCoveTide.blend'
def load_sources():
    lib=bpy.data.scenes.new('Shore | reference assets')
    bpy.context.window.scene=lib
    for file in ['kelp-seaweed','driftwood-branch','pebble-cluster','tide-pool-beach-set']:
        source=base/'ShoreKit'/(file+'.glb')
        if file.startswith('tide'):
            # Select only the existing tide pool hierarchy in the supplied GLB.
            data=source.read_bytes()
            size=struct.unpack_from('<I',data,12)[0]
            doc=json.loads(data[20:20+size])
            root=next(i for i,n in enumerate(doc['nodes']) if n['name']=='TidePool')
            doc['scenes']=[dict(nodes=[root])]
            doc['scene']=0
            meta=json.dumps(doc,separators=(',',':')).encode()
            meta+=b' '*(-len(meta)%4)
            source=base.parents[2]/'Temp/shore_pool_only.glb'
            source.write_bytes(struct.pack('<4s4I',b'glTF',2,len(data)-size+len(meta),len(meta),0x4e4f534a)+meta+data[20+size:])
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(source))
        for ob in bpy.context.selected_objects:
            ob['shore_source']=file
            ob.name='Source | '+(ob.name if file.startswith('tide') else file)
            if ob.type!='MESH': continue
            for slot in ob.material_slots:
                for n in slot.material.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and not n.image.packed_file:n.image.pack()
    bpy.context.view_layer.update()
    return lib

def place(s):
    lib=bpy.data.scenes['Shore | reference assets']
    # Keep the three Mint originals and the pool. Exclude orphan beach-set props.
    for child in list(lib.collection.children):
        if child.name.startswith('Orphan Nodes'):lib.collection.children.unlink(child)
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    s.objects['Wrack'].hide_render=True
    s.objects['Wrack'].hide_viewport=True
    col=bpy.data.collections.new('Tide | prebuilt shoreline')
    s.collection.children.link(col)
    def linked(src,label):
        ob=src.copy()
        ob.parent=None
        ob.name='Tide | '+label
        col.objects.link(ob)
        return ob
    def tint(src,label,color):
        mat=src.active_material.copy()
        mat.name='Tide | '+label
        nt=mat.node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        slot=bs.inputs['Base Color']
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.location=(-170,480)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        mix.inputs[2].default_value=(*color,1)
        nt.links.new(slot.links[0].from_socket,mix.inputs[1])
        nt.links.new(mix.outputs[0],slot)
        bs.inputs['Roughness'].default_value=.49
        return mat
    def assign(ob,mat):
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=mat
    def vdata(ob):
        v=np.empty((len(ob.data.vertices),3),'f')
        ob.data.vertices.foreach_get('co',v.ravel())
        return v
    kelp=lib.objects['Source | kelp-seaweed']
    branch=lib.objects['Source | driftwood-branch']
    gravel=lib.objects['Source | pebble-cluster']
    olive=tint(kelp,'olive bladderwrack',(.86,.56,.24))
    amber=tint(kelp,'amber wrack',(1.48,.61,.19))
    wood=tint(branch,'silvered timber',(1.12,1.19,1.24))
    rock=tint(gravel,'underwater pebbles',(.41,.78,.75))
    surf=[s.objects[k] for k in ['Cove | shingle bank','Strand | sorted tide stones','Coastal ledges']]
    def top(x,y):
        return max((p.z for ob in surf for hit,p,n,i in [ob.ray_cast((x,y,2.2),(0,0,-1))] if hit),default=-2.2)
    # Orient the weathered branch along the previous high-water mark.
    for i,(x,y,angle,scale) in enumerate([(-1.42,-10.96,-.71,1.02),(3.42,-9.43,-1.3,.53)]):
        ob=linked(branch,'driftwood')
        assign(ob,wood)
        ob.scale=(scale,scale*.88,scale*.46)
        ob.rotation_euler=(.22,.09,angle)
        m=np.array(ob.rotation_euler.to_matrix())@np.diag(ob.scale[:])
        v=vdata(ob)@m.T
        floor=[top(x+a,y+b)-c for a,b,c in v[::15]]
        ob.location=(x,y,float(np.percentile(floor,93)))
    # Kelp clings to rocks at the sides or lies flattened on the wrack line.
    for j,(x,y,length,yaw,lean) in enumerate([
        (-2.25,-13.7,.66,.36,1.31),(-2.54,-13.52,.43,2.44,1.19),
        (-2.09,-13.36,.59,-.04,1.45),(-1.08,-13.2,.33,1.8,1.29),
        (2.93,-12.24,.54,1.01,1.21),(3.12,-12.3,.46,1.84,1.32),
        (3.88,-12.08,.42,.27,1.35),(4.16,-12.25,.61,2.8,1.37),
        (.75,-13.78,.51,2.06,1.31),(.32,-13.62,.29,1.3,1.38),
        (-4.28,-14.24,.42,.42,.88),(-4.25,-14.31,.51,1.29,1.04),
        (-3.49,-15.59,.39,.37,.77),(4.41,-12.68,.43,1.73,1.16),
        (-.8,-11.67,.39,.38,1.43),(-.73,-11.63,.32,2.2,1.42)]):
        ob=linked(kelp,'rockweed')
        assign(ob,amber if j%4==1 else olive)
        ob.scale=(length*.68,length*.45,length*.55)
        ob.rotation_euler=(0,lean,yaw)
        ob.location=Vector((x,y,top(x,y)-.045))+ob.rotation_euler.to_matrix()@Vector((0,0,.88*ob.scale.z))
    # Mint's pebble groups beneath a few clear areas of the wash.
    spots=[(-2.85,-16.88,.88),(-1.87,-16.47,.96),(-.84,-16.05,1.02),(.12,-15.33,.94),
           (1.06,-15.18,1.18),(2.15,-14.78,.93),(3.02,-14.51,.94),(3.93,-14.18,.87),
           (4.74,-13.62,.9),(5.76,-13.55,1.04)]
    for j,(x,y,r) in enumerate(spots):
        ob=linked(gravel,'shallows')
        ob.scale=(r*1.13,r*.94,.46*r)
        ob.rotation_euler.z=j*2.36
        ob.location=(x,y,-1.64-.024*math.sin(j))
        assign(ob,rock)
    sea=s.objects['Sea | foam and shallows']
    me=sea.data
    pts=vdata(sea)
    color=np.empty((len(pts),4),'f')
    me.color_attributes['Paint'].data.foreach_get('color',color.ravel())
    weight=np.zeros(len(pts))
    for x,y,r in spots:
        weight=np.maximum(weight, np.clip(1.62-1.85*np.hypot(pts[:,0]-x,pts[:,1]-y)/r,0,1))
    weight*=np.clip(1.16-color[:,0]*2,0,1)
    attr=me.color_attributes.new(name='Shallow tint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.repeat(weight.astype('f'),4))
    me.color_attributes.active_color=me.color_attributes['Paint']
    nt=sea.active_material.node_tree
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    slot=out.inputs['Surface']
    mask=nt.nodes.new('ShaderNodeVertexColor')
    mask.layer_name='Shallow tint'
    mask.location=(95,-380)
    window=nt.nodes.new('ShaderNodeBsdfTransparent')
    window.inputs[0].default_value=(.42,.76,.78,1)
    window.location=(255,-490)
    blend=nt.nodes.new('ShaderNodeMixShader')
    blend.location=(484,88)
    strength=nt.nodes.new('ShaderNodeMath')
    strength.operation='MULTIPLY'
    strength.inputs[1].default_value=.55
    strength.location=(265,-280)
    nt.links.new(mask.outputs[0],strength.inputs[0])
    nt.links.new(strength.outputs[0],blend.inputs[0])
    nt.links.new(slot.links[0].from_socket,blend.inputs[1])
    nt.links.new(window.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],slot)
    out.location=(720,88)
    # Keep the Shuriken Studio rock ring and water in their original arrangement.
    root=lib.objects['Source | TidePool']
    water=lib.objects['Source | Water']
    wet=water.active_material.copy()
    wet.name='Tide | sheltered green water'
    bs=next(n for n in wet.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.027,.24,.21,1)
    bs.inputs['Roughness'].default_value=.165
    bs.inputs['Alpha'].default_value=.67
    stones=[]
    for j,rgb in enumerate([(.21,.092,.073),(.136,.076,.068),(.142,.108,.104),(.275,.125,.089)]):
        mat=s.objects['Strand | sorted tide stones'].data.materials[1].copy()
        mat.name='Tide | sandstone '+str(j)
        mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB')
        mat.node_tree.links.remove(mix.inputs[1].links[0])
        mix.inputs[1].default_value=(*rgb,1)
        stones.append(mat)
    for x,y,z,ang,rx,ry,rz in [(-4.54,-16.13,-1.015,.14,.093,.057,.158),(5.64,-12.58,-1.13,.52,.073,.049,.128)]:
        matrix=Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Z')@Matrix.Diagonal((rx,ry,rz,1))@Matrix.Translation((0,-6,-1.30))
        for j,src in enumerate(root.children):
            if src.name.endswith('Seaweed'):continue
            ob=linked(src,'pool '+src.name.split(' | ')[-1])
            ob.matrix_world=matrix@src.matrix_world
            assign(ob,wet if src==water else stones[(j*7)%4])
        ob=linked(gravel,'pool bed')
        assign(ob,rock)
        ob.location=(x,y,z-.13)
        ob.scale=(rx*12,ry*12,.32)
        ob.rotation_euler.z=ang
    cam=s.objects['Shingle strand'].copy()
    cam.data=cam.data.copy()
    cam.name='Wrack line'
    s.collection.objects.link(cam)
    cam.location=(2.3,-21.3,6.25)
    cam.rotation_euler=(Vector((.12,-13,-.77))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=32
    s.camera=cam
    print(len(col.objects),'linked shore pieces')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

if __name__=='__main__':
    assert Path(bpy.data.filepath).name=='IronCoveShingle.blend' and not dest.exists()
    load_sources()
    place(bpy.data.scenes['Iron coast'])
