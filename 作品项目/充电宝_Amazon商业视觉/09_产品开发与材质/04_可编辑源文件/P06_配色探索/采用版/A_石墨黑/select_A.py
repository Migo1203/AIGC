from pathlib import Path
import bpy,hashlib
D=Path(__file__).resolve().parent;src=D.parents[1]/'V02'/'P06_Color_V02.blend';out=D/'P06_A_Graphite_Orange.blend';s=bpy.context.scene
assert bpy.app.background and hashlib.sha256(src.read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
views=['Body','Contact','Band','Notch']
def select(n):s.frame_set(n);bpy.context.view_layer.update()
def obj(p):return next(o for o in s.objects if o.name.startswith(p))
def sig():
 vals=[]
 for m in bpy.data.materials:
  if not m.node_tree:continue
  for n in m.node_tree.nodes:
   for p in n.inputs:
    if p.type=='RGBA':vals.append(tuple(p.default_value))
   if n.type=='VALTORGB':vals.extend(tuple(e.color) for e in n.color_ramp.elements)
 return vals
if Path(bpy.data.filepath).resolve()==src:
 assert not out.exists();select(1);ref=sig()
 for i,v in enumerate(views):select(1+7*i);assert s.camera.name==v and sig()==ref
 select(1)
 for m in bpy.data.materials:
  if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=4;s.name='P06 A / Graphite + Signal orange';s.render.filepath='//P06_A_'
 for i,v in enumerate(views,1):s.timeline_markers.new(v,frame=i).camera=s.objects[v]
 t=bpy.data.texts.get('P06 | 阅读说明');t.clear();t.write('A 石墨黑 / 信号橙。V02 采用色，原点缀材质，装饰环与开启槽同色。1 握持面 / 2 磁吸面 / 3 装饰环 / 4 内衬。对应 V02 的 01、08、15、22。')
 for i,v in enumerate(views,1):select(i);assert s.camera.name==v and sig()==ref
 select(1);bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
else:assert Path(bpy.data.filepath).resolve()==out
for i,v in enumerate(views,1):
 select(i);assert s.camera.name==v
 m=obj('L07 /').active_material;assert m==obj('S05 /').active_material and not m.node_tree.animation_data
 e=m.node_tree.nodes['Graphite tonal grain'].color_ramp.elements;assert all(abs((e[0].color[k]+e[1].color[k])*.5-x)<1e-5 for k,x in enumerate([.95,.172,.017]))
print('PASS: 4 views / V02 shared signal orange / no color switching')
