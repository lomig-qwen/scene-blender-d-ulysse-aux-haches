import bpy,numpy as np
from mathutils import Vector as V
S=bpy.context.scene
for o in list(S.objects):
    if o.type=='CAMERA': continue
    c=np.array(o.matrix_world@V(np.mean([list(b) for b in o.bound_box],0)))
    if o.hide_render or o.type not in('MESH','CURVE') or o.name.startswith(('T_','EP_','croix','sol','P_','ext')) or max(o.dimensions)>2 or np.linalg.norm(c-(0,0,1.2))>1.2: bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath='/tmp/mini.blend',compress=False)
print([o.name for o in S.objects if o.name[:3] not in('lau','cor','lig')])
