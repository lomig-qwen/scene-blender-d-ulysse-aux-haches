import bpy
for o in bpy.data.objects:
    if o.type=='MESH':
        w=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]; x=[v.x for v in w]
        if max(x)>1.3: print('OB',o.name,len(o.data.vertices),[round(min(c[i] for c in w),2) for i in range(3)],[round(max(c[i] for c in w),2) for i in range(3)],[m.name for m in o.data.materials if m])
