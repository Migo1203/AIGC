import bpy,math,numpy as np,sys,hashlib
from math import sin,cos,radians as rad,pi
from pathlib import Path
from mathutils import Vector as V,Matrix as M
D=Path(__file__).resolve().parent;P=D.parent;file=P/'P05_Finish_V01.blend';ctx=bpy.context;s=ctx.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
def o(pre): return next(a for a in s.objects if a.name.startswith(pre))
def frame(i):s.frame_set(i);ctx.view_layer.update()
body=o('01   Shell');unit=o('P04 / Assembly');leaf=o('S02 /');hinge=o('S00 /');core=o('W01 /')
if mode=='probe':
 print(s.render.engine,s.cycles.device,s.view_settings.view_transform,s.view_settings.look)
 for ob in [body,leaf,o('03   Contact'),o('D01'),o('W01'),o('S01'),o('L02')]:print(ob.name,[(m.name,m.users)for m in ob.data.materials]);
 for m in [body.active_material,leaf.active_material]:
  print('MAT',m.name)
  for n in m.node_tree.nodes:
   print(n.name,n.label,[(i.name,i.links[0].from_node.name if i.is_linked else (i.default_value if i.type=='VALUE' else tuple(i.default_value) if i.type=='RGBA' else '-')) for i in n.inputs if i.is_linked or i.name in ['Base Color','Metallic','Roughness','Strength','Distance','Scale','IOR','Coat Weight']])
 print('parents',[(a.name,a.parent and a.parent.name) for a in s.objects if a.type in ['EMPTY','LIGHT']]); print([(k.name,k.value)for k in core.data.shape_keys.key_blocks]);print('stand',hinge.rotation_euler,leaf.matrix_local);print('body',body.matrix_local);print('lamp',[(a.name,tuple(a.location),a.data.energy) for a in s.objects if a.type=='LIGHT']);print('colors',s.world.name)
variants=[('A','Soft matte',.0,.585,.05,.38,3.4,.17,.039,.045),('B','Satin micrograin',.53,.335,.09,.28,4.9,.34,.037,.081),('C','Gloss glaze',.12,.215,.63,.126,6.7,.044,.007,.012)]
labels=['ABC'[i%3]+('_Body' if i<3 else '_Detail') for i in range(6)]
def matbuild():
 orig=body.active_material;col=tuple(orig.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value);m=bpy.data.materials.new('P05 / Graphite · A B C');m.use_nodes=True;m.diffuse_color=col;body.data.materials[0]=m;nt=m.node_tree;nt.nodes.clear();wire=nt.links.new
 def node(kind,pos,label):
  a=nt.nodes.new('ShaderNode'+kind);a.name=label;a.label=label;a.location=pos;return a
 coord=node('TexCoord',(-1360,80),'Local mm');shaders=[]
 for i,(code,name,metal,rough,coat,cr,freq,st,dist,variation) in enumerate(variants):
  y=740-i*870;bs=node('BsdfPrincipled',(-185,y),code+' / '+name);bs.width=245;bs.inputs['Base Color'].default_value=col;bs.inputs['Metallic'].default_value=metal;bs.inputs['Coat Weight'].default_value=coat;bs.inputs['Coat Roughness'].default_value=cr;bs.inputs['IOR'].default_value=1.47;bs.inputs['Roughness'].default_value=rough
  tex=node('TexNoise',(-1040,y),code+' / Grain');tex.inputs['Scale'].default_value=freq;tex.inputs['Detail'].default_value=2.0;tex.inputs['Roughness'].default_value=.54;wire(coord.outputs['Object'],tex.inputs['Vector']);bump=node('Bump',(-570,y-285),code+' / Micro relief');bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=st;wire(tex.outputs['Fac'],bump.inputs['Height']);wire(bump.outputs['Normal'],bs.inputs['Normal']);r=node('MapRange',(-570,y),code+' / Roughness');r.inputs[3].default_value=rough-variation;r.inputs[4].default_value=rough+variation;wire(tex.outputs['Fac'],r.inputs[0]);wire(r.outputs[0],bs.inputs['Roughness']);shaders.append(bs)
  if i<2:
   tint=node('ValToRGB',(-640,y+236),code+' / Grain contrast');amount=[.16,.31][i];tint.color_ramp.elements[0].color=tuple(x*(1-amount)for x in col[:3])+(1,);tint.color_ramp.elements[1].color=tuple(x*(1+amount)for x in col[:3])+(1,);wire(tex.outputs['Fac'],tint.inputs[0]);wire(tint.outputs[0],bs.inputs['Base Color'])
 mix=node('MixShader',(205,250),'Select B');last=node('MixShader',(473,105),'Select C');out=node('OutputMaterial',(763,105),'Shell only');wire(shaders[0].outputs[0],mix.inputs[1]);wire(shaders[1].outputs[0],mix.inputs[2]);wire(mix.outputs[0],last.inputs[1]);wire(shaders[2].outputs[0],last.inputs[2]);wire(last.outputs[0],out.inputs[0]);
 for j in range(6):
  for k,x in enumerate((mix,last),1):
   x.inputs[0].default_value=float(j%3==k);x.inputs[0].keyframe_insert('default_value',frame=j+1)
 for layer in nt.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='CONSTANT'

def verts(a):
 ev=a.evaluated_get(ctx.evaluated_depsgraph_get());me=ev.to_mesh();v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);ev.to_mesh_clear();xf=np.array(ev.matrix_world);return v.reshape(-1,3)@xf[:3,:3].T+xf[:3,3]
