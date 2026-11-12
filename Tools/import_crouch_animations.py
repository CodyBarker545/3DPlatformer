import bpy, json, struct, hashlib, math
from pathlib import Path
from mathutils import Matrix, Vector
ROOT=Path('D:/SoftwareEng/Platformer')
TARGET=ROOT/'Game/Assets/Characters/DreamAnt/DreamAnt.glb'
BACKUP=ROOT/'Temp/DreamAnt_before_crouch.glb'
if not BACKUP.exists(): BACKUP.write_bytes(TARGET.read_bytes())

def read_glb(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];doc=json.loads(b[20:20+n]);offset=20+n
 size=struct.unpack_from('<I',b,offset)[0]
 return doc,b[offset+8:offset+8+size]

def merge_animations(original, clip_paths):
 doc,buffer=read_glb(original);buffer=bytearray(buffer)
 existing={a['name'] for a in doc['animations']}
 for path in clip_paths:
  src,data=read_glb(path)
  mapping={i:next(j for j,node in enumerate(doc['nodes']) if node.get('name')==n.get('name')) for i,n in enumerate(src['nodes']) if any(c['target']['node']==i for a in src['animations'] for c in a['channels'])}
  for a in src['animations']:
   assert a['name'] not in existing,a['name']
   accessors={}
   for sampler in a['samplers']:
    for key in ['input','output']:
     index=sampler[key]
     if index not in accessors:
      acc=dict(src['accessors'][index]);view=dict(src['bufferViews'][acc['bufferView']]);old_offset=view.get('byteOffset',0)
      while len(buffer)%4:buffer.append(0)
      view['byteOffset']=len(buffer);view['buffer']=0
      buffer.extend(data[old_offset:old_offset+view['byteLength']])
      acc['bufferView']=len(doc['bufferViews']);doc['bufferViews'].append(view)
      accessors[index]=len(doc['accessors']);doc['accessors'].append(acc)
     sampler[key]=accessors[index]
   for c in a['channels']:c['target']['node']=mapping[c['target']['node']]
   doc['animations'].append(a);existing.add(a['name'])
 doc['buffers'][0]['byteLength']=len(buffer)
 while len(buffer)%4:buffer.append(0)
 js=json.dumps(doc,separators=(',',':')).encode()
 while len(js)%4:js+=b' '
 result=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(buffer))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buffer),0x004E4942)+buffer
 TARGET.write_bytes(result)
 old,_=read_glb(original);new,_=read_glb(TARGET)
 for key in ['nodes','meshes','skins','materials','textures','images']:
  assert old.get(key)==new.get(key),key
 assert old['animations']==new['animations'][:len(old['animations'])]
 print('PRESERVED existing nodes meshes skins materials textures images and all six animations')

