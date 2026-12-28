import bpy,bmesh,math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene; print(s.name, 'mm',s.unit_settings.scale_length)
for o in s.objects:
 if o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();assert all(e.is_manifold and e.is_contiguous for e in bm.edges); assert bm.calc_volume(signed=True)>0 and min(f.calc_area() for f in bm.faces)>1e-9;print(o.name,len(bm.verts),round(bm.calc_volume(),3),'OK');bm.free()
case=next(o for o in s.objects if o.name.startswith('01   Shell'));face=next(o for o in s.objects if o.name.startswith('03   Contact'));assert abs(min(v.co.y for v in face.data.vertices)+9.6)<1e-5
print('face plane',max(max(abs(v.co.y+9.6) for v in [face.data.vertices[i] for i in f.vertices]) for f in face.data.polygons if len(f.vertices)>8 and f.normal.y<-.9999))
for i in range(1,7):
 s.frame_set(i); print(i,s.camera.name);assert s.camera.name.startswith('%02d_'%i)
# Cut true horizontal profile of mid-body at Z=0 to verify symmetric shoulder, plane and height.
for x in (0,11,13,18,23,28,31,33):
 pts=[case.ray_cast(Vector((k*x,25,0)),Vector((0,-1,0)))[1].y for k in [1,-1]];print('grip X',x,'Y',pts); assert abs(pts[0]-pts[1])<.0001
