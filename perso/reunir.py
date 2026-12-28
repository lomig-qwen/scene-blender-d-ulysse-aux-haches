import bpy,os
with bpy.data.libraries.load('/home/user/scene-blender-d-ulysse-aux-haches/perso/cape.blend') as (a,b): b.objects=['cape']
for o in b.objects: bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['argile'])
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/corps.blend')
