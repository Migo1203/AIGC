from pathlib import Path
import bpy,sys,hashlib,numpy as np,math
from mathutils import Matrix as M,Vector as V
from math import sin,cos,pi,radians as rad
D=Path(__file__).resolve().parent;P=D.parent;file=P/'P05_Finish_V02.blend';ctx=bpy.context;s=ctx.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
def o(pre): return next(a for a in s.objects if a.name.startswith(pre))
def frame(i):s.frame_set(i);ctx.view_layer.update()
body=o('01   Shell');unit=o('P04 / Assembly');leaf=o('S02 /');hinge=o('S00 /');core=o('W01 /');frame(2)
if mode=='probe':
 seen=set();mats=set()
 for a in sorted(s.objects,key=lambda x:x.name):
  if a.hide_render or a.type not in ('MESH','CURVE','FONT') or a.name[:3] in seen:continue
  seen.add(a.name[:3]);print(a.name,'->',[(m.name,m.users) for m in a.data.materials]);mats.update(a.data.materials)
 for m in sorted(mats,key=lambda x:x.name):
  if m==body.active_material:continue
  n=m.node_tree.nodes if m.use_nodes else [];print(m.name,[(b.name,[(k.name,k.links[0].from_node.name if k.is_linked else round(k.default_value,4) if k.type=='VALUE' else tuple(round(x,4) for x in k.default_value))for k in b.inputs if k.name in ('Base Color','Roughness','Metallic','IOR','Transmission Weight','Coat Weight','Specular IOR Level','Emission Strength')])for b in n if b.type=='BSDF_PRINCIPLED'], [b.name for b in n if b.type not in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED')][:8]);
 print('glass',o('D02').matrix_local);print('ring',[(n.name,n.label)for n in o('03   Contact').active_material.node_tree.nodes if n.label]);print('lights',[(a.name,tuple(a.location))for a in s.objects if a.type=='LIGHT']);print('cameras',[(a.name,tuple(a.location))for a in s.objects if a.type=='CAMERA'])
 for m in [o('03   Contact').active_material,o('D02').active_material]:
  for n in m.node_tree.nodes:
   if n.type in ('MATH','SEPARATE_XYZ','BSDF_PRINCIPLED','TEX_COORD'):continue
   print(n.name,[(i.name,i.links[0].from_node.name if i.is_linked else (round(i.default_value,3) if i.type=='VALUE' else tuple(i.default_value) if i.type=='RGBA' else '-')) for i in n.inputs]);
 from collections import Counter
 print(Counter(a.active_material.name for a in s.objects if a.name.startswith('W02')))
 for name in ['01   Shell','S02','L02 /','L07','W01','D02','D04']:
  ob=o(name);print(ob.name,'bounds',np.round(np.array([ob.matrix_world@V(v) for v in ob.bound_box]).min(0),2),np.round(np.array([ob.matrix_world@V(v) for v in ob.bound_box]).max(0),2))
 print('Transforms',unit.matrix_world);print('mask',o('03   Contact').matrix_local);print('local',body.matrix_local)
labels=['01_Grip','02_Shoulder','03_Contact','04_Stand','05_Display','06_Braid']
source=P.parent/'V01'/'P05_Finish_V01.blend'
def setval(bs,**args):
 for k,v in args.items():bs.inputs[k.replace('_',' ')].default_value=v
def node(nt,kind,x,y,tag):
 a=nt.nodes.new('ShaderNode'+kind);a.name=tag;a.label=tag;a.location=(x,y);return a
def material(label,color,metal,rough,coat,cr,freq=0,amount=.0,dist=.0,spread=.0,grain=.0,side=False):
 m=bpy.data.materials.new('V02 / '+label);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();ln=nt.links.new;m.diffuse_color=(*color,1);m.roughness=rough;m.metallic=metal
 out=node(nt,'OutputMaterial',630,90,'Surface');bs=node(nt,'BsdfPrincipled',275,90,'Finish');bs.width=255;ln(bs.outputs[0],out.inputs[0]);setval(bs,Base_Color=(*color,1),Metallic=metal,Roughness=rough,IOR=1.47,Coat_Weight=coat,Coat_Roughness=cr)
 if not freq:return m,bs
 xyz=node(nt,'TexCoord',-1590,30,'Object mm');noise=node(nt,'TexNoise',-1320,30,'Surface micrograin');ln(xyz.outputs['Object'],noise.inputs[0]);setval(noise,Scale=freq,Detail=1.65,Roughness=.48);fac=noise.outputs['Fac'];bump=node(nt,'Bump',-450,-380,'Soft relief');setval(bump,Strength=amount,Distance=dist);ln(fac,bump.inputs['Height']);ln(bump.outputs[0],bs.inputs['Normal']);r=node(nt,'MapRange',-825,-20,'Micro roughness');r.inputs[3].default_value=rough-spread;r.inputs[4].default_value=rough+spread;ln(fac,r.inputs[0]);roughout=r.outputs[0]
 if grain:
  ramp=node(nt,'ValToRGB',-820,297,'Graphite tonal grain');ln(fac,ramp.inputs[0]);ln(ramp.outputs[0],bs.inputs['Base Color']);
  for i in [0,1]:ramp.color_ramp.elements[i].color=tuple(v*(1+grain*(i*2-1))for v in color)+(1,)
 if side:
  # Side strip blends around the radius using the local, unbumped normal. No mesh seams.
  geom=node(nt,'NewGeometry',-1580,650,'Unperturbed normal');local=node(nt,'VectorTransform',-1350,650,'Object space');local.vector_type='NORMAL';local.convert_from='WORLD';local.convert_to='OBJECT';ln(geom.outputs['Normal'],local.inputs[0]);sep=node(nt,'SeparateXYZ',-1115,640,'Across sides');ln(local.outputs[0],sep.inputs[0]);ab=node(nt,'Math',-925,640,'Symmetric sides');ab.operation='ABSOLUTE';ln(sep.outputs['X'],ab.inputs[0]);mask=node(nt,'MapRange',-696,650,'Side transition');mask.interpolation_type='SMOOTHERSTEP';mask.inputs[1].default_value=.55;mask.inputs[2].default_value=.995;ln(ab.outputs[0],mask.inputs[0]);val=mask.outputs[0]
  met=node(nt,'MapRange',-330,585,'Metallic · grip to side');ln(val,met.inputs[0]);met.inputs[3].default_value=metal;met.inputs[4].default_value=.56;ln(met.outputs[0],bs.inputs['Metallic']);mult=node(nt,'Math',-360,152,'Semi matte sides');mult.operation='MULTIPLY_ADD';ln(val,mult.inputs[0]);mult.inputs[1].default_value=-.06;ln(roughout,mult.inputs[2]);roughout=mult.outputs[0]
 ln(roughout,bs.inputs['Roughness']);return m,bs

def put(pre,m):o(pre).data.materials[0]=m
def finish():
 graphite=(.074,.080,.091);m,bs=material('01-02 · Soft satin + side',graphite,.375,.414,.055,.315,8.3,.155,.017,.047,.117,True);put('01   Shell',m)
 # Preserve the exact printed ring and index graphics on the contact plane.
 pad=o('03   Contact').active_material;pad.name='V02 / 03 · Soft contact + ink';nt=pad.node_tree;bs=nt.nodes['Principled BSDF'];setval(bs,Metallic=.04,Roughness=.59,IOR=1.455,Specular_IOR_Level=.37);setval(nt.nodes['Noise Texture'],Scale=9.7,Detail=1.55);setval(nt.nodes['Bump'],Strength=.145,Distance=.018);pm=node(nt,'MapRange',bs.location.x-215,bs.location.y-390,'Ink reflectance');pm.inputs[3].default_value=.59;pm.inputs[4].default_value=.385;nt.links.new(nt.nodes['Mix (Legacy)'].inputs[0].links[0].from_socket,pm.inputs[0]);nt.links.new(pm.outputs[0],bs.inputs['Roughness'])
 m,bs=material('04 · Bead blasted stand',(.141,.153,.17),.84,.365,.052,.25,9.3,.23,.019,.071,.205);put('S02',m)
 # Black laminated display: keep existing white / cyan glyphs. Low transmission avoids exposing the backing.
 m,bs=material('05 · Black display lens',(.002,.004,.007),.0,.105,.185,.085);setval(bs,IOR=1.485,Transmission_Weight=.09,Specular_IOR_Level=.23);put('D02',m)
 # Keep a restrained reflection at the grazing angle, comparable to a dark AR coating.
 nt=m.node_tree;ln=nt.links.new;mask=node(nt,'LayerWeight',-260,410,'Edge response');r=node(nt,'MapRange',10,480,'AR coating');r.inputs[1].default_value=.28;r.inputs[2].default_value=.94;r.inputs[3].default_value=.08;r.inputs[4].default_value=.73;r.interpolation_type='SMOOTHERSTEP';ln(mask.outputs['Facing'],r.inputs[0]);mix=node(nt,'MixShader',760,140,'Dark glass');back=node(nt,'BsdfDiffuse',355,430,'Backing');back.inputs[0].default_value=(.002,.004,.007,1);out=nt.nodes['Surface'];out.location=(1000,140);ln(r.outputs[0],mix.inputs[0]);ln(bs.outputs[0],mix.inputs[1]);ln(back.outputs[0],mix.inputs[2]);ln(mix.outputs[0],out.inputs[0])
 m,bs=material('06 · Metal key',(.154,.167,.185),.84,.265,.115,.21,10,.117,.013,.04,.095);put('D04',m)
 strands=[a for a in s.objects if a.name.startswith('W02')];yarns=sorted(set(a.active_material for a in strands),key=lambda m:m.name);assert len(yarns)==2
 for i,yarn in enumerate(yarns):
  yarn.name='V02 / 07 · Nylon '+str(i+1);bs=yarn.node_tree.nodes['Principled BSDF'];setval(bs,Metallic=.016,Roughness=[.48,.421][i],Sheen_Weight=[.155,.105][i],Sheen_Roughness=.385,Specular_IOR_Level=.395,Anisotropic=.235) if 'Anisotropic' in bs.inputs else setval(bs,Metallic=.016,Roughness=[.48,.421][i],Sheen_Weight=[.155,.105][i],Sheen_Roughness=.385,Specular_IOR_Level=.395)
 m,bs=material('08 · Soft overmold',(.022,.024,.029),.012,.515,.018,.44,7.65,.231,.025,.05,.1);setval(bs,Specular_IOR_Level=.375);put('L02',m);put('L04',m)
 m,bs=material('09 · Signal orange',(.95,.172,.017),.105,.365,.11,.29,9.5,.087,.014,.031,.05);put('L07',m);put('S05',m)

def aim(cam,p,roll):cam.rotation_euler=((V(p)-cam.location).to_track_quat('-Z','Y').to_matrix()@M.Rotation(rad(roll),3,'Z')).to_euler()
def build():
 assert Path(bpy.data.filepath).resolve()==source and hashlib.sha256(source.read_bytes()).hexdigest()=='a85c70541344cfeb4bebb47d8d0e06ac803ec1669dde2ffdc5bc098dedefa35c';s.name='P05 V02 / Soft satin';finish();s.timeline_markers.clear();cams=[o('Body'),o('Detail')];cc=cams[0].users_collection[0];cc.name='04 │ V02 · Six cameras'
 for label,az,el,roll,pos,span in [('Contact',-22,17,-11,(21,0,82),167),('Stand',153,24,-24,(0,8,68),79),('Display',-76,15,-28,(-33,-2,101),59),('Weave',36,-15,-15,(37,-2,43),49)]:
  cd=bpy.data.cameras.new(label);cam=bpy.data.objects.new(label,cd);cc.objects.link(cam);a=rad(az);e=rad(el);cam.location=V(pos)+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*span*3;aim(cam,pos,roll);cd.lens=108;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.clip_start=.3;cd.clip_end=30000;cam.hide_set(True);cams.append(cam)
 cams[2].data.shift_x=.026;cams[2].data.shift_y=-.021
 for i,cam in enumerate(cams):s.timeline_markers.new(labels[i],frame=i+1).camera=cam
 s.camera=cams[0];s.render.filepath='//01_材质渲染/V02_';frame(6);frame(1)
 for ar in ctx.screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.camera=s.camera;ar.spaces.active.region_3d.view_perspective='CAMERA'
 info=bpy.data.texts.get('P05 | 阅读说明');info.clear();info.write('P05 V02｜石墨黑 · 材质精修，待审。\n1 整机  2 握持曲面  3 磁吸面  4 支架  5 侧屏与按键  6 挂绳与弯头。各帧仅切换相机。\n1、2 对应 V01 B 的 2、5 帧。机位、灯光与曝光不变。材质按 V02 / 01–09 查找，01 与 02 共用外壳，侧边按局部法线渐变过渡。')

def verify():
 assert not hinge.rotation_euler.x and o('M01').hide_render and len([a for a in s.objects if a.name.startswith('W02') and not a.hide_render])==80
 assert o('S05').active_material==o('L07').active_material and o('D04').active_material!=leaf.active_material
 assert 'Side transition' in body.active_material.node_tree.nodes and o('03   Contact').active_material.node_tree.nodes['Math.001'].inputs[1].default_value==19
 for i,k in enumerate(['Body','Detail','Contact','Stand','Display','Weave'],1):
  frame(i);assert s.camera.name==k,(i,s.camera.name);sig=[(a.name,tuple(x for row in a.matrix_world for x in row))for a in s.objects if not a.hide_render];assert i==1 or sig==old;old=sig;print(i,k,'OK')
 frame(1);print('Pose and materials OK',flush=True)
if mode!='probe':
 if mode in ('draft','save'):build()
 verify()
 if mode=='save':
  assert not file.exists();bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
 if mode in ('draft','final'):
  if mode=='draft':s.render.resolution_percentage=39;s.cycles.samples=4
  for j in ([int(i) for i in args[1:]] or range(1,7)):
   frame(j);s.render.filepath=str((D if mode=='draft' else P/'01_材质渲染')/(labels[j-1]+'.png'));print('RENDER',j,flush=True);bpy.ops.render.render(write_still=True)


