# Blender 5.0 | run only in a NEW background process: blender -b --factory-startup -P P01.py -- draft
import bpy, bmesh, sys, math, json
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians
P=Path(__file__).resolve().parents[1]; D=P/'02_制作记录'; draft='draft' in sys.argv
assert bpy.app.background and not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='P01  /  Form study 01';u=s.unit_settings;u.system='METRIC';u.scale_length=.001;u.length_unit='MILLIMETERS'
# Coordinates: +Z upright. -Y = magnetic face. X is viewer right when facing the contact plane. All units mm.
W,H,T,R=68.0,108.0,19.2,11.5
A,B,F=W/2,H/2,T/2
spine=13.; shoulder=1.75; back_end=43.; cap=.32*W

def collection(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
form=collection('01 │ 机身  ·  Surface'); guides=collection('02 │ 占位片  ·  Blockouts'); layout=collection('03 │ 出线定位  ·  Guides only'); cameras=collection('04 │ 六机位  ·  01—06'); studio=collection('05 │ 白模照明  ·  Clay')
def link(col,n,data):
 o=bpy.data.objects.new(n,data);col.objects.link(o);return o

def clay(n,rgb,r):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True;bs=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=r;return m
body=clay('Clay 01 | Shell',(.65,.68,.72),.295); face=clay('Clay 02 | Contact',(.77,.795,.82),.51); joint=clay('Clay 03 | Shadow',(.17,.19,.22),.54); patch=clay('Clay 04 | Reserved',(.47,.496,.523),.48)
# CCW in XZ when seen from the front. One common topology for all loft profiles.
def border(a,b,r,steps=28):
 assert min(a,b)>r>0
 xy=[]
 for j,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  cx,cz=sx*(a-r),sz*(b-r)
  for k in range(steps+1):
   t=pi*.5*(j+k/steps);xy.append((cx+r*cos(t),cz+r*sin(t)))
  # intermediate edge verts give the continuous shoulder enough geometry for curvature edits
  x0,z0=xy[-1];x1,z1=[(-a+r,b),(-a,-b+r),(a-r,-b),(a,b-r)][j]
  for k in range(1,9):xy.append((x0+(x1-x0)*k/9,z0+(z1-z0)*k/9))
 return xy

def loft(name,profiles,mat,col=form,side=False,loc=(0,0,0)):
 v=[];fs=[]
 for i,(y,a,b,r) in enumerate(profiles):
  loop=border(a,b,r);n=len(loop);v.extend((x,y,z) for x,z in loop)
  if i:
   for j in range(n):
    x=(i-1)*n+j;q=(i-1)*n+(j+1)%n;fs.append((x,x+n,q+n,q))
 fs += [tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],fs);mesh.update();assert not mesh.validate(verbose=True)
 bm=bmesh.new();bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); assert all(e.is_manifold for e in bm.edges);assert abs(bm.calc_volume())>0.00001;bm.to_mesh(mesh);bm.free(); mesh.update();o=link(col,name,mesh); o.location=loc
 if side:o.rotation_euler.z=-pi/2
 for f in mesh.polygons:f.use_smooth=len(f.vertices)==4
 mesh.materials.append(mat);o['status']='P01 / study only';return o

def rounded(name,a,b,r,y0,y1,fil,m,col=form,side=False,loc=(0,0,0)):
 assert y1-y0>2*fil
 sections=[]
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-sin(t));sections.append((y0+fil*(1-cos(t)),a-d,b-d,r-d))
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-cos(t));sections.append((y1-fil+fil*sin(t),a-d,b-d,r-d))
 return loft(name,sections,m,col,side,loc)

# Front: one planar cap with a shallow fine lip. Body: vertical screen band blended into an elliptical back.
y0=-F+1.12; sections=[]
for j in range(15):
 t=j*pi/28;d=1.13*(1-sin(t));sections.append((y0+1.13*(1-cos(t)),A-d,B-d,R-d))
sections+=[(-4.9,A,B,R),(-1,A,B,R),(shoulder-.2,A,B,R)]
for j in range(57):
 t=j*pi/112;h=1-cos(t);sections.append((shoulder+(F-shoulder)*sin(t), A-(A-spine)*h, B-(B-back_end)*h,R-(R-4.2)*h))
