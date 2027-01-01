"""Blender shoreline finish on existing linked assets."""
import bpy,math
import numpy as np
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[2]/'SourceAssets/Levels/Village'
dest=base/'IronCoveMinerals.blend'

def mineral():
    group=bpy.data.node_groups.new('Shingle | iron, slate and quartz','ShaderNodeTree')
    for name,kind in [('Stone','Color'),('Relief','Vector'),('Roughness','Float')]:
        for io in ('INPUT','OUTPUT'):
            group.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+kind)
    def node(ty,x,y,title=''):
        n=group.nodes.new(ty)
        n.location=(x,y)
        n.label=title
        return n
    def wire(a,b):
        if isinstance(a,bpy.types.NodeSocket):group.links.new(a,b)
        else:b.default_value=a
    def op(kind,a,b,x,y):
        n=node('ShaderNodeMath',x,y)
        n.operation=kind
        wire(a,n.inputs[0]);wire(b,n.inputs[1])
        return n.outputs[0]
    def band(a,lo,hi,b,c,x,y,title):
        n=node('ShaderNodeMapRange',x,y,title)
        for inp,val in zip(n.inputs,[a,lo,hi,b,c]):wire(val,inp)
        return n.outputs[0]
    def noise(pos,sc,detail,w,x,y,title):
        n=node('ShaderNodeTexNoise',x,y,title)
        n.noise_dimensions='4D'
        for k,t in [('Vector',pos),('W',w),('Scale',sc),('Detail',detail),('Roughness',.61),('Distortion',.23)]:wire(t,n.inputs[k])
        return n.outputs[0]
    def mix(a,b,t,x,y,title,mode='MIX'):
        n=node('ShaderNodeMixRGB',x,y,title);n.blend_type=mode
        for i,v in enumerate([t,a,b]):wire(v,n.inputs[i])
        return n.outputs[0]
    inp=node('NodeGroupInput',-125,1200)
    out=node('NodeGroupOutput',1870,690)
    geo=node('ShaderNodeNewGeometry',-1940,330)
    pos=geo.outputs['Position']
    ident=op('MULTIPLY',geo.outputs['Random Per Island'],29.6,-1720,20)
    veins=node('ShaderNodeVectorMath',-1470,820)
    veins.operation='MULTIPLY'
    wire(pos,veins.inputs[0]);wire((.84,.81,1.94),veins.inputs[1])
    vein=noise(veins.outputs[0],2.9,2.3,ident,-1230,860,'Fracture course')
    coarse=noise(pos,5.5,3.8,ident,-1230,406,'Mineral islands')
    grain=noise(pos,43,3.1,ident,-1230,-47,'Grain and mica')
    pits=noise(pos,95,1.6,ident,-1230,-500,'Fine pits')
    flecks=band(grain,.31,.66,.49,1.4,-810,133,'Granite grain')
    flecked=mix(inp.outputs[0],flecks,.81,80,1000,'Mineral flecks','MULTIPLY')
    dark=band(coarse,.355,.60,.60,1.21,-818,471,'Broad patches')
    marble=mix(flecked,dark,.94,280,1000,'Clouded stone','MULTIPLY')
    iron=band(coarse,.5,.635,0,.74,-538,580,'Iron oxide')
    stained=mix(marble,(1.39,.83,.57,1),iron,485,1000,'Ochre wash','MULTIPLY')
    distance=op('ABSOLUTE',op('SUBTRACT',vein,.51,-958,925),0,-766,925)
    seam=band(distance,.006,.035,1,0,-548,932,'Quartz ribbon')
    exposure=band(geo.outputs['Random Per Island'],.55,.79,.035,.68,-521,235,'Selected seams')
    exposed=op('MULTIPLY',seam,exposure,-278,771)
    light=mix(stained,(.73,.64,.49,1),exposed,725,968,'Worn quartz')
    recess=band(pits,.225,.396,.86,0,-784,-481,'Porosity')
    final=mix(light,(.29,.23,.245,1),recess,951,968,'Dark pits','MULTIPLY')
    wire(final,out.inputs[0])
    bump=node('ShaderNodeBump',1345,437,'Grain relief')
    bump.inputs['Strength'].default_value=.49
    bump.inputs['Distance'].default_value=.012
    wire(op('SUBTRACT',op('ADD',grain,op('MULTIPLY',exposed,.28,476,334),677,273),op('MULTIPLY',recess,.47,646,-30),961,243),bump.inputs['Height'])
    wire(inp.outputs[1],bump.inputs['Normal'])
    wire(bump.outputs[0],out.inputs[1])
    change=band(grain,.28,.7,-.094,.085,781,-325,'Patchy polish')
    wire(op('ADD',inp.outputs[2],change,1329,-258),out.inputs[2])
    return group

