from pathlib import Path
import bpy,sys,hashlib
D=Path(__file__).resolve().parent; P=D.parent; raw=P/'01_配色渲染'; src=P.parent/'V02'/'P06_Color_V02.blend'; out=P/'P06_Color_V06.blend'
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:];mode=args[0];assert bpy.app.background
assert hashlib.sha256(src.read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
views=['Body','Contact','Band','Notch'];active=list(range(29,37))
def frame(j):s.frame_set(j);bpy.context.view_layer.update()
def tag(j):return str(j)+("_E_Orange_" if j%2 else "_F_Burgundy_")+views[(j-29)//2]
def rgb(hexcode):
 def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(linear(int(hexcode[i:i+2],16)/255) for i in [0,2,4])
def val(col,ratio):return tuple(v*ratio for v in rgb(col))+(1.,)
def mat(prefix):return next(a for a in bpy.data.materials if a.name.startswith(prefix)).node_tree.nodes
def ramp(prefix):return [(v,'color') for v in mat(prefix)['Graphite tonal grain'].color_ramp.elements]
cord=[(mat('V02 / 07 · Nylon '+str(i))['Principled BSDF'].inputs[0],'default_value')for i in (1,2)]+ramp('V02 / 08');accent=ramp('V02 / 09');ink=[(mat('P06 / Contact')['Mix (Legacy)'].inputs[2],'default_value')]

# main / contact base / stand / side key / ink / braid and plug / accent, sRGB design inputs
palette=[('ED8650','EC9162','EF9461','B86640','AB5937','B86339','FFE6BD'),('693337','673437','7B4345','502832','3E2029','492528','E0B79A')]
original=[('F37021','E2661B','F77C32','C65419','A54413','B84C18','FFE6BD'),('801B36','70162E','962D46','61152C','451022','50152A','E0B79A')]
import colorsys
# Restore each V04 input's HSV saturation only. Keep the V05 hue and value in sRGB space.
def hsv(code):return colorsys.rgb_to_hsv(*(x/255 for x in bytes.fromhex(code)))
def restore(code,old):
 h,_,v=hsv(code);new=colorsys.hsv_to_rgb(h,hsv(old)[1],v)
 return bytes(round(x*255) for x in new).hex().upper()
palette=[[restore(c,p) for c,p in zip(row,ref)] for row,ref in zip(palette,original)]
print('V06 palette',palette,flush=True)
shell=[(mat('P06 / Shell')['Fine grain contrast'].inputs[k],'default_value') for k in [1,2]]
perim=[(mat('P06 / Perimeter')['Principled BSDF'].inputs[0],'default_value')];contact=[(mat('P06 / Contact')['Mix (Legacy)'].inputs[1],'default_value')]
stand=ramp('P06 / Stand');key=ramp('P06 / Side key')
props=shell+perim+contact+stand+key+ink+cord+accent
assert len(props)==15
def changes(j):
 b,p,t,k,i,c,a=palette[(j-29)%2]
 groups=[(b,(.686,1.314,1)),(p,(1,)),(t,(.795,1.205)),(k,(.905,1.095)),(i,(1,)),(c,(.82,1.13,.9,1.1)),(a,(.95,1.05))]
 return [val(code,r) for code,ratios in groups for r in ratios]
def snap():return [tuple(getattr(o,k)) for o,k in props]
def geometry():return [(a.name,tuple(t for row in a.matrix_world for t in row),a.data.energy if a.type=='LIGHT' else 0)for a in s.objects]
frame(1);baseline=geometry()
if mode in ('build','proof'):
 assert Path(bpy.data.filepath).resolve()==src and not out.exists();before={}
 for j in range(1,29):frame(j);before[j]=(snap(),s.camera.name)
 s.frame_end=36
 for j in active:
  s.timeline_markers.new(tag(j),frame=j).camera=s.objects[views[(j-29)//2]]
  for (o,k),v in zip(props,changes(j)):
   setattr(o,k,v);o.keyframe_insert(data_path=k,frame=j)
 for nt in {o.id_data for o,k in props}:
  for l in nt.animation_data.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for pt in fc.keyframe_points:pt.interpolation='CONSTANT'
 s.name='P06 V06 / E + F';info=bpy.data.texts.get('P06 | 阅读说明');info.clear();info.write('P06 V06 / V05 色相和明度 + V04 饱和度。E 雾铜橙：29、31、33、35。F 勃艮第酒红：30、32、34、36。依次为握持面、磁吸面、插头环、开启槽。01–28 完整保留 V02 参照。B、C 沿用 V02，A、D 待定。选帧后 F12。')
 for j in range(1,29):frame(j);assert before[j]==(snap(),s.camera.name),j
else:assert Path(bpy.data.filepath).resolve()==out
for j in active:
 frame(j);assert s.camera.name==views[(j-29)//2] and geometry()==baseline
 for x,y in zip(snap(),changes(j)):assert max(abs(a-b)for a,b in zip(x,y))<1e-5,(j,x,y)
print('PASS E/F camera, scene and 15 color controls per frame',flush=True);frame(29)
if mode=='build':bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
if mode in ('proof','render'):
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';devices=pref.get_devices_for_type('OPTIX');assert any(d.type=='OPTIX' for d in devices)
 for dev in devices:dev.use=dev.type=='OPTIX'
 s.cycles.device='GPU';s.render.use_persistent_data=True
 if mode=='proof':s.render.resolution_percentage=40;s.cycles.samples=6
 for j in [int(x) for x in args[1:]] or active:
  assert j in active;frame(j);dest=(D/('proof_'+str(j)+'.png') if mode=='proof' else raw/(tag(j)+'.png'));s.render.filepath=str(dest);print('RENDER',tag(j),flush=True);bpy.ops.render.render(write_still=True);assert dest.is_file()



