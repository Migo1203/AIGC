from pathlib import Path
import bpy,numpy as np
P=Path(__file__).resolve().parents[1];s=bpy.context.scene;file=P.parent/'V02'/'P04_Stand_V02.blend';assert bpy.app.background and Path(bpy.data.filepath)==P/'P04_Stand_V03.blend'
current={a.name:a for a in s.objects if a.type in ['CAMERA','LIGHT']}
with bpy.data.libraries.load(str(file),link=True) as (src,dst):dst.objects=list(current)
for name,ref in zip(current,dst.objects):
 a=current[name];assert ref.name==name and ref.parent is None and a.parent is None;assert np.allclose(a.location,ref.location) and np.allclose(a.rotation_euler,ref.rotation_euler)
 for k in (['type','ortho_scale','sensor_fit','lens','sensor_width','shift_x','shift_y'] if ref.type=='CAMERA' else ['type','size','size_y','energy']):assert getattr(ref.data,k)==getattr(a.data,k)
 if ref.type=='LIGHT':assert tuple(ref.data.color)==tuple(a.data.color)
 print(a.type,name,'V02 = V03')
assert sum(a.type=='CAMERA' for a in current.values())==4
print('PASS: exact camera and lamp comparison. No save.')
