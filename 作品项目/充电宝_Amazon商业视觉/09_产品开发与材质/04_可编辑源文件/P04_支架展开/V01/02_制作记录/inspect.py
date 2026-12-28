import bpy,math,bmesh
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
from math import radians as rad,sin,cos
s=bpy.context.scene;s.frame_set(3);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def o(n):return next(a for a in s.objects if a.name.startswith(n))
def mesh(a):
 ob=a.evaluated_get(dg);me=ob.to_mesh();me.calc_loop_triangles();v=[ob.matrix_world@p.co for p in me.vertices];ts=[tuple(t.vertices) for t in me.loop_triangles];ob.to_mesh_clear();return v,ts
for a in s.objects:
 if a.type=='LIGHT':print(a.name,a.data.energy,a.data.shape,a.data.size,a.data.size_y)
 if a.name.startswith(('M08','C1 /','S0','D0')):print(a.name,a.parent,a.location[:],a.matrix_world.translation[:],a.dimensions[:],a.bound_box[0][:],a.bound_box[6][:])
print(s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.cycles.device,s.cycles.samples)
pivot=o('S00');orig=pivot.location.copy();print('PIVOT WORLD',pivot.matrix_world);print('BLADE',o('S02').matrix_parent_inverse)
main=o('01   Shell');blade=o('S02');liner=o('S01');shell=BVHTree.FromPolygons(*mesh(main),all_triangles=True);lin=BVHTree.FromPolygons(*mesh(liner),all_triangles=True);bv,bt=mesh(blade)
for n in [0,4,10,15,25,35,45,55,65,75,85,90,100]:
 m=M.Rotation(rad(n),3,'X');v=[m@(pt-orig)+orig for pt in bv];tr=BVHTree.FromPolygons(v,bt,all_triangles=True);print('Angle',n,'body',len(tr.overlap(shell)),'liner',len(tr.overlap(lin)), 'maxZ',max(p.z for p in v))
for horiz,beta in [(False,b) for b in (32,34,35,36,37,38,39,40)]+[(True,b) for b in (18,22,25)]:
 v=V((cos(rad(beta)) if horiz else 0,-sin(rad(beta)),0 if horiz else cos(rad(beta))))
 print('landscape' if horiz else 'portrait',beta,[(ob.name[:4],round(min(v.dot(p) for p in mesh(ob)[0]),2)) for ob in [main,o('M01'),o('M02'),o('M03')]+[x for x in s.objects if x.name.startswith('M08')]],[(n,round(min(v.dot(M.Rotation(rad(n),3,'X')@(p-orig)+orig) for p in bv),2)) for n in [32,40,45,50,55,60,65,75,90]])
