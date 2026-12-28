from pathlib import Path
import bpy,sys,hashlib,math,numpy as np
from mathutils import Vector as V,Matrix as M
from math import radians as rad,cos,sin
D=Path(__file__).resolve().parent;P=D.parent;file=P/'P05_Finish_V03.blend';ctx=bpy.context;s=ctx.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
def o(pre):return next(a for a in s.objects if a.name.startswith(pre))
def frame(i):s.frame_set(i);ctx.view_layer.update()
frame(1);body=o('01   Shell');nt=body.active_material.node_tree;pad=o('03   Contact').active_material.node_tree;lights=[a for a in s.objects if a.type=='LIGHT'];yarns=sorted(set(a.active_material for a in s.objects if a.name.startswith('W02')),key=lambda m:m.name)
if mode=='probe':
 pref=ctx.preferences.addons['cycles'].preferences
 for kind in ['OPTIX','CUDA','HIP','ONEAPI']:
  try:print(kind,[(d.name,d.type)for d in pref.get_devices_for_type(kind)])
  except Exception as e: print(str(e))
 for m in yarns:
  print(m.name,[(i.name,tuple(i.default_value) if i.type=='RGBA' else i.default_value) for i in m.node_tree.nodes['Principled BSDF'].inputs if i.name in ['Metallic','Roughness','Anisotropic IOR Level','Sheen Weight','Base Color','Specular IOR Level']])
 print('shader',[(a.name,a.type)for a in nt.nodes]);print('pad',[(a.name,a.label) for a in pad.nodes if a.label]);print('lights',[(a.name,tuple(a.location),a.data.energy,a.data.size,a.data.size_y)for a in lights]);print('elbow',[(n.name,n.type)for n in o('L02').active_material.node_tree.nodes]);print(s.cycles.samples,s.cycles.device,s.render.resolution_x,s.render.resolution_y,s.view_settings.exposure)
source=P.parent/'V02'/'P05_Finish_V02.blend';sh='86c05e0335d9729aa071f86a0d3549e19f399a3b939238259b7997486c037295'
# metal, base roughness, coat, grain scale, relief, distance, roughness span, contrast, side metal, side delta
profiles={'A':(.82,.292,.075,6.35,.265,.026,.063,.275,.84,-.034),'B':(.115,.493,.018,3.65,.402,.043,.091,.49,.29,-.081),'C':(.505,.366,.058,5.12,.328,.033,.073,.314,.66,-.060)}
shots=[(cam,rig,mat,'Silver') for cam in ['Body','Detail'] for rig in ['Studio','Edge'] for mat in 'ABC']+ [('Contact',rig,'C',ink)for rig in ['Studio','Edge']for ink in ['Silver','Dark']]+[('Weave',rig,'C','Silver') for rig in ['Studio','Edge']]
names=[f'{i:02d}_{a}_{b}_{d if a=="Contact" else c}'for i,(a,b,c,d) in enumerate(shots,1)]
frontlights=[('Long key',(156,84,133),30,194,315000,(1,.956,.89),(0,0,96),-16),('Crown',(10,-98,197),158,32,307000,(.81,.91,1),(0,0,85),5),('Side rim',(-122,-74,126),16,176,256000,(.83,.92,1),(-20,1,85),-10),('Front softbox',(-60,155,182),127,150,222000,(.985,.985,1),(0,0,81),-32),('Cable rake',(110,-99,77),26,87,81000,(1,.96,.92),(36,-2,45),35)]
inkref={'Silver':(.205,.22,.24,1),'Dark':(.0105,.0125,.016,1)}
def value(sock,v,i=0):
 sock.default_value=v
 if i:sock.keyframe_insert('default_value',frame=i)
