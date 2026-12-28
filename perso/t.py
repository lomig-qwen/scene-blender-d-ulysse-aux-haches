import bpy,math
from mathutils import Vector as V
dg=bpy.context.evaluated_depsgraph_get()
def px(l,t,s,g,u,v):
    r=math.radians(g); d=V((math.sin(r),-math.cos(r),.12)).normalized(); q=(-d).to_track_quat('-Z','Y'); o=V(t)+d*5+q@V(((u-320)/640*s,(320-v)/640*s,0))
    for k in range(2):
        h=bpy.context.scene.ray_cast(dg,o,-d)
        if not h[0]: print('PX',l,k,None); break
        p=h[1]; print('PX',l,k,h[4].name,[round(x,3) for x in p],'aa',round(math.degrees(math.atan2(p.y-.04,p.x))),'r',round(math.hypot(p.x,p.y-.04),3)); o=p-d*.0005
J=((0,.04,.88),.66); C=((.03,.03,1.58),.28); T=((.02,.02,1.36),.56)
for u,v in((425,335),(445,360),(460,355),(480,340),(495,360),(440,300)): px('jupe40',*J,40,u,v)
for u,v in((420,88),(420,94),(420,80),(504,135),(420,105)): px('fente',*J,180,u,v)
for u,v in((500,245),(480,270),(350,400),(365,408),(200,460),(600,375)): px('cou0',*C,0,u,v)
for u,v in((300,395),(320,400),(400,430),(480,470),(140,355)): px('cou60',*C,60,u,v)
for u,v in((310,68),(330,75),(310,55)): px('oreille',*C,180,u,v)
