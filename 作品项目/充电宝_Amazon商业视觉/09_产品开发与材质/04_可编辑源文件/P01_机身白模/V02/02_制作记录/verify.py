import bpy, bmesh,json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene; P=Path(__file__).resolve().parent
assert s.unit_settings.scale_length==.001 or abs(s.unit_settings.scale_length-.001)<1e-8
assert Path(bpy.data.filepath).name=='P01_Form_V02.blend'
m=[o for o in s.objects if o.type=='MESH'];assert len(m)==5
case,edge,face,stand,screen=[next(o for o in m if o.name.startswith(k)) for k in ('01','02','03','G1','G2')]
dg=bpy.context.evaluated_depsgraph_get();ev=lambda o:o.evaluated_get(dg)
for o in m:
 bm=bmesh.new();bm.from_mesh(ev(o).data);bm.normal_update();assert all(e.is_manifold and e.is_contiguous for e in bm.edges); assert bm.calc_volume(signed=True)>0 and min(f.calc_area() for f in bm.faces)>1e-9; print(o.name,len(bm.verts),round(bm.calc_volume(),3),list(o.dimensions),'OK');bm.free()
assert abs(stand.dimensions.x-21.76)<.0001
pts=[ev(o).matrix_world@a.co for o in (case,edge,face) for a in ev(o).data.vertices]; dims=[max(p[i] for p in pts)-min(p[i] for p in pts) for i in (0,2,1)]; print('W H D',dims);assert max(abs(x-y) for x,y in zip(dims,[68,108,19.2]))<1e-4
fdata=ev(face).data
assert max(max(abs(fdata.vertices[i].co.y+9.6) for i in f.vertices) for f in fdata.polygons if len(f.vertices)>8 and f.normal.y<-.9999)<1e-5
for i in range(1,7):
 s.frame_set(i);print(i,s.camera.name);assert s.camera.name.startswith('%02d_'%i)
k=case.data.shape_keys.key_blocks['V02 | Grip']; assert k.value==1
changes=[]
for p,q in zip(case.data.vertices,ev(case).data.vertices):
 x,y,z=p.co;dx,dy,dz=p.co-q.co;assert abs(dy)+abs(dz)<1e-5
 if abs(z)>=38.8 or abs(x)<=13 or y<=1.75:assert abs(dx)<.00001
 if abs(dx)>1e-5:assert dx*x>0; changes.append(abs(dx))
print('modified vertices',len(changes),'max lateral inset',max(changes));assert 2.93<max(changes)<2.941
for value in (0,1):
 k.value=value;bpy.context.view_layer.update();e=ev(case);print('Key',value)
 for x in (0,11,13,18,23,28,30,33):
  rays=[e.ray_cast(Vector((sign*x,25,0)),Vector((0,-1,0))) for sign in [1,-1]];assert all(r[0] for r in rays);ys=[r[1].y for r in rays];assert abs(ys[0]-ys[1])<1e-4
  if x<=13:assert abs(ys[0]-9.6)<1e-4
  print('grip X',x,'Y',ys)
 profile=json.loads(((P if value else P.parents[1]/'V01'/'02_制作记录')/'profile.json').read_text(encoding='utf-8-sig'))['back']
 coords=sorted([(v.co.x,v.co.y) for v in e.data.vertices if abs(v.co.z)<1e-4 and v.co.x>12.99 and v.co.y>=1.7499],key=lambda v:v[1]);assert len(coords)==len(profile)==57 and max(abs(x-a)+abs(y-b) for (x,y),(a,b) in zip(coords,profile))<1e-4
print('PASS')
