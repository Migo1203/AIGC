import bpy,bmesh,math,sys,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,sin,cos,radians,sqrt
P=Path(__file__).resolve().parents[1];D=P/'02_制作记录';draft='draft' in sys.argv
src=Path(bpy.data.filepath);assert bpy.app.background and hashlib.sha256(src.read_bytes()).hexdigest().upper()=='65A00EC4B966C5D1BDF91E74C66F5AD43BC8FD27934F41C3B952F84265912345'
s=bpy.context.scene;s.name='P02  /  Components 01';form=next(c for c in s.collection.children if c.name.startswith('01 '));case,seal,front=[next(o for o in form.objects if o.name.startswith(k)) for k in ('01','02','03')]
for c in list(s.collection.children):
 if c.name[:2] in ('02','03'):
  for ob in list(c.objects):bpy.data.objects.remove(ob,do_unlink=True)
  bpy.data.collections.remove(c)
def collection(n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def link(col,n,data):
 o=bpy.data.objects.new(n,data);col.objects.link(o);return o

def clay(n,rgb,r):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True;bs=next(b for b in m.node_tree.nodes if b.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=r;return m
# CCW in XZ when seen from the front. One common topology for all loft profiles.
def border(a,b,r,steps=12):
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
 mesh.materials.append(mat);o['status']='P02 V01 / review';return o

def rounded(name,a,b,r,y0,y1,fil,m,col=form,side=False,loc=(0,0,0)):
 assert y1-y0>2*fil
 sections=[]
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-sin(t));sections.append((y0+fil*(1-cos(t)),a-d,b-d,r-d))
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-cos(t));sections.append((y1-fil+fil*sin(t),a-d,b-d,r-d))
 return loft(name,sections,m,col,side,loc)


stand=collection('02 │ 支架  ·  Closed');display=collection('03 │ 侧屏与按键  ·  Left');ends=collection('06 │ 线端  ·  Stowed');braid=collection('07 │ 尼龙编织  ·  Loop');cuts=collection('08 │ 内嵌槽  ·  Boolean tools');cuts.hide_render=True

