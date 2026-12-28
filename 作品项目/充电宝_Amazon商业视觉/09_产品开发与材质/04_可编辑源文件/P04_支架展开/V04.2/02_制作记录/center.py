import bpy
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;s.frame_set(1);c=s.camera;c.data.type='ORTHO';c.data.ortho_scale=211;c.data.shift_x=0;c.data.shift_y=0;c.location=(0,-540,52);c.rotation_euler=(Vector((0,0,52))-c.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_y=1000;s.render.filepath=str(Path(__file__).resolve().parents[1]/'01_状态渲染/03_Center.png');bpy.ops.render.render(write_still=True)