def setup():
 assert Path(bpy.data.filepath).resolve()==source and hashlib.sha256(source.read_bytes()).hexdigest()==sh
 s.name='P05 V03 / Graphite · DACCB';s.timeline_markers.clear();s.frame_start=1;s.frame_end=len(shots);s.render.filepath='//01_材质渲染/V03_';s.render.use_persistent_data=True;s.cycles.samples=24;s.cycles.adaptive_threshold=.014;s.cycles.seed=31;s.cycles.use_animated_seed=False
 body.active_material.name='V03 / Graphite · A B C';o('03   Contact').active_material.name='V03 / Contact · ink';pad.nodes['Mix (Legacy)'].label='Silver or graphite ink';base=tuple(nt.nodes['Finish'].inputs['Base Color'].default_value);print('graphite',base);assert abs(base[0]-.074)<.0001
 ramp=nt.nodes['Graphite tonal grain'];mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=ramp.location;nt.nodes.remove(ramp);mix.name='Fine grain contrast';mix.label='Grain · same midtone';nt.links.new(nt.nodes['Surface micrograin'].outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Finish'].inputs['Base Color'])
 for j,m in enumerate(yarns):
  m.name=f'V03 / Nylon {j+1}';bs=m.node_tree.nodes['Principled BSDF'];
  for tag,vals in [('Base Color',[(.011,.012,.014,1),(.032,.034,.038,1)]),('Roughness',[.377,.292]),('Sheen Weight',[.24,.178]),('Sheen Roughness',[.31,.245]),('Specular IOR Level',[.53,.61]),('Metallic',[.035,.055])]:value(bs.inputs[tag],vals[j])
 plug=o('L02').active_material;plug.name='V03 / Overmold';n=plug.node_tree.nodes;assert o('L04').active_material==plug
 value(n['Finish'].inputs['Specular IOR Level'],.45);value(n['Surface micrograin'].inputs['Scale'],4.15);value(n['Soft relief'].inputs['Strength'],.38);value(n['Soft relief'].inputs['Distance'],.04);value(n['Micro roughness'].inputs[3],.35);value(n['Micro roughness'].inputs[4],.51)
 for i,el in enumerate(n['Graphite tonal grain'].color_ramp.elements):el.color=tuple(x*(.71+i*.58) for x in (.022,.024,.029))+(1,)
 added=[];col=bpy.data.collections.new('P05 · 02 | Commercial edge lights');s.collection.children.link(col)
 for name,pos,w,h,pow,c,t,roll in frontlights:
  data=bpy.data.lights.new('V03 · '+name,'AREA');data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=pow;data.color=c;a=bpy.data.objects.new('E / '+name,data);col.objects.link(a);a.location=pos;a.rotation_euler=((V(t)-a.location).to_track_quat('-Z','Y').to_matrix()@M.Rotation(rad(roll),3,'Z')).to_euler();a.hide_set(True);added.append(a)
 lightpairs=[(a,a.data.energy,a in added)for a in lights+added];n=nt.nodes
 for i,(cam,rig,m,ink) in enumerate(shots,1):
  s.timeline_markers.new(names[i-1],frame=i).camera=s.objects[cam]
  for a,watts,edge in lightpairs:value_power=watts if edge==(rig=='Edge') else 0;a.data.energy=value_power;a.data.keyframe_insert(data_path='energy',frame=i)
  metal,rough,coat,scale,bump,dist,spread,tint,side,delta=profiles[m]
  for nid,k,v in [('Metallic · grip to side',3,metal),('Metallic · grip to side',4,side),('Semi matte sides',1,delta),('Finish','Coat Weight',coat),('Surface micrograin','Scale',scale),('Soft relief','Strength',bump),('Soft relief','Distance',dist),('Micro roughness',3,rough-spread),('Micro roughness',4,rough+spread)]:value(n[nid].inputs[k],v,i)
  for j in (0,1):value(mix.inputs[j+1],tuple(x*(1+(2*j-1)*tint) for x in base[:3])+(1,),i)
  value(pad.nodes['Mix (Legacy)'].inputs[2],inkref[ink],i)
 for owner in [nt,pad]+[a.data for a in lights+added]:
  for layer in owner.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='CONSTANT'
 s.camera=s.objects['Body'];frame(1);frame(6)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera;ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False
 info=bpy.data.texts.get('P05 | 阅读说明');info.clear();info.write('P05 V03 · DACCB 石墨黑，待审。所有帧独立静态样片。用渲染视图 / F12 检查。\n1–3 原灯 A B C，4–6 轮廓灯 A B C；7–12 对应曲面近景。\n13/14 原灯银灰/深灰，15/16 轮廓灯银灰/深灰。17/18 同一接头与挂绳两套灯光。13–18 暂用 C 作控制项。支架、数显、按键与橙环沿用 V02。\n外壳节点、印环颜色、两套灯的功率由阶梯关键帧驱动。')

def check():
 assert len(s.timeline_markers)==18 and len([a for a in s.objects if a.name.startswith('W02') and not a.hide_render])==80
 assert abs(pad.nodes['Math.001'].inputs[1].default_value-19)<.0001
 for i,(cam,rig,m,ink) in enumerate(shots,1):
  frame(i);assert s.camera.name==cam,(i,s.camera.name);lit=[a for a in s.objects if a.type=='LIGHT'and a.data.energy>0];assert len(lit)==5 and all(a.name.startswith('E /')==(rig=='Edge') for a in lit)
  assert np.allclose(tuple(pad.nodes['Mix (Legacy)'].inputs[2].default_value),inkref[ink]);n=nt.nodes
  def v(name,k):return n[name].inputs[k].default_value
  assert np.allclose([v('Metallic · grip to side',3),sum(v('Micro roughness',j)for j in (3,4))/2,v('Finish','Coat Weight'),v('Surface micrograin','Scale'),v('Soft relief','Strength'),v('Soft relief','Distance')],profiles[m][:6]);assert np.allclose((np.array(v('Fine grain contrast',1))+np.array(v('Fine grain contrast',2)))/2,[.074,.080,.091,1])
  sig=[tuple(x for row in a.matrix_world for x in row)for a in s.objects if a.type not in ('LIGHT','CAMERA')];assert i==1 or sig==old;old=sig
 print('PASS: 18 combinations, fixed graphite midpoint, 5 active lights, original 80 strands, fixed pose and contact ink',flush=True);frame(6)
if mode!='probe':
 if mode in ['save','draft']:setup()
 check()
 if mode=='save':
  assert not file.exists();bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
 if mode in ('draft','final'):
  pref=ctx.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';dev=pref.get_devices_for_type('OPTIX');assert any(a.type=='OPTIX' for a in dev)
  for a in dev:a.use=a.type=='OPTIX'
  s.cycles.device='GPU';print('GPU',[(d.name,d.type)for d in dev if d.use],flush=True)
  if mode=='draft':s.cycles.samples=5;s.render.resolution_percentage=39
  for i in ([int(n) for n in args[1:]] or range(1,len(shots)+1)):
   frame(i);s.render.filepath=str((D if mode=='draft' else P/'01_材质渲染')/(names[i-1]+'.png'));print('Rendering',names[i-1],flush=True);bpy.ops.render.render(write_still=True)
