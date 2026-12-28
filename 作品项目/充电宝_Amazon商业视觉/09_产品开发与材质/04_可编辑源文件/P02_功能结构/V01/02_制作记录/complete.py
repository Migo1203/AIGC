import bpy
from pathlib import Path
s=bpy.context.scene
for i in range(1,7):
 s.frame_set(i);dest=Path(bpy.data.filepath).parent/'01_六视角'/(s.camera.name+'.png')
 if not dest.exists():
  s.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
