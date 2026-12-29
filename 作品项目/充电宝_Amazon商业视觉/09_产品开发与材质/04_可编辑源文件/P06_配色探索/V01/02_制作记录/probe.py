import bpy
s=bpy.context.scene
for m in bpy.data.materials:
 if m.users and m.name.startswith(('V02','V04','01 /','03 /')):
  print(m.name, [x.name for x in s.objects if x.active_material==m][:3]);
  if m.node_tree:
   for n in m.node_tree.nodes:
    for i,sock in enumerate(n.inputs):
     if sock.type=='RGBA' and not sock.is_linked:print(n.name,i,tuple(round(z,5) for z in sock.default_value))
    if n.type=='VALTORGB':print(n.name,[tuple(round(z,4) for z in e.color) for e in n.color_ramp.elements])
