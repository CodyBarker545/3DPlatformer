"""Export a portable static review kit. Run in a background Blender study copy."""
import bpy,json,struct
from pathlib import Path
root=Path(__file__).resolve().parents[2]
source=Path(bpy.data.filepath)
out=root/'SourceAssets/Levels/Village'/('CoastGame' if source.stem=='WestCliffGame' else 'CoastKit')
out.mkdir(exist_ok=True)
scene=bpy.context.scene
visible=[o for o in scene.objects if o.type=='MESH' and not o.hide_render]
material=bpy.data.materials.new('Preview vertex paint')
material.use_nodes=True
bs=material.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.82
material.diffuse_color=(1,1,1,1)
vc=material.node_tree.nodes.new('ShaderNodeVertexColor')
vc.layer_name='Paint'
material.node_tree.links.new(vc.outputs[0],bs.inputs['Base Color'])
seen=set()
for o in visible:
 o.hide_set(False)
 o.hide_viewport=False
 mesh=o.data
 if mesh.as_pointer() in seen:continue
 seen.add(mesh.as_pointer())
 assert 'Paint' in mesh.color_attributes, o.name+' has no display paint'
 for attr in list(mesh.color_attributes):
  if attr.name!='Paint':mesh.color_attributes.remove(attr)
 mesh.color_attributes.active_color=mesh.color_attributes['Paint']
 mesh.color_attributes.render_color_index=0
 mesh.materials.clear()
 mesh.materials.append(material)
 for p in mesh.polygons:p.material_index=0
manifest={'source':source.name,'coordinate_system':'glTF Y up, metres, positions retained','colour':'Paint only, COLOR_0','cameras':{},'objects':[],'categories':{},'exports':{}}
for o in scene.objects:
 if o.type=='CAMERA':manifest['cameras'][o.name]={'matrix_world':[list(r) for r in o.matrix_world],'lens_mm':o.data.lens,'sensor_width_mm':o.data.sensor_width}
def export(name,objects):
 if not objects:return
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0]
 # Applying modifiers makes every flower a unique mesh. These are static mesh
 # instances with separate transforms, so preserve sharing and apply no modifiers.
 bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',use_selection=True,export_apply=False,export_materials='EXPORT',export_all_vertex_colors=True,export_attributes=False)
 data=(out/(name+'.glb')).read_bytes()
 n=struct.unpack_from('<I',data,12)[0]
 doc=json.loads(data[20:20+n])
 for mesh in doc['meshes']:
  for primitive in mesh['primitives']:
   attrs=primitive['attributes']
   assert 'COLOR_0' in attrs and 'COLOR_1' not in attrs,(name,attrs)
 manifest['exports'][name]={'nodes':len(doc['nodes']),'meshes':len(doc['meshes']),'bytes':len(data),'color_0_verified':True}
 manifest['categories'][name]=[o.name for o in objects]
for o in visible:manifest['objects'].append({'name':o.name,'mesh':o.data.name,'vertices':len(o.data.vertices),'triangles':sum(len(p.vertices)-2 for p in o.data.polygons)})
land=[o for o in visible if o.name=='WestCut']
stones=[o for o in visible if any(k in o.name for k in ['outcrops','Scree','ledges','Stone chips'])]
sea=[o for o in visible if o.name.startswith('Sea |')]
plants=[o for o in visible if o not in land+stones+sea]
for name,objects in [('all_visible',visible),('preview_land',land),('preview_stones',stones),('preview_plants',plants),('preview_sea',sea)]:export(name,objects)
for key,label in [('Crowberry','crowberry_raw'),('Wind pruned juniper','juniper_raw')]:
 ob=scene.objects.get(key)
 if ob and ob in visible:export(label,[ob])
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
print('KIT COMPLETE',str(out),manifest['exports'],flush=True)