case=loft('01   Shell  /  连续握持曲面',sections,body);case['grip_curve']='elliptical • 21 mm run / 7.85 mm rise';case['test_envelope_mm']=[W,H,T]
seal=rounded('02   Reveal  /  接触面分界',A-1.48,B-1.48,R-1.48,-F+.78,y0+.01,.08,joint)
front=rounded('03   Contact  /  平整磁吸面',A-1.17,B-1.17,R-1.17,-F,-F+.795,.362,face)
# Guide areas are surface patches, not hinges, real screens or openings. Do not cut shell in P01.
stand=rounded('G1   支架范围  /  32% width',cap/2,35.8,3.25,F-.015,F+.09,.044,patch,guides,False,(0,0,-4.3))
screen=rounded('G2   侧屏范围  /  Left',3.8,13.95,2.85,-A-.091,-A+.015,.046,patch,guides,True,(0,-2.72,26.67))
for n,loc in [('G3   固定端参考点 · 非开孔',(A,-2.7,-29)),('G4   收纳方向参考点 · 非开孔',(A-1.54,-2.7,-48.15))]:
 o=link(layout,n,None);o.empty_display_type='CIRCLE';o.empty_display_size=2.12;o.rotation_euler.y=pi/2;o.location=loc;o.hide_render=True;o.show_in_front=True
layout.hide_render=True;layout.hide_viewport=True
s.world=bpy.data.worlds.new('White room');s.world.color=(.085,.098,.113)
# Studio follows each review viewpoint. The product never moves.
axis=link(studio,'Turntable | light rig',None);axis.empty_display_size=4
for n,loc,w,h,pow,c in [('Key',(69,-93,125),116,130,417000,(1,.98,.94)),('Strip',(-102,12,15),23,168,47500,(.90,.95,1)),('Hair',(44,96,92),100,68,255000,(.92,.96,1)),('Fill',(-60,-98,-80),125,86,54000,(.82,.90,1))]:
 l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=pow;l.color=c; ob=link(studio,n,l);ob.parent=axis;ob.location=loc;ob.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
shots=[('01_Front',0,0),('02_Back',180,0),('03_Left',-90,0),('04_Right',90,0),('05_Contact45',-45,18),('06_Grip45',135,18)]
s.frame_start=1;s.frame_end=6; s.render.engine='CYCLES';s.cycles.samples=6 if draft else 32;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.film_transparent=True;s.render.resolution_x=1080;s.render.resolution_y=1350;s.render.resolution_percentage=32 if draft else 100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.filepath='//01_六视角/review_'
views=[]
for i,(n,a,e) in enumerate(shots,1):
 d=bpy.data.cameras.new(n);cam=link(cameras,n,d);r=335;az=radians(a);el=radians(e);cam.location=(r*sin(az)*cos(el),-r*cos(az)*cos(el),r*sin(el));cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();d.clip_start=.5;d.clip_end=1200;d.display_size=16
 if i<=4:d.type='ORTHO';d.ortho_scale=127
 else:d.lens=84;d.sensor_height=36;d.sensor_fit='VERTICAL'
 marker=s.timeline_markers.new(n,frame=i);marker.camera=cam;views.append(cam);axis.rotation_euler.z=az;axis.keyframe_insert(data_path='rotation_euler',index=2,frame=i)
s.frame_set(6);s.camera=views[-1]; bpy.context.view_layer.objects.active=case
for o in list(studio.objects)+list(cameras.objects):o.hide_set(True)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.clip_start=.2;sp.clip_end=1800;sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH';sp.shading.curvature_ridge_factor=1.25;sp.shading.curvature_valley_factor=1.3;sp.region_3d.view_location=(0,0,0);sp.region_3d.view_distance=202;sp.region_3d.view_rotation=views[-1].rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
info=bpy.data.texts.new('P01 | 阅读说明');info.write('P01  ·  机身白模 V01\n帧 1–4：前、背、左、右正投影；5–6：正侧、背侧透视。小键盘 0 切换相机。\n02 为占位片，可隐藏。03 为线端参考点，默认隐藏，非开孔。\n机身试模包络 68 × 108 × 19.2 mm，不含占位片；不代表量产尺寸。\nX 为宽度，+Z 朝上，-Y 为磁吸面。P02 再做真实功能结构。')
profile=dict(front=[[-A+1.532,-F],[A-1.532,-F]],back=[[a,y] for y,a,b,r in sections[-57:]],width=W,height=H,depth=T,stand=cap)
(D/'profile.json').write_text(json.dumps(profile),encoding='utf8')
for tag,i0,i1 in [('A  Front radius',0,14),('B  Screen band',14,18),('C  Grip transition',18,len(sections)-1),('D  Rear flat',len(sections)-1,len(sections)-1)]:
 num=len(border(A,B,R));case.vertex_groups.new(name=tag).add(list(range(i0*num,(i1+1)*num)),1,'REPLACE')
if not draft:
 path=P/'P01_Form_V01.blend';assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
for i,(n,az,el) in enumerate(shots,1):
 s.frame_set(i);assert s.camera==views[i-1];s.render.filepath=str((D if draft else P/'01_六视角')/(n+'.png')); print('FRAME',i,n,flush=True);bpy.ops.render.render(write_still=True)


