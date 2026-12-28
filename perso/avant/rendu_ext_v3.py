"""blender -b scene.blend -P rendu_ext.py -- <prefixe> <echelle %> <ech.> vue..."""
import bpy,sys,math
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; c=S.camera
for o in S.objects:
    if o.name.startswith('E_'): o.hide_render=False
    if o.name in('T_vantaux','T_porte_clous','sol'): o.hide_render=True
w=S.world; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
for k in list(bg.inputs['Color'].links): w.node_tree.links.remove(k)
bg.inputs['Color'].default_value=(.75,.75,.75,1); bg.inputs['Strength'].default_value=.34; sun_=bpy.data.objects['E_soleil'].data; sun_.color=(1,1,1); S.view_settings.exposure=-.65
S.render.engine='CYCLES'; S.cycles.samples=int(a[2]); S.cycles.use_denoising=True; S.cycles.diffuse_bounces=2; S.render.resolution_percentage=int(a[1]); c.data.dof.use_dof=False; c.data.type='PERSP'; c.data.clip_end=900
sol=bpy.data.objects['E_soleil']; Y=-.10; X=6.3
T={'tuiles':((24.6,9.4,10.6),(20.6,5.2,9.35),36,(1600,900),(.62,-.30,.42)),'mur':((17.1,7.5,2.0),(15.2,5.6,2.0),27,(1600,900),(.45,.80,.36)),'angle':((29.5,-12.2,-.1),(24.0,-7.9,1.0),32,(1600,1000),(.62,-.55,.5)),'seuil':((25.6,-.9,1.5),(20.4,.1,2.6),32,(900,1100),(.70,-.40,.45)),'pieds':((23.2,8.9,1.4),(17,5.4,1.2),30,(1400,900),(.5,.62,.62)),'figs':((40,-3,8.0),(24.6,-.1,8.95),75,(1800,560),(.62,-.55,.42)),'face':((82,Y,3.6),(24,Y,4.35),70,(1600,900),(.62,-.55,.62)),'dos':((-70,Y,3.6),(-12,Y,4.35),70,(1600,900),(-.62,-.55,.62)),'gauche':((X,92,3.6),(X,8,3.9),70,(1600,620),(.5,.62,.62)),'droit':((X,-92,3.6),(X,-8,3.9),70,(1600,620),(.5,-.62,.62)),'dessus':((X,Y-.01,120),(X,Y,0),104,(1700,960),(.5,-.55,.75)),
'trois':((47,-25,2.6),(9.5,-1.2,4.4),33,(1920,1080),(.80,-.34,.52)),'fronton':((46,-3,5.5),(24,Y,9.0),62,(1600,900),(.62,-.55,.62)),'colonne':((30.5,-13.5,5.2),(24.3,-8.4,6.3),45,(1200,1200),(.62,-.55,.62)),'acro':((31,-14.5,8.6),(25,-8.95,8.65),75,(1200,1200),(.62,-.55,.62)),'porte':((33.5,-1.2,1.0),(20,-.05,2.9),30,(1200,1400),(.70,-.40,.45))}
for k in a[3:]:
    p,t,f,r,s=T[k]; c.location=p; d=V(t)-V(p); c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sol.rotation_euler=(-V(s)).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x,S.render.resolution_y=r; S.render.filepath=f'{a[0]}_{k}.png'; bpy.ops.render.render(write_still=True)
