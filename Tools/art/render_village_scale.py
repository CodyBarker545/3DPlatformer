import bpy,sys
from pathlib import Path
s=bpy.data.scenes['Village | Newfoundland']
bpy.context.window.scene=s
print('Scene',len(s.objects),s.camera.name,flush=True)
s.cycles.samples=4
s.cycles.max_bounces=2
s.render.resolution_percentage=90
s.render.use_persistent_data=True
for frame in [1,91,31,61,121]:
    s.frame_set(frame)
    print(frame,s.camera.name,flush=True)
    s.render.filepath=str(Path(__file__).resolve().parents[2]/'Docs/Images'/('blender-village-%d.png'%frame))
    bpy.ops.render.render(write_still=True,scene=s.name)
