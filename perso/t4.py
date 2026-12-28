import bpy,math
from mathutils import Vector as V
dg=bpy.context.evaluated_depsgraph_get()
for u,v in((471,225),(471,240),(471,252),(462,240)):
    d=V((0,1,.12)).normalized(); q=(-d).to_track_quat('-Z','Y'); o=V((.075,-.01,1.665))+d*2+q@V(((u-320)/640*.17,(320-v)/640*.17,0))
    for k in range(3):
        h=bpy.context.scene.ray_cast(dg,o,-d); print('PX',u,v,h[4].name if h[0] else None,[round(x,4) for x in h[1]],[round(x,2) for x in h[2]]); o=h[1]-d*.0003
