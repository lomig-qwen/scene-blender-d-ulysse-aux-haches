"""blender -b ulysse_equip2.blend -P rendu_tete.py -- [--preview] portrait|profil|buste"""
import bpy,sys
from mathutils import Vector as V
S=bpy.context.scene; c=S.camera; a=sys.argv[sys.argv.index('--')+1:]; prev='--preview' in a
l=bpy.data.objects.new('douce',bpy.data.lights.new('douce','AREA')); S.collection.objects.link(l); l.data.energy=17; l.data.size=1.3; l.location=(2.1,-1.7,2.5); l.rotation_euler=(V((0,-.05,1.65))-l.location).to_track_quat('-Z','Y').to_euler()
VUES={'portrait':((1.02,-1.18,1.74),(.075,-.06,1.665),95,(1400,1400)),'profil':((.25,-1.9,1.70),(.09,-.06,1.655),100,(1600,1200)),'buste':((1.15,-2.75,1.66),(.13,-.05,1.52),75,(1600,1200))}
S.cycles.samples=20 if prev else 72; S.cycles.use_denoising=True; S.render.resolution_percentage=100; c.data.dof.use_dof=False
for k,(p,t,f,r) in VUES.items():
    if k not in a: continue
    c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; S.render.resolution_x,S.render.resolution_y=[x//2 for x in r] if prev else r
    S.render.filepath='/home/user/scene-blender-d-ulysse-aux-haches/'+(f'preview_t_{k}.png' if prev else f'ulysse_tete_{k}.png'); bpy.ops.render.render(write_still=True)
