import bpy,bmesh,math,sys,json,hashlib
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from math import sqrt,sin,cos,radians,pi
from pathlib import Path
from bisect import bisect_left
V=Vector; P=Path(__file__).resolve().parents[1];D=P/'02_制作记录';out=P/'01_状态渲染';s=bpy.context.scene;draft='draft' in sys.argv
assert bpy.app.background and Path(bpy.data.filepath).name=='P02_Structure_V01.2.blend'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest().upper()=='C08BC323A3D4591051B226FECD6D420CF2F8E088B732895E330E9152126FCCF4'
def o(prefix):return next(a for a in s.objects if a.name.startswith(prefix))
case=o('01   Shell');form=case.users_collection[0];cuts=o('C3 /').users_collection[0];ends=o('L01').users_collection[0];braid=o('W01').users_collection[0];cams=o('01_Front').users_collection[0];s.name='P03  /  Cable 02'
def get(n):return next(m for m in bpy.data.materials if m.name.startswith(n+' /'))
black,rubber,orange,glass,body=map(get,('03','07','08','06','01'));yarn=[m for m in bpy.data.materials if m.name.startswith('12 / Yarn')];assert len(yarn)==2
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
 mesh.materials.append(mat);o['status']='P03 V02';return o

def rounded(name,a,b,r,y0,y1,fil,m,col=form,side=False,loc=(0,0,0)):
 assert y1-y0>2*fil
 sections=[]
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-sin(t));sections.append((y0+fil*(1-cos(t)),a-d,b-d,r-d))
 for k in range(10):
  t=pi/2*k/9;d=fil*(1-cos(t));sections.append((y1-fil+fil*sin(t),a-d,b-d,r-d))
 return loft(name,sections,m,col,side,loc)


