import bpy
s=bpy.context.scene
print('SET',s.render.engine,s.cycles.samples,s.cycles.adaptive_threshold,s.cycles.max_bounces,s.cycles.use_denoising,s.cycles.use_adaptive_sampling,s.cycles.use_persistent_data if hasattr(s.cycles,'use_persistent_data') else s.render.use_persistent_data,s.render.resolution_percentage,s.render.resolution_x,s.render.resolution_y,s.render.use_motion_blur,s.render.use_compositing,s.render.use_sequencer,s.render.use_simplify,[(a.name,a.data.energy)for a in s.objects if a.type=='LIGHT'])
print('scene',s.name,len(s.objects),s.view_settings.exposure,bpy.context.view_layer.cycles.use_denoising,[(x.name,x.samples)for x in s.view_layers])
