import bpy, bmesh, sys, math, hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix
from math import sin,cos,pi,radians,sqrt
from bisect import bisect_left
D=Path(__file__).resolve().parent;P=D.parent;ref=P.parent/'V02';src=ref/'02_制作记录';s=bpy.context.scene
assert bpy.app.background and Path(bpy.data.filepath)==ref/'P03_Cable_V02.blend'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest().upper()=='7E52A47F0BD3AE3BBA70D7C5C86578F1108A1F9081442FC20F963EDCD7D0FBE7'
variant=sys.argv[sys.argv.index('--')+1];assert variant=='C';deep=False;proof='proof' in sys.argv
s.frame_set(1);s.name='P03 / V02 '+variant
v2=(src/'p03.py').read_text(encoding='utf-8-sig');part=lambda a,b:v2[v2.index(a):v2.index(b,v2.index(a))]
def o(k):return next(ob for ob in s.objects if ob.name.startswith(k))
case=o('01   Shell');form=case.users_collection[0];cuts=o('C3 /').users_collection[0];ends=o('L01').users_collection[0];root=o('USB-C |');cams=o('A_Stowed').users_collection[0];black=o('L01').data.materials[0]
exec(part('def link(col,','def mat(n,'));exec(part('def cut(obj,','def cyl('))
for m in list(case.modifiers):
 if m.type=='BOOLEAN' and m.object.name.startswith(('C3 /','C6 /')):case.modifiers.remove(m)
for pr in ['L01','C3 /','C6 /','C7 /']:bpy.data.objects.remove(o(pr),do_unlink=True)
# B lateral position; A nesting height and shallow cavity profile.
X,Y,Z=(20.93,-2.7,-44.90)
# The aperture is an open-bottom swept envelope. The crown follows the neck;
# vertical rails give the rigid plug a straight escape path along -Z.
xs=[(-4.68-1.17*cos(i*pi/32),1.17*(1-sin(i*pi/32))) for i in range(17)]+[(x,0) for x in (-3.9,-3.2,-2.45,-1,0,1,2,3,4,4.85,5.24,5.43,5.53,5.58,5.612,5.63)]
xs+=[(5.64+1.68*(1-cos(i*pi/48)),0) for i in range(25)]+[(7.39+.19*k,0) for k in range(49)]
vs=[];fs=[]
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
for i,(x,sh) in enumerate(xs):
 u=ease((x-2.6)/5.6); r=2.86-.2*u-sh
 # Two-sided clearance flare only at the bottom of the deep version.
 a=math.acos(1-min(1,max(0,(x-5.64)/1.68)));f=ease((x-5.3)/2.02)
 top=.34-3.42*sin(a);rad=min(r-.018,.21+2.445*f);wide=1.12*math.exp(-((X+x-29.8)/3.20)**2) if deep else 0
 loop=[]
 for k in range(31):
  ang=k*pi/30;side=1 if k<=15 else -1
  if k==15:loop.append((0,top));continue
  loop.append((side*(r-rad)+rad*cos(ang),top-rad+rad*sin(ang)))
 bot=top-rad
 M=64 if deep else 20
 for side in [-1,1]:
  for k in (range(1,M+1) if side==-1 else range(M,0,-1)):
   z=bot+(-58-Z-bot)*k/M
   loop.append((side*(r+wide*ease((-z-5.95)/4.9)),z))
 N=len(loop);vs.extend([(X+x,Y+y,Z+z) for y,z in loop])
 if i:
  for j in range(N):
   p=(i-1)*N+j;q=(i-1)*N+(j+1)%N;
   if deep and j>=30:fs.extend([(p,q,q+N),(p,q+N,p+N)])
   else:fs.append((p,q,q+N,p+N))
