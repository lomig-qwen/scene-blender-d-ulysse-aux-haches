import bpy,sys,math
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; out,px,smp=a[0],int(a[1]),int(a[2]); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=smp; S.cycles.use_denoising=True; S.render.resolution_x=S.render.resolution_y=px; S.render.threads_mode='FIXED'; S.render.threads=4
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.37,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); S.collection.objects.link(l); l.data.energy=3; l.data.angle=.12
T={'f':(0,.94,1.95),'q':(40,.94,1.95),'m':(-40,.94,1.95),'g':(90,.94,1.95),'d':(180,.94,1.95),'h':(140,.94,1.95),'T':(0,1.3,.75),'U':(35,1.3,.75),'B':(180,1.3,.75),'H':(0,1.72,.36),'I':(50,1.72,.36),'J':(-90,1.72,.36),'P':(20,.3,.7),'C':(8,1.25,.62),'L':(0,.38,.75),'Y':(0,1.735,.17),'V':(28,1.60,.62)}
for k in a[3]:
    g,z,o=T[k]; r=math.radians(g); d=V((math.sin(r),-math.cos(r),.06)); c.data.ortho_scale=o; c.location=V((0,0,z))+d*4; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); q=math.radians(g-45); e=V((math.sin(q),-math.cos(q),.9)); l.rotation_euler=(-e).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{out}_{k}.png'; bpy.ops.render.render(write_still=True)
