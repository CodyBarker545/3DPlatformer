"""Export only the named object from the village master, including vertex colours."""
from pathlib import Path
import bpy
root = Path(__file__).resolve().parents[2]
def export(scene, name, path):
    view=scene.view_layers[0]
    view.update()
    obj=scene.objects[name]
    ref=scene.collection.children["00_Reference"]
    ref.hide_select=False
    with bpy.context.temp_override(scene=scene,view_layer=view):
        for o in scene.objects:
            o.select_set(False,view_layer=view)
        obj.hide_viewport=False
        view.update()
        obj.select_set(True,view_layer=view)
        view.objects.active=obj
        try:
            bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_active_vertex_color_when_no_material=True,export_yup=True,use_active_scene=True)
        finally:
            ref.hide_select=True
            obj.hide_viewport=(name=='ScaleWitness')
            obj.select_set(False,view_layer=view)
if __name__=='__main__':
    scene=bpy.data.scenes['Village | west cut']
    export(scene,'ScaleWitness',root/'Temp/ScaleWitness.glb')
    if scene.objects.get('WestCut'):
        export(scene,'WestCut',root/'Game/Assets/Props/OpenHall/WestCut.glb')

