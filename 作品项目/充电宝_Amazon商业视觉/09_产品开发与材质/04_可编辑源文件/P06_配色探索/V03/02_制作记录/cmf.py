from pathlib import Path
import bpy,sys,hashlib
D=Path(__file__).resolve().parent; P=D.parent; raw=P/'01_配色渲染'; src=P.parent/'V02'/'P06_Color_V02.blend'; out=P/'P06_Color_V03.blend'
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
assert hashlib.sha256(src.read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
views=['Body','Contact','Band','Notch'];active=[19,20,26,27,5,6,12,13]
def frame(j):s.frame_set(j);bpy.context.view_layer.update()
def tag(j):return f"{j:02d}_{'A_Cyan' if j%7==5 else 'C_CyberBlue'}_{views[(j-1)//7]}"
def rgb(hexcode):
 def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(linear(int(hexcode[i:i+2],16)/255) for i in [0,2,4])
def val(col,ratio):return tuple(v*ratio for v in rgb(col))+(1.,)
def mat(prefix):return next(a for a in bpy.data.materials if a.name.startswith(prefix)).node_tree.nodes
def ramp(prefix):return [(v,'color') for v in mat(prefix)['Graphite tonal grain'].color_ramp.elements]
cord=[(mat('V02 / 07 · Nylon '+str(i))['Principled BSDF'].inputs[0],'default_value')for i in (1,2)]+ramp('V02 / 08');accent=ramp('V02 / 09');ink=[(mat('P06 / Contact')['Mix (Legacy)'].inputs[2],'default_value')]
def changes(j):
 a=j%7==5;props=accent if a else accent+cord
 values=[val('63D9E6' if a else '4997D6',k) for k in (.95,1.05)]
 if not a:values.extend(val('29313C',k)for k in (.82,1.13,.90,1.10))
 return dict(zip(props,values))
def snap():return {(o,k):tuple(getattr(o,k))for o,k in cord+accent+ink}
if mode=='build':
 assert Path(bpy.data.filepath).resolve()==src and not out.exists();before={}
 for j in range(1,29):frame(j);before[j]=snap()
 for j in active:
  frame(j);next(m for m in s.timeline_markers if m.frame==j).name=tag(j)
  for (o,k),v in changes(j).items():setattr(o,k,v);o.keyframe_insert(data_path=k,frame=j)
 for prefix in ['V02 / 07 · Nylon 1','V02 / 07 · Nylon 2','V02 / 08','V02 / 09']:
  for l in mat(prefix).id_data.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 s.name='P06 V03 / A + C';info=bpy.data.texts.get('P06 | 阅读说明');info.clear();info.write('P06 V03 / A 石墨黑 + 青 #63D9E6：05、12、19、26。C 冷钛银 + 青灰 #29313C + 赛博蓝 #4997D6：06、13、20、27。依次为握持面、磁吸面、插头环、开启槽。其余帧沿用 V02 对照。选帧后 F12。')
else:assert Path(bpy.data.filepath).resolve()==out
for j in range(1,29):
 frame(j);assert s.camera.name==views[(j-1)//7];actual=snap();expected=before[j].copy() if mode=='build' else {}
 if j in active:expected.update(changes(j))
 for key,v in expected.items():assert max(abs(a-b)for a,b in zip(actual[key],v))<1e-6,(j,key,actual[key],v)
print('PASS: 28 frame camera and color checks / sRGB converted to scene-linear',flush=True);frame(19)
if mode=='build':bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
if mode=='render':
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 for j in [int(x) for x in args[1:]] or active:
  assert j in active;frame(j);dest=raw/(tag(j)+'.png');s.render.filepath=str(dest);print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True);assert dest.is_file()
