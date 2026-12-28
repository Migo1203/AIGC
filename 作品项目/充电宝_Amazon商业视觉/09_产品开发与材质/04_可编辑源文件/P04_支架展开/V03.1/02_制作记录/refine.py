import bpy,bmesh,sys,math,hashlib
from math import sin,cos,pi,radians as rad,sqrt,tan
from mathutils import Matrix as M,Vector as V
from mathutils.bvhtree import BVHTree as B
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;P=D.parent;dst=P/'P04_Stand_V03.1.blend';ctx=bpy.context;s=ctx.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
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
def rim(y0,y1,r0,r1,n=10):
 return [(y0+r0*(1-cos(t)),r0*(1-sin(t))) for t in np.linspace(0,pi/2,n+1)]+[(y1-r1*(1-sin(t)),r1*(1-cos(t))) for t in np.linspace(0,pi/2,n+1)]
def getmesh(a):
 ob=a.evaluated_get(ctx.evaluated_depsgraph_get());me=ob.to_mesh();me.calc_loop_triangles();v=[ob.matrix_world@q.co for q in me.vertices];f=[tuple(q.vertices) for q in me.loop_triangles];ob.to_mesh_clear();return v,f
def tree(g):return B.FromPolygons(*g,all_triangles=True)

def profile():
 update(1);body=tree(getmesh(o('01   Shell')));blade=tree(getmesh(o('S02')));pad=tree(getmesh(o('S05')))
 for i in [1,4]:
  update(i);eye=s.camera.matrix_world.translation;print('camera',i,eye)
  for x in np.arange(-6.5,6.51,.5):
   hits=[]
   for z in np.arange(-39.45,-35.,.01):
    p=V((x,7.661,z));d=(eye-p).normalized() if i==4 else V((0,1,0))
    if not body.ray_cast(p,d)[0] and not blade.ray_cast(p,d)[0] and pad.ray_cast(p,-d)[0]:hits.append(z)
   if hits: print(x,round(min(hits),2),round(max(hits),2))
if mode=='probe':profile()
source=P.parent/'V03'/'P04_Stand_V03.blend'
def curve(y,d):
 # Right half from center crest to the original lower fillet. Inset along normals.
 pts=[]
 def bez(points,n):
  a,b,c,e=[np.array(p) for p in points]
  for t in np.linspace(0,1,n,endpoint=False):
   u=1-t;x,z=u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*e;dx,dz=u*u*(b-a)+2*u*t*(c-b)+t*t*(e-c);k=d/math.hypot(dx,dz);pts.append((x+k*dz,y,z-k*dx))
 bez([(0,-35.71),(1.94,-35.71),(3.30,-36.39),(4.9,-37.27)],72)
 bez([(4.9,-37.27),(6.33,-38.0565),(6.52,-38.88437),(5.94,-38.18-1.2*cos(pi/6))],50)
 for t in np.linspace(-pi/3,-pi/2,9):pts.append((5.34+(1.2-d)*cos(t),y,-38.18+(1.2-d)*sin(t)))
 return pts+[(-x,y,z) for x,y,z in pts[:0:-1]]
def prepare():
 assert Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()=='ea4fc6ef63292adb6a777886fac20792d9b05925c07436ea0f6f9c0b3068f950'
 update(1);old=o('S05');col=old.users_collection[0];assert old.active_material==o('L07').active_material
 new=loft('New liner',[curve(y,d) for y,d in rim(7.367,7.66,.04,.105,9)],old.active_material,col)
 # Replace only mesh data, leaving the object links, offset and material intact.
 old.data=new.data;bpy.data.objects.remove(new,do_unlink=True);old.name=old.data.name='S05 / Arched liner • V03.1';old['contour']='Curved shoulders, original lower contact edge';s.name='P04 / Stand V03.1 · Lift liner';s.render.filepath='//01_结构审稿/V03_1_'
 info=bpy.data.texts.get('P04 V03 | 阅读说明');info.name='P04 V03.1 | 阅读说明';info.cursor_set(len(info.lines)-1,character=len(info.lines[-1].body));info.write('\nV03.1｜仅调整 S05 上缘和两肩。V03 比例、转轴、开启槽已采用。第 3 帧看展开状态，第 4 帧复核闭合。')
 o('D01_Closed').users_collection[0].name='04 │ V03.1 · review cameras';update(3);update(1)
