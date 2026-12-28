"""Clay render sans texture : une seule matiere grise mate partout, aucune variation de couleur. A lancer en dernier."""
import bpy
for m in bpy.data.materials:
    if not m.node_tree or m.name=='T_flamme': continue
    for b in m.node_tree.nodes:
        if b.type!='BSDF_PRINCIPLED': continue
        i=b.inputs['Base Color']
        for l in list(i.links): m.node_tree.links.remove(l)
        i.default_value=(.8,.8,.8,1); r=b.inputs['Roughness']
        for l in list(r.links): m.node_tree.links.remove(l)
        r.default_value=.85
bpy.ops.wm.save_mainfile(); print('NEUTRE ok')
