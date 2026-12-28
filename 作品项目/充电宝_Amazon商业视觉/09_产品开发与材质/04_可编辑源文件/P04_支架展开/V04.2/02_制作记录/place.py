import bpy, numpy as np, sys, math, hashlib
from math import radians as rad, degrees, sin, cos, pi
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree as BVH
from pathlib import Path
D=Path(__file__).resolve().parent; P=D.parent; s=bpy.context.scene; ctx=bpy.context; args=sys.argv[sys.argv.index('--')+1:];mode=args[0]
assert bpy.app.background
unit=bpy.data.objects['P04 / Assembly']
def o(pre):return next(a for a in s.objects if a.name.startswith(pre))
def frame(i):s.frame_set(i);ctx.view_layer.update()
def geom(a,local=True):
 ev=a.evaluated_get(ctx.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles();xf=(unit.matrix_world.inverted()@ev.matrix_world if local else ev.matrix_world);v=[xf@p.co for p in me.vertices];f=[tuple(q.vertices) for q in me.loop_triangles];ev.to_mesh_clear();return v,f
def vs(a,local=True):return np.array(geom(a,local)[0])
phone=[a for a in o('M01').users_collection[0].objects if a.type=='MESH'];assert len(phone)==26
labels=['01_Standby','02_Back']
file=P/'P04_Stand_V04_2.blend'
def extrema(a):
 p=vs(a)[:,0];return np.array([p.min(),p.max()])
def build():
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='604cd27babea60831dc7c8f628e95a96fefc5023582c2f7f92e25043718f0d8f'
 frame(1);s.name='P04 · V04.2 / Centered';f=o('M00 /');dx=extrema(o('01   Shell')).mean()-extrema(o('M01')).mean();print('shift X',dx);assert abs(dx+9)<.001
 f.location.x+=dx;f.name='M00 / Phone · centered on shell';ctx.view_layer.update()
 info=bpy.data.texts.get('P04 | 阅读说明');info.clear();info.write('P04 V04.2｜机身竖放 × 手机横屏居中\n第 1、2 帧为同一姿态正面与背面。手机整体相对 V04.1 沿机身局部 X 移动 -9 mm，两侧各露 41.5 mm。其余保持原样。\n对齐的是手机和充电宝外壳几何中心线，不代表线圈实测。')

def validate():
 for i in (1,2):
  frame(i);offsets=np.abs(extrema(o('M01'))-extrema(o('01   Shell')));print('frame',i,'left/right',offsets);assert np.max(np.abs(offsets-41.5))<.001;assert abs(extrema(o('M03')).mean())<.001
 frame(1);assert s.camera.name==labels[0];unit1=unit.matrix_world.copy();frame(2);assert s.camera.name==labels[1] and unit.matrix_world==unit1;frame(1)
 for k in ['01   Shell','S02','M01','M03','L02','W01']:
  a=vs(o(k),False);print(k,'minZ',a[:,2].min(),'local',vs(o(k)).min(0),vs(o(k)).max(0));assert a[:,2].min()>=-.001
  if k in ['01   Shell','S02']:assert a[:,2].min()<.001
 print('camera X gap',vs(o('01   Shell'))[:,0].min()-vs(o('M04'))[:,0].max());print('screen angle',s.camera['screen_deg'])
 assert abs(vs(o('03   Contact'))[:,1].min()-vs(o('M02'))[:,1].max())<.0001
 parts=[a for a in s.objects if a.type in ('MESH','FONT','CURVE') and a not in phone and not a.hide_render and not a.name.startswith(('W02','Desk'))];hits=[]
 def bvh(a):return BVH.FromPolygons(*geom(a),all_triangles=True)
 def bounds(a):p=vs(a);return p.min(0),p.max(0)
 walls=[(q,*bounds(q)) for q in parts]
 for f in phone:
  l,h=bounds(f);t=bvh(f)
  for q,ll,hh in walls:
   if (h<ll).any() or (hh<l).any() or (f==o('M02') and q==o('03   Contact')):continue
   if t.overlap(bvh(q)):hits.append((f.name,q.name))
 print('intersections',hits);assert not hits
 core=o('W01');pts=np.array([p.co[:] for p in core.data.shape_keys.key_blocks[-1].data]);length=np.linalg.norm(np.diff(pts,axis=0),axis=1).sum();print('length',length);assert abs(length-132)<.01
 assert (V(pts[-1])-o('USB-C |').matrix_local@V((14.76,0,-5.84))).length<.001
 fibres=[a for a in s.objects if a.name.startswith('W02')];assert len(fibres)==80;zmin=999
 for a in fibres:
  sk=a.data.shape_keys.key_blocks[-1];assert sk.value==1;arr=np.empty(pts.size,dtype='f');sk.data.foreach_get('co',arr);u=arr.reshape(-1,3);zmin=min(zmin,(u@np.array(unit.matrix_world[2][:3])).min()+unit.location.z)
 print('braid bottom before thread radius',zmin);assert zmin>.09
 for k in ['01   Shell','S02','M01','M02']:
  t=bvh(o(k));gap=min(t.find_nearest(x)[3] for x in pts);print(k,'core distance',gap);assert gap>1.74
 assert bpy.data.images.get('Dusk.png').packed_file;print('validated',flush=True)
if mode!='probe':
 if mode!='final':build()
 validate()
 if mode=='save':
  assert not file.exists();bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
 if mode in ('draft','final'):
  if mode=='draft':
   s.render.resolution_percentage=40;s.cycles.samples=3
   for a in s.objects:
    if a.name.startswith('W02'):a.hide_render=True
  for i in [1,2]:
   frame(i);s.render.filepath=str((D if mode=='draft' else P/'01_状态渲染')/(labels[i-1]+'.png'));bpy.ops.render.render(write_still=True)



