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
if mode=='probe':
 frame(2)
 for a in s.objects:
  if a.type not in ('MESH','FONT','CURVE') or a.name.startswith(('W02','Desk')) or a.hide_render:continue
  p=vs(a);print(a.name,'|',a.parent.name if a.parent else '-',np.round(p.min(0),3),np.round(p.max(0),3))
 print('phone',len(phone));frame(1);print(unit.matrix_world, 'camera',s.camera.name);print('floor',vs(o('W01'),False)[:,2].min());print('screen',o('M03').matrix_local)
labels=['01_Standby','02_Back']
file=P/'P04_Stand_V04_1.blend'
def cord():
 core=o('W01'); U=np.array(unit.matrix_world); R=U[:3,:3];z=U[:3,3];pts=core.data.shape_keys.key_blocks[0].data;A,B=[R@np.array(k.co)+z for k in (pts[0],pts[-1])];print('ends',A,B)
 def sample(x):
  b=1.744; u=A[1];v=B[1];h=A[2]; w=B[2];outer=u+5;mid=(u+v)*.5+1.2
  controls=np.array([A,[53,u,h],[x-26,outer,h-8],[x-14,outer,h-8],[x-2,outer,h-8],[x+1,mid+2,b],[x-10,mid,b],[x-21,mid-2,b],[x-21,v,b],[x-29,v,b],[x-37,v,b],[51,v,w],B]);t=np.linspace(0,1,1153)[:,None];H=np.hstack([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]);p=np.concatenate([(H@controls[j:j+4])[int(j>0):] for j in range(0,12,3)]);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return p,dist
 lo,hi=82,113
 for _ in range(32):
  x=(lo+hi)/2;p,d=sample(x)
  if d[-1]<132:lo=x
  else:hi=x
 assert abs(d[-1]-132)<.001; ds=np.linspace(0,132,len(pts));p=np.stack([np.interp(ds,d,a) for a in p.T],axis=1);p=(p-z)@R;t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.cross(t,[0,1,0]);n/=np.linalg.norm(n,axis=1)[:,None];v=np.cross(n,t);a=ds[:,None]*.67
 print('cord',x,'min radius',.05593/np.linalg.norm(np.diff(t,axis=0),axis=1).max())
 for ob in list(core.users_collection[0].objects):
  if not ob.name.startswith(('W01','W02')):continue
  keys=ob.data.shape_keys;keys.animation_data_clear()
  for k in list(keys.key_blocks)[1:]:k.value=0
  points=p
  if ob.name.startswith('W02'):
   sig,j,offset=ob.name.split(' / ')[1].split('.');sign=1 if sig=='A' else -1;theta=sign*a+2*pi*int(j)/20+(1 if offset=='a' else -1)*.0387;rho=1.563+sign*.068*np.cos(20*a);points=p+(v*np.cos(theta)+n*np.sin(theta))*rho
  sk=ob.shape_key_add(name='F · Upright / desk',from_mix=False);sk.data.foreach_set('co',np.asarray(points,dtype='f').reshape(-1));sk.value=1