def mat(n,c,r=.35,metal=0,emit=0,grain=0):
 m=clay(n,c,r);nt=m.node_tree;bs=next(b for b in nt.nodes if b.type=='BSDF_PRINCIPLED');bs.inputs['Metallic'].default_value=metal
 if emit:bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=emit
 if grain:
  co=nt.nodes.new('ShaderNodeTexCoord');co.location=(-860,-360);noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-640,-360);noise.inputs['Scale'].default_value=7.5;noise.inputs['Detail'].default_value=2
  bump=nt.nodes.new('ShaderNodeBump');bump.location=(-310,-340);bump.inputs['Strength'].default_value=grain;bump.inputs['Distance'].default_value=.021;nt.links.new(co.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 return m
def trace(n,pts,r,m,col,closed=False):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for v,p in zip(sp.points,pts):v.co=(*p,1)
 sp.use_cyclic_u=closed;cu.materials.append(m);return link(col,n,cu)

# Only disposable components from the P02 stowed placeholder, not the stand or fixed anchor.
for m in list(case.modifiers):
 if m.type=='BOOLEAN' and m.object.name.startswith('C3'):case.modifiers.remove(m)
for a in list(s.objects):
 if a.name[:3] in ['L01','L02','L06','L07','L08','C3 ','C4 ','C6 ','C7 ','C8 ','W01','W02'] or a.type=='CAMERA':bpy.data.objects.remove(a,do_unlink=True)
s.timeline_markers.clear();ends.name='06 │ 固定端与收纳槽';braid.name='07 │ 同一根线 · Shape keys';plug=collection('09 │ L 型 USB-C · 同一插头');phone=collection('10 │ 手机占位 · 74 × 151 × 8.2');cams.name='04 │ 机位 · 1—5'
edge=mat('P03 / Edge',(.24,.25,.27),.26,.86);metal=mat('P03 / Nickel',(.61,.65,.71),.225,.85);gold=mat('P03 / Contacts',(.72,.395,.128),.25,.71);alloy=mat('P03 / Titanium',(.38,.36,.32),.32,.74);frost=mat('P03 / Porcelain',(.66,.645,.592),.41,.27);lens=mat('P03 / Optics',(.006,.012,.022),.14,.36);shadow=mat('P03 / Mark',(.009,.01,.012),.51);coating=mat('P03 / Lens flare',(.019,.032,.058),.18,.42)
def cut(obj,a,n):
 a.hide_render=True;a.display_type='WIRE';a.hide_set(True);m=obj.modifiers.new(n,'BOOLEAN');m.object=a;m.operation='DIFFERENCE';m.solver='EXACT'
 if obj==case:obj.modifiers.move(len(obj.modifiers)-1,len(obj.modifiers)-2)
def slab(n,x,y,z,w,h,r,z1,z2,m,c,f=.07):
 a=rounded(n,w/2,h/2,r,z1,z2,f,m,c,False,(x,y,z));a.rotation_euler.x=pi/2;return a
def cyl(n,loc,r,l,m,c,ax='Z',bev=.06):
 rot={'Y':(pi/2,0,0),'Z':(0,0,0),'X':(0,pi/2,0)}[ax];bpy.ops.mesh.primitive_cylinder_add(vertices=80,radius=r,depth=l,location=loc,rotation=rot);a=bpy.context.object;a.name=n
 for u in list(a.users_collection):u.objects.unlink(a)
 c.objects.link(a);a.data.materials.append(m);mod=a.modifiers.new('Lip','BEVEL');mod.width=bev;mod.segments=5;mod.harden_normals=True
 for f in a.data.polygons:f.use_smooth=len(f.vertices)==4
 return a
# A short, open-sided seat, bounded above and below by the original case skins.
seat=slab('C3 / Saddle',25.97,-2.7,0,19.90,6.12,2.65,-56.6,-44.21,black,cuts,.28);cut(case,seat,'A / Recess')
well=slab('C6 / Retention pocket',23.27,-2.7,0,9.02,3.18,1.52,-45,-37.24,black,cuts,.14);cut(case,well,'A / Tongue clearance')
lining=slab('L01 / Slot floor',25.69,-2.7,0,19.02,5.92,2.59,-44.39,-44.205,black,ends,.066);cut(lining,well,'Tongue clearance')
# Limit the liner where the body turns through the lower corner.
limit=link(cuts,'C7 / Liner inset',case.data);limit.location=(-.38,0,.38);limit.hide_render=True;limit.hide_set(True);limit.display_type='WIRE';mod=lining.modifiers.new('Inside rim','BOOLEAN');mod.object=limit;mod.operation='INTERSECT';mod.solver='EXACT'
# The rigid part local origin is the centre of the plug mating face, +Z points into the port.
root=link(plug,'USB-C | Rigid connector',None);root.empty_display_size=1.8
# Independent shell and collar: keep the USB-C shoulder square. A short inside fillet
# sweeps into the strain relief. All section coordinates local to the rigid plug.
neck_z=-5.84
sections=[]
def add(x,hi,lo,r,corner):sections.append((x,hi,lo,r,corner))
for i in range(13):
 a=i*pi/24;u=1-sin(a);add(-5.66+.98*(1-cos(a)),-.79-.29*u,-8.91+.81*u,2.67-1.02*u,1.32-.76*u)
for x in [-4.3,-3,-1,0,1,2,3,4,4.85,5.05]:
 u=min(1,max(0,(x-2.6)/5.6));c=u*u*(3-2*u);add(x,-.79,-8.91+.60*c,2.67-.2*c,1.32+.49*c)
for i in range(1,10):
 a=pi*i/18;x=5.05+.32*sin(a);u=(x-2.6)/5.6;c=u*u*(3-2*u);add(x,-.79-.32*(1-cos(a)),-8.91+.6*c,2.67-.2*c,1.32+.49*c)
add(5.384,-1.38,-8.61,2.57,1.566);add(5.397,-1.65,-8.606,2.569,1.57)
for i in range(17):
 a=i*pi/32;u=1-cos(a);x=5.405+1.62*u;v=(x-2.6)/5.6;c=v*v*(3-2*v);add(x,-1.75-1.62*sin(a),-8.91+.6*c,2.67-.2*c,1.57+.81*sin(a))
add(7.38,-3.37,-8.343,2.482,2.417);add(7.75,-3.37,-8.321,2.474,2.448)
for x in [8.2,9.1,10.2,11.5,12.6,13.7,14.02]:add(x,-3.37,-8.31,2.47,2.465)
for i in range(1,9):
 a=i*pi/16;u=.22*(1-cos(a));add(14.02+.22*sin(a),-3.37-u,-8.31+u,2.47-u,2.465-u)
vs=[];fs=[]
for idx,(x,hi,lo,r,corner) in enumerate(sections):
 b=(hi-lo)/2;cz=(lo+hi)/2;verts=border(r,b,min(corner,r-.001,b-.001),20);N=len(verts);vs.extend((x,y,z+cz) for y,z in verts)
 if idx:
  for j in range(N):
   p=(idx-1)*N+j;q=(idx-1)*N+(j+1)%N;fs.append((p,q,q+N,p+N))
fs.extend([tuple(range(N-1,-1,-1)),tuple(range(len(vs)-N,len(vs)))]);me=bpy.data.meshes.new('V02 / elbow sweep');me.from_pydata(vs,[],fs);me.update();me.materials.append(rubber);cap=link(plug,'L02 / Return elbow',me)
for f in me.polygons:f.use_smooth=len(f.vertices)==4
for k in [-1,1]:
 cutter=rounded('C9 / Grip inset',1.615,.742,.736,-.27,.27,.109,shadow,cuts,loc=(1.11,2.778*k,-3.056));cutter.parent=root
 for f in cutter.data.polygons:f.use_smooth=False
 cut(cap,cutter,'Grip recess')
 mark=rounded('L09 / Thumb detail',1.557,.687,.683,-.065,.065,.048,shadow,plug,loc=(1.11,2.517*k,-3.056))
ref=link(cuts,'C10 / Original side normals',cap.data);ref.parent=root;ref.hide_render=True;ref.hide_set(True);ref.display_type='WIRE'
m=cap.modifiers.new('Thumb inset surface normals','DATA_TRANSFER');m.object=ref;m.use_loop_data=True;m.data_types_loops={'CUSTOM_NORMAL'};m.loop_mapping='POLYINTERP_NEAREST';m.use_max_distance=True;m.max_distance=.015
slab('L10 / Plug gasket',0,0,0,9.5,4.26,2.05,-1.74,0,black,plug,.18)
# A single hollow, bevelled USB-C shell, contacts set back in shadow.
loops=[(4.065,1.146,1.138,-.3),(4.115,1.207,1.204,.12),(4.115,1.207,1.204,6.335),(4.105,1.196,1.191,6.40),(4.065,1.16,1.158,6.438),(4.002,1.10,1.098,6.45),(3.932,1.03,1.025,6.45),(3.879,.975,.973,6.414),(3.867,.96,.958,6.361),(3.867,.96,.958,-.3)]
vs=[];fs=[]
for a,b,r,z in loops:
 xy=border(a,b,r,16);N=len(xy);vs.extend((x,y,z) for x,y in xy)
for j in range(len(loops)):
 for k in range(N):
  i=j*N+k;q=j*N+(k+1)%N;fs.append((i,q,(q+N)%len(vs),(i+N)%len(vs)))
me=bpy.data.meshes.new('Formed nickel shell');me.from_pydata(vs,[],fs);me.update();me.materials.append(metal);me.materials.append(edge);tip=link(plug,'L11 / USB-C shell',me)
for i,f in enumerate(me.polygons):f.use_smooth=True;f.material_index=int(i//N>=8)
slab('L12 / Insulator',0,0,0,7.7,1.89,.94,.03,4.16,black,plug,.05)
for k in [-1,1]:
 slab('L13 / Rail',0,.787*k,0,6.35,.328,.135,4.05,6.08,black,plug,.04)
 for j in range(12):slab('L14 / Pin',(j-5.5)*.491,k*.614,0,.205,.074,.032,4.39,5.72,gold,plug,.015)
for n,start,stop,r,m,bv in [('L07 / Orange band',14.12,14.85,2.314,orange,.09),('L08 / Cable seat',14.73,15.05,1.93,black,.085)]:cyl(n,((start+stop)/2,0,neck_z),r,stop-start,m,plug,'X',bv)
for ob in plug.objects:
 if ob!=root:ob.parent=root
# Anonymous phone fixture, back flat at -9.6, centred USB-C port at Z=-65.5.
pb=-65.5;py=-13.7
phonecase=rounded('M01 / 74 x 151 x 8.2',37,75.5,11.8,-17.8,-9.6,1.01,alloy,phone,loc=(0,0,10));pocket=slab('C8 / Phone socket',0,py,0,9.08,3.13,1.558,pb-1,pb+7.1,black,cuts,.16);cut(phonecase,pocket,'USB-C opening')
rounded('M02 / Back',35.86,74.355,10.72,-9.86,-9.604,.052,frost,phone,loc=(0,0,10));rounded('M03 / Screen',35.96,74.46,10.75,-17.835,-17.68,.066,glass,phone,loc=(0,0,10))
# Back is coplanar only at the fit interface; pull metal support inside to let the inset cover be the visible skin.
for vert in phonecase.data.vertices:vert.co.y-=.18*max(0,min(1,(vert.co.y+10.8)/1.2))
phonecase.data.update();o('M02').location.y=.004
rounded('M04 / Camera island',19.75,8.52,8.45,-9.89,-7.55,.64,body,phone,loc=(10.2,0,71.4))
for x in (1.2,18.1):
 for tag,r,y,h,m in [('Edge',7.23,-7.52,1.18,edge),('Glass',6.74,-6.94,.67,glass),('Iris',3.79,-6.61,.19,coating),('Pupil',2.33,-6.506,.05,glass)]:cyl('M05 / '+tag,(x,y,71.4),r,h,m,phone,'Y',min(h*.36,.12))
cyl('M06 / Flash',(-16,-9.52,71.4),2.32,.48,frost,phone,'Y',.075)
for sign in [-1,1]:
 for j in range(5):cyl('M07 / Grille',(sign*(10+j*2.3),py,pb),.655,.065,black,phone,'Z',.022)
for x,z,l in [(37,18,15),(-37,23,18),(-37,42,10)]:rounded('M08 / Button',1.09,l*.5,1.06,x-.38,x+.38,.17,alloy,phone,True,(0,py,z))

# One continuous braid, three arc-length matched samples. Shape states only, not an insertion animation.
rigid=[(V((23.27,-2.7,-44.56)),0),(V((52,4,-74)),radians(-21)),(V((0,py,pb-.17)),0)]
LENGTH=132.; count=1152 if draft else 2360;fixed=V((38.28,-2.7,-29));ex=V((1,0,0));ey=V((0,1,0));ez=V((0,0,1))
def cubic(pts,res):
 a,b,c,d=pts;return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in [i/res for i in range(res+1)]]
def guide(index):
 pos,angle=rigid[index];R=Matrix.Rotation(angle,3,'Y');end=pos+R@V((14.76,0,neck_z));tangent=R@ex
 def build(w,res):
  if index==0:
   ctrl=[fixed,fixed+ex*16,V((w-22,-2.7,-21)),V((w-10,-2.7,-25.6)),V((w+3,-2.7,-30.58)),V((w+4,-2.7,-45.7)),V((w-9,-2.7,-50.1)),V((w-22,-2.7,-54.5)),end+ex*16,end]
  elif index==1:
   mid=V((w,1,-45));ctrl=[fixed,fixed+ex*24,mid+ez*24,mid,mid-ez*19,end+tangent*19,end]
  else:
   mid=V((w,-7.92,-56));sag=V((w-30.5,-12.83,-84.6));ctrl=[fixed,fixed+ex*18.8,mid+V((0,2.25,16.6)),mid,mid-V((0,2.25,17.5)),sag+V((15,.63,0)),sag,sag-V((12.5,.525,0)),end+ex*13.7,end]
  path=[]
  for j in range(0,len(ctrl)-1,3):path+=cubic(ctrl[j:j+4],res)[int(j!=0):]
  ls=[0.]
  for a,b in zip(path,path[1:]):ls.append(ls[-1]+(b-a).length)
  return path,ls
 lo=[80.,82.,54.][index];hi=146
 for _ in range(21):
  mid=(lo+hi)/2;path,ls=build(mid,140)
  if ls[-1]<LENGTH:lo=mid
  else:hi=mid
 path,ls=build(mid,720);assert abs(ls[-1]-LENGTH)<.01
 pts=[]
 for i in range(count+1):
  l=ls[-1]*i/count;j=min(len(path)-1,max(1,bisect_left(ls,l)));pts.append(path[j-1].lerp(path[j],(l-ls[j-1])/(ls[j]-ls[j-1])))
 vectors=[]
 for i,p in enumerate(pts):
  t=(pts[min(count,i+1)]-pts[max(0,i-1)]).normalized();n=t.cross(ey).normalized();v=n.cross(t);vectors.append((p,n,v,LENGTH*i/count*.67))
 print('Guide',index,len(pts),ls[-1],list(pts[-1]),'farthest',max(p.x for p in pts),flush=True);return vectors
guides=[guide(k) for k in range(3)];seq=[0,1,2,1,2]
def key(a,prop,num):a.keyframe_insert(data_path=prop,frame=num)
for frame,k in enumerate(seq,1):
 root.location=rigid[k][0];root.rotation_euler.y=rigid[k][1];key(root,'location',frame);key(root,'rotation_euler',frame)
 for ob in phone.objects:
  ob.hide_render=ob.hide_viewport=k!=2;key(ob,'hide_render',frame);key(ob,'hide_viewport',frame)
def thread(n,pts,rad,m):
 ob=trace(n,pts[0],rad,m,braid);ob.data.bevel_resolution=(0 if draft else 1) if rad<1 else 4
 base=ob.shape_key_add(name='A · Stowed',from_mix=False)
 for idx in (1,2):
  sk=ob.shape_key_add(name=['','B · Free','C · Phone'][idx],from_mix=False)
  for v,p in zip(sk.data,pts[idx]):v.co=p
  for f,k in enumerate(seq,1):sk.value=float(idx==k);sk.keyframe_insert(data_path='value',frame=f)
 return ob
core=thread('W01 / Single core',[[p for p,n,v,a in g] for g in guides],1.455,black);core['centreline_mm']=LENGTH
for sign in (-1,1):
 for j in range(20):
  for offset in (-1,1):
   states=[]
   for g in guides:
    pts=[]
    for p,n,v,a in g:
     theta=sign*a+2*pi*j/20+offset*.0387;rho=1.563+sign*.068*cos(20*a);pts.append(p+(v*cos(theta)+n*sin(theta))*rho)
    states.append(pts)
   thread('W02 / %s.%02d.%s'%('A' if sign==1 else 'B',j,'a' if offset==1 else 'b'),states,.089,yarn[(j+int(sign==1))%2])
# CAD-style discrete frame switches, all motions baked into plain Blender keys.
rig=o('Turntable');rig.animation_data_clear();s.frame_start=1;s.frame_end=5;s.camera=None
shots=[('A_Stowed',-28,14,(23,0,-4),159),('B_Free',157,-12,(35,0,-11),181),('C_Phone',157,-15,(18,-5,0),205),('B_Connector',167,33,(55,3,-74.5),37),('C_Port',152,-34,(6,-8,-69),63)]
# A low strip for the underside and insertion views.
lamp=bpy.data.lights.new('P03 • Bottom softbox','AREA');lamp.shape='RECTANGLE';lamp.size=80;lamp.size_y=32;lamp.energy=64000;lamp.color=(.9,.96,1);light=link(rig.users_collection[0],'Bottom',lamp);light.location=(-56,42,-137);light.rotation_euler=(V((10,0,-56))-light.location).to_track_quat('-Z','Y').to_euler();light.hide_set(True)
for i,(nm,az,el,ctr,dim) in enumerate(shots,1):
 cd=bpy.data.cameras.new(nm);cam=link(cams,nm,cd);a=radians(az);e=radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));cam.location=V(ctr)+d*dim*2.65;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cd.lens=95.4;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.35;cd.clip_end=1400;cam.hide_set(True);s.timeline_markers.new(nm,frame=i).camera=cam;rig.rotation_euler.z=a;key(rig,'rotation_euler',i)
 if i==1:s.camera=cam
