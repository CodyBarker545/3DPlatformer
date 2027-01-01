"""Approximate the actual VillageAir and Sun in the west cliff's local frame."""
import math
import bpy
from mathutils import Vector

def linear(rgb):
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb)

def apply(scene):
    # The master WestCut has Z rotation +90 degrees in Blender.
    local_sun = Vector((-.41830227,-.78671205,.4539905))
    for ob in list(scene.objects):
        if ob.type == 'LIGHT':
            ob.hide_render = True
    light = bpy.data.lights.new('Village directional sun','SUN')
    light.energy = 1.95
    light.color = linear((1,.87,.68))
    light.angle = math.radians(1.2)
    sun = bpy.data.objects.new(light.name, light)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (-local_sun).to_track_quat('-Z','Y').to_euler()
    # Ambient is a blend of the blue VillageAir tint and painted sky gradient.
    world = scene.world.copy()
    world.name = 'VillageAir approximation'
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    path = nt.nodes.new('ShaderNodeLightPath')
    camera = nt.nodes.new('ShaderNodeBackground')
    ambient = nt.nodes.new('ShaderNodeBackground')
    coords = nt.nodes.new('ShaderNodeTexCoord')
    xyz = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for i,(height,color) in enumerate(((0,(.71,.8,.87)),(.28,(.33,.54,.77)),(.95,(.15,.34,.62)))):
        el=ramp.color_ramp.elements[0] if i==0 else ramp.color_ramp.elements.new(height)
        el.color=(*linear(color),1)
        el.position=height
    nt.links.new(coords.outputs['Normal'],xyz.inputs[0])
    nt.links.new(xyz.outputs['Z'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],camera.inputs[0])
    ambient.inputs[0].default_value=(*linear((.5,.57,.86)),1)
    ambient.inputs[1].default_value=.72
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
    nt.links.new(ambient.outputs[0],mix.inputs[1])
    nt.links.new(camera.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs['Surface'])
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    return sun
