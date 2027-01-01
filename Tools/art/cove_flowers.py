"""Place licensed GLB instances in the Iron Cove study. No generated petals or stems."""
from pathlib import Path
import bpy, math, random
import numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
dest=base/'IronCoveFlowers.blend'
sources={'Lupin':'purple-lupine-flowers','Daisy':'white-daisy-flower','Pitcher':'purple-pitcher-plant'}

def load_assets():
    lib=bpy.data.scenes.new('Wildflowers | Mint originals')
    bpy.context.window.scene=lib
    for key,file in sources.items():
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(base/'Wildflowers'/(file+'.glb')))
        ob,=[o for o in bpy.context.selected_objects if o.type=='MESH']
        ob.name='Mint | '+key
        ob.data.name=ob.name
        ob['source']='https://mint.gg/free-3d-models/'+file
        ob['license']='CC0'
        for node in ob.active_material.node_tree.nodes:
            if node.type=='TEX_IMAGE' and not node.image.packed_file:node.image.pack()
        ob.location.x=3*list(sources).index(key)
        print(ob.name,len(ob.data.polygons),tuple(ob.dimensions))
        v=np.array([tuple(i.co) for i in ob.data.vertices])
        for a in np.arange(-1,.91,.25):
            part=v[(v[:,2]>=a)&(v[:,2]<a+.25)]
            if len(part):print(round(a,2),len(part),part[:,:2].min(0).round(2),part[:,:2].max(0).round(2))
    return lib

