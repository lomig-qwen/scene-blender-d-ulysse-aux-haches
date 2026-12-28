import bpy
S=bpy.context.scene
for k in(2,4,6,8,3,7):
    for q in('T_lum_','T_flamme_'): S.objects[q+str(k)].hide_render=True
S.view_settings.exposure=.85; bpy.ops.wm.save_mainfile(); print('ETEINT ok')
