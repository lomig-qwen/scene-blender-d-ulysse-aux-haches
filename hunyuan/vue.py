import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; src,out,px=a[0],a[1],int(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
o=[x for x in bpy.data.objects if x.type=='MESH'][0]; print('DIM',o.dimensions[:],len(o.data.polygons))
m=bpy.data.materials.new('a'); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(.55,.5,.45,1); b.inputs['Roughness'].default_value=.75
o.data.materials.clear(); o.data.materials.append(m)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=px; s.render.threads_mode='FIXED'; s.render.threads=4
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.35,.37,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=2.15
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); s.collection.objects.link(l); l.data.energy=3; l.data.angle=.15
for i,g in enumerate((0,45,-45,90,180)):
    r=math.radians(g); d=Vector((math.sin(r),-math.cos(r),.08)); c.location=d*5; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    q=math.radians(g-45); k=Vector((math.sin(q),-math.cos(q),.9)); l.rotation_euler=(-k).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)