for act in bpy.data.actions:
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for pt in curve.keyframe_points:pt.interpolation='CONSTANT'
s.render.resolution_x=1440;s.render.resolution_y=1440;s.render.resolution_percentage=48 if draft else 100;s.cycles.samples=5 if draft else 32;s.render.film_transparent=True;s.render.filepath='//01_状态渲染/P03_';s.frame_set(4);bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=root
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.clip_start=.25
info=bpy.data.texts.get('P02 | 阅读说明');info.name='P03 | 阅读说明';info.clear();info.write('P03 / 自带线 V02 · 帧 1 收纳，2 拔出，3 连接，4 弯头细节，5 连接细节。用左右方向键逐帧切换，小键盘 0 回到相机视角。五个机位对应三种姿态，不是连续拔插动画。\n共用 USB-C | Rigid connector 和 W01 / W02（同拓扑形态键）。132 mm 按线芯中心线计。手机 74 × 151 × 8.2 mm 是比例和走线占位，不对应特定机型。P02 V01.2 支架保持闭合。')
if not draft and 'check' not in sys.argv:
 dest=P/'P03_Cable_V02.blend';assert not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
if 'check' in sys.argv:exec((D/'verify.py').read_text(encoding='utf-8-sig'),{'__file__':str(D/'verify.py')})
for i in ([] if 'check' in sys.argv else ([4,3,5] if draft else [4,3,5,2,1])):
 s.frame_set(i);bpy.context.view_layer.update();assert s.camera.name==shots[i-1][0];print('render',i,s.camera.name,root.location[:],phonecase.hide_render,flush=True);s.render.filepath=str((D if draft else out)/(s.camera.name+'.png'));bpy.ops.render.render(write_still=True)




