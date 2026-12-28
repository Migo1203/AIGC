import bpy,bmesh,sys,hashlib,math
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;P=D.parent;s=bpy.context.scene;src=P.parent/'V01.1'/'P02_Structure_V01.1.blend';dst=P/'P02_Structure_V01.2.blend';views=P/'01_审阅图'
assert bpy.app.background and hashlib.sha256(src.read_bytes()).hexdigest().upper()=='84AFDBF989971FF3B0335F2A90289AE304F2150EC4BC14CFB90A72BFE1B51E15'
def o(n):return next(a for a in s.objects if a.name.startswith(n))
case,seat,insert,blade,tab,pivot,liner,cap,neck=map(o,['01   Shell','C1 /','S01','S02','S03','S00','L01','L02','L06'])
assert blade.parent==tab.parent==pivot

def measure(ob):
 pts=[ob.matrix_world@v.co for v in ob.data.vertices];return tuple((min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3))
def fit(length,bottom=-41.3):
 assert Path(bpy.data.filepath)==src
 bpy.context.view_layer.update();oldmin,oldmax=measure(blade)[2];assert abs(oldmin+40.1)<.001 and abs(oldmax-31.5)<.001
 centre=bottom+length/2;newtop=bottom+length
 # Translate the two end profiles without scaling the radii, bevels or slot clearances.
 for a,r in [(seat,3.45),(insert,3.41),(blade,3.25)]:
  assert a.data.users==1;half=max(v.co.z for v in a.data.vertices);rail=half-r;delta=(length-71.6)*.5
  for v in a.data.vertices:
   z=v.co.z;v.co.z=z+delta*min(1,max(-1,z/rail))
  a.data.update()
 seat.location.z=insert.location.z=centre;pivot.location.z=newtop-.33;dy=9.38-pivot.location.y;pivot.location.y+=dy;blade.location.y-=dy;tab.location.y-=dy;blade.location.z=centre-pivot.location.z;tab.location.z=bottom+1.48-pivot.location.z
 bpy.context.view_layer.update();verify(length,bottom)
def verify(length,bottom):
 for a in (blade,tab,insert,seat):print(a.name,measure(a))
 x,y,z=measure(blade);assert abs(z[0]-bottom)<.0001 and abs(z[1]-bottom-length)<.0001 and abs(x[1]-x[0]-21.76)<.0001
 assert abs(pivot.matrix_world.translation.z-z[1]+.33)<.0001 and abs(tab.matrix_world.translation.z-z[0]-1.48)<.0001
 assert abs(measure(seat)[2][0]-bottom+.3)<.0001 and abs(measure(insert)[2][0]-bottom+.24)<.0001
 assert abs(measure(seat)[2][1]-z[1]-.3)<.0001 and abs(measure(insert)[2][1]-z[1]-.24)<.0001
 print('top, bottom margins',54-z[1],54+z[0], 'hinge Z',pivot.matrix_world.translation.z)
 def bvh(a):
  e=a.evaluated_get(bpy.context.evaluated_depsgraph_get());bm=bmesh.new();bm.from_mesh(e.data);bm.transform(e.matrix_world);tree=BVHTree.FromBMesh(bm);bm.free();return tree
 shell=bvh(case);blade_bvh=bvh(blade);assert not blade_bvh.overlap(shell);assert not blade_bvh.overlap(bvh(insert));assert not bvh(tab).overlap(shell)
 # Check slot on the flat land just outside its lip at top, bottom and sides.
 for xx,zz in [(0,z[0]-.55),(0,z[1]+.55),(-11.38,z[0]+4),(11.38,z[0]+4)]:
  pos=shell.ray_cast(Vector((xx,15,zz)),Vector((0,-1,0)))[0];assert abs(pos.y-9.6)<.0001
 print('closed geometry OK',flush=True)
def camera():
 s.frame_set(2);cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=123;cam.location=(0,330,0);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();s.render.resolution_x=767;s.render.resolution_y=1040;s.render.film_transparent=True;s.render.resolution_percentage=100
mode=sys.argv[-1]
if mode=='test':
 camera();s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_specular_highlight=True;sh.show_object_outline=False;s.display.render_aa='8';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=.65
 for key,sz in [('old',None),('a',61.6),('b',56)]:
  if sz is not None:
   orig={a:a.location.copy() for a in [pivot,tab,blade,seat,insert]};coords={a:[v.co.copy() for v in a.data.vertices] for a in (blade,seat,insert)};fit(sz)
  s.render.filepath=str(D/(key+'.png'));bpy.ops.render.render(write_still=True)
  if sz is not None:
   for a,loc in orig.items():a.location=loc
   for a,pts in coords.items():
    for v,pt in zip(a.data.vertices,pts):v.co=pt
    a.data.update()
   bpy.context.view_layer.update()
if mode=='save':
 fit(61.6);s.name='P02  /  Components 01.2';s.frame_set(6);bpy.context.view_layer.update()
 info=bpy.data.texts.get('P02 | 阅读说明');t=info.as_string().replace('功能结构 V01.1 /','功能结构 V01.2 /');info.clear();info.write(t+'\nV01.2：支架 21.76 × 61.6 mm，中心 Z = -10.5 mm，枢轴 Z = 19.97 mm；同步内衬、开口与橙色标记。帧 2 为正背视图，帧 6 为侧后视图。')
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':a.spaces.active.camera=s.camera
 assert not dst.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
if mode=='verify':
 assert Path(bpy.data.filepath)==dst;verify(61.6,-41.3);exec((D/'audit.py').read_text(encoding='utf-8-sig'));audit()
 for i in range(1,7):
  s.frame_set(i);assert s.camera.name.startswith('%02d_'%i)
 for a in (seat,blade,insert):print(a.name,'scale',tuple(a.scale))
 # Non-persistent check of rotation clearance, not a stability or hardware test.
 dg=bpy.context.evaluated_depsgraph_get()
 def tree(ob):
  e=ob.evaluated_get(dg);bm=bmesh.new();bm.from_mesh(e.data);bm.transform(e.matrix_world);t=BVHTree.FromBMesh(bm);bm.free();return t
 shell,base=tree(case),tree(insert);collisions=[]
 verts=[blade.matrix_world@v.co for v in blade.data.vertices];polys=[p.vertices[:] for p in blade.data.polygons];q=pivot.matrix_world.translation.copy()
 for ang in range(91):
  m=Matrix.Translation(q)@Matrix.Rotation(math.radians(ang),4,'X')@Matrix.Translation(-q);t=BVHTree.FromPolygons([m@v for v in verts],polys)
  if t.overlap(shell) or t.overlap(base):collisions.append(ang)
 print('0-90 deg blade vs actual shell & recess liner',collisions);assert not collisions
 print('CHECKED')
if mode=='render':
 assert Path(bpy.data.filepath)==dst
 for i,n in [(6,'06_Grip33'),(2,'02_Back')]:
  s.frame_set(i);assert s.camera.name==n;s.render.filepath=str(views/(n+'.png'));bpy.ops.render.render(write_still=True)

