"""Isolated Blender review file. No game export or changes to the master."""
from pathlib import Path
import bpy
from mathutils import Vector
base=Path(__file__).resolve().parents[2]
source=base/'SourceAssets/Levels/Village'
with bpy.data.libraries.load(str(source/'VillageBluff.blend')) as (src,dst):
    dst.objects=['WestCut']
obj=dst.objects[0]
scene=bpy.context.scene
for item in list(scene.objects):
    for collection in list(item.users_collection): collection.objects.unlink(item)
scene.collection.objects.link(obj)
obj.location=(0,0,0)
obj.rotation_euler=(0,0,0)
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.cycles.max_bounces=2
scene.render.resolution_x=1280
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.43,.56,.72,1)
bg.inputs[1].default_value=.41
def aim(o,pt):
    o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Cliff study',bpy.data.cameras.new('Cliff portrait'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.lens=39
cam.location=(-10,-46,15)
aim(cam,(0,0,10.5))
for name,pos,energy,color,size in [('Sun',(-26,-12,34),21900,(1,.86,.69),10),('Sky',(23,1,26),13200,(.66,.8,1),14)]:
    light=bpy.data.lights.new(name,'AREA')
    light.energy=energy
    light.color=color
    light.shape='DISK'
    light.size=size
    o=bpy.data.objects.new(name,light)
    scene.collection.objects.link(o)
    o.location=pos
    aim(o,(0,0,9))
def mat(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.87
    return m,bs
clay,bs=mat('01 | Warm stone clay')
bs.inputs['Base Color'].default_value=(.52,.48,.41,1)
clay.use_fake_user=True
obj.data.materials.clear()
obj.data.materials.append(clay)
def render(name):
    scene.render.filepath=str(base/'Docs/Images'/('bluff-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
# A flat datum makes the submerged portions of the cut unambiguous.
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-1.5))
water=bpy.context.object
water.name='Sea level | reference only'
sea,surf=mat('Waterline')
surf.inputs['Base Color'].default_value=(.066,.164,.203,1)
surf.inputs['Roughness'].default_value=.35
water.data.materials.append(sea)
water.select_set(False)
water.hide_select=True
render('clay')
rock,bs=mat('02 | Iron and turf')
nodes=rock.node_tree.nodes
link=rock.node_tree.links.new
def node(t,x,y):
    a=nodes.new(t)
    a.location=(x,y)
    return a
v=node('ShaderNodeVertexColor',-1380,220)
v.layer_name=obj.data.color_attributes[0].name
sep=node('ShaderNodeSeparateColor',-1150,220)
link(v.outputs[0],sep.inputs[0])
coords=node('ShaderNodeTexCoord',-1380,-220)
noise=node('ShaderNodeTexNoise',-1150,-150)
noise.inputs['Scale'].default_value=1.15
noise.inputs['Detail'].default_value=6
noise.inputs['Roughness'].default_value=.66
link(coords.outputs['Object'],noise.inputs[0])
def mix(x,y,a,b,t,op='MIX'):
    m=node('ShaderNodeMixRGB',x,y)
    m.blend_type=op
    for i,arg in enumerate((t,a,b)):
        if isinstance(arg,(tuple,float)):m.inputs[i].default_value=arg
        else:link(arg,m.inputs[i])
    return m.outputs[0]
tone=mix(-890,230,sep.outputs[1],noise.outputs[0],.6)
ramp=node('ShaderNodeValToRGB',-660,240)
ramp.color_ramp.elements[0].position=.26
ramp.color_ramp.elements[0].color=(.085,.035,.052,1)
ramp.color_ramp.elements[1].position=.74
ramp.color_ramp.elements[1].color=(.525,.29,.195,1)
link(tone,ramp.inputs[0])
turf=mix(-640,-80,(.036,.064,.02,1),(.28,.35,.063,1),noise.outputs[0])
coat=mix(-360,220,ramp.outputs[0],turf,sep.outputs[2])
link(mix(-130,250,coat,sep.outputs[0],.65,'MULTIPLY'),bs.inputs[0])
tex=node('ShaderNodeTexImage',-860,-500)
tex.image=bpy.data.images.load(str(base/'Game/Assets/Props/OpenHall/WestMineral.png'))
tex.image.colorspace_settings.name='Non-Color'
tex.image.pack()
tex.projection='BOX'
tex.projection_blend=.24
mapping=node('ShaderNodeVectorMath',-1090,-490)
mapping.operation='SCALE'
mapping.inputs['Scale'].default_value=.26
link(coords.outputs['Object'],mapping.inputs[0])
link(mapping.outputs[0],tex.inputs[0])
bump=node('ShaderNodeBump',-280,-200)
bump.inputs['Strength'].default_value=.56
bump.inputs['Distance'].default_value=.075
link(mix(-540,-370,tex.outputs[1],noise.outputs[0],.35,'MULTIPLY'),bump.inputs['Height'])
link(bump.outputs[0],bs.inputs['Normal'])
obj.data.materials[0]=rock
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=8
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
bpy.ops.wm.save_as_mainfile(filepath=str(source/'WestCliffReview.blend'),compress=True)
render('iron')
