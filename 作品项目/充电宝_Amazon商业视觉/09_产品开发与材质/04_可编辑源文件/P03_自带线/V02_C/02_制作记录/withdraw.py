# Sample the rigid elbow, including its nickel shell, against the evaluated dock.
# This is a geometric clearance check, not a bend, latch or force simulation.
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree as Tree
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();root=bpy.data.objects['USB-C | Rigid connector']
def data(ob):
 ev=ob.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles();vs=[ev.matrix_world@p.co for p in mesh.vertices];ts=[tuple(t.vertices) for t in mesh.loop_triangles];ev.to_mesh_clear();return vs,ts
walls=[(ob.name,Tree.FromPolygons(*data(ob),all_triangles=True)) for ob in s.objects if ob.name.startswith(('01   Shell','L01 /','L04 /'))]
parts=[(ob.name,*data(ob)) for ob in s.objects if ob.parent==root and not ob.hide_render and ob.type=='MESH' and ob.name.startswith(('L02','L07','L08','L09','L10','L11'))]
assert len(walls)==3 and len(parts)>=6
for i in range(61):
 shift=Vector((0,0,-i*.25))
 for name,vs,ts in parts:
  tr=Tree.FromPolygons([v+shift for v in vs],ts,all_triangles=True)
  for label,wall in walls:assert not wall.overlap(tr),(i,name,label)
print('CLEAR: rigid exterior vs. case, liner, fixed anchor at 61 positions, 0 to 15 mm, 0.25 mm step',flush=True)
