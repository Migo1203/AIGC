import bpy,sys
from pathlib import Path
D=Path(__file__).parent;P=D.parent;ref=P.parent/'V02'/'02_制作记录';s=bpy.context.scene;variant=sys.argv[sys.argv.index('--')+1];proof='proof' in sys.argv
verify=(ref/'verify.py').read_text(encoding='utf-8-sig');exec(verify,{'__file__':str(ref/'verify.py')})
exec((D/'withdraw.py').read_text(encoding='utf-8-sig'),{})
root=bpy.data.objects['USB-C | Rigid connector'];s.frame_set(1);position=root.location.copy()
for i,name in [(6,'Side'),(7,'Underside')]:
 s.frame_set(i);bpy.context.view_layer.update();assert (root.location-position).length<.0001 and s.camera.name=='Dock / '+name
 assert all([k.value==0 for o in s.objects if o.name.startswith('W0') and o.type=='CURVE' and o.data.shape_keys for k in list(o.data.shape_keys.key_blocks)[1:]])
 print('DETAIL',name,s.view_settings.exposure,flush=True)
 s.render.resolution_x=640 if proof else 1320;s.render.resolution_y=420 if proof else 870;s.cycles.samples=4 if proof else 16;s.cycles.use_denoising=True;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA';s.render.filepath=str((D if proof else P/'01_状态渲染')/(variant+'_'+name+'.png'));bpy.ops.render.render(write_still=True)

