from pathlib import Path
import bpy,sys,hashlib
D=Path(__file__).resolve().parent; P=D.parent; raw=P/'01_配色渲染'; src=P.parent/'V02'/'P06_Color_V02.blend'; out=P/'P06_Color_V09.blend'
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
assert hashlib.sha256(src.read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
views=['Body','Contact','Band','Notch'];active=list(range(29,37))
def frame(j):s.frame_set(j);bpy.context.view_layer.update()
def tag(j):return f'{j:02}_G_RoseGold_{views[(j-29)%4]}'
def rgb(hexcode):
 def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(linear(int(hexcode[i:i+2],16)/255) for i in [0,2,4])
def mat(prefix):return next(a for a in bpy.data.materials if a.name.startswith(prefix)).node_tree.nodes
def ramp(prefix):return [(v,'color') for v in mat(prefix)['Graphite tonal grain'].color_ramp.elements]
cord=[(mat('V02 / 07 · Nylon '+str(i))['Principled BSDF'].inputs[0],'default_value')for i in (1,2)]+ramp('V02 / 08');accent=ramp('V02 / 09');ink=[(mat('P06 / Contact')['Mix (Legacy)'].inputs[2],'default_value')]

# sRGB targets, separate edge, ink and rose-toned woven cable. Preserve texture nodes.
palette=['F0B9B9','AE7878','FBCAC5','DFABAB','C18C89','A47570','AF8786','BD736C']
shell=[(mat('P06 / Shell')['Fine grain contrast'].inputs[k],'default_value') for k in [1,2]]
perim=[(mat('P06 / Perimeter')['Principled BSDF'].inputs[0],'default_value')];contact=[(mat('P06 / Contact')['Mix (Legacy)'].inputs[1],'default_value')]
stand=ramp('P06 / Stand');key=ramp('P06 / Side key')
props=shell+perim+contact+stand+key+ink+cord+accent
assert len(props)==15
def changes(j):
 ratios=[.81,1.14,1,1,.84,1.16,.905,1.095,1,.82,1.13,.9,1.1,.95,1.05]
 colors=[tuple(x*r for x in rgb(code))+(1.,) for code,r in zip(tones,ratios)]
 assert len(colors)==15 and all(max(col)<=1 for col in colors)
 return colors
def snap():return [tuple(getattr(o,k)) for o,k in props]
def geometry():return [(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0)for a in s.objects if not a.name.startswith('RG / ')]
frame(1);baseline=geometry()
frame(6);reference=snap()
tones=[code for code,n in zip(palette,[2,1,1,2,2,1,4,2]) for _ in range(n)]
assert len(tones)==len(reference)
for j in (13,20,27):frame(j);assert snap()==reference
for i,col in enumerate(changes(29)):
 print('SLOT',i,tuple(round(x,5) for x in col),''.join(f'{round((1.055*x**(1/2.4)-.055)*255):02X}' for x in col[:3]),flush=True)
if mode in ('build','proof'):
 from mathutils import Vector
 desk=s.objects['Desk / Matte pearl']
 desk.visible_camera=True;desk.keyframe_insert('visible_camera',frame=32)
 desk.visible_camera=False;desk.keyframe_insert('visible_camera',frame=33)
 bg=s.world.node_tree.nodes['Background.001']
 for socket,high in [(bg.inputs[0],(1,1,1,1)),(bg.inputs[1],15.)]:
  socket.keyframe_insert('default_value',frame=32);socket.default_value=high;socket.keyframe_insert('default_value',frame=33)
 def box(name,xyz,w,h,energy,tint):
  light=bpy.data.lights.new('RG / '+name,'AREA');light.shape='RECTANGLE';light.size=w;light.size_y=h;light.color=tint
  lamp=bpy.data.objects.new('RG / '+name,light);s.collection.objects.link(lamp);lamp.location=xyz;lamp.rotation_euler=(Vector((0,0,83))-lamp.location).to_track_quat('-Z','Y').to_euler()
  light.energy=0.;light.keyframe_insert('energy',frame=32);light.energy=energy;light.keyframe_insert('energy',frame=33)
 box('Silk',(134,151,23),121,145,486000,(1,.85,.89))
 box('Soft fill',(-95,153,91),160,185,177000,(1,.81,.81))
 box('Contact',(90,-132,32),151,185,367000,(1,.75,.73))
 box('Line',(-142,60,82),20,173,59000,(1,.92,.96))
 box('Lustre',(-20,-66,66),57,103,127000,(1,.77,.76))
 assert Path(bpy.data.filepath).resolve()==src and not out.exists();before={}
 for j in range(1,29):frame(j);before[j]=(snap(),s.camera.name)
 s.frame_end=36
 for j in active:
  s.timeline_markers.new(tag(j),frame=j).camera=s.objects[views[(j-29)%4]]
  for (o,k),v in zip(props,changes(j)):
   setattr(o,k,v);o.keyframe_insert(data_path=k,frame=j)
 for nt in {o.id_data for o,k in props}:
  for l in nt.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 s.name='P06 V09 / G RoseGold';info=bpy.data.texts.get('P06 | 阅读说明');info.clear();info.write('P06 V09 / G 浅玫瑰金 · 参考色试样。29–32 原棚光、33–36 白底柔光，每组 依次为握持面、磁吸面、插头装饰环、支架开启槽。对照 C 冷钛银 / 冰蓝 06、13、20、27。保留 V02 原始 01–28 帧。D、E、F 暂停。选帧后 F12。')
 for j in range(1,29):frame(j);assert before[j]==(snap(),s.camera.name),j
else:assert Path(bpy.data.filepath).resolve()==out
for j in active:
 frame(j);assert all((a.data.energy>0)==(j>=33) for a in s.objects if a.name.startswith('RG / '));assert s.objects['Desk / Matte pearl'].visible_camera==(j<33);assert s.camera.name==views[(j-29)%4] and geometry()==baseline
 for x,y in zip(snap(),changes(j)):assert max(abs(a-b)for a,b in zip(x,y))<1e-5,(j,x,y)
print('PASS G camera, scene and 15 color controls per frame',flush=True);frame(33)
if mode=='build':bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
if mode in ('proof','render'):
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 if mode=='proof':s.render.resolution_percentage=40;s.cycles.samples=6
 for j in [int(x) for x in args[1:]] or active:
  assert j in active;frame(j);dest=(D/('proof_'+str(j)+'.png') if mode=='proof' else raw/(tag(j)+'.png'));s.render.filepath=str(dest);print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True);assert dest.is_file()








