import sys; KS=sys.argv[-2]; sys.argv[-2]='1'
src=open('/home/user/scene-blender-d-ulysse-aux-haches/perso/film.py').read().split('# ---------- portes')[0]; exec(src)
debut_corps(); debut_geste(); carte_armure(); 
keep=set(BUSTE+BRASD)|{'gousset_d'}|{'main_arc','poignet_g','tete','crane','cheveux','chevelure_fond','bandeau','barbe','moustache','sourcils'}|{o.name for o in ARC+FL}|{o.name for o,_ in CORDE}
for o in list(S.objects):
    if o.type=='CAMERA': continue
    ok=o.name in keep or (o.type=='MESH' and not o.name.startswith(('T_','EP_','E_','croix','sol','P_','ext')) and max(o.dimensions)<2 and np.linalg.norm(np.array(o.matrix_world@V(np.mean([list(b) for b in o.bound_box],0)))-(0,0,1.2))<1.2)
    if o.hide_render or not ok: o.hide_render=True
for n in os.environ.get('CACHE_','').split(): O[n].hide_render=True
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); S.world.node_tree.nodes['Background'].inputs[1].default_value=.35
l=bpy.data.objects.new('cle',bpy.data.lights.new('cle','SUN')); l.data.energy=3; l.data.angle=.1; S.collection.objects.link(l); l.rotation_euler=V((-.5,1,-.9)).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES'; S.cycles.samples=12; S.cycles.use_denoising=True; S.cycles.diffuse_bounces=1; S.render.use_motion_blur=False; c.data.dof.use_dof=False; S.view_settings.exposure=0; S.render.resolution_percentage=100; S.render.use_persistent_data=False
VUES={'cou':((-.75,-.75,1.65),(-.36,-.05,1.58),75),'poi':((-.35,-.95,1.68),(-.20,-.05,1.58),80),'epa':((-.55,-.95,1.72),(-.13,-.05,1.47),60),'der':((-1.0,.35,1.75),(-.1,0,1.47),60),'cam':((.9,-2.1,1.62),(.18,-.05,1.45),45),'gros':((-.55,-1.25,1.75),(-.08,-.03,1.47),45),'haut':((.05,-.5,3.0),(.05,-.02,1.4),45),'dos':((-1.1,1.5,1.7),(-.05,.05,1.45),45)}
c.animation_data_clear(); c.data.sensor_width=36; c.rotation_mode='XYZ'
W_=int(a[1]); S.render.resolution_x=S.render.resolution_y=W_
for ks in KS.split(','):
    k=float(ks); z=time.time(); x=XN0+(XDEB-XN0)*k; th=TH*clip((x-XN0)/(XB-XN0))
    for o,P in zip(ARC,A0): pose_(o,plie_arc(P,th))
    n0=np.array((XN0,YA,ZA)); t0=np.array([[.4705,-.073,2.2115],[.4695,-.073,.9675]]); t1=plie_arc(t0,th); n1=np.array((x,YA,ZA))
    for (o,kk),(P,_) in zip(CORDE,C0):
        if kk==2: pose_(o,P+n1-n0); continue
        e0=n0+np.array((0,0,.026*(1-2*kk))); e1=n1+np.array((0,0,.026*(1-2*kk))); d=t0[kk]-e0; u=np.clip((P-e0)@d/(d@d),0,1)[:,None]; pose_(o,P-(e0+d*u)+e1+(t1[kk]-e1)*u)
    for o in FL: o.location=(x,YA,ZA)
    geste(k,np.array((x-XN0,0,0))); print('G',k,{q:np.round(v,3).tolist() if not isinstance(v,list) else v for q,v in GEO.items()},round(time.time()-z,1),flush=True)
    for v in a[4].split(','):
        p,t,f=VUES[v]; c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; S.render.filepath=f'{a[0]}/{v}_{ks}.png'; bpy.ops.render.render(write_still=True)
