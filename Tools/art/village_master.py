"""Run in Blender via MCP after survey_village.gd. Write a fresh reference without touching an open scene."""
from pathlib import Path
import bpy, json
from mathutils import Vector
root = Path(__file__).resolve().parents[2]
survey = json.loads((root/'Temp/village_survey.json').read_text())
master = root/'SourceAssets/Levels/Village/VillageMaster.blend'
master.parent.mkdir(parents=True, exist_ok=True)
if master.exists():
    raise FileExistsError("Keep the artist's master. Refresh references in a new file.")
scene = bpy.data.scenes.new('Village | west cut')
scene['source_sha256'] = survey['source']
scene.unit_settings.system = 'METRIC'
def collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c
ref, land, cliffs, town, planting, distance, out = [collection(n,scene.collection) for n in
    ('00_Reference','10_Land','20_Cliffs','30_Settlement','40_Planting','50_Background','90_Export')]
ref.hide_select = True
ref.hide_render = True
def coord(p):
    return p[0],-p[2],p[1]
def make(name,group,v,f,color):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],f)
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    group.objects.link(ob)
    ob.color=(*color,1)
    return ob
groups={}
for path,points in survey['shapes'].items():
    key=path.split('/')[0]
    if key not in groups: groups[key]=collection('Guide | '+key,ref)
    if not points: continue
    v={}; ids=[]
    for p in points:
        q=tuple(round(x,5) for x in coord(p))
        ids.append(v.setdefault(q,len(v)))
    tri=[ids[i:i+3][::-1] for i in range(0,len(ids),3) if len(set(ids[i:i+3]))==3]
    ob=make(path,groups[key],list(v),tri,{'Land':(.24,.43,.17),'Lanes':(.7,.49,.27),'Houses':(.68,.26,.15)}.get(key,(.45,.36,.27)))
    if path=='Land/Sea': ob.hide_viewport=True
marks=collection('Route | anchors and moving endpoints',ref)
for path,p in survey['markers'].items():
    ob=bpy.data.objects.new(path,None)
    marks.objects.link(ob)
    ob.location=coord(p)
    ob.empty_display_size=.45
H=survey['heights']
v=[(x-124,72-z,h) for z,row in enumerate(H) for x,h in enumerate(row)]
f=[(i,i+65,i+66,i+1) for i in range(len(v)-65) if i%65<64]
make('Western Terrain3D | metre survey',ref,v,f,(.42,.21,.17))
# Three world-space vertices and an asymmetric landmark survive the GLB round trip.
make('ScaleWitness',ref,[(0,0,0),(10,0,0),coord(survey['markers']['Stations/Start']),coord(survey['markers']['Stations/Wharf'])],[(0,1,2),(0,3,1)],(1,.5,.1)).hide_viewport=True
bpy.data.libraries.write(str(master),{scene},compress=True)
print(master, len(scene.objects), 'objects')