def attach(mat,group):
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    g=nt.nodes.new('ShaderNodeGroup')
    g.node_tree=group;g.location=(136,490)
    bs.location=(442,495)
    for n in nt.nodes:
        if n.type=='OUTPUT_MATERIAL':n.location=(861,490)
    for j,k in enumerate(['Base Color','Normal','Roughness']):
        inp=bs.inputs[k]
        if inp.links:nt.links.new(inp.links[0].from_socket,g.inputs[j])
        else:g.inputs[j].default_value=inp.default_value
        nt.links.new(g.outputs[j],inp)

def finish(s):
    assert not dest.exists() and Path(bpy.data.filepath).name=='IronCoveTide.blend'
    lib=bpy.data.scenes['Shore | reference assets']
    bpy.context.window.scene=lib
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(base/'ShoreKit/fallen-wooden-log.glb'))
    log,=bpy.context.selected_objects
    log.name='Source | fallen-wooden-log'
    log['shore_source']='fallen-wooden-log'
    for n in log.active_material.node_tree.nodes:
        if n.type=='TEX_IMAGE' and not n.image.packed_file:n.image.pack()
    bpy.context.window.scene=s
    col=bpy.data.collections['Tide | prebuilt shoreline']
    group=mineral()
    mats=set(sl.material for sl in s.objects['Strand | sorted tide stones'].material_slots)
    for ob in list(col.objects):
        if ob.name.startswith(('Tide | pool Pool','Tide | shallows','Tide | pool bed')):
            mats.add(ob.active_material)
        if ob.name.startswith('Tide | pool Pool'):
            ob.scale.z*=.48
            ob.scale.x*=1.12
            ob.scale.y*=1.09
            ob.location.z+=.066
        if ob.name.startswith('Tide | shallows'):
            ob.location.z-=.093
            ob.scale.z*=1.08
            copy=ob.copy()
            col.objects.link(copy)
            copy.location+=Vector((.21,-.14,-.137))
            copy.rotation_euler.z+=1.27
            copy.scale.x*=1.31
            copy.scale.y*=1.35
        if ob.name.startswith('Tide | driftwood'):
            ob.hide_render=ob.hide_viewport=True
        if ob.name.startswith('Tide | rockweed'):
            ob.scale.x*=1.46
            ob.scale.y*=1.46
    for mat in mats:
        attach(mat,group)
    sea=s.objects['Sea | foam and shallows']
    sea.visible_shadow=False
    nt=sea.active_material.node_tree
    transparent=next(n for n in nt.nodes if n.type=='BSDF_TRANSPARENT')
    transparent.inputs[0].default_value=(.32,.64,.69,1)
    source=next(n for n in nt.nodes if n.type=='MIX_SHADER')
    source.inputs[0].links[0].from_node.inputs[1].default_value=.36
    # Match the centre of the lower bark to the existing shingle.
    ob=log.copy()
    col.objects.link(ob)
    ob.name='Tide | salt worn log'
    ob.scale=(1.24,.63,.54)
    ob.rotation_euler=(.16,.025,.22)
    ob.location=(-1.23,-10.94,0)
    sky=[s.objects[n] for n in ('Cove | shingle bank','Strand | sorted tide stones','Coastal ledges')]
    bpy.context.view_layer.update()
    gaps=[]
    for v in list(ob.data.vertices)[::9]:
        x,y,z=ob.matrix_world@v.co
        gaps.append(max((p.z for a in sky for hit,p,n,i in [a.ray_cast((x,y,3),(0,0,-1))] if hit),default=-2)-z)
    ob.location.z=float(np.percentile(gaps,92))
    print('Log',ob.location[:],'materials',len(mats))
    cam=s.camera.copy();cam.data=s.camera.data.copy();cam.name='Beach minerals'
    cam.location=(1.9,-15.25,.095)
    cam.rotation_euler=(Vector((.62,-13.15,-1.13))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=48
    s.collection.objects.link(cam)
    polish(s)
    s.camera=s.objects['Low tide | along the wash']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
def polish(s):
    group=bpy.data.node_groups['Shingle | iron, slate and quartz']
    for node in group.nodes:
        if node.label=='Quartz ribbon':
            node.inputs[1].default_value=.002
            node.inputs[2].default_value=.020
        if node.label=='Selected seams':
            node.inputs[1].default_value=.62
            node.inputs[4].default_value=.39
        if node.label=='Worn quartz':
            node.inputs[2].default_value=(.59,.51,.415,1)
    log=s.objects['Tide | salt worn log']
    log.hide_viewport=log.hide_render=True
    ob=s.objects['Tide | driftwood']
    ob.hide_viewport=ob.hide_render=False
    ob.rotation_euler=(.19,.086,.27)
    ob.scale=(1.47,.41,.37)
    ob.location=(-1.2,-10.83,-.4)
    m=ob.active_material
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    coord=nt.nodes.new('ShaderNodeTexCoord')
    scale=nt.nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.88,12,13)
    nt.links.new(coord.outputs['Object'],scale.inputs[0])
    noise=nt.nodes.new('ShaderNodeTexNoise')
    nt.links.new(scale.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value=3.8
    noise.inputs['Distortion'].default_value=.42
    col=nt.nodes.new('ShaderNodeValToRGB')
    for e,t,c in zip(col.color_ramp.elements,[.33,.67],[(.078,.036,.019,1),(.49,.355,.216,1)]):
        e.position=t;e.color=c
    nt.links.new(noise.outputs[0],col.inputs[0])
    nt.links.new(col.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.024
    bump.inputs['Strength'].default_value=.48
    nt.links.new(noise.outputs[0],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    for i,n in enumerate([coord,scale,noise,col,bump]):n.location=(-1320+222*i,840)
    bs.inputs['Roughness'].default_value=.78
    for name in ['Tide | olive bladderwrack','Tide | amber wrack']:
        mix=next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=='MIX_RGB')
        mix.inputs[2].default_value=(.47,.95,.24,1) if 'olive' in name else (.96,.68,.21,1)
    wet=s.objects['Tide | pool Water'].active_material
    nt=wet.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.39
    bs.inputs['Base Color'].default_value=(.015,.156,.158,1)
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.location=(-720,-315)
    noise.inputs['Scale'].default_value=11
    bump=nt.nodes.new('ShaderNodeBump')
    bump.location=(-390,-310)
    bump.inputs['Distance'].default_value=.035
    bump.inputs['Strength'].default_value=.38
    nt.links.new(noise.outputs[0],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    for ob in bpy.data.collections['Tide | prebuilt shoreline'].objects:
        if ob.name.startswith('Tide | shallows'):
            top=max((ob.matrix_world@Vector(c)).z for c in ob.bound_box)
            ob.location.z+=min(.05,-1.56-top)
        if ob.name.startswith('Tide | pool bed'):
            ob.location.z+=.05
    nt=s.objects['Sea | foam and shallows'].active_material.node_tree
    next(n for n in nt.nodes if n.type=='MIX_SHADER').inputs[0].links[0].from_node.inputs[1].default_value=.49

if __name__=='__main__':
    finish(bpy.data.scenes['Iron coast'])
