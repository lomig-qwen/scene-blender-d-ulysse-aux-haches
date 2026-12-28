import bpy
for m in bpy.data.materials:
    if not m.users or not m.node_tree: continue
    print('MAT',m.name,m.users,[ (n.type,n.name) for n in m.node_tree.nodes][:14])
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            b=n.inputs['Base Color']; print('   base',[round(x,3) for x in b.default_value],'lie' if b.links else '', 'rough',round(n.inputs['Roughness'].default_value,2))
w=bpy.context.scene.world
for o in bpy.data.objects:
    if o.type=='LIGHT' and not o.hide_render: print('LUM',o.name,o.data.type,[round(x,2) for x in o.data.color],o.data.energy)