def detail():
 update(3);cam=s.camera;focus=V((0,7.5,-36.5));cam.location=focus+V((.55,1,-.47)).normalized()*31*2.75;look(cam,focus);ctx.view_layer.update()
def audit():
 for i in range(1,5):
  update(i);print('frame',i,s.camera.name,o('S00').rotation_euler.x,flush=True);assert s.camera.name==names[i-1] and abs(o('S00').rotation_euler.x-rad(angles[i-1]))<.00001
 update(1);fixed=['01   Shell','S01','S04','S05'];walls={};issues=[]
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
 assert o('S05').active_material==o('L07').active_material
 assert abs(o('S00').location.z-pivot.z)<.00001
 blade=tree((v,f));shell=walls['01   Shell'];pad=walls['S05'];assert all(abs(shell.ray_cast((x,13,-39.8),(0,-1,0))[0].y-9.60)<.001 for x in range(-7,8))
 for x in [0,2,4,6,7]:
  a=blade.ray_cast((x,9.1,-40),(0,0,1))[0];b=shell.ray_cast((x,9.1,-39.4),(0,0,-1))[0];print('notch x',x,'opening',round(a.z-b.z,3));
  if x==0:assert 2.38<a.z-b.z<2.49
 for z in [-39,-38.5,-38,-37.6]:
  assert not blade.ray_cast((0,13,z),(0,-1,0))[0];hit=pad.ray_cast((0,13,z),(0,-1,0))[0];assert hit and hit.y<7.8
 assert min(vv.y for vv in v)-max(q.y for q in getmesh(o('S05'))[0])>.34
 print('V03.1: center access, flush pocket and orange material checked')
 # Verify visibility of the spindle at each review angle through the actual camera.
 for i in [1,2,3,4]:
  update(i);R=M.Rotation(rad(angles[i-1]),3,'X');cover=tree(([R@(q-pivot)+pivot for q in v],f));eye=s.camera.matrix_world.translation;testpoints=[pivot+V((x,0,0)) for x in [-5.45,-5.05,0,5.05,5.45]]
  for point in testpoints:
   direction=(eye-point).normalized();hits=[b.ray_cast(point,direction)[3] for b in [cover,walls['S01'],walls['01   Shell']]];assert any(h is not None and h>.19 for h in hits),(i,point,hits)
  print('axle masked',i)
 update(1)
 print('PASS: 0–72° in 1° steps, all stand components',flush=True)
def compare():
 update(1);body=tree(getmesh(o('01   Shell')));leaf=tree(getmesh(o('S02')));old=o('S05');original=tree(getmesh(old));prepare();current=tree(getmesh(o('S05')))
 for i in [1,4]:
  update(i);eye=s.camera.matrix_world.translation;added=lost=same=0;diff=[]
  for x in np.arange(-6.75,6.751,.025):
   for z in np.arange(-39.7,-35.2,.025):
    p=V((x,7.661,z));d=(eye-p).normalized() if i==4 else V((0,1,0))
    if body.ray_cast(p,d)[0] or leaf.ray_cast(p,d)[0]:continue
    was=original.ray_cast(p,-d,.31)[0];now=current.ray_cast(p,-d,.31)[0]
    if was and now:same+=1
    elif was or now:
     if was:lost+=1
     else:added+=1
     diff.append((x,z))
  print('Ray mask',i,'same',same,'lost',lost,'added',added,'range', (np.min(diff,axis=0),np.max(diff,axis=0)) if diff else 'none',flush=True)
if mode=='coverage':compare()
if mode in ['probe','coverage']:sys.exit(0)
if mode not in ('verify','render','old'):prepare()
elif mode=='old':pass
else:assert Path(bpy.data.filepath)==dst
if mode in ('verify','save','draft'):audit()
if mode=='save':
 update(3);assert s.camera.name=='D03_Inside'
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera
 assert not dst.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
if mode in ['render','draft','old']:
 draft=mode=='draft'
 if draft:
  s.render.resolution_percentage=40;s.cycles.samples=4
  for a in s.objects:
   if a.name.startswith('W02'):a.hide_render=True
 for i in ([int(x) for x in args[1:]] or [3,4,1,5]):
  if i==5:
   detail();name='Macro_V03' if mode=='old' else 'Macro_V03_1'
  else:
   update(i);assert s.camera.name==names[i-1];name=names[i-1]
  s.render.filepath=str((D if draft else P/'01_结构审稿')/(name+'.png'));print('render',i,flush=True);bpy.ops.render.render(write_still=True)









