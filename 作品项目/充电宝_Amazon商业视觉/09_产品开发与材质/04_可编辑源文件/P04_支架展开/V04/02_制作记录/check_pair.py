import bpy,numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as B
P=Path(__file__).resolve().parents[1];s=bpy.context.scene;file=P.parent/'V03.1'/'P04_Stand_V03.1.blend';assert bpy.app.background and Path(bpy.data.filepath)==P/'P04_Stand_V04.blend'
print('Opening frame',s.frame_current,s.camera.name);assert s.frame_current==2
o=lambda n:next(a for a in s.objects if a.name.startswith(n))
current={a.name:a for a in s.objects if a.type=='MESH' and not a.name.startswith('Desk')}
with bpy.data.libraries.load(str(file),link=True) as (src,dst):dst.objects=list(current)
for name,ref in zip(current,dst.objects):
 a=current[name];assert ref.name==name
 assert len(a.data.vertices)==len(ref.data.vertices) and len(a.data.polygons)==len(ref.data.polygons)
 pts=np.zeros(len(a.data.vertices)*3,dtype='f');vs=pts.copy();a.data.vertices.foreach_get('co',pts);ref.data.vertices.foreach_get('co',vs);assert np.array_equal(pts,vs),name
print('V03.1 mesh coordinates unchanged',len(current),flush=True)
assert o('S05').active_material==o('L07').active_material
unit=o('P04 / Assembly');hinge=o('S00');root=o('USB-C |');core=o('W01');assert (hinge.location-V((0,8.96,11.44))).length<.0001
for i in range(1,7):
 s.frame_set(i);bpy.context.view_layer.update();sig=np.r_[np.array(unit.matrix_world).ravel(),np.array(hinge.matrix_world).ravel(),np.array(root.matrix_world).ravel(),[k.value for k in core.data.shape_keys.key_blocks]]
 if i==4:wired=sig
 if i>4:assert np.allclose(sig,wired)
 print(i,s.camera.name,'angle',s.camera['blade_deg'],'screen tilt',round(90-s.camera['lean_deg'],2))
 if i!=4:continue
 dg=bpy.context.evaluated_depsgraph_get();mx=unit.matrix_world.inverted()
 def geom(a):
  ev=a.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles();xf=mx@ev.matrix_world;v=[xf@p.co for p in m.vertices];f=[tuple(q.vertices) for q in m.loop_triangles];ev.to_mesh_clear();return v,f
 def tree(a):return B.FromPolygons(*geom(a),all_triangles=True)
 for n in ['M01','M02','M04','03   Contact','L02','L11','S02']:
  v=np.array(geom(o(n))[0]);print(n,'local',v.min(0),v.max(0))
 phone=[(a,tree(a)) for a in s.objects if a.name.startswith('M0') and a.type=='MESH' and not a.hide_render];issues=[]
 for n in ['01   Shell','02   Reveal','03   Contact','L02','L07','L11','D01 /','D02 /','D04 /']:
  t=tree(o(n))
  for m,q in phone:
   pairs=t.overlap(q)
   if n=='03   Contact' and m==o('M02'):
    face,ft=geom(o(n));back,bt=geom(m);separation=min(p.y for p in face)-max(p.y for p in back)
    print('Design contact pair: Y separating plane, signed separation =',separation,'mm. BVH counts tangent/coplanar triangles too:',len(pairs))
    assert abs(separation)<.0001 and all(min(face[v].y for v in ft[j])<-9.5999 and max(back[v].y for v in bt[k])>-9.6001 for j,k in pairs)
   elif pairs:issues.append((n,m.name,len(pairs)))
 print('Other phone / power bank mesh surface intersections',issues,flush=True)
 m=tree(o('M01'));print('phone bottom and port recess in mm:')
 for x in [0,2,4,4.5,5,6]:
  hit=m.ray_cast((x,-13.7,-86),(0,0,1))[0];print(x,hit.z if hit else None)
 tip=np.array(geom(o('L11'))[0]);bottom=m.ray_cast((6,-13.7,-86),(0,0,1))[0].z;stop=m.ray_cast((0,-13.7,-86),(0,0,1))[0].z;overlap=tip[:,2].max()-bottom;gap=stop-tip[:,2].max();print('USB insertion',overlap,'axis end clearance',gap);assert overlap>6 and gap>.7
 assert not issues
print('Pass: same horizontal connected pose on frames 4–6.')

