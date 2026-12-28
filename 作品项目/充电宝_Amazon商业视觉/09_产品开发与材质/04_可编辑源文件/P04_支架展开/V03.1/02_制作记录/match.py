import bpy,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1];s=bpy.context.scene;file=P.parent/'V03'/'P04_Stand_V03.blend';assert bpy.app.background and Path(bpy.data.filepath)==P/'P04_Stand_V03.1.blend'
print('Opening frame',s.frame_current,s.camera.name);assert s.frame_current==3
current={a.name:a for a in s.objects if a.type in ['CAMERA','LIGHT','MESH','EMPTY'] and not a.name.startswith('S05')}
with bpy.data.libraries.load(str(file),link=True) as (src,dst):dst.objects=list(current)
for name,ref in zip(current,dst.objects):
 a=current[name];assert ref.name==name
 if a.type=='MESH':
  assert len(a.data.vertices)==len(ref.data.vertices) and len(a.data.polygons)==len(ref.data.polygons)
  pts=np.zeros(len(a.data.vertices)*3,dtype='f');vs=pts.copy();a.data.vertices.foreach_get('co',pts);ref.data.vertices.foreach_get('co',vs);assert np.array_equal(pts,vs),name
 if a.type in ['CAMERA','LIGHT']:
  assert np.allclose(a.location,ref.location) and np.allclose(a.rotation_euler,ref.rotation_euler)
  for k in (['type','ortho_scale','sensor_fit','lens','sensor_width','shift_x','shift_y'] if ref.type=='CAMERA' else ['type','size','size_y','energy']):assert getattr(ref.data,k)==getattr(a.data,k)
  if ref.type=='LIGHT':assert tuple(ref.data.color)==tuple(a.data.color)
print('Objects checked:',{t:sum(a.type==t for a in current.values()) for t in ['MESH','LIGHT','CAMERA']})
print('PASS: other mesh coordinates and camera/light setup match V03')
