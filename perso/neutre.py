"""Rendu neutre d'inspection. blender -b perso/scene.blend -P perso/neutre.py -- <dossier> <px> <ech.> zone:angle ..."""
import bpy,sys,math
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene
for o in list(S.objects):
    n=o.name.split('.')[0]
    if n in('colonne','oeil','lame','l','b','terre') and not o.name=='l.001' or o.type=='LIGHT': o.hide_render=True
m=bpy.data.materials.new('neutre'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.42,.42,.42,1); b.inputs['Roughness'].default_value=.62
S.view_layers[0].material_override=m
S.render.engine='CYCLES'; S.cycles.samples=int(a[2]); S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0; S.view_settings.gamma=1
w=bpy.data.worlds.new('n'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'
L=[]
for e,an in((2.1,.35),(.55,.8)): l=bpy.data.objects.new('L',bpy.data.lights.new('L','SUN')); S.collection.objects.link(l); l.data.energy=e; l.data.angle=an; L.append(l)
S.render.resolution_x=S.render.resolution_y=int(a[1]); S.render.resolution_percentage=100
Z={'piedg':((.36,0,.10),.40),'piedd':((-.36,.02,.10),.40),'jambg':((.32,.08,.34),.46),'jambd':((-.32,.08,.34),.46),'cuisses':((0,.05,.66),.66),'jupe':((0,.04,.88),.66),'taille':((.02,.02,1.10),.56),'torse':((.02,.02,1.36),.56),'brasg':((.45,0,1.50),.62),'brasd':((-.28,0,1.53),.50),'mains':((.70,-.11,1.54),.26),'maind':((-.14,-.1,1.58),.26),'cou':((.03,.03,1.58),.28),'tete':((.02,.03,1.73),.36),'carq':((-.06,.2,1.5),.62),'cape':((.18,.2,1.0),1.25),'hache':((1.55,-.1,1.5),.6),'entier':((.17,0,1.12),2.35)}
for q in a[3:]:
    k,g=q.split(':'); t,s=Z[k]; r=math.radians(float(g)); d=V((math.sin(r),-math.cos(r),.12)).normalized()
    if k=='hache':
        for o in S.objects:
            if o.name.split('.')[0] in('oeil','lame','l','b'): o.hide_render=o.name not in('oeil','lame','lame.001','l.003','l.004','b')and not(o.name.startswith('b.')and int(o.name[2:])<9)
    c.data.ortho_scale=s; c.location=V(t)+d*5; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    for l,da,up in zip(L,(-50,60),(.75,.2)): f=r+math.radians(da); e=V((math.sin(f),-math.cos(f),up)); l.rotation_euler=(-e).to_track_quat('-Z','Y').to_euler()
    S.render.filepath=f'{a[0]}/{k}_{g}.png'; bpy.ops.render.render(write_still=True)
