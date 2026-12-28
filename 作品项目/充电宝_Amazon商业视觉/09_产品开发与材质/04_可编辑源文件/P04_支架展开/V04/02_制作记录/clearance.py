from pathlib import Path
import bpy,math,sys,numpy as np
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree as B
D=Path(__file__).parent;s=bpy.context.scene;ctx=bpy.context
assert Path(bpy.data.filepath)==D.parent/'P04_Stand_V04.blend'
assert bpy.data.images.get('Dusk.png').packed_file
ob=lambda n:next(a for a in s.objects if a.name.startswith(n))
def geom(a):
 o=a.evaluated_get(ctx.evaluated_depsgraph_get());m=o.to_mesh();m.calc_loop_triangles();v=[o.matrix_world@p.co for p in m.vertices];t=[tuple(p.vertices) for p in m.loop_triangles];o.to_mesh_clear();return v,t
def tree(a):return B.FromPolygons(*geom(a),all_triangles=True)
unit=ob('P04 / Assembly');hinge=ob('S00 /');root=ob('USB-C |');blade=ob('S02');shell=ob('01   Shell');lin=ob('S01');phone=ob('M01');cable=ob('W01');fibres=[a for a in s.objects if a.name.startswith('W02')];assert len(fibres)==80 and all(not a.hide_render for a in fibres)
for i in range(1,5):
 s.frame_set(i);ctx.view_layer.update();k=[0,0,3,4][i-1];pts=np.array([v.co[:] for v in cable.data.shape_keys.key_blocks[k].data]);v=pts[::8];D2=np.sum((v[None,:,:]-v[:,None,:])**2,axis=2);mind=np.sqrt(np.min(D2[np.abs(np.subtract.outer(np.arange(len(v)),np.arange(len(v))))>13]));assert mind>3.48,mind
 for a in fibres:
  keys=a.data.shape_keys.key_blocks;assert all(abs(keys[j].value-float(k==j))<.001 for j in range(1,5));vs=np.empty(len(pts)*3,dtype='f');keys[k].data.foreach_get('co',vs);rho=np.linalg.norm(vs.reshape((-1,3))-pts,axis=1);assert rho.min()>1.48 and rho.max()<1.64
 walls=[shell,ob('L01')]+([phone,ob('M02')] if i>1 else []);w=[(wall.name,tree(wall)) for wall in walls]
 for a in s.objects:
  if a.parent!=root or a.type!='MESH' or a.hide_render:continue
  t=tree(a)
  for name,b in w:assert not b.overlap(t),(i,a.name,name)
 if i==2:
  print('Vertical wired: geometric projection relative to desk in mm:')
  xf=unit.matrix_world@M.Translation((0,-13.7,-65.67));plug=[xf@v.co for v in ob('L02').data.vertices];print('Plug lowest point',min(p.z for p in plug));assert min(p.z for p in plug)<0
 print('FRAME',i,'braid xyz, connector surfaces, separated centreline sections OK',flush=True)
s.frame_set(1);ctx.view_layer.update();wall=tree(shell);liner=tree(lin);pin=tree(ob('S04'));pad=tree(ob('S05'));v,t=geom(blade);m=hinge.matrix_world;lv=[m.inverted()@p for p in v];origin=unit.matrix_world@M.Translation(hinge.location)
for a in range(73):
 mx=origin@M.Rotation(math.radians(a),4,'X');b=B.FromPolygons([mx@p for p in lv],t,all_triangles=True);assert not b.overlap(wall) and not b.overlap(liner) and not b.overlap(pin) and not b.overlap(pad),a
print('PASS: 0-72 degrees, 1 degree spacing, blade vs pin, orange pad, bearing & shell. Not an engineering simulation.')

