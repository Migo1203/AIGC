from pathlib import Path
import bpy,hashlib,sys
D=Path(__file__).resolve().parent;P=D.parent;R=P/'01_验证渲染';A=P/'03_品牌资产'
assert bpy.app.background
colors={'A':'Graphite','B':'Porcelain','C':'Titanium','G':'RoseGold'}
def nodes(s):
 def obj(n):return next(o for o in s.objects if o.name.startswith(n))
 p=obj('03   Contact');b=obj('01   Shell');assert all(abs(x-y)<1e-4 for x,y in zip(p['plate_mm'],[0,-9.6,-42.4,42,6.3]))
 return p.active_material.node_tree.nodes,b.active_material.node_tree.nodes
def audit(s,k):
 n,b=nodes(s); assert len(s.objects)==213 and abs(n['Plate / density'].inputs[1].default_value-(.91 if k=='B' else .70))<1e-5
 assert n['Plate + magnetic ink'].inputs[0].links[0].from_node==n['Plate / density'] and n['Plate + magnetic ink'].inputs[1].links[0].from_node==n['Math.017']
 assert b['V12 · 100% / packed'].image.packed_file.data==(A/'MELDAN_V12_mask.png').read_bytes()
 return tuple(b['MELDAN / ink'].inputs[0].default_value),tuple(n['Mix (Legacy)'].inputs[2].default_value),[(o.name,len(o.data.vertices))for o in s.objects if o.type=='MESH']
def load(f):
 bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False);return bpy.context.scene
def gpu(s):
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for d in devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.render.film_transparent=True;s.render.resolution_percentage=100;s.cycles.adaptive_threshold=.009
for k in sys.argv[sys.argv.index('--')+1:]:
 ver='V07' if k=='B' else 'V06';src=P.parent/ver/f'M01_{k}_{ver}_MELDAN.blend';dst=P/f'MELDAN_Loop_10K_L10_{k}_{colors[k]}.blend';s=load(src);before=audit(s,k);h=hashlib.sha256(src.read_bytes()).hexdigest()
 if not dst.exists():
  n,b=nodes(s);plate=n['Plate / artwork'];old=plate.image;assert old.users==1 and old.packed_file
  im=bpy.data.images.load(str(A/'MELDAN_L10.png'),check_existing=False);im.name='MELDAN / L10 · Final';im.colorspace_settings.name='Non-Color';im.pack();im.filepath='//03_品牌资产/MELDAN_L10.png';plate.image=im;assert not old.users;bpy.data.images.remove(old)
  if 'V06_plate' in s:del s['V06_plate']
  s.name='MELDAN Loop 10K / L10 / '+colors[k];s['Product']='MELDAN Loop 10K Magnetic Power Bank';s['Model']='L10';s['MELDAN_brand']='MELDAN V12 | 18.75 mm | '+colors[k];s['Nameplate']='MELDAN L10 Magnetic Power Bank | 10,000 mAh · USB-C 30 W · Wireless 15 W';s['Source_SHA256']=h
  note=bpy.data.texts.get('M01 | 阅读说明');note.clear();note.write(s.name+' · V08\n13 磁吸面铭牌，11 握持面，14 手机，16 支架。08–19 整数帧切换机位，F12 渲染。\n03 Contact > Plate / artwork 机身铭牌。Plate / density 第二输入为 '+('0.91' if k=='B' else '0.70')+'。\n01 Shell > MELDAN / ink 控制品牌印色。主标及铭牌已打包。')
  s.render.filepath='//01_验证渲染/L10_'+k+'_';s.frame_set(13);bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
 s=load(dst);assert s['Source_SHA256']==h and s['Model']=='L10' and audit(s,k)==before
 im=nodes(s)[0]['Plate / artwork'].image;assert im.packed_file.data==(A/'MELDAN_L10.png').read_bytes() and list(im.size)==[4000,600] and im.colorspace_settings.name=='Non-Color'
 assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
 for j in range(8,20):
  s.frame_set(j);bpy.context.view_layer.update();assert s.camera==next(m.camera for m in s.timeline_markers if m.frame==j and m.camera)
 print('verified',k,h,'12 cameras, same topology counts, logo, ring, exact L10 mask',flush=True)
 s.frame_set(13);gpu(s)
 for detail,sz,sp in [(False,1600,24),(True,4400,32)]:
  f=R/(k+('_detail' if detail else '_contact')+'.png');
  if f.exists():continue
  s.render.resolution_x=s.render.resolution_y=sz;s.cycles.samples=sp;s.render.use_border=s.render.use_crop_to_border=detail
  if detail:s.render.border_min_x=.311;s.render.border_max_x=.657;s.render.border_min_y=.093;s.render.border_max_y=.223
  s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
