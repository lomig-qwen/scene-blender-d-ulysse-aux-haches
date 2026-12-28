src=open('/home/user/scene-blender-d-ulysse-aux-haches/perso/film.py').read().split('# ---------- portes')[0]
import sys; KS=sys.argv[-1]; sys.argv[-1]='1'; exec(src)
debut_corps(); debut_geste(); carte_armure(); debut_doigts(); print('D reste mm',np.linalg.norm(DR,axis=1).max()*1000,'articulations deg',{n:round(math.degrees(np.linalg.norm(v))) for n,v in DL.items()})
def corde_pts(x):      # points de la corde pres de la main
    z=np.linspace(-.12,.12,200); return np.c_[np.full(200,x),np.full(200,YA),ZA+z]
F=np.array([p.vertices[:] for p in MT.data.polygons])
for o in list(S.objects):
    if o.type=='CAMERA': continue
    if o.name in('gousset_d','main_tir'): continue
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; b=S.world.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.35
l=bpy.data.objects.new('cle',bpy.data.lights.new('cle','SUN')); l.data.energy=3; l.data.angle=.1; S.collection.objects.link(l); l.rotation_euler=V((-.5,1,-.9)).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES'; S.cycles.samples=12; S.cycles.use_denoising=True; S.cycles.diffuse_bounces=1; S.render.use_motion_blur=False; c.data.dof.use_dof=False; S.view_settings.exposure=0; S.render.resolution_percentage=100; c.animation_data_clear(); c.rotation_mode='XYZ'; S.render.resolution_x=S.render.resolution_y=int(a[1])
for k in KS.split(','):
    tp=float(k)/1000; T_=T_LACHE+max(tp,0)/TP2*(T_RAL-T_LACHE) if tp>=0 else T_LACHE-.1; etat.clear(); corps(T_); corps_fleche(T_); x,*_=fleche(T_); rec=0 if tp<0 else 1-math.exp(-tp*16)
    for o in FL: o.location=(x,YA,ZA)
    0 and main_ouverte(tp,np.array((-.10*rec,-.045*rec,.006*rec)))
    for v,(p,t,f) in {'pro':((.05,-.75,1.70),(-.10,-.08,1.575),75),'hau':((-.35,-.55,2.15),(-.09,-.09,1.58),75)}.items():
        c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; S.render.filepath=f'{a[0]}/{v}_{k}.png'; bpy.ops.render.render(write_still=True)
