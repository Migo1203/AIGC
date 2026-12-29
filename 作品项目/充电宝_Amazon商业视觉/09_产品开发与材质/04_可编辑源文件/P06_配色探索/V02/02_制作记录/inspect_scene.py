import bpy
from mathutils import Vector
s=bpy.context.scene
print('cameras',[(o.name,o.data.type,o.data.lens,o.data.ortho_scale,o.data.shift_x,o.data.shift_y,o.data.dof.use_dof) for o in s.objects if o.type=='CAMERA'])
for a in s.objects:
 if a.name.startswith(('L0','S0','W01','W03')):print(a.name, a.active_material and a.active_material.name,tuple(round(v,2) for v in a.matrix_world@(sum([Vector(c)for c in a.bound_box],Vector())/8)), tuple(round(v,2) for v in a.dimensions))
for m in bpy.data.materials:
 if m.name.startswith(('V02 / 07','V02 / 08','V02 / 09')):
  print(m.name,[(n.name,tuple(n.inputs[0].default_value) if n.type=='BSDF_PRINCIPLED' else [tuple(e.color) for e in n.color_ramp.elements] if n.type=='VALTORGB' else '') for n in m.node_tree.nodes]);print([(l.from_node.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links])
print(s.view_settings.view_transform, s.render.resolution_percentage, s.cycles.use_animated_seed)
