import bpy, math, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene
def o(n):return next(a for a in s.objects if a.name.startswith(n))
case,insert,blade,tab,pivot=map(o,['01   Shell','S01','S02','S03','S00']);dg=bpy.context.evaluated_depsgraph_get()
def tree(ob):
 e=ob.evaluated_get(dg);bm=bmesh.new();bm.from_mesh(e.data);bm.transform(e.matrix_world);t=BVHTree.FromBMesh(bm);bm.free();return t
shell,base=tree(case),tree(insert)
from mathutils import Matrix
verts=[blade.matrix_world@v.co for v in blade.data.vertices];polys=[p.vertices[:] for p in blade.data.polygons]
for y,delta in [(9.38,.33),(9.42,.36),(9.46,.36),(9.46,.28)]:
 q=Vector((0,y,20.3-delta));hits=[]
 for ang in range(0,91):
  m=Matrix.Translation(q)@Matrix.Rotation(math.radians(ang),4,'X')@Matrix.Translation(-q);t=BVHTree.FromPolygons([m@v for v in verts],polys)
  if t.overlap(shell) or t.overlap(base):hits.append(ang)
 print(y,delta,hits)