def finish_material(key,label,hue,sat,value):
    mat=bpy.data.objects['Mint | '+key].active_material.copy()
    mat.name='Wild | '+label
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    raw=bs.inputs['Base Color'].links[0].from_socket
    sep=nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(raw,sep.inputs[0])
    sep.location=(-470,550)
    mask=nt.nodes.new('ShaderNodeMapRange')
    mask.location=(-250,650)
    nt.links.new(sep.outputs[2],mask.inputs[0])
    mask.inputs[1].default_value=.07
    mask.inputs[2].default_value=.39
    adjust=nt.nodes.new('ShaderNodeHueSaturation')
    adjust.location=(-260,340)
    nt.links.new(raw,adjust.inputs['Color'])
    adjust.inputs['Hue'].default_value=hue
    adjust.inputs['Saturation'].default_value=sat
    adjust.inputs['Value'].default_value=value
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.location=(-55,440)
    nt.links.new(mask.outputs[0],mix.inputs[0])
    nt.links.new(raw,mix.inputs[1])
    nt.links.new(adjust.outputs[0],mix.inputs[2])
    if label=='Lavender':
        adjust.inputs['Fac'].default_value=0
        mix.blend_type='MULTIPLY'
        nt.links.remove(mix.inputs[2].links[0])
        mix.inputs[2].default_value=(.58,.32,.96,1)
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    nt.links.new(mix.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.155
    return mat

def plant(s,lane):
    rng=random.Random(432)
    R=rng.uniform
    mats={k:finish_material(*a) for a in [
        ('Lupin','Violet',.49,.82,1.03),('Lupin','Rose',.69,.8,1.16),
        ('Lupin','Lilac',.526,.63,1.24),('Daisy','White',.5,1,1),
        ('Daisy','Lavender',.5,1,1),('Pitcher','Pitcher',.5,1,1)] for k in [a[1]]}
    def put(scene,label,point,h):
        key='Daisy' if label in ['White','Lavender'] else 'Pitcher' if label=='Pitcher' else 'Lupin'
        src=bpy.data.objects['Mint | '+key]
        ob=src.copy()
        ob.name='Bloom | '+label
        scene.collection.objects.link(ob)
        ob.material_slots[0].link='OBJECT'
        ob.material_slots[0].material=mats[label]
        width={'Lupin':.69,'Daisy':.61,'Pitcher':1.08}[key]*R(.89,1.12)
        scale=h/src.dimensions.z
        ob.scale=(scale*width,scale*width,scale)
        ob.rotation_euler=(R(-.115,.115),R(-.14,.14),R(0,math.tau))
        anchor=Vector((0,.13 if key=='Daisy' else 0,-.29 if key=='Pitcher' else -.95))
        ob.location=Vector(point)-ob.rotation_euler.to_matrix()@(anchor*scale*Vector((width,width,1)))-Vector((0,0,.032))
    for o in list(s.objects):
        if o.name.startswith(('Lupin.','Daisy.')):
            x,y,z=o.location
            if o.name.startswith('Lupin'):
                label='Rose' if -6<x<-3.7 and z>10 else 'Lilac' if math.sin(.86*x+y)>.6 else 'Violet'
                put(s,label,o.location,R(.59,1.02))
            else:
                put(s,'White' if math.cos(.61*x+y)<.66 else 'Lavender',o.location,R(.29,.52))
            o.hide_render=o.hide_viewport=True
        if o.name=='Coastal flowers':o.hide_render=o.hide_viewport=True
    bpy.context.window.scene=lane
    bpy.context.view_layer.update()
    ground=lane.objects['Upper lane | 4 m running surface']
    for key in ['Daisy','Buttercup','Lupin']:
        lane.objects[key].hide_render=lane.objects[key].hide_viewport=True
    def axis(y):
        return -.2*y-(2/3-.2)*(max(0,y+1.4)**2-max(0,y-1.4)**2)/5.6
    def slope(y):return math.hypot(1,.2+(2/3-.2)*max(0,min(1,(y+1.4)/2.8)))
    def patch(label,offset,y0,count,spread,lo,hi):
        used=[]
        for _ in range(count*10):
            y=y0+rng.gauss(0,spread)
            x=axis(y)+offset*slope(y)+rng.gauss(0,spread*.61)
            if abs(x-axis(y))/slope(y)<2.19:continue
            if any(math.hypot(x-u,y-v)<lo*.32 for u,v in used):continue
            hit,point,n,_=ground.ray_cast((x,y,4),(0,0,-1))
            if not hit or n.z<.79:continue
            used.append((x,y))
            tone='Lilac' if label=='Violet' and rng.random()<.23 else label
            put(lane,tone,point,R(lo,hi))
            if len(used)==count:break
    for data in [('Violet',-3.48,-3.6,20,.76,.69,1.05),('Rose',-3.05,-.72,11,.46,.61,.95),
                 ('Violet',-3.6,2.1,26,.92,.65,1.04),('Violet',3.6,1.77,22,.71,.72,1.09),
                 ('Rose',3.19,3.3,9,.45,.66,.96),('Violet',4.04,6.3,30,.91,.76,1.11),
                 ('White',-2.45,-2.56,21,.44,.31,.54),('White',2.76,-1.21,26,.52,.34,.58),
                 ('White',2.49,1.98,14,.39,.32,.55),('Lavender',-2.6,1.3,13,.44,.37,.57),
                 ('Lavender',3.04,-4.42,14,.41,.34,.57),('Pitcher',-3.42,-5.68,6,.4,.68,.78)]:
        patch(*data)
    for y in [-8.2,6.5,9]:
        for side in (-1,1):
            patch('Violet',side*3.9,y,13,.92,.65,.99)
            patch('White',side*2.68,y+.65,14,.56,.34,.54)
    cam=lane.camera.copy()
    cam.data=lane.camera.data.copy()
    cam.name='Lupin bank'
    lane.collection.objects.link(cam)
    cam.location=(.74,-3.85,1.07)
    cam.rotation_euler=(Vector((-3.1,-.78,.68))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=56
    lane.camera=cam
    for sc in (s,lane):
        print(sc.name,sum(o.name.startswith('Bloom |') for o in sc.objects))
    refine(s,lane)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

def refine(s,lane):
    rng=random.Random(525)
    for scene in [s,lane]:
        for ob in scene.objects:
            if not ob.name.startswith('Bloom |'):continue
            label=ob.material_slots[0].material.name.split(' | ')[1]
            daisy=label in ('White','Lavender')
            if label=='Pitcher':
                # The library plant has green hoods but lacks the burgundy blooms.
                ob.hide_render=ob.hide_viewport=True
                continue
            anchor=Vector((0,.13 if daisy else 0,-.95))
            root=ob.location+ob.rotation_euler.to_matrix()@(anchor*ob.scale)
            if daisy:
                ob.rotation_euler.x-=rng.uniform(.26,.76)
                ob.scale.z*=1.11
            else:
                ob.scale.x*=1.12
                ob.scale.y*=1.12
                ob.scale.z*=rng.uniform(.96,1.17)
                ob.rotation_euler.y+=rng.uniform(-.11,.18)
            ob.location=root-ob.rotation_euler.to_matrix()@(anchor*ob.scale)
    for label,sat,val in [('Violet',.96,.49),('Lilac',.76,.85),('Rose',.95,.84)]:
        nodes=bpy.data.materials['Wild | '+label].node_tree.nodes
        adjust=next(n for n in nodes if n.type=='HUE_SAT')
        adjust.inputs['Saturation'].default_value=sat
        adjust.inputs['Value'].default_value=val
        next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=.07
    cam=lane.objects['Lupin bank']
    cam.location=(.15,-4.9,1.93)
    cam.rotation_euler=(Vector((-3.22,-1.86,.67))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=48
    check=cam.copy()
    check.data=cam.data.copy()
    lane.collection.objects.link(check)
    check.name='Pitcher inspection'
    check.location=(-1.45,-7.03,1.19)
    check.rotation_euler=(Vector((-2.34,-5.71,.45))-check.location).to_track_quat('-Z','Y').to_euler()

if __name__=='__main__':
    assert Path(bpy.data.filepath).name=='IronCoveMeadow.blend' and not bpy.data.is_dirty and not dest.exists()
    load_assets()
    plant(bpy.data.scenes['Iron coast'],bpy.data.scenes['Meadow lane'])
