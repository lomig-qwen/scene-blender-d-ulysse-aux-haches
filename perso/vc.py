import bpy
for o in bpy.data.objects:
    if 'colonne' in o.name:
        c=[(o.matrix_world@v.co).x for v in o.data.vertices]; y=[(o.matrix_world@v.co).y for v in o.data.vertices]; print('C',o.name,o.data.name,len(c),[round(q,2) for q in o.location],round(min(c),2),round(max(c),2),round(min(y),2),round(max(y),2),[m.type for m in o.modifiers])