clips=[];report=[]
for filename,name in [('Crouching Idle.fbx','CrouchIdle'),('Crouched To Standing.fbx','CrouchToStand')]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(BACKUP))
 target=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 target_objects=list(bpy.context.scene.objects)
 meshes=[o for o in target_objects if o.type=='MESH' and o.find_armature()==target]
 target.animation_data_clear()
 for pb in target.pose.bones:pb.matrix_basis=Matrix.Identity(4);pb.rotation_mode='QUATERNION'
 bpy.context.view_layer.update()
 rest_ground=min((o.matrix_world@v.co).z for o in meshes for v in o.data.vertices)
 target_rest={b.name:(target.matrix_world@b.matrix_local).to_quaternion() for b in target.data.bones}
 target_hips=target.matrix_world@target.data.bones['mixamorig:Hips'].head_local
 bpy.ops.import_scene.fbx(filepath=str(ROOT/'SourceAssets/Characters/Ant_Animations_maxio'/filename))
 imported=[o for o in bpy.context.scene.objects if o not in target_objects]
 source=next(o for o in imported if o.type=='ARMATURE')
 action=source.animation_data.action;first,last=map(int,action.frame_range)
 if name=='CrouchToStand':
  # Keep the actual rise; remove initial crouch hold and the standing settle
  # that would become a noticeable standing delay during reverse playback.
  first,last=first+3,min(last,first+11)
 source_rest={b.name:(source.matrix_world@b.matrix_local).to_quaternion() for b in source.data.bones}
 source_hips=source.matrix_world@source.data.bones['mixamorig:Hips'].head_local
 ratio=target_hips.z/source_hips.z
 samples=[]
 for frame in range(first,last+1):
  bpy.context.scene.frame_set(frame)
  samples.append({pb.name:(source.matrix_world@pb.matrix).to_quaternion() for pb in source.pose.bones})
 for o in imported:bpy.data.objects.remove(o,do_unlink=True)
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 bpy.context.scene.render.fps=30;bpy.context.scene.render.fps_base=1
 baked=bpy.data.actions.new(name);target.animation_data_create();target.animation_data.action=baked
 rig_inverse=target.matrix_world.to_quaternion().inverted()
 # All matching rotations are transferred in world/rest space; differing rest axes
 # and proportions do not require modifying the target skeleton or skinning.
 for frame,sample in enumerate(samples,1):
  bpy.context.scene.frame_set(frame)
  for pb in target.pose.bones:
   pb.matrix_basis=Matrix.Identity(4)
  bpy.context.view_layer.update()
  for pb in target.pose.bones:
   if pb.name not in sample:continue
   world_q=sample[pb.name] @ source_rest[pb.name].inverted() @ target_rest[pb.name]
   # Rest-delta rotation alone leaves target A-pose arms sticking sideways
   # when the source was bound in a T-pose. Match the source's actual limb
   # direction, retaining the transferred roll around that direction.
   actual_axis=world_q @ Vector((0,1,0))
   desired_axis=sample[pb.name] @ Vector((0,1,0))
   world_q=actual_axis.rotation_difference(desired_axis) @ world_q
   q=rig_inverse @ world_q
   head=pb.bone.head_local.copy() if not pb.parent else pb.parent.matrix @ (pb.parent.bone.matrix_local.inverted() @ pb.bone.head_local)
   m=q.to_matrix().to_4x4();m.translation=head;pb.matrix=m
   bpy.context.view_layer.update()
  # Anchor feet to the original model ground; only visual hip height changes.
  deps=bpy.context.evaluated_depsgraph_get();low=1e9
  for obj in meshes:
   evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
   low=min(low,min((obj.matrix_world@v.co).z for v in mesh.vertices));evaluated.to_mesh_clear()
  hips=target.pose.bones['mixamorig:Hips'];m=hips.matrix.copy();m.translation.z+=(rest_ground-low)/target.matrix_world.to_scale().z;hips.matrix=m
  bpy.context.view_layer.update()
  for pb in target.pose.bones:
   for prop in ['location','rotation_quaternion','scale']:pb.keyframe_insert(data_path=prop,frame=frame,group=pb.name)
 baked.use_frame_range=True;baked.frame_start=1;baked.frame_end=len(samples)
 for layer in baked.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for key in fc.keyframe_points:key.interpolation='LINEAR'
 bpy.context.scene.frame_start=1;bpy.context.scene.frame_end=len(samples);bpy.context.scene.frame_set(1)
 bpy.ops.object.select_all(action='DESELECT')
 for o in target_objects:o.select_set(True)
 bpy.context.view_layer.objects.active=target
 output=ROOT/'Temp'/f'{name}.glb'
 bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_materials='NONE',export_cameras=False,export_lights=False)
 clips.append(output);report.append({'source':filename,'clip':name,'source_frame_range':[first,last],'frames':len(samples),'duration':(len(samples)-1)/30,'target_bones':len(target.pose.bones),'source_bones':len(source_rest),'ground_height':rest_ground})
 print('CLIP_DONE',report[-1],flush=True)
merge_animations(BACKUP,clips)
(ROOT/'Temp/crouch_import_report.json').write_text(json.dumps(report,indent=2))
print('CROUCH IMPORT COMPLETE',flush=True)
