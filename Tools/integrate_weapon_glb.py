"""Merge the Blender-exported weapon/poses without replacing any game animation data."""
import copy, hashlib, json, struct
from pathlib import Path
from inspect_glb import read_glb

ROOT=Path(__file__).resolve().parents[1]
original=ROOT/'Temp/DreamAnt_before_weapon_integration.glb'
source=ROOT/'Temp/DreamAnt_Weapon_Blender_Export.glb'
target=ROOT/'Game/Assets/Characters/DreamAnt/DreamAnt.glb'
doc,oldbin=read_glb(original);src,srcbin=read_glb(source)
old=copy.deepcopy(doc);buffer=bytearray(oldbin)
byname={n['name']:i for i,n in enumerate(doc['nodes'])}
source_names={n['name']:i for i,n in enumerate(src['nodes'])}
mapping={i:byname[n['name']] for i,n in enumerate(src['nodes']) if n.get('name') in byname}
weapon_names=['DreamPulse_HandAttachment','WeaponRoot','Weapon_Body','Weapon_Glass','Weapon_Muzzle','Weapon_Grip']
# Skeleton rest transforms must agree before animation channels can be shared safely.
max_error=0.
for i,n in enumerate(src['nodes']):
    if n.get('name','').startswith('mixamorig:') or n.get('name')=='headfront':
        dst=doc['nodes'][mapping[i]]
        for key,default in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]:
            a=n.get(key,default);b=dst.get(key,default)
            if key=='rotation' and sum(x*y for x,y in zip(a,b))<0:a=[-x for x in a]
            error=max(abs(x-y) for x,y in zip(a,b));max_error=max(max_error,error)
            assert error<1e-5,(n['name'],key,a,b)

views={};accessors={}
def view(index):
    if index not in views:
        v=copy.deepcopy(src['bufferViews'][index]);offset=v.get('byteOffset',0)
        while len(buffer)%4:buffer.append(0)
        v['byteOffset']=len(buffer);v['buffer']=0
        buffer.extend(srcbin[offset:offset+v['byteLength']])
        views[index]=len(doc.setdefault('bufferViews',[]));doc['bufferViews'].append(v)
    return views[index]
def accessor(index):
    if index not in accessors:
        a=copy.deepcopy(src['accessors'][index]);assert 'sparse' not in a
        a['bufferView']=view(a['bufferView'])
        accessors[index]=len(doc.setdefault('accessors',[]));doc['accessors'].append(a)
    return accessors[index]

image_offset=len(doc.get('images',[]));sampler_offset=len(doc.get('samplers',[]));texture_offset=len(doc.get('textures',[]));material_offset=len(doc.get('materials',[]))
for item in src.get('images',[]):
    item=copy.deepcopy(item)
    if 'bufferView' in item:item['bufferView']=view(item['bufferView'])
    doc.setdefault('images',[]).append(item)
doc.setdefault('samplers',[]).extend(copy.deepcopy(src.get('samplers',[])))
for item in src.get('textures',[]):
    item=copy.deepcopy(item)
    if 'source' in item:item['source']+=image_offset
    if 'sampler' in item:item['sampler']+=sampler_offset
    doc.setdefault('textures',[]).append(item)
def material_textures(obj):
    if isinstance(obj,dict):
        for key,value in obj.items():
            if key.endswith('Texture') and isinstance(value,dict) and 'index' in value:value['index']+=texture_offset
            else:material_textures(value)
    elif isinstance(obj,list):
        for v in obj:material_textures(v)
for item in src.get('materials',[]):
    item=copy.deepcopy(item);material_textures(item);doc.setdefault('materials',[]).append(item)

meshes={}
for name in weapon_names:
    index=source_names[name];assert name not in byname
    mapping[index]=len(doc['nodes']);doc['nodes'].append({})
for name in weapon_names:
    index=source_names[name];node=copy.deepcopy(src['nodes'][index]);assert 'skin' not in node
    if name in ['Weapon_Muzzle','Weapon_Grip']:
        # Blender exports local axes through its Z-up -> glTF Y-up conversion.
        # Restore a conventional Godot socket: -Z forward along the barrel (-X
        # in weapon mesh space), +Y up. This does not change either mesh.
        node['rotation']=[0,2**-0.5,0,2**-0.5]
    if 'children' in node:node['children']=[mapping[c] for c in node['children']]
    if 'mesh' in node:
        mi=node['mesh']
        if mi not in meshes:
            mesh=copy.deepcopy(src['meshes'][mi])
            for p in mesh['primitives']:
                p['attributes']={k:accessor(v) for k,v in p['attributes'].items()}
                if 'indices' in p:p['indices']=accessor(p['indices'])
                if 'material' in p:p['material']+=material_offset
                assert 'targets' not in p
            meshes[mi]=len(doc['meshes']);doc['meshes'].append(mesh)
        node['mesh']=meshes[mi]
    doc['nodes'][mapping[index]]=node
hand=byname['mixamorig:RightHand'];attachment=mapping[source_names['DreamPulse_HandAttachment']]
doc['nodes'][hand].setdefault('children',[]).append(attachment)

for name in ['Weapon_Hold_Pose','Weapon_Fire']:
    assert not any(a['name']==name for a in doc['animations'])
    anim=copy.deepcopy(next(a for a in src['animations'] if a['name']==name))
    # Only skeleton tracks are needed; the weapon's corrected transform is static.
    anim['channels']=[c for c in anim['channels'] if src['nodes'][c['target']['node']].get('name','').startswith('mixamorig:') or src['nodes'][c['target']['node']].get('name')=='headfront']
    for sampler in anim['samplers']:
        for key in ['input','output']:sampler[key]=accessor(sampler[key])
    for c in anim['channels']:c['target']['node']=mapping[c['target']['node']]
    doc['animations'].append(anim)

doc['buffers'][0]['byteLength']=len(buffer)
while len(buffer)%4:buffer.append(0)
js=json.dumps(doc,separators=(',',':')).encode()
while len(js)%4:js+=b' '
raw=struct.pack('<III',0x46546C67,2,28+len(js)+len(buffer))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buffer),0x004E4942)+buffer
target.write_bytes(raw)
new,newbin=read_glb(target)
assert newbin[:len(oldbin)]==oldbin
assert new['animations'][:len(old['animations'])]==old['animations']
assert new['meshes'][:len(old['meshes'])]==old['meshes']
for key in ['skins','materials','textures','images','samplers']:
    assert new.get(key,[])[:len(old.get(key,[]))]==old.get(key,[]),key
for i,node in enumerate(old['nodes']):
    expected=copy.deepcopy(node)
    if i==hand:expected['children'].append(attachment)
    assert new['nodes'][i]==expected
report={'original_binary_prefix_unchanged':True,'all_8_existing_animations_exactly_preserved':True,'existing_meshes_skins_materials_unchanged':True,'existing_nodes_unchanged_except_hand_child_attachment':True,'max_skeleton_rest_transform_error':max_error,'new_nodes':weapon_names,'new_animations':['Weapon_Hold_Pose','Weapon_Fire'],'godot_socket_forward_axis':'-Z','godot_socket_up_axis':'+Y','original_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(raw).hexdigest()}
(ROOT/'Temp/weapon_glb_integration_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