fs.extend([tuple(range(N-1,-1,-1)),tuple(range(len(vs)-N,len(vs)))])
me=bpy.data.meshes.new('Dock / '+variant);me.from_pydata(vs,[],fs);me.update();assert not me.validate();me.materials.append(black)
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
for f in me.polygons:f.use_smooth=len(f.vertices)<=4
seat=link(cuts,'C3 / '+variant+' / Profiled saddle',me);cut(case,seat,variant+' / Matched opening')
well=slab('C6 / Retention pocket',X,Y,0,8.95,3.08,1.52,Z-.6,Z+7.06,black,cuts,.14);cut(case,well,variant+' / Tongue clearance')
lining=slab('L01 / Slot floor',X,Y,0,10.44,5.09,1.63,Z+.16,Z+.347,black,ends,.066);cut(lining,well,'Tongue clearance')
# Recompute only the Basis cable pose; free/phone keys, plug and body meshes are from the reference file.
neck_z=-5.84;rigid=[(V((X,Y,Z)),0)];draft=False
exec(part('LENGTH=132.','guides=[guide'))
g=guide(0);root.location=(X,Y,Z);root.keyframe_insert(data_path='location',frame=1)
def write_basis(ob,pts):
 k=ob.data.shape_keys.key_blocks[0];assert len(pts)==len(k.data)
 for vert,p in zip(k.data,pts):vert.co=p
 for vert,p in zip(ob.data.splines[0].points,pts):vert.co=(*p,1.)
 ob.data.update_tag()
write_basis(o('W01'),[p for p,n,v,a in g]);
for sign in (-1,1):
 for j in range(20):
  for offset in (-1,1):
   ob=o('W02 / %s.%02d.%s'%('A' if sign==1 else 'B',j,'a' if offset==1 else 'b'));pts=[]
   for p,n,v,a in g:
    theta=sign*a+2*pi*j/20+offset*.0387;rho=1.563+sign*.068*cos(20*a);pts.append(p+(v*cos(theta)+n*sin(theta))*rho)
   write_basis(ob,pts)
s.frame_set(2);s.frame_set(1);bpy.context.view_layer.update();print('POSITION',root.location[:],flush=True)
for frame,(label,az,el,centre,w) in enumerate([('Side',57,-22,(32,-2,-43),58),('Underside',21,-68,(28,-1,-49.6),46)],6):
 cd=bpy.data.cameras.new('Dock / '+label);cam=link(cams,'Dock / '+label,cd);a=radians(az);e=radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));cam.location=V(centre)+d*w*2.65;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cd.lens=95.4;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.35;cd.clip_end=1400;cam.hide_set(True);s.timeline_markers.new('Dock / '+label,frame=frame).camera=cam
 for ob in [root,o('Turntable')]:
  for prop in (['location','rotation_euler'] if ob==root else ['rotation_euler']):ob.keyframe_insert(data_path=prop,frame=frame)
 for ob in o('M01').users_collection[0].objects:
  for attr in ('hide_render','hide_viewport'):ob.keyframe_insert(data_path=attr,frame=frame)
 for ob in o('W01').users_collection[0].objects:
  for k in list(ob.data.shape_keys.key_blocks)[1:]:k.keyframe_insert(data_path='value',frame=frame)
s.frame_end=7
for act in bpy.data.actions:
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
info=bpy.data.texts.get('P03 | 阅读说明');info.write('\nV02 '+variant+' 融合版（A 的浅槽，B 的横向位置）：第 6 帧侧下方，第 7 帧底面。1–5 保留原机位。独立审稿版本，不用于机械公差验收。')
# Local fill for the inspection shots. Other views keep the original rig.
for name,pos,watts,width,height in [('Base', (18,5,-116),13800,46,22),('Mouth',(99,-29,-59),5600,42,48)]:
 lamp=bpy.data.lights.new('Slot / '+name,'AREA');lamp.shape='RECTANGLE';lamp.size=width;lamp.size_y=height;lamp.color=(.94,.97,1);light=link(o('Bottom').users_collection[0],'Slot / '+name,lamp);light.location=pos;light.rotation_euler=(V((25,-2.7,-49))-light.location).to_track_quat('-Z','Y').to_euler();light.hide_set(True)
 for i in (1,5,6,7):lamp.energy=watts if i>=6 else 0;lamp.keyframe_insert(data_path='energy',frame=i)
s.view_settings.exposure+=.46
# Accent only the new detail cameras, preserving previous shots.
for i in (1,5,6,7):
 if i==1:s.view_settings.exposure-=.46
 if i==6:s.view_settings.exposure+=.46
 s.view_settings.keyframe_insert(data_path='exposure',frame=i)
s.frame_set(6);bpy.context.view_layer.update();assert (root.location-V((X,Y,Z))).length<.0001
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera
if not proof:
 dest=P/('P03_Dock_'+variant+'.blend');assert not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
else:
 exec((D/'inspect_pose.py').read_text(encoding='utf-8-sig'),{'__file__':str(D/'inspect_pose.py')})



