from pathlib import Path
import bpy,sys,hashlib,math
from mathutils import Vector,Quaternion
D=Path(__file__).resolve().parent; P=D.parent; raw=P/'01_配色渲染'; src=P.parent/'V01'/'P06_Color_V01.blend'; out=P/'P06_Color_V02.blend'
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
views=['Body','Contact','Band','Notch']; names=['A_Orange','B_Orange','C_Orange','D_Orange','A_Gold','C_Ice','D_Mist']; indices=[0,1,2,3,0,2,3]
def tag(j):return f'{j:02d}_{names[(j-1)%7]}_{views[(j-1)//7]}'
def mat(st):return next(a for a in bpy.data.materials if a.name.startswith(st))
def frame(j):s.frame_set(j);bpy.context.view_layer.update()
def ramp(m):return m.node_tree.nodes['Graphite tonal grain'].color_ramp.elements
# secondary tone, ink (linear RGB), housing inputs sampled directly from V01
secondary=[(.024,.027,.032),(.524,.487,.414),(.233,.270,.319),(.033,.077,.128)]
ink=[(.0105,.0125,.016),(.370,.341,.291),(.171,.202,.246),(.025,.058,.092)]
acc=[(.950,.172,.017)]*4+[(.558,.462,.314),(.283,.485,.644),(.680,.738,.769)]
def scaled(v,k):return tuple(x*k for x in v)+(1.,)
def macro(name,center,eye,width,roll):
 data=s.objects['Weave'].data.copy(); data.name='CMF / '+name; ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob)
 ob.location=Vector(center)+Vector(eye);ob.rotation_mode='QUATERNION';ob.rotation_quaternion=(-Vector(eye)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll));data.shift_x=data.shift_y=0;data.lens=data.sensor_width*Vector(eye).length/width;data.dof.use_dof=False;data.clip_start=.5
body,pad,stand,key,edge,cord1,cord2,plug,signal=[mat(st) for st in ['P06 / Shell','P06 / Contact','P06 / Stand','P06 / Side key','P06 / Perimeter','V02 / 07 · Nylon 1','V02 / 07 · Nylon 2','V02 / 08','V02 / 09']]
base=[(body.node_tree.nodes['Fine grain contrast'].inputs[k],'default_value')for k in [1,2]]+[(pad.node_tree.nodes['Mix (Legacy)'].inputs[1],'default_value'),(edge.node_tree.nodes['Principled BSDF'].inputs[0],'default_value')]+[(e,'color')for m in [stand,key]for e in ramp(m)]
extra=[(pad.node_tree.nodes['Mix (Legacy)'].inputs[2],'default_value')]+[(m.node_tree.nodes['Principled BSDF'].inputs[0],'default_value')for m in [cord1,cord2]]+[(e,'color') for m in [plug,signal] for e in ramp(m)]
def values(sl):
 i=indices[sl];v=secondary[i];return [scaled(ink[i],1),scaled(v,.82),scaled(v,1.13),scaled(v,.9),scaled(v,1.1),scaled(acc[sl],.95),scaled(acc[sl],1.05)]
def read(items):return [tuple(getattr(n,k)) for n,k in items]
if mode in ('build','test'):
 assert Path(bpy.data.filepath).resolve()==src and not out.exists()
 print('Source SHA256',hashlib.sha256(src.read_bytes()).hexdigest());ref=[]
 for j in range(1,5):frame(j);ref.append(read(base))
 for m in [body,pad,stand,key,edge,cord1,cord2,plug,signal]:m.node_tree.animation_data_clear()
 macro('Band',(33.8,-2.7,32.8),(75,-105,-26),25,14)
 macro('Notch',(0,8.4,45.3),(34,116,-24),31,12)
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=28;s.name='P06 V02 / CMF';s.render.filepath='//01_配色渲染/CMF_';s.camera=s.objects['Body']
 for j in range(1,29):
  sl=(j-1)%7;s.timeline_markers.new(tag(j),frame=j).camera=s.objects[views[(j-1)//7]]
  for (o,k),v in zip(base+extra,ref[indices[sl]]+values(sl)):
   setattr(o,k,v);o.keyframe_insert(data_path=k,frame=j)
 for m in [body,pad,stand,key,edge,cord1,cord2,plug,signal]:
  for l in m.node_tree.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 info=bpy.data.texts.get('P06 | 阅读说明') or bpy.data.texts.new('P06 | 阅读说明');info.clear();info.write('P06 V02 / 选色样片 · 待审\n握持面 01–07 · 磁吸面 08–14 · 插头装饰环 15–21 · 支架开启槽 22–28。\n各组先 A/B/C/D 信号橙，再 A 浅钛金、C 冰蓝、D 雾银白。B 暖瓷白共用一帧。选帧后 F12。V02 / 09 材质名沿用，颜色按帧切换。')
else:assert Path(bpy.data.filepath).resolve()==out
seen={};orig=None
for j in range(1,29):
 frame(j);sl=(j-1)%7;assert s.camera.name==views[(j-1)//7],(j,s.camera.name);assert len([a for a in s.objects if a.type=='LIGHT'])==5
 for v,w in zip(read(extra),values(sl)):assert max(abs(x-y)for x,y in zip(v,w))<1e-5,(v,w)
 sig=read(base+extra[:-2]);i=indices[sl];assert seen.setdefault(i,sig)==sig
 transforms=[(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0)for a in s.objects];assert orig is None or orig==transforms;orig=transforms
print('PASS 28 stills / matched material pairs / static cameras, lights & transforms',flush=True);frame(2)
if mode=='build':bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
if mode in ('test','render'):
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 if mode=='test':s.render.resolution_percentage=45;s.cycles.samples=6
 for j in [int(x) for x in args[1:]] or list(range(1,29)):
  frame(j);dest=D/('proof_'+str(j)+'.png') if mode=='test' else raw/(tag(j)+'.png');s.render.filepath=str(dest);print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True);assert dest.is_file()

