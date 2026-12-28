import bpy,bmesh,sys,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parents[1]; D=P/'02_制作记录'; draft='draft' in sys.argv
assert bpy.app.background and Path(bpy.data.filepath).name=='P01_Form_V01.blend'
s=bpy.context.scene; case=next(o for o in s.objects if o.name.startswith('01   Shell')); assert len(case.data.vertices)==11100 and not case.data.shape_keys
print('Source',[(o.name,[round(sum(v.co[i]**2 for v in o.data.vertices),3) for i in range(3)]) for o in s.objects if o.type=='MESH'])
# Densify only the longitudinal straight side strips. The original fillets are left intact.
b=bmesh.new();b.from_mesh(case.data);edges=[e for e in b.edges if abs((e.verts[0].co-e.verts[1].co).z)>7.5 and abs(e.verts[0].co.x-e.verts[1].co.x)<1e-5 and abs(e.verts[0].co.y-e.verts[1].co.y)<1e-5]; print('edges',len(edges)); assert len(edges)==75*18
bmesh.ops.subdivide_edges(b,edges=edges,cuts=5,use_grid_fill=True);b.normal_update();assert all(e.is_manifold for e in b.edges);b.to_mesh(case.data);b.free();case.data.update()
for f in case.data.polygons:f.use_smooth=len(f.vertices)==4
base=case.shape_key_add(name='V01 | Original',from_mix=False); key=case.shape_key_add(name='V02 | Grip',from_mix=False)
# A soft roll from a fixed central land to a fixed edge. At t=0,1 both versions meet.
K=.56; inner=13;outer=34; end=38.8;start=12
for v in key.data:
 x,y,z=v.co;a=abs(x);t=(a-inner)/(outer-inner)
 if not (y>1.75 and 0<t<1 and abs(z)<end):continue
 u=max(0,(abs(z)-start)/(end-start)); fade=1-u**3*(10-15*u+6*u*u)
 v.co.x=x-math.copysign((outer-inner)*K*t*(1-t)*fade,x)
key.value=1;case.active_shape_key_index=1;case['grip_curve']='V02 | shape key 0 = original, 1 = rolled sides'; case['side_roll_factor']=K
s.name='P01  /  Form study 02';s.frame_set(6);bpy.context.view_layer.update();case.select_set(True);bpy.context.view_layer.objects.active=case
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.camera=s.camera;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4;sp.overlay.show_overlays=False
 if ar.type=='PROPERTIES':
  try: ar.spaces.active.context='DATA'
  except: pass
info=bpy.data.texts.get('P01 | 阅读说明');info.clear();info.write('P01  /  V02  ·  机身白模\n选中 Shell，物体数据属性 → 形态键 V02 | Grip。值 0 为 V01，1 为本轮；中间值可试收弧幅度。\n正面、四角、支架区、侧屏与出线位置未改。灰色占位，不是正式结构。试模 68 × 108 × 19.2 mm。\n时间轴 1–4：前后左右；5–6：磁吸面与握持面 45°。\n')
# Record the center profile from the actual modified mesh, not a smoothed illustration.
profile=json.loads((P.parent/'V01'/'02_制作记录'/'profile.json').read_text(encoding='utf-8-sig')); coords=sorted([(v.co.x,v.co.y) for v in key.data if abs(v.co.z)<1e-4 and v.co.x>12.99 and v.co.y>=1.7499],key=lambda v:v[1]);print('profile',len(coords),coords[:2],coords[-2:]);assert len(coords)==57
profile['back']=coords;(D/'profile.json').write_text(json.dumps(profile),encoding='utf8')
if draft:s.render.resolution_percentage=47;s.cycles.samples=8
else:
 dest=P/'P01_Form_V02.blend';assert not dest.exists();s.render.filepath='//01_六视角/review_';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
for i in ([2,6,4] if draft else [6,2,1,3,4,5]):
 s.frame_set(i);s.render.filepath=str((D if draft else P/'01_六视角')/(s.camera.name+'.png'));print('FRAME',i,flush=True);bpy.ops.render.render(write_still=True)

