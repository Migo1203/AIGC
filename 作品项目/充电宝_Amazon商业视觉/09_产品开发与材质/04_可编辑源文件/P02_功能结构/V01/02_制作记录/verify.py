import bpy,bmesh,hashlib,struct
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;P=Path(bpy.data.filepath);assert P.name=='P02_Structure_V01.blend';src=P.parents[2]/'P01_机身白模'/'V01'/'P01_Form_V01.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest().upper()=='65A00EC4B966C5D1BDF91E74C66F5AD43BC8FD27934F41C3B952F84265912345'
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
def sig(o):return hashlib.sha256(b''.join(struct.pack('fff',*v.co) for v in o.data.vertices)).hexdigest()
case,front,blade,glass,cord=[obj(n) for n in ('01   Shell','03   Contact','S02','D02','W01')];orig=[sig(obj(n)) for n in ['01   Shell','02   Reveal','03   Contact']]
for i in range(1,7):
 s.frame_set(i);assert s.camera.name.startswith('%02d_'%i);print(i,s.camera.name)
dg=bpy.context.evaluated_depsgraph_get();ev=lambda o:o.evaluated_get(dg)
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.name.startswith('D07'):continue
 bm=bmesh.new();bm.from_mesh(ev(o).data);bm.normal_update(); bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges);print(o.name,len(bm.verts),'open/inconsistent',bad,'vol',round(bm.calc_volume(signed=True),4));assert bad==0 and bm.calc_volume(signed=True)>0;bm.free()
assert abs(blade.dimensions.x-21.76)<1e-4 and abs(glass.dimensions.z-27.9)<1e-4
for x in (-23,0,23):
 for z in (-22,0,19):
  ok,p,*_=ev(front).ray_cast(Vector((x,-18,z)),Vector((0,1,0)));assert ok and abs(p.y+9.6)<.0001
for x in (13,18,23,28,30,33):
 for side in (1,-1):
  ray=(Vector((x*side,16,0)),Vector((0,-1,0)));a=ev(case).ray_cast(*ray);b=ev(obj('C5')).ray_cast(*ray);assert a[0] and b[0] and (a[1]-b[1]).length<.0001
assert glass.location.x==0 and max((glass.matrix_world@v.co).x for v in glass.data.vertices)<-33
assert obj('L04').location.x>34 and obj('L07').location.x>34 and obj('L04').location.z>obj('L07').location.z
assert all(v.co.x>37 for v in cord.data.splines[0].points);print('Cord centreline mm',cord['centreline_mm']);print('Profiles, screen, contact plane and blade OK')
with bpy.data.libraries.load(str(src),link=False) as (data_src,data_dest):data_dest.objects=[n for n in sorted(data_src.objects) if n.startswith(('01   Shell','02   Reveal','03   Contact'))]
assert orig==[sig(o) for o in data_dest.objects];print('Base mesh coordinate hashes match P01 V01:',orig);print('PASS')
