import bpy,math
from mathutils import Vector as V
dg=bpy.context.evaluated_depsgraph_get()
for l,g,u,v in [('pic',135,366,97),('pic',135,395,140),('bord',135,470,120),('paup haut',180,50,275),('paup bas',180,40,350),('paup',135,400,300),('noir',180,550,390)]:
    r=math.radians(g); d=V((math.sin(r),-math.cos(r),.12)).normalized(); q=(-d).to_track_quat('-Z','Y'); o=V((.085,-.01,1.725))+d*2+q@V(((u-320)/6400,(320-v)/6400,0))
    for k in range(3):
        h=bpy.context.scene.ray_cast(dg,o,-d)
        if not h[0]: break
        print('PX',l,h[4].name,[round(x,4) for x in h[1]]); o=h[1]-d*.0003
