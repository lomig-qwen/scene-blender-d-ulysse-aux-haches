def ed(p,L):
    s=open(p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a); s=s.replace(a,b)
    open(p,'w').write(s)
ed('vieille_pierre.py',[
("s.F,s.M,s.n=[],[],[],[],[],[],[],0","s.F,s.M,s.X,s.n=[],[],[],[],[],[],[],[],0"),
("s.F.append(F+s.n);","s.F.append(F+s.n); w=np.ones(3); w[:]=(.28,.28,.28) if dos else 1\n        if dos: w[dos[0]]=1\n        s.X.append(np.broadcast_to(w,(n,3)));"),
("A=np.concatenate(s.A); q=P+O","A=np.concatenate(s.A); W=np.concatenate(s.X); q=P+O"),
("r=.007+.022*b3(q,1.7)**2*A","r=.005+.013*b3(q,1.7)**2*A"),
("X=X-N*(d*m)[:,None]+C","X=X-N*W*(d*m)[:,None]+N*(1-W)*.007+C        # joints serres : les cotes des blocs se touchent"),
("def pierre(nom",'''def user(o,mat,voxel=0,sub=0,amp=1.,eclat=.030,bois=False,it=6,plus=None):
    """use un objet deja modele : aretes rabotees et ebrechees, creux, coups"""
    if voxel: md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=voxel
    if sub: md=o.modifiers.new('s','SUBSURF'); md.subdivision_type='SIMPLE'; md.levels=md.render_levels=sub
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; P=lire(o); N=normales(o); E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); a,b=E.reshape(-1,2).T; n=len(P); dg=np.maximum(np.bincount(a,minlength=n)+np.bincount(b,minlength=n),1); lg=np.linalg.norm(P[a]-P[b],axis=1).mean(); Q=P.copy()
    for _ in range(it): Q=Q*.4+.6*np.stack([(np.bincount(a,Q[b,k],n)+np.bincount(b,Q[a,k],n))/dg for k in range(3)],-1)
    ar=np.clip(((P-Q)*N).sum(1)/(.35*lg),0,1); q=P+31.; ec=np.clip((b3(q,4.3)-.55)/.2,0,1); d=amp*(.006*(1-b3(q+3,2.))+.006*(1-abs(2*b3(q+5,6.)-1))+.004*b3(q+8,17.)+.020*np.clip((b3(q+12,3.1)-.68)/.12,0,1))+ar*ec*eclat*(.4+b3(q+2,13.))
    if bois: g=b3(q*np.array((1,16.,.9)),1.7); d=d+.007*g+.018*np.clip((b3(q*np.array((.3,9.,.5))+9,1.3)-.70)/.06,0,1)
    P=P+(Q-P)*(ar*(.55+.45*ec))[:,None]-N*d[:,None]
    if plus: P=plus(P,N)
    ecrire(o,P); me.materials.clear(); me.materials.append(bpy.data.materials[mat]); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.update(); print('USE',o.name,n); return o
def pierre(nom''')])
ed('temple.py',[
("pierre('T_pierre_mur',.52,.88,1.);","pierre('T_pierre_mur',.52,.88,1.); pierre('T_use',1.,1.,.40);"),
("B.fin('T_porte','T_argile_mur')","user(B.fin('T_porte','T_argile_mur'),'T_pierre_mur',.014,eclat=.045)"),
("B.fin('T_vantaux','T_argile_mur'); net(T.fin('T_porte_clous'),lisse=True)","user(B.fin('T_vantaux','T_argile_mur'),'T_use',.011,amp=.9,eclat=.030,bois=True); user(T.fin('T_porte_clous'),'T_use',sub=1,amp=.35,eclat=.006,it=3)"),
("for r in(.17,.40): a=np.linspace(0,2*np.pi,97)","for r in(.17,.40): a=np.linspace(0,2*np.pi+.13,99)"),
("net(T.fin('T_boucliers'),lisse=True)","""gb=np.random.default_rng(12); XB=(np.array(XC[:-1])+np.array(XC[1:]))/2; CP=[[(gb.uniform(-.3,.3),gb.uniform(-.3,.3),gb.uniform(0,np.pi),gb.uniform(.10,.30),gb.uniform(.010,.022)) for _ in range(6)] for _ in range(2*len(XB))]
def coups(P,N):      # bord mordu, enfoncements et coups de lame, differents sur chaque bouclier
    k=np.argmin(abs(P[:,:1]-XB[None]),1); u=P[:,0]-XB[k]; v=P[:,2]-2.25; h=(P[:,1]>YC).astype(int); s=np.where(h==1,-1.,1.); r=np.hypot(u,v)+1e-9; id_=k*2+h; bo=np.clip((r-.50)/.07,0,1); q=np.stack((u+id_*3.7,v+id_*1.9,0*u),-1)+20.; m=bo*(.075*np.clip((b3(q,4.5)-.60)/.14,0,1)+.016*b3(q+5,14.)); P=P.copy(); P[:,0]-=u/r*m; P[:,2]-=v/r*m; dy=.050*np.clip((b3(q+9,3.)-.62)/.16,0,1)*(1-bo)
    for i,C in enumerate(CP):
        w=id_==i; uu,vv=u[w],v[w]; e=np.zeros(w.sum())
        for x,y,a,l,pr in C: t=(uu-x)*np.cos(a)+(vv-y)*np.sin(a); n=-(uu-x)*np.sin(a)+(vv-y)*np.cos(a); e=np.maximum(e,pr*np.clip(1-abs(n)/.011,0,1)*np.clip((l-abs(t))/.06,0,1))
        dy[w]+=e
    P[:,1]-=s*np.minimum(dy,.07); return P
user(T.fin('T_boucliers'),'T_use',sub=2,amp=.7,eclat=.02,it=4,plus=coups)"""),
("l.data.color=(1,.79,.58)","l.data.color=(1,1,1)"),("e.inputs[0].default_value=(1,.50,.20,1)","e.inputs[0].default_value=(1,1,1,1)"),("elements[0].color=(1,.66,.34,1)","elements[0].color=(1,1,1,1)"),("elements[1].color=(1,.30,.08,1)","elements[1].color=(.55,.55,.55,1)"),
("exposure=1.25","exposure=.1")])
ed('exterieur.py',[
("B.fin('E_porte','E_pierre')","user(B.fin('E_porte','E_pierre'),'E_pierre',.016,eclat=.05)"),
("net(T.fin('E_bouclier'),'E_sculpt',True)","user(T.fin('E_bouclier'),'E_sculpt',sub=1,amp=.8,eclat=.03,it=4)"),
("an=np.linspace(0,np.pi,9)[None]\n","an=np.linspace(0,np.pi,17)[None]; LR=np.array([0,0,.05,.12,.2,.32,.5,.8,1.10]); gt=np.random.default_rng(77)\ndef casse(t):      # bord bas de tuile : irregulier, parfois ebreche ou casse\n    c=.010*gt.random(t.size)+.012*np.sin(t*gt.uniform(3,7)+gt.uniform(0,6)); k=gt.random()\n    if k<.42: c=c+gt.uniform(.05,.10 if k>.12 else .22)*np.clip(1.15-abs(t-gt.uniform(0,1)*t.max())/(t.max()*gt.uniform(.12,.30)),0,1)\n    return c[None]\n"),
("dz=rng.normal()*.004; dx=rng.normal()*.005; l=np.array([0,0,.5,1.10])[:,None]*pt+l0+rng.normal()*.006; rr=np.array([.055,.100,.093,.084])[:,None]; h_=np.array([.055,.055,.045,.030])[:,None]","dz=rng.normal()*.006; dx=rng.normal()*.011; gl=-gt.uniform(.03,.09) if gt.random()<.07 and j else 0; tw=gt.normal()*.014; l=LR[:,None]*pt+l0+rng.normal()*.012+gl+casse(an[0])*np.clip(1-LR/.55,0,1)[:,None]; dx=dx+tw*(LR[:,None]-.5); rr=np.r_[.072,np.interp(LR[1:],(0,.5,1.1),(.100,.093,.084))][:,None]; h_=np.interp(LR,(0,.5,1.1),(.055,.045,.030))[:,None]"),
("u=np.linspace(0,1,7)[None]; l=np.array([0,0,1.08])[:,None]*pt+l0; T.add(tp(xc+u*px,l+0*u,np.array([-.02,.040,.012])[:,None]+.030*(2*u-1)**2+dz))","u=np.linspace(0,1,15)[None]; l=LR[:,None]*pt*.98+l0+casse(u[0])*np.clip(1-LR/.55,0,1)[:,None]; T.add(tp(xc+u*px,l,np.r_[.004,np.interp(LR[1:],(0,1.08),(.040,.012))][:,None]+.030*(2*u-1)**2+dz+gt.normal()*.006*(2*u-1)))"),
("net(o,'E_tuile',True)","user(o,'E_tuile',amp=.8,eclat=.0,it=0)"),
("l.data.color=(1,.95,.88)","l.data.color=(1,1,1)")])
ed('neutralise.py',[("(.36,.36,.36,1)","(.8,.8,.8,1)")])
ed('rendu_ext.py',[("exposure=0;","exposure=-.75;") if open('rendu_ext.py').read().count("exposure=0;")==1 else ("exposure=0\n","exposure=-.75\n"),("(.70,.70,.71,1)","(.75,.75,.75,1)"),
("T={'mur'","T={'tuiles':((29.5,13.5,12.6),(20.5,4.6,9.3),42,(1600,900),(.80,.30,.42)),'mur'")])
ed('rendu_scene.py',[("T={'murint'","T={'portint':((14.6,-1.0,2.0),(20.1,-.1,2.35),24,(1200,1200)),'murint'")])
