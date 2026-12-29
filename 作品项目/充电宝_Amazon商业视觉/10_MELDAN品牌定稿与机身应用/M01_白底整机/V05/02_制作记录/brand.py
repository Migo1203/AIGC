import bpy,sys,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;P=D.parent;R=P/'01_验证渲染';A=P/'03_品牌资产'
src=P.parent/'V04/M01_A_V04.blend';dst=P/'M01_A_V05_MELDAN.blend'
mode,*params=sys.argv[sys.argv.index('--')+1:];ctx=bpy.context;s=ctx.scene
assert mode in ('cal','build','verify') and bpy.app.background
assert Path(bpy.data.filepath).resolve()==(dst if mode=='verify' else src)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='1a67499b2c2bcf4a5066f8be4efeceb15ae7f0b1f6c482137f857a444be1985d'
def say(*a):print('M05:',*a,flush=True)
def frame(i):s.frame_set(i);ctx.view_layer.update();assert s.camera==next(m.camera for m in s.timeline_markers if m.frame==i and m.camera)
frame(14);o=next(x for x in s.objects if x.name.startswith('01   Shell'));W=18.75;H=W*100/565;Z=31.05
if mode!='verify':
 value=float(params[0]);assert .02<value<1
 mat=o.active_material.copy();mat.name='MELDAN / Graphite + Light grey print';o.material_slots[0].link='OBJECT';o.material_slots[0].material=mat
 tree=mat.node_tree;L=tree.links.new;nodes=tree.nodes
 def node(t,name,x,y):
  n=nodes.new(t);n.name=n.label=name;n.location=(x,y);return n
 tex=node('ShaderNodeTexCoord','Logo / shell local',-1510,-950);sep=node('ShaderNodeSeparateXYZ','Local X Y Z',-1290,-950);L(tex.outputs['Object'],sep.inputs[0]);comb=node('ShaderNodeCombineXYZ','Print UV',-795,-960)
 for j,(a,b) in enumerate([(-1/W,.5),(1/H,.5-Z/H)]):
  n=node('ShaderNodeMath',['U / -X','V / Z'][j],-1050,-920-210*j);n.operation='MULTIPLY_ADD';L(sep.outputs[j*2],n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;L(n.outputs[0],comb.inputs[j])
 back=node('ShaderNodeMath','Grip only  Y > 8',-805,-1350);back.operation='GREATER_THAN';L(sep.outputs['Y'],back.inputs[0]);back.inputs[1].default_value=8
 im=bpy.data.images.load(str(A/'MELDAN_V12_mask.png'),check_existing=False);im.name='MELDAN / V12 · ink mask';im.colorspace_settings.name='Non-Color';im.pack();im.filepath='//03_品牌资产/MELDAN_V12_mask.png'
 decal=node('ShaderNodeTexImage','V12 · 100% / packed',-570,-880);decal.image=im;decal.extension='CLIP';decal.interpolation='Linear';L(comb.outputs[0],decal.inputs[0]);mask=node('ShaderNodeMath','Front exclusion',-200,-915);mask.operation='MULTIPLY';L(decal.outputs[0],mask.inputs[0]);L(back.outputs[0],mask.inputs[1]);mask.use_clamp=True
 bs=node('ShaderNodeBsdfPrincipled','MELDAN / ink',273,-925);bs.inputs['Base Color'].default_value=(value*1.014,value*1.019,value*.974,1);bs.inputs['Roughness'].default_value=.49;bs.inputs['Metallic'].default_value=0;L(nodes['Soft relief'].outputs[0],bs.inputs['Normal']);bs.use_custom_color=True;bs.color=(.28,.40,.42)
 mx=node('ShaderNodeMixShader','MELDAN / print',645,92);L(mask.outputs[0],mx.inputs[0]);L(nodes['Finish'].outputs[0],mx.inputs[1]);L(bs.outputs[0],mx.inputs[2]);out=nodes['Surface'];out.location=(900,92);L(mx.outputs[0],out.inputs['Surface']);nodes.active=decal
 o['MELDAN_placement_mm']=[0,9.6,Z,W,H];s.name='M01 / Graphite · MELDAN V05';s.render.filepath='//01_验证渲染/MELDAN_';s['MELDAN_brand']='V12 · 100% | Light grey A | LD A not printed';s['MELDAN_ink_linear']=value
 note=bpy.data.texts.get('M01 | 阅读说明');note.clear();note.write('MELDAN V05 · 石墨黑 / V12 主标，100% 宽度，握持背板浅灰印刷。\n14 磁吸收纳主机位，11 背板，12 拔线，16 支架，13 磁吸接触面。沿用 08–19 整数机位。\n01 Shell > MELDAN / Graphite + Light grey print > MELDAN / ink 修改印色，已嵌入字标遮罩。无额外网格。\nLD A 仅作辅助图形，不印在机身。V04.1 的开启槽校色为后期处理，未在三维母版中重做。')
 ctx.view_layer.update()
else:
 mat=o.active_material;nodes=mat.node_tree.nodes;im=nodes['V12 · 100% / packed'].image;assert im.packed_file and list(im.size)==[4520,800];assert nodes['Surface'].inputs['Surface'].links[0].from_node==nodes['MELDAN / print'];assert bpy.data.objects.get('C5 / Original normals').active_material.name=='P06 / Shell'
assert len(s.objects)==213 and o.active_material==mat and len([m for m in s.timeline_markers if m.camera and 8<=m.frame<=19])==12
for i in range(8,20):
 frame(i);assert o.active_material==mat;printpts=[]
 for dx in (W/2,0,-W/2):
  u,v,_=world_to_camera_view(s,s.camera,o.matrix_world@V((dx,9.6,Z)));printpts.append((round(u*2600,2),round((1-v)*2600,2)))
 say(i,s.camera.name,printpts)
frame(14)
if mode=='build':
 assert not dst.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False);say('SAVED',dst)
else:
 pref=ctx.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True;s.render.image_settings.color_depth='8';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
 def render(i,size,samples,path,crop=None):
  frame(i);s.render.resolution_x=s.render.resolution_y=size;s.cycles.samples=samples;s.cycles.adaptive_threshold=.01;s.render.use_border=bool(crop);s.render.use_crop_to_border=bool(crop)
  if crop:s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=crop
  s.render.filepath=str(path);bpy.ops.render.render(write_still=True);say('render',i,path)
 if mode=='cal':render(14,2600,24,D/'cal.png',(.36,.54,.58,.74))
 else:
  for i in (14,11,13,16):render(i,2600 if i==14 else 1344,40 if i==14 else 20,R/(str(i)+'_Graphite.png'))

