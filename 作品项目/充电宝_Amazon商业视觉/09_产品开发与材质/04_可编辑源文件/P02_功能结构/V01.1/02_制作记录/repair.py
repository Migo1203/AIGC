import bpy, bmesh,sys,hashlib,math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent;s=bpy.context.scene
assert bpy.app.background
src=P.parent/'V01'/'P02_Structure_V01.blend';assert hashlib.sha256(src.read_bytes()).hexdigest().upper()=='F286BF543C32B03E9086043013D0782436EEFF400C8E897A1A8FE3C6A9470CA4'
def o(prefix):return next(obj for obj in s.objects if obj.name.startswith(prefix))
liner,cap,neck,ref=map(o,('L01','L02','L06','C4'))
def tool(source,name):
 a=source.copy();a.name=name;ref.users_collection[0].objects.link(a);a.modifiers.clear();a.display_type='WIRE';a.hide_set(True);a.hide_render=True;return a
def recess():
 assert Path(bpy.data.filepath)==src
 # Dedicated inner limit; never re-use the cap's outer trim surface for the shadow insert.
 lim=tool(ref,'C6 / Inner corner · L01 only');lim.location+=Vector((-.43,0,.43));liner.modifiers[0].object=lim
 # Independent relief for the cap and return barrel with a small gap around each.
 for k,part,scale in [('C7 / Cap clearance',cap,(1.021,1.053,1.048)),('C8 / Collar clearance',neck,(1.054,1.054,1.03))]:
  a=tool(part,k);a.scale=scale;m=liner.modifiers.new(k,'BOOLEAN');m.solver='EXACT';m.operation='DIFFERENCE';m.object=a
 s.name='P02  /  Components 01.1';bpy.context.view_layer.update()
 info=bpy.data.texts.get('P02 | 阅读说明');t=info.as_string().replace('功能结构 V01 /','功能结构 V01.1 /');info.clear();info.write(t+'\nV01.1：L01 衬底独立内收；C6–C8 仅作用于内衬，L02 仍保留 C4 原始外轮廓。')
def audit():
 dg=bpy.context.evaluated_depsgraph_get(); parts={}; print('AUDIT',s.name)
 for ob in s.objects:
  if ob.hide_render or ob.type not in ('MESH','CURVE','FONT') or ob.name.startswith('W02'):continue
  obj=ob.evaluated_get(dg);me=obj.to_mesh();bm=bmesh.new();bm.from_mesh(me);bm.transform(obj.matrix_world);bm.normal_update();key=ob.name.split(' /')[0].strip();
  if ob.type=='MESH' and not key.startswith('D07'):
   assert bm.verts and all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,ob.name
  if ob==liner:print('L01 volume',bm.calc_volume(), 'min area',min(f.calc_area() for f in bm.faces),'faces',len(bm.faces))
  # Triangulated surface centres as probes, overlapping triangles for intersection tests.
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update();tree=BVHTree.FromBMesh(bm);samples=[(f.calc_center_median(),f.normal.copy()) for f in bm.faces if f.calc_area()>1e-8];parts[ob]=(tree,samples);bm.free();obj.to_mesh_clear()
 pairs=[]
 for i,a in enumerate(parts):
  for b in list(parts)[i+1:]:
   u,v=parts[a][0],parts[b][0];cross=u.overlap(v);hits=0
   for p,q in [(a,b),(b,a)]:
    for xyz,normal in parts[p][1]:
     loc,n,idx,dist=parts[q][0].find_nearest(xyz,.0001)
     if loc is not None and abs(normal.dot(n))>.99999:hits+=1
   if hits:pairs.append((a.name,b.name,hits))
   if liner in (a,b) and (cap in (a,b) or neck in (a,b)):
    print('Liner intersection',a.name,b.name,len(cross));
    if s.name.endswith('01.1'):assert not cross
 print('Coplanar probes',pairs,'objects',len(parts))
 if s.name.endswith('01.1'):assert not pairs
 for t in [26,27,28,29,30]:
  print('X',t,[(a.name[:3],round(hit.z,6) if hit else None) for a in [liner,cap,neck] for hit in [parts[a][0].ray_cast(Vector((t,-2.7,-75)),Vector((0,0,1)))[0]]])
 for a in (cap,neck):
  tree=parts[liner][0];dist=min(tree.find_nearest(p)[3] for p,_ in parts[a][1]);print('Sample clearance',a.name,dist)
 yarns=[ob for ob in s.objects if ob.name.startswith('W02')];hits=0;sampled=0
 for ob in yarns:
  ev=ob.evaluated_get(dg);me=ev.to_mesh()
  for f in me.polygons:
   c=ev.matrix_world@f.center
   if c.x>39:continue
   sampled+=1
   for k in ('L04','L05','L07','L08'):
    loc,n,idx,dist=parts[o(k)][0].find_nearest(c,.0001)
    if loc is not None and abs(f.normal.dot(n))>.99999:hits+=1
  ev.to_mesh_clear()
 print('weave ends',len(yarns),'strands, probes',sampled,'coplanar hits',hits);assert not hits and len(yarns)==48
 print('AUDIT END',flush=True)
def shot(label):
 # Temporary viewport camera only, never saved in the six-view project.
 s.frame_set(4);cam=s.camera;z=Vector((.04,.445,-1)).normalized();u=Vector((1,0,0));u=(u-u.dot(z)*z).normalized();v=z.cross(u);x=(-u-v).normalized();y=z.cross(x);cam.matrix_world=Matrix((x,y,z)).transposed().to_4x4();cam.location=Vector((31,-1.3,-49.9))+z*117;cam.data.type='ORTHO';cam.data.ortho_scale=38
 s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1060;s.render.resolution_y=820;s.render.resolution_percentage=100;s.render.film_transparent=False;sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_specular_highlight=True;sh.show_object_outline=False;s.display.render_aa='16';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=.46
 s.render.filepath=str(D/(label+'.png'));bpy.ops.render.render(write_still=True)
mode=sys.argv[-1]
if mode in ('test','save'):recess()
audit()
if mode=='save':
 dest=P/'P02_Structure_V01.1.blend';assert not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
if mode in ('before','test','after'):shot(mode)


