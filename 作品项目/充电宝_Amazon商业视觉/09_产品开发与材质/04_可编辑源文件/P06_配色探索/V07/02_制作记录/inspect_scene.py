import bpy
s=bpy.context.scene;s.frame_set(1);m=next(m for m in bpy.data.materials if m.name.startswith('V02 / 09'));print([(o.name,len(o.material_slots),o.data.users)for o in s.objects if o.active_material==m])
for n in m.node_tree.nodes:
 print(n.name,n.type,[(i.name,round(i.default_value,4) if i.type=='VALUE' else i.type)for i in n.inputs if i.is_linked or i.name in ('Metallic','Roughness','Coat Weight','IOR','Coat Roughness','Strength','Distance') or n.name=='Micro roughness'])
print([(m.name,m.node_tree.animation_data is not None) for m in bpy.data.materials if m.use_nodes and m.node_tree.animation_data]);print(s.render.resolution_x,s.render.resolution_y,s.cycles.samples)