def look(a,p,roll=0):a.rotation_euler=((V(p)-a.location).to_track_quat('-Z','Y').to_matrix()@M.Rotation(rad(roll),3,'Z')).to_euler()
def make():
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='54510e4d5983a7c63928a48ab29742844657053445e6812579e0859558d4b293';frame(1);s.name='P05 / Graphite · 3 finishes';s.timeline_markers.clear();s.camera=None;cams=o('01_Standby').users_collection[0];cams.name='04 │ P05 · Finish cameras';rig=o('Studio / Light');rig.animation_data_clear();rig.rotation_euler=(0,0,0)
 for a in list(s.objects):
  if a.type=='CAMERA':bpy.data.objects.remove(a,do_unlink=True)
  elif a.name.startswith(('M00','M01','M02','M03','M04','M05','M06','M07','M08')):a.hide_render=True;a.hide_viewport=True
  elif a.name.startswith(('W01','W02')):
   for k in list(a.data.shape_keys.key_blocks)[1:]:k.value=0
 hinge.rotation_euler.x=0;unit.rotation_quaternion=(1,0,0,0);unit.location=(0,0,83);ctx.view_layer.update();matbuild()
 for n,pos,w,h,power,c,focus,roll in [('Window',(108,109,245),96,226,450000,(1,.965,.917),(0,0,82),-21),('Edge',(93,-89,175),47,176,358000,(.85,.918,1),(0,0,72),16),('Rim',(-107,-66,146),24,158,195000,(.825,.91,1),(0,0,89),-8),('Bounce',(-120,165,74),195,132,104000,(.94,.965,1),(0,0,80),0),('Hinge softbox',(-34,70,224),105,28,88500,(1,.94,.87),(0,0,125),25)]:
  a=o(n);a.location=pos;a.data.energy=power;a.data.size=w;a.data.size_y=h;a.data.color=c;look(a,focus,roll)
 s.frame_start=1;s.frame_end=6;s.render.resolution_x=1200;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.021;s.render.use_persistent_data=True;s.render.filepath='//01_材质渲染/P05_';s.view_settings.exposure=-.24;s.cycles.seed=31;s.cycles.use_animated_seed=False
 ctx.view_layer.update();cloud=np.concatenate([verts(a) for a in s.objects if not a.hide_render and a.type in ('MESH','CURVE','FONT') and not a.name.startswith(('W02','Desk'))]);print('lowest',cloud[:,2].min());
 for k,(label,az,el,roll,focus,span) in enumerate([('Body',-145,20,17,(13,0,78),159),('Detail',-134,22,22,(-26,6,115),58)]):
  a=rad(az);e=rad(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));cd=bpy.data.cameras.new(label);cam=bpy.data.objects.new(label,cd);cams.objects.link(cam);cam.location=V(focus)+d*span*2.85;look(cam,focus,roll);cd.lens=102.6;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.4;cd.clip_end=30000;cam.hide_set(True);ctx.view_layer.update()
  if not k:
   mat=np.array(cam.matrix_world.inverted());xyz=cloud@mat[:3,:3].T+mat[:3,3];uv=-xyz[:,:2]/xyz[:,2:]*2.85;cx,cy=(uv.min(0)+uv.max(0))*.5;cd.shift_x=cx;cd.shift_y=cy-.002;print('bounds',(uv.max(0)-uv.min(0))*[1,1200/1080]);s.camera=cam
  for j in range(3):s.timeline_markers.new(labels[3*k+j],frame=3*k+j+1).camera=cam
 frame(4);frame(2);ctx.view_layer.objects.active=body;body.select_set(True)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera;ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.overlay.show_overlays=False
 info=bpy.data.texts.get('P04 | 阅读说明');info.name='P05 | 阅读说明';info.clear();info.write('P05 V01｜石墨黑外壳表面试验，非定稿。\n1 A 柔雾  2 B 细砂缎面  3 C 亮釉；4、5、6 帧为各自的侧屏近景。每组三个画面仅外壳材质变化。\n01 Shell 材质节点 A/B/C 独立，可在 Roughness 节点调节范围；支架、数显、磁吸面、弯头与编织线未更换材质。')
def verify():
 nt=body.active_material.node_tree;assert all(tuple(nt.nodes[k+' / '+n].inputs['Base Color'].default_value)==tuple(nt.nodes['A / Soft matte'].inputs['Base Color'].default_value) for k,n,*rest in variants)
 for j in range(6):
  frame(j+1);assert s.camera.name==('Body' if j<3 else 'Detail');assert [nt.nodes['Select '+k].inputs[0].default_value for k in 'BC']==[float(j%3==v)for v in (1,2)];assert hinge.rotation_euler.x==0 and o('M01').hide_render
  sig=[(a.name,tuple(a.matrix_world[r][c]for r in range(4)for c in range(4))) for a in s.objects if not a.hide_render];assert j==0 or sig==before;before=sig
  print(j+1,labels[j],s.camera.name,'OK')
 assert len([a for a in s.objects if a.name.startswith('W02') and not a.hide_render])==80;frame(2);print('check passed',flush=True)
if mode!='probe':
 if mode in ('draft','save'):make()
 verify()
 if mode=='save':
  assert not file.exists();bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
 if mode in ('draft','final'):
  if mode=='draft':
   s.render.resolution_percentage=38;s.cycles.samples=4
   for a in s.objects:
    if a.name.startswith('W02'):a.hide_render=True
  for j in ([int(i) for i in args[1:]] or range(1,7)):
   frame(j);s.render.filepath=str((D if mode=='draft' else P/'01_材质渲染')/(labels[j-1]+'.png'));print('RENDER',j,flush=True);bpy.ops.render.render(write_still=True)

