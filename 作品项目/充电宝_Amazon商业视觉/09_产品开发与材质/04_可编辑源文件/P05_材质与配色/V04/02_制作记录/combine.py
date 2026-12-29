import bpy,sys,hashlib,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent; P=D.parent; ctx=bpy.context; scene=ctx.scene
args=sys.argv[sys.argv.index('--')+1:]; mode=args[0]; assert bpy.app.background
v2,v3,v4=[P.parent/f'V0{i}'/f'P05_Finish_V0{i}.blend' for i in (2,3,4)]
for src,sha in [(v2,'86c05e0335d9729aa071f86a0d3549e19f399a3b939238259b7997486c037295'),(v3,'066f28a348dddbba862151cdda7757470551b088a0471c382ad8695e8f0829be')]:assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
cams=['Body','Detail','Contact','Stand','Display','Weave'];tags=['01_Grip','02_Shoulder','03_Contact','04_Stand','05_Display','06_Braid']
def frame(i):scene.frame_set(i);ctx.view_layer.update()
def obj(pre):return next(x for x in scene.objects if x.name.startswith(pre))
frame(1);body=obj('01   Shell');pad=obj('03   Contact')
if mode=='save':
 assert not v4.exists() and Path(bpy.data.filepath).resolve()==v2
 with bpy.data.libraries.load(str(v3),link=False) as (src,app):
  app.materials=['V03 / Graphite · A B C','V03 / Contact · ink']
 for target,m,name in zip([body,pad],app.materials,['V04 / Graphite C · Micro satin','V04 / Contact · dark graphite']):
  assert m and m.library is None
  nt=m.node_tree; act=nt.animation_data.action
  # Read each animated socket at the same studio shot: 14 = graphite C and dark ink.
  keys=[(fc.data_path,fc.array_index,fc.evaluate(14)) for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves];assert keys
  nt.animation_data_clear()
  for path,k,val in keys:
   assert path.endswith('.default_value');sock=nt.path_resolve(path.rsplit('.',1)[0]);value=sock.default_value
   if hasattr(value,'__len__'):value[k]=val
   else:sock.default_value=val
  if act.users==0:bpy.data.actions.remove(act)
  source_mat=m;m=source_mat.copy();assert source_mat.users==0;bpy.data.materials.remove(source_mat)
  old=target.active_material;print('MATERIAL',old.name,'=>',name,len(keys));old.user_remap(m);m.name=name
  if old.users==0:bpy.data.materials.remove(old)
 for lib in list(bpy.data.libraries):
  print('source library',lib.users,lib.users_id); assert not lib.users_id; bpy.data.libraries.remove(lib,do_unlink=True)
 pad.active_material.node_tree.nodes['Mix (Legacy)'].label='Dark graphite ink · fixed'
 scene.name='P05 V04 / Graphite · CBCA';scene.frame_start=1;scene.frame_end=6;scene.timeline_markers.clear()
 for i,k in enumerate(cams,1):scene.timeline_markers.new(tags[i-1],frame=i).camera=scene.objects[k]
 scene.camera=scene.objects['Body'];scene.render.filepath='//01_材质渲染/V04_';scene.render.use_persistent_data=True;scene.cycles.seed=31;scene.cycles.use_animated_seed=False;scene.cycles.samples=32;scene.cycles.adaptive_threshold=.012
 scene['P05 selection']='CBCA | C micro satin, dark ink, V02 cable and plug, original studio lights'
 for col in bpy.data.collections:
  if 'Six cameras' in col.name:col.name=col.name.replace('V02','V04')
 info=bpy.data.texts.get('P05 | 阅读说明');info.clear();info.write('P05 V04 / CBCA 石墨黑整合稿 · 待审\n一套材质，六个静态视角。01 握持面 02 曲面 03 磁吸面 04 支架 05 数显 06 编织线与接头。切换帧后用 F12 审阅。\n外壳与磁吸面取 V03 第 14 帧静态值，编织线和接头、信号橙、原棚光均来自 V02，未引入商业轮廓灯。')
else:assert Path(bpy.data.filepath).resolve()==v4 and scene.frame_current==1
assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False),bpy.utils.blend_paths(absolute=True,packed=False)
assert len([a for a in scene.objects if a.type=='LIGHT'])==5
assert scene.render.resolution_percentage==100 and (scene.render.resolution_x,scene.render.resolution_y)==(1200,1080)
for i,k in enumerate(cams,1):
 frame(i);assert scene.camera.name==k;nt=body.active_material.node_tree;n=nt.nodes;pt=pad.active_material.node_tree
 assert not nt.animation_data and not pt.animation_data
 assert np.allclose([n['Metallic · grip to side'].inputs[3].default_value,n['Metallic · grip to side'].inputs[4].default_value,n['Surface micrograin'].inputs['Scale'].default_value,n['Soft relief'].inputs['Strength'].default_value,n['Micro roughness'].inputs[3].default_value,n['Micro roughness'].inputs[4].default_value],[.505,.66,5.12,.328,.293,.439])
 assert np.allclose(pt.nodes['Mix (Legacy)'].inputs[2].default_value,[.0105,.0125,.016,1]) and abs(pt.nodes['Math.001'].inputs[1].default_value-19)<1e-5
 strands=[a for a in scene.objects if a.name.startswith('W02')and not a.hide_render];assert len(strands)==80 and {round(a.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value,3)for a in strands}=={.48,.421}
 assert obj('L02').active_material==obj('L04').active_material and not obj('L02').active_material.name.startswith('V03')
 sig=[(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0) for a in scene.objects];assert i==1 or sig==old;old=sig
print('PASS: CBCA materials, 80 strands, 5 fixed lamps, 6 cameras, no dependent library',flush=True);frame(1)
if mode=='save':bpy.ops.wm.save_as_mainfile(filepath=str(v4),compress=True,relative_remap=False)
if mode in ['final','cpu']:
 if mode=='cpu':
  scene.cycles.device='CPU'
 else:
  pref=ctx.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';dev=pref.get_devices_for_type('OPTIX');assert any(a.type=='OPTIX' for a in dev)
  for a in dev:a.use=a.type=='OPTIX'
  scene.cycles.device='GPU';print('GPU',[(d.name,d.type)for d in dev if d.use],flush=True)
 for i in [int(k) for k in args[1:]] or [1,3,2,6,4,5]:
  frame(i);scene.render.filepath=str((P/'01_材质渲染' if mode=='final' else D)/(tags[i-1]+'.png'));print('RENDER',tags[i-1],flush=True);bpy.ops.render.render(write_still=True)



