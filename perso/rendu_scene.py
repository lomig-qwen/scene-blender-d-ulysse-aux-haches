"""blender -b perso/scene.blend -P perso/rendu_scene.py -- <prefixe> <echelle %> <ech.> cle..."""
import bpy,sys
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; c=S.camera; c.data.dof.use_dof=False; S.render.engine='CYCLES'; S.cycles.samples=int(a[2]); S.cycles.use_denoising=True; S.render.resolution_percentage=int(a[1])
l=bpy.data.objects.new('douce',bpy.data.lights.new('douce','AREA')); S.collection.objects.link(l); l.data.energy=22; l.data.size=1.5; l.location=(1.7,-2.4,2.5); l.rotation_euler=(V((0,-.05,1.3))-l.location).to_track_quat('-Z','Y').to_euler()
l.hide_render=bool(S.get('feu_seul'))
T={'fer':((1.02,-.92,1.78),(1.60,-.12,1.655),62,(1500,1100)),'portint':((14.6,-1.0,2.0),(20.1,-.1,2.35),24,(1200,1200)),'murint':((1.9,2.2,1.9),(3.2,5.0,2.35),28,(1600,900)),'trous':((1.18,-.10,1.592),(12,-.10,1.588),40,(1500,1500)),'douze':((-1.75, -2.62, 2.35),(2.346,0.248,1.010),25,(1920,1080)),'nef':((-3.25,-1.95,1.80),(2.6,.12,1.40),19,(1920,1080)),'profil':((-1.55,-2.78,1.50),(1.30,.0,1.22),21,(1920,1080)),'flamb':((-.9,-1.5,2.0),(.6,-3.0,2.55),45,(1100,1400)),'retour':((5.6,-2.45,1.75),(.2,.15,1.35),27,(1920,1080)),'paire':((-.75,-.62,1.42),(1.55,-.10,1.36),58,(1500,1500)),'visee':((.88,-.30,1.60),(1.75,-.09,1.50),23,(1600,1200)),'croix':((-.55,-2.9,1.55),(2.6,.0,1.12),40,(1500,1200)),'cou':((.75,-1.2,1.58),(.03,0,1.60),70,(900,900)),'aiss':((-.75,-1.5,1.45),(-.22,0,1.47),62,(900,900)),'main':((.75,-1.2,1.6),(.6,-.08,1.5),70,(900,900)),'arr':((-1.0,1.5,1.7),(-.1,0,1.45),50,(900,900)),'scene':((-2.0,-3.9,1.65),(1.45,.0,1.13),32,(1920,1080)),'face':((1.7,-4.1,1.35),(.17,0,1.12),56,(1200,1500)),'buste':((1.05,-1.9,1.62),(.10,-.02,1.52),62,(1400,1400)),'dos':((-1.7,3.6,1.5),(.1,0,1.05),58,(1200,1500)),'epaules':((-.5,-1.9,1.6),(-.12,0,1.48),62,(1400,1400)),'haches':((8.2,-2.6,1.75),(1.0,0,1.2),50,(1920,1080))}
import os
for n_ in os.environ.get('ETEINT','').split():      # essai : torches eteintes
    bpy.data.objects['T_lum_'+n_].hide_render=True; bpy.data.objects['T_flamme_'+n_].hide_render=True
if 'EXPO' in os.environ: S.view_settings.exposure=float(os.environ['EXPO'])
for k in a[3:]:
    p,t,f,r=T[k]; l.data.energy=4 if k in('nef','profil','flamb','retour') else 7 if k in('scene','haches') else 22; c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; S.render.resolution_x,S.render.resolution_y=r; S.render.filepath=f'{a[0]}_{k}.png'; bpy.ops.render.render(write_still=True)
