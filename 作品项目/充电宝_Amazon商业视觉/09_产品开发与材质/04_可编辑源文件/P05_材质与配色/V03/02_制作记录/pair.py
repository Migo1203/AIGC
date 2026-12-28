from pathlib import Path
import numpy as np,bpy
D=Path(__file__).resolve().parent;P=D.parent;v1=P.parent/'V02'/'P05_Finish_V02.blend';scene=bpy.context.scene
assert bpy.app.background and Path(bpy.data.filepath)==P/'P05_Finish_V03.blend'
assert scene.frame_current==6;scene.frame_set(1);bpy.context.view_layer.update()
saved={a.name:a for a in scene.objects if a.type in ('MESH','CURVE','LIGHT','FONT','EMPTY','CAMERA') and not a.name.startswith('E / ')}
with bpy.data.libraries.load(str(v1),link=True) as (orig,ref):ref.objects=list(saved)
counts={}
for name,b in zip(saved,ref.objects):
 a=saved[name];assert b and b.name==name and a.type==b.type
 counts[a.type]=counts.get(a.type,0)+1
 for k in ['location','rotation_euler','rotation_quaternion','scale','matrix_parent_inverse']:
  assert np.allclose(np.array(getattr(a,k)),np.array(getattr(b,k)),rtol=0,atol=1e-6),(name,k)
 if a.type=='MESH':
  assert len(a.data.vertices)==len(b.data.vertices) and len(a.data.polygons)==len(b.data.polygons)
  pa=np.empty(len(a.data.vertices)*3,'f');pb=pa.copy();a.data.vertices.foreach_get('co',pa);b.data.vertices.foreach_get('co',pb);assert np.array_equal(pa,pb),name
 if a.type=='CURVE':
  assert len(a.data.splines)==len(b.data.splines)
  for sa,sb in zip(a.data.splines,b.data.splines):
   assert len(sa.points)==len(sb.points);x=np.empty(len(sa.points)*4,'f');y=x.copy();sa.points.foreach_get('co',x);sb.points.foreach_get('co',y);assert np.array_equal(x,y),name
  if a.data.shape_keys:assert [(k.name,k.value)for k in a.data.shape_keys.key_blocks]==[(k.name,k.value)for k in b.data.shape_keys.key_blocks]
 if a.type=='LIGHT':
  assert all(getattr(a.data,k)==getattr(b.data,k)for k in ['energy','size','size_y','shape']) and tuple(a.data.color)==tuple(b.data.color)
 if a.type=='CAMERA':assert all(getattr(a.data,k)==getattr(b.data,k)for k in ['lens','shift_x','shift_y','sensor_width','sensor_fit'])
print('PASS V02 vs V03: local transforms, mesh vertex data, curve points, camera and lamp data',counts)
