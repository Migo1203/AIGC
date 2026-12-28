import bpy
s=bpy.context.scene
for i in [1,3]:
 s.frame_set(i);bpy.context.view_layer.update()
 for ob in s.objects:
  if ob.name.startswith(('W02','L14','M07','D0','M05','L13','M08')):continue
  if i==3 and not ob.name.startswith(('Turntable','M01','M02','S02','W01','USB-C')): continue
  rd=lambda p:tuple(round(x,3) for x in p)
  print(ob.name,ob.type,ob.parent.name if ob.parent else '-',rd(ob.matrix_world.translation),rd(ob.dimensions),rd(ob.rotation_euler),ob.hide_render,[(m.name,m.type) for m in ob.modifiers] if ob.modifiers else '')
  if ob.name.startswith(('S0','M01','01   Shell','M02')):print('BBOX',rd(ob.bound_box[0]),rd(ob.bound_box[6]))
print('unit',s.unit_settings.scale_length)
