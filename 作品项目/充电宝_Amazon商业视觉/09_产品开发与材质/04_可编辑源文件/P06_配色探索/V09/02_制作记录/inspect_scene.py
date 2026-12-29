import bpy
s=bpy.context.scene
for a in s.objects:
 if a.type=='LIGHT':print(a.name,tuple(a.location),a.data.energy,a.data.size,a.data.size_y,tuple(a.data.color))
 if a.name.startswith(('01 ', '03 ', 'S02')):print(a.name,a.matrix_world)
for a in bpy.data.materials:
 if a.name.startswith('P06 /'):
  for n in a.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED':print(a.name,[(x.name,round(x.default_value,3),x.is_linked) for x in n.inputs if x.name in ['Metallic','Roughness','Coat Weight']])
print('world',s.world.name)
for n in s.world.node_tree.nodes:print(n.name,[(i.name,i.default_value) for i in n.inputs if i.type=='VALUE'])
for a in s.objects:
 if a.dimensions.length>200:print(a.name,tuple(a.dimensions),a.active_material)
for n in s.world.node_tree.nodes:
 if n.type=='BACKGROUND':print(n.name,n.inputs[0].is_linked,tuple(n.inputs[0].default_value))
for link in s.world.node_tree.links:print(link.from_node.name,link.to_node.name,link.from_socket.name)
