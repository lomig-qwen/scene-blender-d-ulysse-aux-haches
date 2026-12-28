import bpy
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and o.name not in('croix','sol'): o.hide_render=True
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/hachevue.py').read())
