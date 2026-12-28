import bpy
N=['colonne']+[f'colonne.00{k}' for k in range(1,6)]
with bpy.data.libraries.load('/home/user/scene-blender-d-ulysse-aux-haches/perso/scene_pierre_neuve.blend') as (a,b): b.meshes=list(N)
for n,m in zip(N,b.meshes): o=bpy.data.objects[n]; o.data=m; print('REP',n,m.name,round(min(v.co.x for v in m.vertices),2))
for m in list(bpy.data.meshes):
    if m.name.startswith(('colonne_origine','colonne_usee')): m.use_fake_user=False; bpy.data.meshes.remove(m)
bpy.ops.wm.save_mainfile()
