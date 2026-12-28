"""blender -b ulysse_equip3.blend -P rendu_tenue.py -- [--preview] entier|torse|jambes"""
import bpy,sys
from mathutils import Vector as V
S=bpy.context.scene; c=S.camera; a=sys.argv[sys.argv.index('--')+1:]; prev='--preview' in a
l=bpy.data.objects.new('douce',bpy.data.lights.new('douce','AREA')); S.collection.objects.link(l); l.data.energy=15; l.data.size=1.2; l.location=(2.1,-1.9,2.5); l.rotation_euler=(V((0,-.05,1.3))-l.location).to_track_quat('-Z','Y').to_euler()
VUES={'entier':((1.7,-4.1,1.35),(.13,0,1.03),62,(1200,1500)),'torse':((.75,-1.9,1.48),(.06,-.05,1.36),62,(1400,1400)),'jambes':((1.0,-2.1,.55),(.02,-.02,.45),58,(1400,1100))}
S.cycles.samples=16 if prev else 56; S.cycles.use_denoising=True; S.render.resolution_percentage=100; c.data.dof.use_dof=False
for k,(p,t,f,r) in VUES.items():
    if k not in a: continue
    c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; S.render.resolution_x,S.render.resolution_y=[x//2 for x in r] if prev else r
    S.render.filepath=('/tmp/gen/pt_%s.png' if prev else '/home/user/scene-blender-d-ulysse-aux-haches/ulysse_tenue_%s.png')%k; bpy.ops.render.render(write_still=True)
