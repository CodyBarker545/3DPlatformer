"""Save the integrated lighting and shrub study and render the shared cameras."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
src=Path(bpy.data.filepath)
assert src.name=='WestCliffBlooms.blend'
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import west_game_light
import west_clean_shrubs
s=bpy.context.scene
shrubs=west_clean_shrubs.install(s)
assert len(shrubs)==47 and len({o.data.name for o in shrubs})==2
west_game_light.apply(s)
s.view_settings.exposure=1.18
# Retain the mineral relief on the ground and the two-sided petal fill.
preview=bpy.data.materials.new('Game preview | static vertex paint')
preview.use_nodes=True
nt=preview.node_tree
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
v=nt.nodes.new('ShaderNodeVertexColor')
v.layer_name='Paint'
v.location=(-300,290)
nt.links.new(v.outputs[0],bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value=.82
used=set()
for o in s.objects:
    if o.type!='MESH' or o.hide_render or o.data in used: continue
    me=o.data
    assert 'Paint' in me.color_attributes,o.name
    me.color_attributes.active_color=me.color_attributes['Paint']
    if o.name.startswith(('Lupin','Daisy')):
        if me.has_custom_normals:
            bpy.context.view_layer.objects.active=o
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    elif o.name not in ('WestCut','Bank | outcrops','Coastal ledges','Scree and flakes','Stone chips | slope pockets','Sea | foam and shallows'):
        me.materials.clear()
        me.materials.append(preview)
    used.add(me)
print('CHECK',len(used),'unique meshes and',len(shrubs),'shrubs',flush=True)
overview=s.camera
detail=s.objects['Stone to turf']
close=overview.copy()
close.data=overview.data.copy()
close.name='Crowberry inspection'
s.collection.objects.link(close)
target=min(shrubs,key=lambda ob:(ob.location-Vector((-6,4,19))).length)
close.location=target.location+Vector((-1.3,-4.7,1.65))
close.rotation_euler=(target.location+Vector((0,0,.32))-close.location).to_track_quat('-Z','Y').to_euler()
close.data.lens=43
s.render.filepath='//WestCliffGame.png'
s.cycles.samples=6
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(src.with_name('WestCliffGame.blend')),compress=True)
for cam,key in [(overview,'west-game-blender'),(detail,'west-game-ledge'),(close,'west-game-shrub')]:
    s.camera=cam
    s.render.filepath=str(here.parents[1]/'Docs/Images'/(key+'.png'))
    bpy.ops.render.render(write_still=True)