def build():
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='579aa182a3bf91f17fdf0ee86d559435d858b6685f0913189c353daf366ead13'
 frame(1);s.name='P04 · V04.1 / Upright';s.timeline_markers.clear();s.camera=None;camcol=o('01_Open').users_collection[0];camcol.name='04 │ P04 · Upright'
 for ob in list(s.objects):
  if ob.type=='CAMERA':bpy.data.objects.remove(ob,do_unlink=True);continue
  if ob.animation_data:ob.animation_data_clear()
  if ob.type=='LIGHT' and ob.data.animation_data:ob.data.animation_data_clear()
 for ob in phone:ob.hide_viewport=False;ob.hide_render=False
 ctx.view_layer.update();contact=o('03   Contact');node=next(n for n in contact.active_material.node_tree.nodes if n.label=='Ring centre Z');pivot=contact.matrix_local@V((0,0,node.inputs[1].default_value));print('RING',pivot)
 fixture=bpy.data.objects.new('M00 / Phone · Y rotation about ring',None);phone[0].users_collection[0].objects.link(fixture);fixture.parent=unit;fixture.location=pivot;fixture.empty_display_size=4;fixture.rotation_euler.y=-pi/2
 for ob in phone:
  assert ob.parent==unit;mat=ob.matrix_local.copy();ob.parent=fixture;ob.matrix_parent_inverse=M.Identity(4);ob.matrix_basis=M.Translation(-pivot)@mat
 angle=45;o('S00').rotation_euler.x=rad(angle);ctx.view_layer.update();shell=vs(o('01   Shell'));blade=vs(o('S02'));lo,hi=0,rad(60)
 for j in range(32):
  a=(lo+hi)/2;rot=M.Rotation(-a,3,'X');up=np.array(rot[2]);low=(shell@up).min();foot=(blade@up).min()
  if foot>low:lo=a
  else:hi=a
 assert abs(foot-low)<.0001;unit.rotation_quaternion=rot.to_quaternion();unit.location=(0,0,-low);ctx.view_layer.update();print('angle,screen',angle,90-degrees(a));cord();ctx.view_layer.update()
 # Blend only distant camera views of the floor into the studio sweep.
 nt=o('Desk /').active_material.node_tree;new=nt.nodes.new;link=nt.links.new;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');bs=out.inputs[0].links[0].from_node;wave=new('ShaderNodeMapRange');wave.location=(-440,460);wave.interpolation_type='SMOOTHERSTEP';wave.inputs[1].default_value=130;wave.inputs[2].default_value=480
 geo=next(n for n in nt.nodes if n.type=='NEW_GEOMETRY');length=new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-660,460);link(geo.outputs['Position'],length.inputs[0]);link(length.outputs[1],wave.inputs[0]);light=new('ShaderNodeLightPath');light.location=(-450,800);fac=new('ShaderNodeMath');fac.operation='MULTIPLY';fac.location=(-225,460);link(light.outputs[0],fac.inputs[0]);link(wave.outputs[0],fac.inputs[1]);bg=(.86,.92,.99,1);em=new('ShaderNodeEmission');em.inputs[0].default_value=bg;em.location=(0,450);mix=new('ShaderNodeMixShader');mix.location=(310,200);out.location=(550,180);link(fac.outputs[0],mix.inputs[0]);link(bs.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0]);nt=s.world.node_tree;new=nt.nodes.new;link=nt.links.new;out=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD');old=out.inputs[0].links[0].from_node;light=new('ShaderNodeLightPath');light.location=(-470,340);em=new('ShaderNodeBackground');em.inputs[0].default_value=bg;em.location=(-160,-240);mix=new('ShaderNodeMixShader');mix.location=(180,80);out.location=(420,80);link(light.outputs[0],mix.inputs[0]);link(old.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0])
 s.frame_start=1;s.frame_end=2;s.render.resolution_x=1440;s.render.resolution_y=1152;s.render.filepath='//01_状态渲染/Upright_';s.render.resolution_percentage=100;s.cycles.samples=12
 cloud=np.concatenate([vs(a,False) for a in s.objects if not a.hide_render and a.type in ('MESH','CURVE') and not a.name.startswith(('W02','Desk'))]);rig=o('Studio / Light');s.view_settings.exposure=.23
 for i,(az,el,span,lens,light) in enumerate([(37,4,185,89,12),(-137,16,184,85,2)],1):
  a=rad(az);e=rad(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));target=V((6,0,50));cd=bpy.data.cameras.new(labels[i-1]);cam=bpy.data.objects.new(labels[i-1],cd);camcol.objects.link(cam);cam.location=target+d*span*lens/36;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.4;cd.clip_end=30000;cam.hide_set(True);s.timeline_markers.new(cam.name,frame=i).camera=cam;rig.rotation_euler.z=a+rad(light);rig.keyframe_insert(data_path='rotation_euler',frame=i);cam['blade_deg']=angle;cam['screen_deg']=round(90-degrees(unit.rotation_quaternion.angle),3);ctx.view_layer.update();mat=np.array(cam.matrix_world.inverted());xyz=cloud@mat[:3,:3].T+mat[:3,3];uv=-xyz[:,:2]/xyz[:,2:]*lens/36;cx,cy=(uv.min(0)+uv.max(0))*.5;cd.shift_x=cx;cd.shift_y=cy-.01;print(cam.name,'bounds', (uv.max(0)-uv.min(0))*[1,1.25]);
  if i==1:s.camera=cam
 frame(2);frame(1)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera;ar.spaces.active.region_3d.view_perspective='CAMERA'
 info=bpy.data.texts.get('P04 | 阅读说明');info.clear();info.write('P04 V04.1｜竖放机身 × 横屏吸附 · 摆位试稿\n第 1 帧正面，第 2 帧背面。同一套模型，仅切换机位与灯光。\nM00 绕原机身磁环中心旋转手机；S00 控制支架。F 形态键为 132 mm 线材桌面收纳造型。\n不表示边充边放或稳定性实测。')

def validate():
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


