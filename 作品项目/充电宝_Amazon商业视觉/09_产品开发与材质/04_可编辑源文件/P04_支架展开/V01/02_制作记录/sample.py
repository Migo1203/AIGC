import bpy
s=bpy.context.scene;s.frame_set(3)
for n in ['C1 /','S02','S01','M03','01   Shell']:
 ob=next(a for a in s.objects if a.name.startswith(n));bb=[ob.matrix_world@p.co for p in ob.data.vertices];print(n,len(bb),'y=', sorted(set(round(p.y,3) for p in bb))[:40]);print('upper x',max(p.x for p in bb if p.z>max(t.z for t in bb)-.001),'mat',ob.data.materials[0].name)
print('World',s.world,s.world.node_tree.nodes.keys() if s.world.use_nodes else '-')
print('Render',s.render.engine,s.render.resolution_percentage,s.render.image_settings.file_format)
for a in s.objects:
 if a.animation_data: print(a.name, 'action' if a.animation_data.action else 'none')
