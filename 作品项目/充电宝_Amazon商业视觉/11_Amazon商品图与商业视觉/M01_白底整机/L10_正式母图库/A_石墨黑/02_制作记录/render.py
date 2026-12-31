import bpy,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent;v=P.parents[1]/'V08';model=v/'MELDAN_Loop_10K_L10_A_Graphite.blend';assert bpy.app.background and Path(bpy.data.filepath).resolve()==model and hashlib.sha256(model.read_bytes()).hexdigest()=='28c91386b0da925f616e9b05edec2e16e5eeec86086909e6c15f2b6d697e6fdc'
s=bpy.context.scene;assert s['Model']=='L10' and s.render.engine=='CYCLES';pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX'for d in devices)
for d in devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16';s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.use_border=s.render.use_crop_to_border=False;s.cycles.adaptive_threshold=.008
names=['Contact','OLED','Loop','Grip','Snap','Ring','Hold','Wired','Stand','Display','Plug','Solo'];phone=next(o for o in s.objects if o.name.startswith('M01 /'))
for i in (14,19,8,11,10,12,13,15,16,17,18,9):
 s.frame_set(i);bpy.context.view_layer.update();assert s.camera==next(m.camera for m in s.timeline_markers if m.frame==i and m.camera) and phone.hide_render==(i not in [12,14,15]);file=P/'01_透明原片'/f'{i:02}_{names[i-8]}.png';sz=2600 if i in [8,12,14] else 2100 if i in [13,19] else 1800
 if not file.is_file():
  s.render.resolution_x=s.render.resolution_y=sz;s.cycles.samples=72 if i==8 else 56 if i in [12,13,14,19] else 40;s.render.filepath=str(file);bpy.ops.render.render(write_still=True)
 data=file.read_bytes();assert data[24:26]==bytes([16,6]) and int.from_bytes(data[16:20],'big')==int.from_bytes(data[20:24],'big')==sz and data[-8:-4]==b'IEND';print('MASTER',file.name,sz,s.camera.name,flush=True)
