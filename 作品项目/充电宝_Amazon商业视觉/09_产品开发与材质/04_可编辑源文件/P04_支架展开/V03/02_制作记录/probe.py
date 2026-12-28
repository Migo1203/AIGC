from pathlib import Path
import bpy, numpy as np
s=bpy.context.scene;s.frame_set(1)
for a in s.objects:
 if a.name.startswith(('C1 /','S02','S01','S04','L0','L1')):
  print(a.name,a.active_material.name,a.hide_render,a.matrix_world.translation[:]);
  if a.name.startswith(('C1 /','S02')):
   v=np.array([a.matrix_world@p.co for p in a.data.vertices]);p=v[(v[:,2]<-37)&(abs(v[:,0])<.01)];print('CROSS',len(p),p[::6])
print('CPU',bpy.context.scene.render.threads, __import__('os').cpu_count())
