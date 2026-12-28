import bpy,bmesh,sys,math,hashlib,json
from math import sin,cos,pi,radians as rad,degrees,sqrt
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree as BVH
from pathlib import Path
import numpy as np
s=bpy.context.scene;D=Path(__file__).resolve().parent;P=D.parent;out=P/'01_状态渲染';args=sys.argv[sys.argv.index('--')+1:];mode=args[0];dest=P/'P04_Stand_V04.blend';ctx=bpy.context;assert bpy.app.background
names=['01_Open','02_Portrait','03_Landscape','04_Wired','05_Connector','06_Screen']
def o(prefix):return next(a for a in s.objects if a.name.startswith(prefix))
def update(i):s.frame_set(i);ctx.view_layer.update()
def link(n,data=None,col=None):
 a=bpy.data.objects.new(n,data);(col or stage).objects.link(a);return a
def key(ob,prop,i):ob.keyframe_insert(data_path=prop,frame=i)
def getmesh(a):
 ev=a.evaluated_get(ctx.evaluated_depsgraph_get());mesh=ev.to_mesh();mesh.calc_loop_triangles();vs=[ev.matrix_world@v.co for v in mesh.vertices];ts=[tuple(t.vertices) for t in mesh.loop_triangles];ev.to_mesh_clear();return vs,ts
