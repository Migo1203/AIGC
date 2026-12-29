from pathlib import Path
import bpy,sys,hashlib,json
D=Path(__file__).resolve().parent; P=D.parent;raw=P/'01_配色渲染';src=P.parent/'V02'/'P06_Color_V02.blend';out=P/'P06_Color_V07.blend'
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
assert hashlib.sha256(src.read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
colors=['C2C8CE','929AA3','626B75','7895AD','A4BBCB','72989A','16191D'];codes='A1 A2 A3 B1 B2 B3 D1'.split();finishes=['Base','Metal','Gloss']
# metallic, roughness floor & ceiling, coat, coat roughness, bump strength
params=[(.105,.334,.396,.11,.29,.087),(.97,.205,.261,.045,.19,.038),(0.,.103,.135,.72,.075,.012)]
# Same deep liner across all ring shots. Standard viewing finish for full-product pairs.
select=[1,1,1,0,0,0,2]
shots=[('Band',i,m,6) for i in range(7)for m in range(3)]+[('Notch',i,select[i],i)for i in range(7)]+[('Body',i,select[i],i)for i in range(7)]+[('Body',i,select[i],6) for i in range(6)]+[('Contact',i,select[i],6) for i in range(7)]
def tag(j):
 v,i,m,k=shots[j-1];return f'{j:02d}_{v}_{codes[i]}_{finishes[m]}_{codes[k]}'
def frame(j):s.frame_set(j);bpy.context.view_layer.update()
def obj(pre):return next(o for o in s.objects if o.name.startswith(pre))
def rgb(i,k):
 def f(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(f(t/255)*k for t in bytes.fromhex(colors[i]))+(1.,)
def geo():return [(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0)for a in s.objects]
frame(1);initial=geo();band=obj('L07 /');liner=obj('S05 /');building=mode in ['build','proof']
if building:
 assert Path(bpy.data.filepath).resolve()==src and not out.exists();assert band.active_material==liner.active_material
 for m in bpy.data.materials:
  if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
 band.active_material=liner.active_material.copy();band.active_material.name='P06 V07 / Band';liner.active_material.name='P06 V07 / Notch'
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=len(shots);s.name='P06 V07 / Graphite';s.render.filepath='//01_配色渲染/A_'
else:assert Path(bpy.data.filepath).resolve()==out
assert band.active_material!=liner.active_material
R=band.active_material.node_tree.nodes;N=liner.active_material.node_tree.nodes
controls=[(e,'color')for n in (R,N)for e in n['Graphite tonal grain'].color_ramp.elements]+[(R[t].inputs[p],'default_value') for t,p in [('Finish','Metallic'),('Micro roughness','To Min'),('Micro roughness','To Max'),('Finish','Coat Weight'),('Finish','Coat Roughness'),('Soft relief','Strength')]]
def targets(j):
 cam,i,m,k=shots[j-1];return [rgb(z,u) for z in (i,k)for u in (.95,1.05)]+list(params[m])
if building:
 for j,(cam,i,m,k) in enumerate(shots,1):
  s.timeline_markers.new(tag(j),frame=j).camera=s.objects[cam]
  for (o,att),v in zip(controls,targets(j)):setattr(o,att,v);o.keyframe_insert(data_path=att,frame=j)
 for nt in [band.active_material.node_tree,liner.active_material.node_tree]:
  for l in nt.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 info=bpy.data.texts.get('P06 | 阅读说明');info.clear();info.write('P06 V07 / A 石墨黑 · 待审\n01–21：七色，各三帧（原材质、金属、高光）。22–28：开启槽。29–35：握持面同色槽。36–41：握持面黑槽，D1 共用 35。42–48：磁吸面。依次 A1 冰川银 / A2 钛灰银 / A3 枪灰 / B1 雾霾蓝 / B2 冰川蓝 / B3 冷灰青 / D1 墨黑。整机 A 组金属，B 组原材质，D1 高光。选帧 F12。')
for j,(cam,i,m,k) in enumerate(shots,1):
 frame(j);assert s.camera.name==cam and geo()==initial and len([a for a in s.objects if a.type=='LIGHT'])==5
 for (o,att),v in zip(controls,targets(j)):
  value=getattr(o,att);delta=max(abs(a-b)for a,b in zip(value,v)) if type(v)==tuple else abs(v-value);assert delta<1e-5,(j,v,value)
assert all(not m.node_tree.animation_data for m in bpy.data.materials if m.node_tree and m not in [band.active_material,liner.active_material]);print('PASS: 48 camera & material tests / fixed transforms + 5 lights / split shaders',flush=True);frame(5)
if mode=='build':
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False);(D/'frames.json').write_text(json.dumps([tag(i) for i in range(1,49)],indent=2))
if mode in ('proof','render'):
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 if mode=='proof':s.render.resolution_percentage=45;s.cycles.samples=8
 for j in [int(x) for x in args[1:]] or list(range(1,49)):
  frame(j);dest=D/('proof_'+str(j)+'.png') if mode=='proof' else raw/(tag(j)+'.png');s.render.filepath=str(dest);print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True);assert dest.is_file()
