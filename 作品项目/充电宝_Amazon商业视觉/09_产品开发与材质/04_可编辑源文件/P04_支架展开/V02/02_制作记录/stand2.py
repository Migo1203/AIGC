import bpy,bmesh,sys,math,hashlib
from math import sin,cos,pi,radians as rad,sqrt,tan
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree as B
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent;dst=P/'P04_Stand_V02.blend';ctx=bpy.context;s=ctx.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
names=['D01_Closed','D02_Concealed','D03_Inside','D04_Lift'];angles=[0,36,72,0];pivot=V((0,8.96,11.44))
def o(prefix):return next(a for a in s.objects if a.name.startswith(prefix))
def update(i):s.frame_set(i);ctx.view_layer.update()
def key(a,prop,i):a.keyframe_insert(data_path=prop,frame=i)
def look(a,p):a.rotation_euler=(V(p)-a.location).to_track_quat('-Z','Y').to_euler()
def link(name,dat,col):
 a=bpy.data.objects.new(name,dat);col.objects.link(a);return a
def mesh(name,verts,faces,mat,col):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(m);bm.free();m.materials.append(mat);a=link(name,m,col)
 for f in m.polygons:f.use_smooth=True
 return a
def loft(name,rows,mat,col):
 n=len(rows[0]);k=len(rows);v=sum(rows,[]);f=[list(range(n))[::-1],list(range((k-1)*n,k*n))]
 for j in range(k-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
 a=mesh(name,v,f,mat,col);a.data.polygons[0].use_smooth=False;a.data.polygons[1].use_smooth=False;return a
def outline(w,lo,hi,r,y,d=0,scoop=0,lift=0):
 # continuous rounded perimeter, with dense samples across the bottom edge
 pts=[];rx=w-r
 for j,(cx,cz) in enumerate([(rx,hi-r),(-rx,hi-r),(-rx,lo+r),(rx,lo+r)]):
  rr=r if j>1 else r-2.15;cx=cx if j>1 else math.copysign(w-rr,cx);cz=cz if j>1 else hi-rr
  for a in np.linspace(j*pi/2,(j+1)*pi/2,29):pts.append((cx+(rr-d)*cos(a),y,cz+(rr-d)*sin(a)))
  if j==2:
   for x in np.linspace(-rx,rx,121)[1:-1]:
    u=min(1,abs(x)/6.8);g=cos(u*pi/2)**2;h=cos(max(0,min(1,(abs(x)-4)/3.8))*pi/2)**2
    pts.append((x,y,lo+d-scoop*g+lift*h))
 return pts
def rim(y0,y1,r0,r1,n=10):
 return [(y0+r0*(1-cos(t)),r0*(1-sin(t))) for t in np.linspace(0,pi/2,n+1)]+[(y1-r1*(1-sin(t)),r1*(1-cos(t))) for t in np.linspace(0,pi/2,n+1)]
def prism(name,x,pts,mat,col):
 a=loft(name,[[(k,y,z) for y,z in pts] for k in [-x,x]],mat,col);return a
def circle(r):return [(pivot.y+r*cos(t),pivot.z+r*sin(t)) for t in np.arange(96)*pi/48]
def boolean(a,b,op='DIFFERENCE',apply=True):
 md=a.modifiers.new(op+' • '+b.name,'BOOLEAN');md.operation=op;md.object=b;md.solver='EXACT';ctx.view_layer.update()
 if apply:
  ctx.view_layer.objects.active=a;bpy.ops.object.modifier_apply(modifier=md.name);bpy.data.objects.remove(b,do_unlink=True)
 return md
def normals(a):
 for f in a.data.polygons:
  if abs(f.normal.x)>.9999999 or abs(f.normal.y)>.9999999:f.use_smooth=False
 a.data.update()
def geometry():
 global blade,hinge,liner,case,axle
 case=o('01   Shell');cuts=o('C1 /').users_collection[0];parts=o('S02').users_collection[0];metal=o('S02').active_material;dark=bpy.data.materials.get('07 / Soft graphite').copy();dark.name='Satin • Integral hinge bed';bs=dark.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.64;bs.inputs['Specular IOR Level'].default_value=.18;body=case.active_material
 hinge=o('S00');hinge.animation_data_clear();hinge.location=pivot;hinge.name='S00 / Inboard pivot · 0–72°';hinge.empty_display_size=2
 for n in ['S01','S02','S03']:bpy.data.objects.remove(o(n),do_unlink=True)
 # Recess with one continuous 13.6 mm wide scallop in the pocket wall.
 old=o('C1 /');rows=[outline(11.8,-39.6,13,3.85,y) for y in [7.20,8.16]]
 for t in np.linspace(0,1,37)[1:]:
  y=8.16+1.44*(.5-.5*cos(pi*t));d=.065*t**7;rows.append(outline(11.8,-39.6,13,3.85,y,-d,2.735*t**1.45))
 rows.append(outline(11.8,-39.6,13,3.85,11,-.065,2.735));seat=loft('C1 / Recess + thumb ramp',rows,body,cuts);seat.hide_render=True;seat.hide_set(True);seat.display_type='WIRE';case.modifiers['C1 / Stand'].object=seat;bpy.data.objects.remove(old,do_unlink=True)
 # variable reverse bevel at the toe
 rows=[]
 for y,d in sorted(rim(8.05,9.588,.245,.175,16)+[(v,0) for v in np.linspace(8.32,8.97,14)]):
  l=.91*max(0,1-(y-8.05)/.89)**1.55;rows.append(outline(11.5,-39.3,12.7,3.55,y,d,0,l))
 blade=loft('S02 / Leaf • 52 × 23',rows,metal,parts)
 # slender full-depth pocket liner; hinge bearing integrated into liner
 liner=loft('S01 / Integrated bed & bearing',[outline(11.72,-39.52,12.92,3.77,y,d) for y,d in rim(7.21,7.365,.035,.063,6)],dark,parts)
 # Solid canted neck, sweep sector relieved from inside of blade. Hub envelopes journal.
 pts=[(pivot.y+dy,pivot.z+dy*tan(rad(36))+w) for dy,w in [(-1.68,-.215),(-1.68,.215),(0,.215),(0,-.215)]]
 stem=prism('Neck',5,pts,dark,parts);hub=prism('Bearing housing',5.42,circle(.381),dark,parts)
 for f in stem.data.polygons:f.use_smooth=False
 boolean(stem,hub,'UNION');boolean(liner,stem,'UNION');boolean(liner,prism('Hollow bearing',5.64,circle(.224),dark,parts))
 # Sector sides tangent to a larger radius than the bearing at all angles.
 pts=[(8.0,10.405),(8.0,12.475),(8.94,11.835),(8.94,11.045)]
 sector=prism('Travel envelope',5.09,pts,metal,parts)
 for f in sector.data.polygons:f.use_smooth=False
 boolean(blade,sector);boolean(blade,prism('Hood clearance',5.48,circle(.445),metal,parts));boolean(blade,prism('Blind bores',7.32,circle(.216),metal,parts))
 axle=prism('S04 / Captive spindle • Ø0.38',7.2,circle(.19),dark,parts);normals(blade);normals(liner)
 blade.parent=hinge;blade.location=-pivot;hinge.rotation_euler=(0,0,0);blade['length_mm']=52.;blade['width_mm']=23.;blade['gap_mm']=.30
 # Retain the uninterrupted grip. Tighten the contact reveal to 0.26 and OLED aperture to a 0.16 bezel reveal.
 for v in o('03   Contact').data.vertices:
  if v.co.y> -9.167:v.co.y=-9.167+(v.co.y+9.167)*(.427/.362)
 for v in o('02   Reveal').data.vertices:v.co.y=-8.739+(v.co.y+8.82)*(.258/.35)
 glass=o('D02');glass.scale.x*=7.5/7.6;glass.scale.z*=27.68/27.9
 # Inset bevel seat rather than overlapping the bezel with the lens.
 ctx.view_layer.update();boolean(o('D01'),glass,apply=False)
 ctx.view_layer.update()

def prepare():
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='433b98b77bcc71c621e8d6d663a793756c9d249e1a9c232645e4b5de869a60aa'
 update(1);cams=o('A_Stowed').users_collection[0];lights=o('Key').users_collection[0];s.timeline_markers.clear();s.camera=None;s.animation_data_clear();s.name='P04 / Stand V02 · Design review';cams.name='04 │ V02 · review cameras'
 for a in list(s.objects):
  if a.type in ('CAMERA','LIGHT') or a.name.startswith('Turntable'):bpy.data.objects.remove(a,do_unlink=True);continue
  if a.animation_data:a.animation_data_clear()
  if a.type in ['CURVE','MESH'] and a.data.shape_keys:a.data.shape_keys.animation_data_clear()
  if a.name.startswith('M0'):a.hide_render=True;a.hide_viewport=True
 geometry();s.frame_start=1;s.frame_end=4
 shots=[((30.5,0,0),(0,1,0),165),((0,9,9.65),(-.72,1,1.06),35),((0,20,-11),(1.32,1,-.82),99),((0,9,-38.8),(.32,1,-.83),32)]
 for i,(point,dir,w) in enumerate(shots,1):
  label=names[i-1];c=bpy.data.cameras.new(label);a=link(label,c,cams);c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.lens=99;c.clip_start=.15;c.clip_end=5000;a.location=V(point)+V(dir).normalized()*w*2.75;look(a,point);a.hide_set(True);s.timeline_markers.new(label,frame=i).camera=a
  if i==1:s.camera=a;c.type='ORTHO';c.ortho_scale=w
  hinge.rotation_euler.x=rad(angles[i-1]);key(hinge,'rotation_euler',i)
 for act in bpy.data.actions:
  if act==hinge.animation_data.action:
   for layer in act.layers:
    for strip in layer.strips:
     for bag in strip.channelbags:
      for curve in bag.fcurves:
       for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
 s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.42
 def lamp(name,loc,wh,power,col=(1,1,1),aim=(0,0,0)):
  la=bpy.data.lights.new(name,'AREA');la.shape='RECTANGLE';la.size,la.size_y=wh;la.energy=power;la.color=col;a=link(name,la,lights);a.location=loc;look(a,aim);a.hide_set(True)
 lamp('Window',(115,132,132),(138,165),535000,(1,.97,.935));lamp('Long strip',(-68,47,84),(32,166),148000,(.86,.93,1));lamp('Rim',(75,-42,28),(35,175),255000,(.9,.95,1));lamp('Lower bounce',(35,61,-123),(108,60),137000,(.91,.95,1));lamp('Fold',(-95,15,-49),(37,105),67000,(.94,.97,1));lamp('Rake',(92,44,-84),(52,64),63000);lamp('Ceiling',(-24,200,-15),(85,170),124000)
 bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,-185,0),rotation=(pi/2,0,0));floor=ctx.object;floor.name='Backdrop • Fog';ma=bpy.data.materials.new('Backdrop / Silver mist');ma.use_nodes=True;bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.48,.51,.55,1);bs.inputs['Roughness'].default_value=.87;bs.inputs['Emission Color'].default_value=(.64,.678,.72,1);bs.inputs['Emission Strength'].default_value=1.25;floor.data.materials.append(ma);floor.hide_set(True)
 s.render.resolution_x=1600;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.film_transparent=False;s.render.use_persistent_data=True;s.view_settings.exposure=.17;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath='//01_结构审稿/P04_';update(2);update(1)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=2;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
 bpy.ops.object.select_all(action='DESELECT');ctx.view_layer.objects.active=hinge
 info=bpy.data.texts.get('P03 | 阅读说明') or bpy.data.texts.new('Instructions');info.name='P04 V02 | 阅读说明';info.clear();info.write('P04 V02 / BCAAA · 结构审稿\n左右键 1 背面  2 半开 36°  3 全开 72°  4 指槽。非连续动画。\nS00 控制旋转，S01 为固定内衬和轴座，S02 为隐藏轴孔的支架板，S04 为轴芯。\n本阶段无手机支撑姿态，不代表量产或承重验证。')
