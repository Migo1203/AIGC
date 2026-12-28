import bpy, math, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene
def o(n):return next(a for a in s.objects if a.name.startswith(n))
case,insert,blade,tab,pivot=map(o,['01   Shell','S01','S02','S03','S00']);dg=bpy.context.evaluated_depsgraph_get()
def tree(ob):
 e=ob.evaluated_get(dg);bm=bmesh.new();bm.from_mesh(e.data);bm.transform(e.matrix_world);t=BVHTree.FromBMesh(bm);bm.free();return t
shell,base=tree(case),tree(insert)
for y,delta in [(8.84,.86),(9.2,.3),(9.12,.4),(9.2,.46),(9.18,.34)]:
 pivot.rotation_euler.x=0;move=Vector((0,y,20.3-delta))-pivot.location;pivot.location+=move;blade.location-=move;tab.location-=move;bpy.context.view_layer.update()
 hit1=[];hit2=[]
 for ang in range(0,91):
  pivot.rotation_euler.x=math.radians(ang);bpy.context.view_layer.update();t=tree(blade)
  if t.overlap(shell):hit1.append(ang)
  if t.overlap(base):hit2.append(ang)
 print('PIVOT',y,delta,'shell',hit1[:2],hit1[-2:],'liner',hit2[:2],hit2[-2:])