def mat(n,c,r=.35,metal=0,emit=0,grain=0):
 m=clay(n,c,r);nt=m.node_tree;bs=next(b for b in nt.nodes if b.type=='BSDF_PRINCIPLED');bs.inputs['Metallic'].default_value=metal
 if emit:bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=emit
 if grain:
  co=nt.nodes.new('ShaderNodeTexCoord');co.location=(-860,-360);noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-640,-360);noise.inputs['Scale'].default_value=7.5;noise.inputs['Detail'].default_value=2
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-310,-340);bump.inputs['Strength'].default_value=grain;bump.inputs['Distance'].default_value=.021;nt.links.new(co.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
shell=mat('01 / Satin graphite',(.074,.08,.091),.315,.64,grain=.22);pad=mat('02 / Soft touch',(.045,.049,.057),.52,.15,grain=.31);black=mat('03 / Reveal',(.004,.005,.007),.51);titan=mat('04 / Stand',(.134,.146,.162),.33,.76,grain=.17);rim=mat('05 / Edge',(.24,.25,.27),.26,.86);onyx=mat('06 / Glass',(.002,.004,.007),.185,.19);rubber=mat('07 / Soft graphite',(.022,.024,.029),.4,.13,grain=.21);amber=mat('08 / Signal orange',(.95,.172,.017),.31,.27);ice=mat('09 / Cyan',(.012,.73,1),.29,0,2);white=mat('10 / White',(.84,.96,1),.26,0,2.4);sleep=mat('11 / Track',(.026,.092,.11),.38);yarn=[mat('12 / Yarn '+str(i),(v,v*1.05,v*1.16),.455,.19) for i,v in enumerate([.014,.023])]
for o,m in ((case,shell),(front,pad),(seal,black)):o.data.materials[0]=m
# Printed ink is a shader on the original planar contact surface, not an added rim.
def printmask(m):
 nt=m.node_tree;bs=next(b for b in nt.nodes if b.type=='BSDF_PRINCIPLED');idx={}
 def node(kind,d,n):
  b=nt.nodes.new('ShaderNode'+kind);b.location=(-2260+206*d,650-208*idx.get(d,0));idx[d]=idx.get(d,0)+1;b.label=n;return b
 def op(mode,x,y,d,n=''):
  b=node('Math',d,n);b.operation=mode
  for i,a in enumerate((x,y)):
   if isinstance(a,(int,float)):b.inputs[i].default_value=a
   else:nt.links.new(a,b.inputs[i])
  return b.outputs[0]
 co=node('TexCoord',0,'millimeters');sep=node('SeparateXYZ',1,'');nt.links.new(co.outputs['Object'],sep.inputs[0]);x,yy,z=sep.outputs;xx=op('MULTIPLY',x,x,2);dz=op('SUBTRACT',z,19,2,'Ring centre Z');dist=op('SQRT',op('ADD',xx,op('MULTIPLY',dz,dz,3),4),0,5);band=op('ABSOLUTE',op('SUBTRACT',dist,24,6,'Radius'),0,7);split=op('GREATER_THAN',xx,1.45,5,'Split ends');arc=op('MULTIPLY',op('LESS_THAN',band,.51,8,'Half line width'),split,9)
 sh=op('MAXIMUM',0,op('SUBTRACT',op('ABSOLUTE',op('ADD',z,19.8,2,'Index centre'),0,3),4.65,4),5);bar=op('LESS_THAN',op('ADD',xx,op('MULTIPLY',sh,sh,6),7),.54,8,'Index');mask=op('MAXIMUM',arc,bar,10);mix=node('MixRGB',11,'Cool silver ink');mix.inputs[1].default_value=m.diffuse_color;mix.inputs[2].default_value=(.205,.22,.24,1);nt.links.new(mask,mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color']);bs.location=(290,220);next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(655,220)
printmask(pad)
next(b for b in onyx.node_tree.nodes if b.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.045
def pocket(a):
 for f in a.data.polygons:f.use_smooth=False
 a.display_type='WIRE';a.hide_render=True;a.hide_set(True);m=case.modifiers.new(a.name,'BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=a
# Recess; centre plane spans 26 mm, blade is 21.76 mm wide.
pocket(rounded('C1 / Stand',11.14,36.10,3.45,7.74,11,.13,black,cuts,loc=(0,0,-4.3)))
rounded('S01 / Shadow liner',11.08,36.04,3.41,7.72,8.01,.09,black,stand,loc=(0,0,-4.3))
blade=rounded('S02 / Folding blade',10.88,35.8,3.25,8.07,9.592,.245,titan,stand,loc=(0,0,-4.3));pivot=link(stand,'S00 / Pivot X · closed',None);pivot.empty_display_size=3;pivot.location=(0,8.84,30.64)
for ob in [blade,rounded('S03 / Lift tab',3.24,.32,.29,9.574,9.599,.01,amber,stand,loc=(0,0,-38.62))]:ob.parent=pivot;ob.location-=pivot.location
# Side X=-34, local X of a turned plate is -Y.
pocket(rounded('C2 / OLED',3.95,14.08,2.99,-35.3,-32.85,.12,black,cuts,True,(0,-2.72,26.67)))
def side(n,w,h,r,x0,x1,fil,m,z,y=-2.72):return rounded(n,w/2,h/2,r,x0,x1,fil,m,display,True,(0,y,z))
side('D01 / Bezel',7.82,28,2.93,-34.03,-32.8,.118,black,26.67);side('D02 / Glass',7.6,27.9,2.85,-34.114,-33.55,.18,onyx,26.67)
side('D03 / Key seat',4.21,13.1,2.088,-34.1,-33.87,.079,black,1.19);side('D04 / Key',3.54,12.38,1.76,-34.58,-34.05,.215,titan,1.19)
def trace(n,pts,r,m,col,closed=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for v,p in zip(sp.points,pts):v.co=(*p,1)
 sp.use_cyclic_u=closed;cu.materials.append(m);return link(col,n,cu)
Y=-2.72
for j,(a,b,m) in enumerate([(-52,243,ice),(248,303,sleep)]):
 trace('D05 / Gauge '+str(j),[(-34.146,Y-3.04*cos(radians(t)),32.4+3.04*sin(radians(t))) for t in range(a,b+1)],.093,m,display)
cu=bpy.data.curves.new('UI · 82%','FONT');cu.body='82%';cu.size=2.94;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.005;cu.materials.append(white);tx=link(display,'D06 / Battery · editable',cu);tx.location=(-34.151,Y,32.46);tx.rotation_euler=Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler()
bolt=[(.55,2.31),(-1.3,-.25),(-.18,-.25),(-.52,-2.32),(1.34,.39),(.22,.39)];me=bpy.data.meshes.new('Charge glyph');me.from_pydata([(-34.15,Y-x,24.67+z) for x,z in bolt],[],[tuple(range(6))]);me.materials.append(ice);link(display,'D07 / Charge',me)
for i in range(5):side('D08 / Status '+str(i),.68,.43,.19,-34.17,-34.126,.018,ice if i<4 else sleep,18.21,Y-(i-2)*1.028)
# External cable. The terminal turns into the corner within the thickness of the frame.
yc=-2.7
pocket(rounded('C3 / Corner seat',9.2,5.48,2.97,yc-3.04,yc+3.04,.83,black,cuts,loc=(25.9,0,-50.48)))
rounded('L01 / Recess shadow',8.24,4.16,2.79,yc-2.94,yc+2.94,.9,black,ends,loc=(25.1,0,-49.5))
# bottom cap in XY with thickness in Z
cap=rounded('L02 / Stowed elbow',7.55,2.8,2.72,-3.27,3.27,.63,rubber,ends,loc=(24.44,yc,-50.57));cap.rotation_euler.x=pi/2

def collar(n,x0,x1,r,z,m,bev):
 bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=r,depth=x1-x0,location=((x0+x1)/2,yc,z),rotation=(0,pi/2,0));o=bpy.context.object;o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 ends.objects.link(o);o.data.materials.append(m);mod=o.modifiers.new('Soft lip','BEVEL');mod.width=bev;mod.segments=5;mod.harden_normals=True
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return o
collar('L03 / Anchor gasket',33.8,34.31,3.11,-29,black,.1);collar('L04 / Fixed ferrule',34.1,38.46,2.92,-29,rubber,.37);collar('L05 / Strain relief',38.32,38.73,1.98,-29,black,.125)
collar('L06 / Return ferrule',27.18,37.46,2.74,-48.15,rubber,.37);collar('L07 / Orange band',37.31,38.08,2.52,-48.15,amber,.125);collar('L08 / Cable seat',37.97,38.24,1.94,-48.15,black,.065)

# Keep the undersurface tucked into the original corner radius.
envelope=link(cuts,'C4 / Limit · P01 V01',case.data);envelope.display_type='WIRE';envelope.hide_render=True;envelope.hide_set(True);envelope.scale=(.998,.999,.999)
for obj in ends.objects:
 if obj.name[:3] in ['L01','L02']:
  mod=obj.modifiers.new('Limit to original corner','BOOLEAN');mod.operation='INTERSECT';mod.object=envelope;mod.solver='EXACT'
# Restore smooth normals at the edges of machined recesses using the uncut source surface.
normalref=link(cuts,'C5 / Original normals',case.data);normalref.display_type='WIRE';normalref.hide_render=True;normalref.hide_set(True)
transfer=case.modifiers.new('Finish / preserve shoulder highlights','DATA_TRANSFER');transfer.object=normalref;transfer.use_loop_data=True;transfer.data_types_loops={'CUSTOM_NORMAL'};transfer.loop_mapping='POLYINTERP_NEAREST';transfer.use_max_distance=True;transfer.max_distance=.028
nt=onyx.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');out.location=(600,200);mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(350,170);mix.inputs[0].default_value=.14;df=nt.nodes.new('ShaderNodeBsdfDiffuse');df.location=(-40,510);df.inputs['Color'].default_value=(.002,.003,.005,1);nt.links.new(df.outputs[0],mix.inputs[1]);nt.links.new(b.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
# Offset yarns around a smooth closed return path; resample by arc length for uniform weave.
from bisect import bisect_left
controls=[(38,-29),(51,-29),(64,-24.4),(75.5,-26.7),(89.4,-29.48),(91.4,-43.8),(78,-48.27),(65,-52.607),(50,-48.15),(37.82,-48.15)]
path=[];L=[]
for j in range(0,9,3):
 a,b,c,d=[Vector((x,yc,z)) for x,z in controls[j:j+4]]
 for i in range(int(j!=0),301):
  t=i/300;q=a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3;L.append(L[-1]+(q-path[-1]).length if path else 0);path.append(q)
core=trace('W01 / Braided cord core',path[::3],1.41,black,braid);core['centreline_mm']=L[-1];print('Cable centre length',L[-1]);print('Cord envelope min z',min(q.z for q in path)-1.72)
# Each pair of filaments crosses the opposite family, alternating over / under.
N=12; steps=round(L[-1]*(6 if draft else 10));guide=[];worldY=Vector((0,1,0))
for i in range(steps+1):
 l=L[-1]*i/steps;ii=max(1,min(len(path)-1,bisect_left(L,l)));p=path[ii-1].lerp(path[ii],(l-L[ii-1])/(L[ii]-L[ii-1]));e=(path[ii]-path[ii-1]).normalized();guide.append((p,e.cross(worldY),l*.535))
for f in [-1,1]:
 for j in range(N):
  for strand in [-1,1]:
   points=[]
   for p,n,a in guide:
    theta=f*a+2*pi*j/N+strand*.053;rho=1.532+f*.076*cos(N*a+pi*j);points.append(p+(worldY*cos(theta)+n*sin(theta))*rho)
   ob=trace('W02 / %s.%02d.%s'%('A' if f==1 else 'B',j,'a' if strand==1 else 'b'),points,.116,yarn[(j+(1 if f>0 else 0))%2],braid);ob.data.bevel_resolution=0 if draft else 1
# Six still views using one assembly; lighting tracks each viewpoint, not the product.
cams=sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name);rig=next(o for o in s.objects if o.name.startswith('Turntable'));rig.animation_data_clear()
shots=[(0,0,26,-1,146),(180,0,26,-1,146),(-90,0,0,0,140),(90,0,0,0,140),(-34,16,21,-4,157),(147,14,24,-6,161)]
s.render.resolution_x=1480;s.render.resolution_y=1280;s.render.resolution_percentage=49 if draft else 100;s.cycles.samples=6 if draft else 36;s.cycles.max_bounces=4;s.render.filepath='//01_六视角/P02_';s.view_settings.exposure=.24
for lamp in [o for o in s.objects if o.type=='LIGHT']:
 if lamp.name=='Strip':lamp.data.energy=75000;lamp.data.size=34
 if lamp.name=='Fill':lamp.data.energy=88000
for i,(ob,(az,el,xx,zz,scale)) in enumerate(zip(cams,shots),1):
 a,e=radians(az),radians(el);target=Vector((xx,0,zz));offset=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));ob.location=target+offset*390;ob.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
 if i<=4:ob.data.ortho_scale=scale
 else:ob.data.lens=390*36/scale;ob.data.sensor_fit='HORIZONTAL';ob.data.sensor_width=36
 rig.rotation_euler.z=a;rig.keyframe_insert(data_path='rotation_euler',index=2,frame=i)
cams[4].name='05_Contact34';cams[5].name='06_Grip33'
for mk in s.timeline_markers:mk.name=mk.camera.name
s.frame_set(5);bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=case
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=6;sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
info=bpy.data.texts.get('P01 | 阅读说明');info.name='P02 | 阅读说明';info.clear();info.write('P02 • 功能结构 V01 / 外观审阅\n基于 P01 V01。01 原始网格不变，08 切削工具仅用于支架、玻璃和回插区域，保留非破坏性修改器。磁吸圆环由 02 Soft touch 材质生成，非凸起。\n帧 1–6：正、背、左、右、磁吸面、握持面。切换渲染模式可看印刷、灯光和 UI。\n02 支架闭合；03 的 D06 为可编辑文本。06 为收好后的线头外形，07 编织线。只验证外观，不包含内部锁止、可拔插机构和展开验证。')
if not draft:
 dest=P/'P02_Structure_V01.blend';assert not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
for i in ([3,5,6,1,2,4] if not draft else [3,5,6]):
 s.frame_set(i);assert s.camera==cams[i-1];s.render.filepath=str((D if draft else P/'01_六视角')/(s.camera.name+'.png'));print('Frame',i,flush=True);bpy.ops.render.render(write_still=True)