def getmesh(a):
 ob=a.evaluated_get(ctx.evaluated_depsgraph_get());me=ob.to_mesh();me.calc_loop_triangles();v=[ob.matrix_world@q.co for q in me.vertices];f=[tuple(q.vertices) for q in me.loop_triangles];ob.to_mesh_clear();return v,f
def tree(g):return B.FromPolygons(*g,all_triangles=True)
def audit():
 for i in range(1,5):
  update(i);print('frame',i,s.camera.name,o('S00').rotation_euler.x,flush=True);assert s.camera.name==names[i-1] and abs(o('S00').rotation_euler.x-rad(angles[i-1]))<.00001
 update(1);fixed=['01   Shell','S01','S04'];walls={};issues=[]
 for tag in fixed+['S02']:
  a=o(tag);v,f=getmesh(a);vals=np.array(v);print(a.name,vals.min(0),vals.max(0),flush=True);bm=bmesh.new();bm.from_mesh(a.evaluated_get(ctx.evaluated_depsgraph_get()).data);print('nonmanifold',sum(not e.is_manifold for e in bm.edges));assert all(e.is_manifold for e in bm.edges);bm.free()
  if tag=='S02':assert np.allclose(np.ptp(vals,axis=0)[[0,2]],[23,52]);break
  t=tree((v,f));
  for name,b in walls.items():
   if b.overlap(t):issues.append((tag,name))
  walls[tag]=t
 for deg in range(73):
  R=M.Rotation(rad(deg),3,'X');tr=tree(([R@(q-pivot)+pivot for q in v],f))
  for tag,w in walls.items():
   if tr.overlap(w):
    issues.append((deg,tag,len(tr.overlap(w))))
    if deg in [54,72]:
     pts=np.array([R@(v[j]-pivot)+pivot for i,k in tr.overlap(w) for j in f[i]]);print('hits',deg,pts.min(0),pts.max(0),pts[::120][:5],flush=True)
 print('Intersections',issues,flush=True)
 for x in [0,3.4,6.8]:
  print('scoop',x,[(z,round(walls['01   Shell'].ray_cast((x,13,z),(0,-1,0))[0].y,3)) for z in [-39.7,-40,-41,-42,-42.5]])
 assert not issues
 # Verify visibility of the spindle at each review angle through the actual camera.
 for i in [1,2,3,4]:
  update(i);R=M.Rotation(rad(angles[i-1]),3,'X');cover=tree(([R@(q-pivot)+pivot for q in v],f));eye=s.camera.matrix_world.translation;testpoints=[pivot+V((x,0,0)) for x in [-5.45,-5.05,0,5.05,5.45]]
  for point in testpoints:
   direction=(eye-point).normalized();hits=[b.ray_cast(point,direction)[3] for b in [cover,walls['S01'],walls['01   Shell']]];assert any(h is not None and h>.19 for h in hits),(i,point,hits)
  print('axle masked',i)
 update(1)
 print('PASS: 0–72° in 1° steps, all stand components',flush=True)
if mode not in ('verify','render'):prepare()
else:assert Path(bpy.data.filepath)==dst
if mode!='render':audit()
if mode=='save':
 assert not dst.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
if mode in ['render','draft']:
 draft=mode=='draft'
 if draft:
  s.render.resolution_percentage=43;s.cycles.samples=4
  for a in s.objects:
   if a.name.startswith('W02'):a.hide_render=True
 for i in ([int(x) for x in args[1:]] or [1,2,3,4]):
  update(i);assert s.camera.name==names[i-1];s.render.filepath=str((D if draft else P/'01_结构审稿')/(names[i-1]+'.png'));print('render',i,flush=True);bpy.ops.render.render(write_still=True)





