"""blender -b scene.blend -P rendu_ext.py -- <prefixe> <echelle %> <ech.> vue..."""
import bpy,sys,math
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; c=S.camera
for o in S.objects:
    if o.name.startswith(('E_','EP_')): o.hide_render=False
    if o.name in('T_vantaux','T_porte_clous','sol'): o.hide_render=True
w=S.world; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
for k in list(bg.inputs['Color'].links): w.node_tree.links.remove(k)
bg.inputs['Color'].default_value=(.75,.75,.75,1); bg.inputs['Strength'].default_value=.17; sun_=bpy.data.objects['E_soleil'].data; sun_.color=(1,1,1); S.view_settings.exposure=-.38; S.view_settings.look='AgX - Medium High Contrast'
S.render.engine='CYCLES'; S.cycles.samples=int(a[2]); S.cycles.use_denoising=True; S.cycles.diffuse_bounces=2; S.render.resolution_percentage=int(a[1]); c.data.dof.use_dof=False; c.data.type='PERSP'; c.data.clip_end=30000
nt=w.node_tree; N=nt.nodes; L=nt.links; ou=next(n for n in N if n.type=='OUTPUT_WORLD')      # ciel : degrade gris vu par la camera seulement, la lumiere ne change pas
b2=N.new('ShaderNodeBackground'); tc=N.new('ShaderNodeTexCoord'); se=N.new('ShaderNodeSeparateXYZ'); ra=N.new('ShaderNodeValToRGB'); mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath'); L.new(tc.outputs['Generated'],se.inputs[0]); N.remove(ra)      # panorama de nuages (nuages.py) : azimut 0..360, hauteur -2..60 degres
import numpy as np
R_=np.load('/home/user/scene-blender-d-ulysse-aux-haches/perso/ciel_a.npy'); h_,w_=R_.shape; im=bpy.data.images.new('ciel',w_,h_,float_buffer=True); im.colorspace_settings.name='Non-Color'; px=np.ones((h_,w_,4),np.float32); px[...,:3]=R_[...,None]; im.pixels.foreach_set(px.ravel()); im.update()
def ma(op,x,y=None):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i_,v in enumerate((x,y)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i_].default_value=v
        else: L.new(v,n.inputs[i_])
    return n.outputs[0]
uu=ma('FRACT',ma('DIVIDE',ma('ARCTAN2',se.outputs[1],se.outputs[0]),2*math.pi)); vv=ma('DIVIDE',ma('ADD',ma('ARCSINE',se.outputs[2]),math.radians(2)),math.radians(62)); cb=N.new('ShaderNodeCombineXYZ'); L.new(uu,cb.inputs[0]); L.new(vv,cb.inputs[1]); ti=N.new('ShaderNodeTexImage'); ti.image=im; ti.extension='EXTEND'; L.new(cb.outputs[0],ti.inputs[0]); L.new(ti.outputs[0],b2.inputs[0]); b2.inputs[1].default_value=1; L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(bg.outputs[0],mx.inputs[1]); L.new(b2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],ou.inputs[0])
sol=bpy.data.objects['E_soleil']; Y=-.10; X=6.3
T={'arbre':((50.5,16.5,.9),(43.2,24,1.9),34,(1600,1000),(.75,.30,.45)),'vol':((92,-62,34),(4,2,0),30,(1920,1080),(.45,.62,.42)),'chemin':((76,-13.5,1.6),(24,1,4.4),32,(1920,1080),(.42,-.80,.38)),'cote':((58,38,9),(-10,-14,0),26,(1920,1080),(.72,-.32,.38)),'tuiles':((24.6,9.4,10.6),(20.6,5.2,9.35),36,(1600,900),(.62,-.30,.42)),'mur':((17.1,7.5,2.0),(15.2,5.6,2.0),27,(1600,900),(.45,.80,.36)),'angle':((29.5,-12.2,-.1),(24.0,-7.9,1.0),32,(1600,1000),(.62,-.55,.5)),'seuil':((25.6,-.9,1.5),(20.4,.1,2.6),32,(900,1100),(.70,-.40,.45)),'pieds':((23.2,8.9,1.4),(17,5.4,1.2),30,(1400,900),(.5,.62,.62)),'figs':((40,-3,8.0),(24.6,-.1,8.95),75,(1800,560),(.62,-.55,.42)),'face':((82,Y,3.6),(24,Y,4.35),70,(1600,900),(.62,-.55,.62)),'dos':((-70,Y,3.6),(-12,Y,4.35),70,(1600,900),(-.62,-.55,.62)),'gauche':((X,92,3.6),(X,8,3.9),70,(1600,620),(.5,.62,.62)),'droit':((X,-92,3.6),(X,-8,3.9),70,(1600,620),(.5,-.62,.62)),'dessus':((X,Y-.01,120),(X,Y,0),104,(1700,960),(.5,-.55,.75)),
'trois':((47,-25,2.6),(9.5,-1.2,4.4),33,(1920,1080),(.78,-.20,.40)),'fronton':((46,-3,5.5),(24,Y,9.0),62,(1600,900),(.62,-.55,.62)),'colonne':((30.5,-13.5,5.2),(24.3,-8.4,6.3),45,(1200,1200),(.62,-.55,.62)),'acro':((31,-14.5,8.6),(25,-8.95,8.65),75,(1200,1200),(.62,-.55,.62)),'porte':((33.5,-1.2,1.0),(20,-.05,2.9),30,(1200,1400),(.70,-.40,.45))}
S.cycles.debug_use_compact_bvh=True
if not set(a[3:])&{'porte','seuil','face'}:      # vues larges : l'interieur, invisible, n'est pas charge
    for o in S.objects:
        if not o.name.startswith(('E_','EP_','T_murs','T_plafond','T_porte','T_lum','T_flam')) and o.type!='CAMERA' or o.name=='T_murs_blocs' or o.name=='T_porte_clous': o.hide_render=True
if set(a[3:])&{'tuiles','mur','angle','seuil','pieds','figs','fronton','colonne','acro','porte'}:      # gros plans : sans la vegetation
    for o in S.objects:
        if o.name.startswith('EP_sem'): o.hide_render=True
def soleil(az): e=math.radians(13.5); az=math.radians(az); return (math.cos(e)*math.cos(az),math.cos(e)*math.sin(az),math.sin(e))      # memes soleils que nuages.py
def ciel(n): R=np.load(f'/home/user/scene-blender-d-ulysse-aux-haches/perso/ciel_{n}.npy'); px[...,:3]=R[...,None]; im.pixels.foreach_set(px.ravel()); im.update()
for k in a[3:]:
    p,t,f,r,s=T[k]; large=k in('vol','chemin','cote','arbre','trois','face','dos','gauche','droit'); b_=k in('trois','vol','face'); s=(soleil(25) if b_ else soleil(-60)) if large else s; ciel('b' if b_ else 'a'); sol.data.energy=(6.0 if b_ else 5.0) if large else 4.2; c.location=p; d=V(t)-V(p); c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sol.rotation_euler=(-V(s)).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x,S.render.resolution_y=r; S.render.filepath=f'{a[0]}_{k}.png'; bpy.ops.render.render(write_still=True)
