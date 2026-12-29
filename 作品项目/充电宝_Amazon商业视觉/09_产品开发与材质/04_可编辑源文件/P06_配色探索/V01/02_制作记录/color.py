from pathlib import Path
import bpy,sys,hashlib,numpy as np,shutil
D=Path(__file__).resolve().parent;P=D.parent;src=P.parents[1]/'P05_材质与配色'/'V04';v4=src/'P05_Finish_V04.blend';out=P/'P06_Color_V01.blend';raw=P/'01_配色渲染'
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];s=bpy.context.scene;assert bpy.app.background
assert hashlib.sha256(v4.read_bytes()).hexdigest()=='38f737ee9c8113e9251ecd6332d93daffea4508765f22d337e99a40c7720a684'
def frame(i):s.frame_set(i);bpy.context.view_layer.update()
def mat(n):return next(a for a in bpy.data.materials if a.name.startswith(n if mode=='save' else {'V04 / Graphite':'P06 / Shell','V04 / Contact':'P06 / Contact','V02 / 04':'P06 / Stand','V02 / 06':'P06 / Side key','01 / Satin graphite':'P06 / Perimeter'}[n]))
frame(1);body=mat('V04 / Graphite');pad=mat('V04 / Contact');stand=mat('V02 / 04');key=mat('V02 / 06');edge=mat('01 / Satin graphite')
ns=body.node_tree.nodes['Fine grain contrast'];cp=pad.node_tree.nodes['Mix (Legacy)'];eb=edge.node_tree.nodes['Principled BSDF'].inputs[0]
def ramp(m):return m.node_tree.nodes['Graphite tonal grain'].color_ramp.elements
# scene-linear RGB controls: shell, contact panel, stand, key; orange, dark ink and braid stay fixed
pal=[('A_Graphite',(.074,.080,.091),(.045,.049,.057),(.141,.153,.17),(.154,.167,.185)),('B_Porcelain',(.734,.693,.608),(.620,.590,.528),(.665,.624,.544),(.565,.526,.459)),('C_Titanium',(.405,.441,.484),(.342,.372,.403),(.415,.452,.491),(.359,.39,.438)),('D_Slate',(.091,.178,.268),(.069,.132,.201),(.129,.242,.356),(.152,.252,.349))]
shots=[(i,c)for c in ('Body','Contact') for i in range(4)]
def tag(j):
 i,c=shots[j-1];return f'{j:02d}_{pal[i][0]}_{c}'
def sockets(i):
 _,b,p,t,k=pal[i];q=[(ns.inputs[1],'default_value',np.array(b)*.686),(ns.inputs[2],'default_value',np.array(b)*1.314),(cp.inputs[1],'default_value',p),(eb,'default_value',b)]
 for m,base,spread in ((stand,t,.205),(key,k,.095)):
  for a,el in enumerate(ramp(m)):q.append((el,'color',np.array(base)*(1+(2*a-1)*spread)))
 return q
if mode=='save':
 assert Path(bpy.data.filepath).resolve()==v4 and not out.exists()
 s.name='P06 V01 / Color study';s.frame_start=1;s.frame_end=8;s.timeline_markers.clear();s.render.filepath='//01_配色渲染/P06_';s.camera=s.objects['Body']
 print('edge users',[(a.name,a.hide_render) for a in s.objects if a.active_material==edge]);print('base',[(k,tuple(getattr(sock,k)))for sock,k,v in sockets(0)])
 originals=[tuple(getattr(sock,k))for sock,k,v in sockets(0)]
 for j,(i,c) in enumerate(shots,1):
  s.timeline_markers.new(tag(j),frame=j).camera=s.objects[c]
  for u,(sock,k,val) in enumerate(sockets(i)):
   assert i!=0 or np.allclose(originals[u][:3],val,atol=1e-5),(u,val,originals[u]);setattr(sock,k,originals[u] if i==0 else (*val,1.));sock.keyframe_insert(data_path=k,frame=j)
 for m,n in zip([body,pad,stand,key,edge],['Shell','Contact','Stand','Side key','Perimeter']):
  m.name='P06 / '+n
  for l in m.node_tree.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for point in fc.keyframe_points:point.interpolation='CONSTANT'
 info=bpy.data.texts.get('P05 | 阅读说明');info.name='P06 | 阅读说明';info.clear();info.write('P06 V01 · 待审。01–04 握持面 / 05–08 磁吸面，依次为石墨黑、暖瓷白、冷钛银、岩海蓝。F12 查看。色彩通过材质节点阶梯帧切换。外壳微砂、原棚光、深灰细环、黑色编织线与接头、信号橙和数显不变。色名只指外观。')
else:assert Path(bpy.data.filepath).resolve()==out
for j,(i,c) in enumerate(shots,1):
 frame(j);assert s.camera.name==c,(s.camera.name,c);assert np.allclose(tuple(cp.inputs[2].default_value),[.0105,.0125,.016,1]);assert len([a for a in s.objects if a.type=='LIGHT'])==5
 for sock,k,val in sockets(i):assert np.allclose(tuple(getattr(sock,k))[:3],val,atol=1e-5),(j,k,val,getattr(sock,k))
 sig=[(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0)for a in s.objects];assert j==1 or sig==old;old=sig
frame(1);print('PASS: 8 shots; same ink, geometry transforms and lighting',flush=True)
if mode=='save':
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 for j,name in [(1,'01_Grip'),(5,'03_Contact')]:shutil.copyfile(src/'01_材质渲染'/(name+'.png'),raw/(tag(j)+'.png'))
if mode=='render':
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for d in devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU'
 for j in [int(x) for x in args[1:]] or [2,3,4,6,7,8]:
  frame(j);s.render.filepath=str(raw/(tag(j)+'.png'));print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True)

