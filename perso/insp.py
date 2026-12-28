import bpy
for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
    if o.type=='MESH' and not o.name.startswith(('b.','l.','lame.','oeil.','colonne')):
        b=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]; print('OB',o.name,len(o.data.vertices),[round(min(v[i] for v in b),3) for i in range(3)],[round(max(v[i] for v in b),3) for i in range(3)],[m.type for m in o.modifiers])