def tree(a):return BVH.FromPolygons(*getmesh(a),all_triangles=True)
def getverts(a):return np.array(getmesh(a)[0],dtype=float)
def look(a,p):a.rotation_euler=(V(p)-a.location).to_track_quat('-Z','Y').to_euler()
def solid(name,color,rough,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
def display():
 if not (D/'Dusk.png').exists():exec((D/'dusk.py').read_text(encoding='utf-8-sig'),{'__file__':str(D/'dusk.py')})
 ob=o('M03 /');mat=solid('Fixture / Dusk · landscape display',(.016,.019,.021),.24);nt=mat.node_tree;nodes=nt.nodes;ln=nt.links.new;bs=nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.13
 def make(t,x):a=nodes.new('ShaderNode'+t);a.location=(x,20);return a
 tc=make('TexCoord',-1100);sep=make('SeparateXYZ',-900);ln(tc.outputs['Generated'],sep.inputs[0]);flip=make('Math',-715);flip.operation='SUBTRACT';flip.inputs[0].default_value=1;ln(sep.outputs['Z'],flip.inputs[1]);vec=make('CombineXYZ',-520);ln(flip.outputs[0],vec.inputs['X']);ln(sep.outputs['X'],vec.inputs['Y']);tex=make('TexImage',-315);tex.image=bpy.data.images.load(str(D/'Dusk.png'));tex.image.pack();tex.image.filepath='//02_制作记录/Dusk.png';tex.extension='EXTEND';ln(vec.outputs[0],tex.inputs[0]);ln(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.12;ob.data.materials[0]=mat

def guide(wired):
 # x points upwards in landscape. The loop bends outboard of the phone's lower edge.
 def sample(g):
  if not wired:pts=[[38.28,-2.7,-29],[58,-2.7,-29],[55,18,-32],[44,26+g,-36],[33,34+2*g,-40],[18,34+2*g,-64],[32,20+g,-67],[46,6,-70],[54,-2.7,-50.74],[35.69,-2.7,-50.74]]
  else:pts=[[38.28,-2.7,-29],[58,-2.7,-29],[61+g,-3,-44],[61+g,-5,-61],[61+g,-7,-78],[56+g,-12,-93-g],[43,-13,-93-g],[30,-14,-93-g],[29,-13.7,-71.51],[14.76,-13.7,-71.51]]
  pts=np.array(pts);t=np.linspace(0,1,1153)[:,None];B=np.hstack([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]);p=np.concatenate([(B@pts[j:j+4])[int(j>0):] for j in range(0,len(pts)-1,3)]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return p,d
 lo,hi=-9,26
 for j in range(32):
  g=(lo+hi)/2;p,d=sample(g)
  if d[-1]<132:lo=g
  else:hi=g
 assert abs(d[-1]-132)<.001,(d[-1],g)
 ds=np.linspace(0,132,2361);p=np.stack([np.interp(ds,d,a) for a in p.T],axis=1);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.cross(t,[0,1,0]);n/=np.linalg.norm(n,axis=1)[:,None];v=np.cross(n,t);a=ds[:,None]*.67
 print('Loop',wired,'g',g,'tip',p[-1],'radius',.05593/np.linalg.norm(np.diff(t,axis=0),axis=1).max(),flush=True);return p,n,v,a

def add_cords():
 guides=[guide(w) for w in [False,True]]
 for ob in list(o('W01').users_collection[0].objects):
  if not ob.name.startswith(('W01','W02')):continue
  keys=ob.data.shape_keys;keys.animation_data_clear()
  for k in list(keys.key_blocks)[1:]:k.value=0
  for idx,(p,n,v,a) in enumerate(guides):
   if ob.name.startswith('W02'):
    sig,j,offset=ob.name.split(' / ')[1].split('.');sign=1 if sig=='A' else -1;theta=sign*a+2*pi*int(j)/20+(1 if offset=='a' else -1)*.0387;rho=1.563+sign*.068*np.cos(20*a);points=p+(v*np.cos(theta)+n*np.sin(theta))*rho
   else:points=p
   sk=ob.shape_key_add(name=['D · Landscape','E · Landscape USB-C'][idx],from_mix=False);sk.data.foreach_set('co',np.asarray(points,dtype='f').reshape(-1))
  for i,k in enumerate([0,0,3,4,4,4],1):
   for j in [3,4]:
    sk=keys.key_blocks[j];sk.value=float(k==j);key(sk,'value',i)

def solve(angle,land,phone):
 # Use world contact of real evaluated surfaces, not the axis-aligned bounding box.
 p=V((0,8.96,11.44));rx=M.Rotation(rad(angle),3,'X');q=M.Rotation(-pi/2 if land else 0,3,'Y');b=(verts['S02']-np.array(p))@np.array(rx).T+np.array(p);items=['01   Shell','D01 /','D02 /','D04 /','D05 /']+(['M01','M02','M03'] if phone else [])
 lo,hi=0,rad(54)
 for _ in range(29):
  a=(lo+hi)/2;R=M.Rotation(-a,3,'X')@q;up=np.array(R[2]);levels={k:float((verts[k]*up).sum(axis=1).min()) for k in items};low=min(levels.values());base=(b*up).sum(axis=1).min()
  if base>low:lo=a
  else:hi=a
 assert abs(base-low)<.0001;print('CONTACT',angle,'lean',round(degrees(a),3),{k:round(x-low,3) for k,x in levels.items()},flush=True);return R,-low,degrees(a)

def stage_lights():
 bpy.ops.mesh.primitive_plane_add(size=24000);floor=ctx.object;floor.name='Desk / Matte pearl';floor.data.materials.append(solid('Desk / cool porcelain',(.365,.402,.438),.68))
 for c in list(floor.users_collection):c.objects.unlink(floor)
 stage.objects.link(floor);floor.hide_set(True)
 s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
 nt=floor.data.materials[0].node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.67,.76,.86,1);geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(-780,-420);length=nt.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-570,-420);ramp=nt.nodes.new('ShaderNodeMapRange');ramp.location=(-360,-420);ramp.interpolation_type='SMOOTHERSTEP';ramp.inputs[1].default_value=80;ramp.inputs[2].default_value=440;ramp.inputs[3].default_value=.015;ramp.inputs[4].default_value=.74;nt.links.new(geo.outputs['Position'],length.inputs[0]);nt.links.new(length.outputs['Value'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Emission Strength'])
 rig=link('Studio / Light direction');rig.empty_display_size=5;rig.hide_set(True)
 for name,loc,wh,power,tint in [('Window',(-166,-160,255),(195,160),730000,(1,.95,.90)),('Edge',(55,147,177),(145,52),580000,(.91,.96,1)),('Rim',(170,-30,112),(28,158),153000,(.83,.91,1)),('Bounce',(0,-170,80),(124,108),73000,(1,1,1))]:
  la=bpy.data.lights.new(name,'AREA');la.shape='RECTANGLE';la.size,la.size_y=wh;la.energy=power;la.color=tint;light=link(name,la);light.parent=rig;light.location=loc;look(light,(0,5,48));light.hide_set(True)
 la=bpy.data.lights.new('Shoulder rake','AREA');la.shape='RECTANGLE';la.size=21;la.size_y=40;light=link('Hinge softbox',la);light.location=(140,35,91);look(light,(69,0,38));light.hide_set(True)
 for fi in range(1,7):la.energy=16200 if fi==5 else 0;key(la,'energy',fi)
 return rig

def camera(i,az,el,focus,span,rig):
 a=rad(az);e=rad(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));label=names[i-1];cd=bpy.data.cameras.new(label);cam=link(label,cd,cams);cam.location=V(focus)+d*span*2.35;look(cam,focus);cd.lens=84.6;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.4;cd.clip_end=30000;cam.hide_set(True);s.timeline_markers.new(label,frame=i).camera=cam;rig.rotation_euler.z=a+rad([0,9,-12,5,-6,15][i-1]);key(rig,'rotation_euler',i);return cam

def build():
 global unit,stage,cams,verts
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='cfe1786b6919114acf675209c74bea39c2d59efdb22783f46fe0d3c8a9c738b9'
 s.name='P04 / Folding stand · V04';update(1);s.timeline_markers.clear();s.camera=None;cams=o('D01_Closed').users_collection[0];cams.name='04 │ P04 · 6 shots';stage=bpy.data.collections.new('11 │ Desk · P04');s.collection.children.link(stage)
 root=o('USB-C |');hinge=o('S00');hinge.name='S00 / Pivot X · open';phone=list(o('M01').users_collection[0].objects);plugwired=V((0,-13.7,-65.67));hinge.animation_data_clear();hinge.rotation_euler=(0,0,0);hinge.users_collection[0].name='02 │ 支架 · V03.1';
 for ob in phone:ob.hide_viewport=False;ob.hide_render=False
 ctx.view_layer.update();verts={k:getverts(o(k)) for k in ['01   Shell','D01 /','D02 /','D04 /','D05 /','S02','M01','M02','M03']};update(1);plugpark=root.location.copy()
 for ob in list(s.objects):
  if ob.type in ['CAMERA','LIGHT'] or ob.name.startswith(('Turntable','Backdrop')):bpy.data.objects.remove(ob,do_unlink=True)
 s.animation_data_clear();s.view_settings.exposure=.12
 unit=link('P04 / Assembly');unit.empty_display_size=6;unit.rotation_mode='QUATERNION';unit.hide_set(True)
 for ob in list(s.objects):
  if ob!=unit and ob.parent==None:ob.parent=unit
 for ob in phone+[root]:ob.animation_data_clear()
 display();add_cords();rig=stage_lights();s.frame_start=1;s.frame_end=6
 states=[(54,False,False),(55,False,True),(72,True,True),(72,True,True),(72,True,True),(72,True,True)]
 angles=[(149,20,(24,6,43),172),(-111,14,(18,16,64),202),(-148,22,(3,17,47),179),(139,23,(2,18,43),177),(124,22,None,56),(39,22,(-1,6,46),193)]
 for i,(ang,land,show) in enumerate(states,1):
  R,z,tilt=solve(ang,land,show);unit.location=(0,0,z);unit.rotation_quaternion=R.to_quaternion();key(unit,'location',i);key(unit,'rotation_quaternion',i);hinge.rotation_euler.x=rad(ang);key(hinge,'rotation_euler',i);root.location=plugwired if i in (4,5,6) else plugpark;root.rotation_euler=(0,0,0);key(root,'location',i);key(root,'rotation_euler',i)
  for ob in phone:
   ob.hide_render=ob.hide_viewport=not show;key(ob,'hide_render',i);key(ob,'hide_viewport',i)
  az,el,focus,span=angles[i-1];focus=focus if focus else R@V((8,-12,-67))+unit.location;cam=camera(i,az,el,focus,span,rig);cam['blade_deg']=ang;cam['lean_deg']=round(tilt,3)
  if i==1:s.camera=cam
 for act in bpy.data.actions:
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
 s.render.resolution_x=1440;s.render.resolution_y=1152;s.render.resolution_percentage=100;s.cycles.samples=12;s.cycles.use_denoising=True;s.render.use_persistent_data=True;s.cycles.max_bounces=5;s.render.film_transparent=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath='//01_状态渲染/P04_';update(2);update(1)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
 bpy.ops.object.select_all(action='DESELECT');ctx.view_layer.objects.active=hinge
 info=bpy.data.texts.get('P04 V03.1 | 阅读说明');info.name='P04 | 阅读说明';info.clear();info.write('P04 V04｜从 P04 V03.1 另存。左右键切换，非连续运动。\n1 独立展开 2 竖屏 3 横屏 4 横屏有线 5 USB-C 接口 6 横屏有线正面。第 4、5 和 6 帧共用姿态。\nS00 控制支架，P04 / Assembly 控制整体。按模型实际接触位置摆放，非力学仿真。手机仅作比例示意。C 版弯头、线长和 V03.1 支架板、内衬、转轴中心不变。横屏的曲线为另设的静态形态键，非物理模拟。\n')

def center():
 for i in [1,2,3,4,6]:
  update(i);cam=s.camera;mat=np.array(cam.matrix_world.inverted());cloud=[getverts(a) for a in s.objects if not a.hide_render and a.type in ('MESH','CURVE') and not a.name.startswith(('W02','Desk'))];xyz=np.concatenate(cloud)@mat[:3,:3].T+mat[:3,3];uv=-xyz[:,:2]/xyz[:,2:]*2.35
  cx,cy=(uv.min(axis=0)+uv.max(axis=0))*.5;cam.data.shift_x=float(cx);cam.data.shift_y=float(cy)-.009
  print('Bounds',i,uv.max(axis=0)-uv.min(axis=0))
 update(1)
def check():
 hinge=o('S00');blade=o('S02');body=o('01   Shell');core=o('W01');phone=o('M01');root=o('USB-C |');unit=o('P04 / Assembly');bad=[]
 for i in range(1,7):
  update(i);assert s.camera.name==names[i-1] and phone.hide_render==(i==1)
  print('Frame',i,s.camera.name,'angle',s.camera['blade_deg'],'lean',s.camera['lean_deg'],flush=True)
  if i==5:continue
  obs=[a for a in s.objects if not a.hide_render and a.type in ('MESH','CURVE','FONT') and not a.name.startswith(('W02','Desk'))]
  dg=ctx.evaluated_depsgraph_get();floors=[];cloud=[]
  for a in obs:
   vs=getverts(a);vmin=vs[:,2].min();floors.append((float(vmin),a.name));cloud.append(vs)
  print('feet',[(n,round(z,4)) for z,n in sorted(floors)[:5]],flush=True)
  if min(floors)[0]<-.003 or abs(next(z for z,n in floors if n==blade.name))>.003:bad.append((i,'contact',sorted(floors)[:2]))
  mat=np.array(s.camera.matrix_world.inverted());xyz=np.concatenate(cloud)@mat[:3,:3].T+mat[:3,3];uv=(-xyz[:,:2]/xyz[:,2:]*2.35-np.array([s.camera.data.shift_x,s.camera.data.shift_y]))*np.array([1,1.25])+.5;print('Framing',uv.min(axis=0),uv.max(axis=0),flush=True)
  if uv.min()<.02 or uv.max()>.98:bad.append((i,'crop'))
  t=tree(blade)
  for b in [body,o('S01'),o('S04'),o('S05')]+([] if phone.hide_render else [phone]):
   if t.overlap(tree(b)):bad.append((i,'blade hits',b.name))
  keys=core.data.shape_keys.key_blocks;k=[0,0,3,4,4,4][i-1];assert all(abs(keys[j].value-float(j==k))<.0001 for j in range(1,5));p=[core.matrix_world@v.co for v in keys[k].data];dist=sum((a-b).length for a,b in zip(p[1:],p));err=(p[-1]-root.matrix_world@V((14.76,0,-5.84))).length;print('cable',dist,'seat error',err,'min Z inc braid',min(v.z for v in p)-1.73,flush=True)
  if abs(dist-132)>.015 or err>.001:bad.append((i,'cord length or seat'))
  for b in [body,blade]+([] if phone.hide_render else [phone,o('M02')]):
   tr=tree(b);sep=min(tr.find_nearest(v)[3] for v in p);print(b.name,'cord centre clearance',round(sep,2))
   if sep<1.73:bad.append((i,'cable hit',b.name,sep))
 print('PROBLEMS',bad,flush=True);update(1);return bad

def render():
 draft=mode=='draft';s.render.resolution_percentage=34 if draft else 100;s.cycles.samples=4 if draft else 12
 if draft:
  for ob in list(o('W01').users_collection[0].objects):
   if ob.name.startswith('W02'):ob.hide_render=True
 for i in ([int(n) for n in args[1:]] or [1,2,3,4,5,6]):
  update(i);assert s.camera.name==names[i-1];s.render.filepath=str((D if draft else out)/(names[i-1]+'.png'));print('Rendering',i,flush=True);bpy.ops.render.render(write_still=True)
if mode not in ['render','verify','validate']:build();center()
else:assert Path(bpy.data.filepath)==dest
errors=check() if mode not in ['render','draft'] else []
if mode in ['validate','verify']:
 assert not errors
 exec((D/'clearance.py').read_text(encoding='utf-8-sig'))
if mode=='save':
 update(2)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera
 assert not errors and not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
if mode in ['draft','render']:
 if mode=='render':assert not errors
 render()







