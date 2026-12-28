"""blender -b ulysse_pieds.blend -P rendu_pieds.py -- [--preview]"""
import bpy,sys,math
from mathutils import Vector as V
S=bpy.context.scene; prev='--preview' in sys.argv;
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
for m,c in (('argile',(0.56,0.37,0.27)),('sol',(0.27,0.19,0.145))):
    r=[n for n in bpy.data.materials[m].node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements
    r[1].color=(*c,1); r[0].color=(c[0]*.4,c[1]*.35,c[2]*.32,1)
sun=bpy.data.lights.new('soleil','SUN'); sun.energy=5.5; sun.angle=math.radians(1.5); sun.color=(1,0.90,0.78)
so=bpy.data.objects.new('soleil',sun); S.collection.objects.link(so); so.location=(-4.0,-3.4,3.6); look(so,(0,0,0))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.50,0.60,0.78,1); bg.inputs[1].default_value=0.22
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); S.collection.objects.link(co); S.camera=co; cam.clip_start=0.01
co.location=(1.36,-1.12,0.35); cam.lens=72; look(co,(0.10,-0.03,0.095))
cam.dof.use_dof=True; cam.dof.focus_distance=(V((0.42,-0.11,0.05))-co.location).length; cam.dof.aperture_fstop=8
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.use_denoising=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'
S.view_settings.exposure=0.3
S.cycles.samples=24 if prev else 64; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.04
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
S.render.filepath='/home/user/scene-blender-d-ulysse-aux-haches/'+('preview_pieds.png' if prev else 'ulysse_pieds.png')
bpy.ops.render.render(write_still=True)
if not prev: bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/ulysse_pieds.blend')
