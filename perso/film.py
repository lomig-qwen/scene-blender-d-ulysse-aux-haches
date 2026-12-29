"""Film d'Ulysse. blender -b scene.blend -P film.py -- <dossier> <largeur> <ech.> <images: 0-924:2 ou 10,20,30>   (ne sauvegarde jamais la scene)"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
import os,time,re
REEL=not os.environ.get('ARGILE')      # matieres reelles ; ARGILE=1 : version blanche
from mathutils import Matrix,Quaternion
a=sys.argv[sys.argv.index('--')+1:]; FPS=24; DUR=38.5; c=S.camera; O=bpy.data.objects
def lots(s):
    L=[]
    for q in s.split(','):
        if '-' in q: r,_,p=q.partition(':'); i,j=map(int,r.split('-')); L+=list(range(i,j,int(p or 1)))
        else: L.append(int(q))
    return L
IM=lots(a[3]); clip=lambda x,a_=0.,b_=1.:min(b_,max(a_,x)); dx_=lambda t,a_,b_:float(ss((t-a_)/(b_-a_)))
# ---------- chronologie (secondes)
T_SEAM=219.5/24; T_PORTE=(11.9,14.6); T_INT=365.5/24; T_BANDE=(17.9,21.5); T_LACHE=28.4; T_RAL=34.4; T_CUT=35.0; T_FIN=38.5
# ---------- camera : position, cible, focale, ouverture (0 = tout net)
K=[(0.,(96,-46,20),(20,-190,2),26,0),(3.0,(90,-42,16.5),(-60,-110,4),26,0),(6.2,(66,-17,7.0),(8,-1,4.6),27,0),(9.2,(34.5,-1.6,2.3),(12,-.1,2.6),27,0),(11.4,(22.6,-.25,1.9),(6,-.1,1.75),26,0),(13.4,(15.2,-1.15,1.85),(2,-.3,1.6),27,0),(16.0,(6.4,-1.75,1.72),(.3,-.1,1.5),30,0),(18.6,(2.35,-1.72,1.62),(.22,-.06,1.50),33,5.6),(20.6,(1.0,-1.95,1.62),(.18,-.08,1.52),33,5.6),(22.2,(-.55,-1.30,1.74),(.45,-.10,1.56),30,5.6),(23.6,(-.315,-.235,1.675),(.9,-.10,1.588),25,8),(25.6,(-.300,-.230,1.672),(.9,-.10,1.588),25,8),(28.0,(-.62,-1.42,2.22),(.22,-.12,1.55),30,5.6),(29.3,(-.42,-1.36,2.08),(.30,-.12,1.56),32,5.6)]
XS=[1.55+.92*i for i in range(12)]; XN0=-.055; XB=.615; XDEB=.31; VF=55.; WA=VF/(XB-XN0); TA=math.pi/2/WA; YA,ZA=-.100,1.590; XP=20.245; Y_IMP,Z_IMP=-.205,1.545
XD=XS[-1]+.1      # derniere hache : apres, la fleche devie et tombe un peu
TP2=TA+(XS[1]+.16-XB)/VF
def tphys(t):
    if t<T_LACHE: return -1.
    if t<=T_RAL: return TP2*(t-T_LACHE)/(T_RAL-T_LACHE)
    r0=TP2/(T_RAL-T_LACHE); d=t-T_RAL; k=.30      # acceleration du temps jusqu'au temps reel
    return TP2+(r0*d+(1-r0)*(d**4/(4*k**3) if d<k else k/4+d-k))
def xq(tp): return XN0 if tp<=0 else XN0+(XB-XN0)*(1-math.cos(WA*tp)) if tp<TA else XB+VF*(tp-TA)       # encoche
TIP=1.005; TIMP=TA+(XP-TIP+.055-XB)/VF
t_imp=T_CUT+3.4/FPS
def fleche(t):
    """x de l'encoche, y, z, inclinaison, temps physique"""
    if t>=T_CUT:      # plan de la porte : vol en temps reel cale pour toucher a t_imp
        x=min(XP+.055-TIP,XP+.055-TIP+VF*(t-t_imp)); 
    else: tp=tphys(t); x=xn(t) if tp<0 else xq(tp)
    k=clip((x+TIP-XD)/(XP-XD)); return x,YA+(Y_IMP-YA)*k,ZA+(Z_IMP-ZA)*k*k,-math.atan(2*(ZA-Z_IMP)*k/(XP-XD))
def xn(t):       # encoche tenue par la main
    x=XDEB+(XN0-XDEB)*(.82*dx_(t,*T_BANDE)+.18*dx_(t,T_BANDE[0]+1.2,T_BANDE[1]+.9)); return x+.0007*math.sin(t*9)*(t>T_BANDE[1])
# cles camera du ralenti : elle accompagne la fleche
for t,dp,dt,f in((30.6,(-.55,-1.05,.42),(.62,0,-.03),32),(32.2,(-.05,-1.08,.10),(.60,0,0),34),(33.6,(.00,-1.10,.06),(.62,0,0),34),(34.4,(-.35,-1.02,.16),(.95,0,.0),31)):
    x=fleche(t)[0]; K.append((t,(x+dp[0],YA+dp[1],ZA+dp[2]),(x+dt[0],YA+dt[1],ZA+dt[2]),f,5.6))
xf=K[-1][1]; K.append((T_CUT-.001,(xf[0]+.45,xf[1]+.10,xf[2]+.14),(9.5,YA,ZA-.02),29,5.6))
K2=[(T_CUT,(19.02,-1.62,1.63),(19.86,-.20,1.545),33,5.6),(T_FIN,(19.10,-1.50,1.615),(19.84,-.20,1.545),33.5,4.)]
def pchip(k,Y,t):
    k=np.asarray(k,float); Y=np.asarray(Y,float); t=clip(t,k[0],k[-1]); h=np.diff(k)[:,None]; d=np.diff(Y,axis=0)/h; m=np.zeros_like(Y)
    for i in range(1,len(k)-1):
        w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; ok=d[i-1]*d[i]>0; m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,d[i-1],1)+w2/np.where(ok,d[i],1)),0)
    if k[0]>0: m[0]=d[0]; m[-1]=d[-1]
    i=min(len(k)-2,max(0,int(np.searchsorted(k,t,'right'))-1)); u=(t-k[i])/h[i,0]; return (2*u**3-3*u**2+1)*Y[i]+(u**3-2*u**2+u)*h[i]*m[i]+(3*u**2-2*u**3)*Y[i+1]+(u**3-u**2)*h[i]*m[i+1]
def cam(t):
    Q=K2 if t>=T_CUT else K; R=pchip([q[0] for q in Q],[[*q[1],*q[2],q[3]] for q in Q],t); fs=next((q[4] for q in reversed(Q) if q[0]<=t+1e-6),0); p,g=R[:3].copy(),R[3:6].copy()
    e=.0012 if t>15 else .006; p+=e*np.array([math.sin(t*1.7)+.5*math.sin(t*3.1+1),math.sin(t*1.3+2)+.5*math.sin(t*2.9),math.sin(t*1.9+4)+.4*math.sin(t*3.7)])
    if t>=t_imp: g[2]+=.006*math.exp(-(t-t_imp)*9)*math.sin((t-t_imp)*85)
    return V(p),V(g),float(R[6]),fs
# ---------- corps : arc, corde, bras droit, fleche
def maille_de(o):
    """courbe -> maillage"""
    if o.type=='MESH': return o
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=bpy.data.objects.new(o.name+'_m',me); n.matrix_world=o.matrix_world.copy(); S.collection.objects.link(n); o.hide_render=True; return n
def monde(o): M=np.array(o.matrix_world); return lire(o)@M[:3,:3].T+M[:3,3]
def pose_(o,P): M=np.array(o.matrix_world.inverted()); ecrire(o,P@M[:3,:3].T+M[:3,3])
CORPS=[]; ARC=[]; CORDE=[]; FL=[]
def debut_corps():
    for o in list(S.objects):
        n=o.name; b=n.split('.')[0]; num=int(n.split('.')[1]) if '.' in n else 0
        if o.hide_render: continue
        if n=='l.001':      # le fut est refait avec assez de coupes pour plier
            me=o.data; T=Tas(); x=np.linspace(-.05,.87,70)[:,None]; q=np.linspace(0,2*np.pi,24,endpoint=False)[None]; P=monde(o); r=np.hypot(P[:,1]-YA,P[:,2]-ZA).max(); T.add(np.stack((x+0*q,YA+r*np.cos(q)+0*x,ZA+r*np.sin(q)+0*x),-1),True,True); h=T.fin('fut_film'); h.data.materials[0]=me.materials[0]; o.hide_render=True; FL.append(h)
        elif b in('pointe','penne_fl') or b=='ligature' and num in(12,13,14): FL.append(maille_de(o))
        elif b=='corde_toron': CORDE.append((maille_de(o),0 if num<3 else 1 if num<6 else 2))
        elif b in('arc_bois','bague','laurier','tige','ligature','poignee_cuir','lacet'): ARC.append(maille_de(o))
        elif n in('bras_d','peau_d','main_corde','poignet_d','manche_d','attache_d','bourrelets_brassards'): CORPS.append(o)
    global A0,C0,F0,B0; A0=[monde(o) for o in ARC]; C0=[(monde(o),k) for o,k in CORDE]; F0=[monde(o) for o in FL]; B0=[]
    for o,P in zip(FL,F0): o.data.transform(o.matrix_world); o.matrix_world=Matrix(); P-=(XN0,YA,ZA)
    P=monde(O['bras_d']); g=P[P[:,0]<-.445].mean(0); global Js; Js=dict(S=np.array((-.185,.085,1.495)),E=g+(.022,0,0),W=np.array((-.225,-.048,1.572)))
    for o in CORPS:
        P=monde(o); s_,e_,w_=Js['S'],Js['E'],Js['W']
        def ds(A,B): d=B-A; k=np.clip((P-A)@d/(d@d),0,1); return np.linalg.norm(P-A-k[:,None]*d,axis=1),k
        d1,k1=ds(s_,e_); d2,k2=ds(e_,w_); wf=ss(.5+(d1-d2)/.075); ce=np.linalg.norm(P-e_,axis=1); wf=wf*(1-G_(-(ce/.05)**2))+G_(-(ce/.05)**2)*ss(.5-(P[:,1]-e_[1])/.09); wh=wf*ss((k2-.80)/.2); wu=(1-wf)*ss((k1+.02)/.38)
        if o.name in('main_corde','poignet_d'): wf[:]=1; wh[:]=1; wu[:]=0
        if o.name=='attache_d': wf[:]=0; wh[:]=0; wu*=.5
        if o.name=='manche_d': wf*=ss((P[:,0]*-1-.24)/.08); wh[:]=0; wu=(1-wf)*ss((-.12-P[:,0])/.13)
        if o.name=='bourrelets_brassards': q=P[:,0]>.1; wf[q]=wh[q]=wu[q]=0
        W=np.stack((wu,wf-wh,wh),1)
        if o.name in('bras_d','peau_d','manche_d'):
            ed=aretes(o); dg=np.bincount(ed.ravel(),minlength=len(P))[:,None]+1e-9
            for _ in range(25): W=.4*W+.6*np.stack([np.bincount(ed[:,0],W[ed[:,1],i],len(P))+np.bincount(ed[:,1],W[ed[:,0],i],len(P)) for i in range(3)],-1)/dg
        B0.append((P,W))
def rot(u,v):
    u=u/np.linalg.norm(u); v=v/np.linalg.norm(v); w=np.cross(u,v); k=u@v; X=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return np.eye(3)+X+X@X/(1+k)
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/geste.py').read()); exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/doigts.py').read())
if REEL: exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/matieres.py').read())
TH=math.radians(15.5)
def plie_arc(P,th):
    s_=np.sign(P[:,2]-1.59); h=np.clip(abs(P[:,2]-1.59)-.10,0,None); an=th*np.clip(h/.55,0,1.15); x=P[:,0]-.75; co,si=np.cos(an),np.sin(an); Q=P.copy(); Q[:,0]=.75+x*co+h*si; q=h>0; Q[q,2]=1.59+s_[q]*(.10+h[q]*co[q]-x[q]*si[q]); return Q
etat={}
def corps(t):
    tp=tphys(t) if t<T_CUT else 9.; libre=tp>=0; x=xn(min(t,T_LACHE)); xs=x if not libre else min(xq(tp),XB); vib=0.
    if libre and tp>TA: q=tp-TA; vib=.020*math.exp(-q*22)*math.sin(q*2*math.pi*62)
    cle=(round(xs+vib,5),round(min(max(tp,0),2),5))
    if etat.get('c')==cle or t<T_INT-1 and etat.get('c') is not None and etat['x']==x: return
    etat.update(c=cle,x=x); th=TH*clip((xs-XN0)/(XB-XN0))+TH*.12*vib/.02
    for o,P in zip(ARC,A0): pose_(o,plie_arc(P,th))
    t0=np.array([[.4705,-.073,2.2115],[.4695,-.073,.9675]]); t1=plie_arc(t0,th); n0=np.array((XN0,YA,ZA)); n1=np.array((xs+vib,YA,ZA))
    for (o,k),(P,_) in zip(CORDE,C0):
        if k==2: pose_(o,P+n1-n0); continue
        e0=n0+np.array((0,0,.026*(1-2*k))); e1=n1+np.array((0,0,.026*(1-2*k))); d=t0[k]-e0; u=np.clip((P-e0)@d/(d@d),0,1)[:,None]; pose_(o,P-(e0+d*u)+e1+(t1[k]-e1)*u)
    rec=0 if not libre else 1-math.exp(-tp*16); dep=np.array((x-XN0-.10*rec,-.045*rec,.006*rec)); geste(clip((x-XN0)/(XDEB-XN0)),dep); main_ouverte(tp,dep)
def corps_fleche(t):
    x,y,z,inc=fleche(t); tp=tphys(t) if t<T_CUT else 9.; s0=np.linspace(0,1,2); amp=0.; amp2=0.; sp=0.
    if t<T_CUT and tp>0: amp=.025*math.exp(-tp*7)*math.sin(2*math.pi*62*tp)*min(1,tp/.004); amp2=.0035*math.exp(-tp*18)*math.sin(2*math.pi*150*tp); sp=2*math.pi*11*max(0,tp-TA)
    if t>=T_CUT: q=t-t_imp; sp=1.1; amp=.004*math.sin(q*400) if q<0 else 0; vb=0 if q<0 else .030*math.exp(-q*1.5)*math.sin(q*2*math.pi*17)
    co,si=math.cos(sp),math.sin(sp)
    for o,P in zip(FL,F0):
        s_=(P[:,0])/TIP; Q=P.copy(); Q[:,1]=P[:,1]*co-P[:,2]*si; Q[:,2]=P[:,1]*si+P[:,2]*co
        if t>=T_CUT and t>=t_imp: k=np.clip(1-s_,0,1.1); Q[:,2]+=vb*k**1.7; Q[:,1]+=.35*vb*k**1.7
        else: fl=amp*(1.35*np.sin(np.pi*np.clip(s_,-.05,1.05))-.86)+amp2*np.sin(2*np.pi*s_); Q[:,1]+=.55*fl; Q[:,2]+=.835*fl      # plan de flexion incline, visible de profil
        ecrire(o,Q)
# ---------- portes
def portes():
    global VAN; VAN=[]
    for n in('T_vantaux','T_porte_clous'):
        o=O[n]; P=lire(o); F=np.array([p.vertices[0] for p in o.data.polygons])
        for sg in(1,-1):
            h=o.copy(); h.data=o.data.copy(); S.collection.objects.link(h); bm=bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.y-YA)*sg<0],context='VERTS'); bm.to_mesh(h.data); bm.free(); hy=YA+sg*1.33; h.data.transform(Matrix.Translation((-20.30,-hy,0))); h.location=(20.30,hy,0); VAN.append((h,sg))
        o.hide_render=True
def angle_porte(t): u=clip((t-T_PORTE[0])/(T_PORTE[1]-T_PORTE[0])); return math.radians(97)*(1-u*u*(3-2*u)*(.75+.25*u))
# ---------- eclats de bois et poussiere
def eclats():
    global EC; EC=[]; rng=np.random.default_rng(5); m=O['T_vantaux'].data.materials[0]; p0=np.array((XP-.012,Y_IMP,Z_IMP))
    for i in range(190):
        gros=i<34; moyen=i<85; L=rng.uniform(.035,.095) if gros else rng.uniform(.012,.034) if moyen else rng.uniform(.0018,.005); w=L*(rng.uniform(.10,.22) if moyen else rng.uniform(.5,.9)); n=7; x=np.linspace(-.5,.5,n)[:,None]; q=np.linspace(0,2*np.pi,6,endpoint=False)[None]; r=np.clip(1-abs(2*x)**rng.uniform(1.5,3),.05,1)*(1+rng.uniform(-.3,.3,(n,6))); T=Tas(); T.add(np.stack((L*x+0*q+L*.05*rng.normal(size=(n,6)),w*r*np.cos(q),w*.5*r*np.sin(q)+L*.08*np.sin(3*x)),-1),True,True); o=T.fin(f'eclat_{i}'); o.data.materials[0]=m
        for p in o.data.polygons: p.use_smooth=False
        an=rng.uniform(0,2*np.pi); ou=rng.uniform(.15,1.25); d=np.array((-1,math.tan(ou)*math.cos(an)*.8,math.tan(ou)*math.sin(an)*.8+.25)); d/=np.linalg.norm(d); v=d*(rng.uniform(.9,3.4) if moyen else rng.uniform(.8,6)); EC.append((o,p0+rng.normal(size=3)*(.004,.010,.010),v,V(rng.normal(size=3)).normalized(),rng.uniform(8,45)*(1 if gros else 1.6),0. if moyen else rng.uniform(2.5,6)))
    T=Tas()      # bois eclate, souleve autour de la pointe
    for i in range(26):
        an=2*np.pi*(i+rng.uniform(-.3,.3))/26; fil=abs(math.sin(an)); L=rng.uniform(.012,.026)+.060*fil**3*rng.uniform(.4,1); w=rng.uniform(.003,.006); e=np.array((0,math.cos(an),math.sin(an))); g=np.array((0,-math.sin(an),math.cos(an))); lv=rng.uniform(.25,.9); u=np.linspace(0,1,8)[:,None]; q=np.linspace(0,2*np.pi,6,endpoint=False)[None]; C=np.array((XP+.004,Y_IMP,Z_IMP))+e*(.007+L*(1-u))+np.array((-1,0,0))*(L*lv*(1-u)**0*u*.55); r=w*(1-u*.93); T.add(C[:,None]+g*(np.cos(q)*r)[...,None]+np.array((-1,0,0))*(np.sin(q)*r*.45)[...,None],True,True)
    o=T.fin('bois_leve'); o.data.materials[0]=m; EC.append(o)
def pos_eclat(e,t):
    o,p,v,ax,w,fr=e; q=t-t_imp; zs=.004
    if q<0: return None
    if fr: P=p+v*(1-math.exp(-fr*q))/fr; P[2]-=.35*q*q if q<1 else .35+.7*(q-1); P[2]=max(P[2],zs); return V(P),Quaternion(ax,w*min(q,1.5))
    P=p.copy(); vv=v.copy(); r=q; an=0.
    for _ in range(4):       # rebonds au sol
        tc=(vv[2]+math.sqrt(max(0,vv[2]**2+2*9.81*(P[2]-zs))))/9.81
        if r<tc: P=P+vv*r; P[2]-=4.905*r*r; an+=w*r; r=0; break
        P=P+vv*tc; P[2]=zs; an+=w*tc; r-=tc; vv=np.array((vv[0]*.5,vv[1]*.5,(9.81*tc-vv[2])*.28)); w*=.5
    return V(P),Quaternion(ax,an)
# ---------- decor et lumiere selon l'image
EXT=[o for o in S.objects if o.name.startswith(('E_','EP_')) and o.name!='E_soleil']; LEGER=('E_','EP_','T_','croix'); INT0=[o for o in S.objects if not o.hide_render and not o.name.startswith(('E_','EP_'))]; sol=O['E_soleil']
def ciel():
    global BG; nt=S.world.node_tree; N=nt.nodes; L=nt.links; ou=next(n for n in N if n.type=='OUTPUT_WORLD'); BG=next(n for n in N if n.type=='BACKGROUND')
    for k in list(BG.inputs['Color'].links): L.remove(k)
    BG.inputs['Color'].default_value=(.75,.75,.75,1); b2=N.new('ShaderNodeBackground'); tc=N.new('ShaderNodeTexCoord'); se=N.new('ShaderNodeSeparateXYZ'); mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath'); L.new(tc.outputs['Generated'],se.inputs[0]); R=np.load('/home/user/scene-blender-d-ulysse-aux-haches/perso/ciel_b.npy'); h_,w_=R.shape; im=bpy.data.images.new('ciel',w_,h_,float_buffer=True); im.colorspace_settings.name='Non-Color'; px=np.ones((h_,w_,4),np.float32); px[...,:3]=R[...,None]; im.pixels.foreach_set(px.ravel()); im.update()
    def ma(op,x,y=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    uu=ma('FRACT',ma('DIVIDE',ma('ARCTAN2',se.outputs[1],se.outputs[0]),2*math.pi)); vv=ma('DIVIDE',ma('ADD',ma('ARCSINE',se.outputs[2]),math.radians(2)),math.radians(62)); cb=N.new('ShaderNodeCombineXYZ'); L.new(uu,cb.inputs[0]); L.new(vv,cb.inputs[1]); ti=N.new('ShaderNodeTexImage'); ti.image=im; ti.extension='EXTEND'; L.new(cb.outputs[0],ti.inputs[0]); L.new(ti.outputs[0],b2.inputs[0]); L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(BG.outputs[0],mx.inputs[1]); L.new(b2.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],ou.inputs[0])
EXPO=(.05,1.25) if REEL else (-.38,.85)
def phase(t): return 0 if t<T_SEAM else 1 if t<T_INT else 2
def decor(t):
    ph=phase(t)
    if etat.get('ph')!=ph:
        etat['ph']=ph; FILM={o.name for o in FL+ARC+[q for q,_ in CORDE]}
        for o in EXT: o.hide_render=ph==2 or (ph==1 and (o.name.startswith('EP_sem') or o.parent is not None or o.instance_type!='NONE'))
        for o in INT0:
            if o.name in CACHE: continue
            o.hide_render=ph==0 and (not o.name.startswith(LEGER) or o.name=='T_murs_blocs') or (ph<2 and o.name=='sol')
        for o,sg in VAN: o.hide_render=False
        sol.hide_render=ph==2; BG.inputs['Strength'].default_value=0 if ph==2 else CIEL_ECL if REEL else .17; REEL and ciel_vu(ph); S.view_settings.look='AgX - Medium High Contrast' if REEL or ph==0 else 'AgX - High Contrast'; S.cycles.diffuse_bounces=2 if REEL or ph==0 else 1; S.cycles.debug_use_compact_bvh=ph<2
    for e in EC: (e[0] if isinstance(e,tuple) else e).hide_render=t<t_imp
    k=dx_(t,9.6,13.6); S.view_settings.exposure=(EXPO[0]*(1-k)+EXPO[1]*k)-(.10 if t>=T_CUT else 0); O['T_lum_15'].hide_render=t>=T_CUT; REEL and feu(t); sol.data.energy=6.*(2**-k*(1-dx_(t,10.7,12.0)) if REEL else 1)      # impact : la torche de gauche seule, a contre-jour
def feu(t):
    """torches vivantes : la lumiere tremble, les flammes ondulent (chacune a son rythme)"""
    for o,e0 in FEU:
        i=int(o.name.rsplit('_',1)[1]) if o.name[-1].isdigit() else 16; b=i*2.399
        if o.type=='LIGHT': o.data.energy=e0*(1+.07*math.sin(t*9.1+b)+.05*math.sin(t*15.7+2*b)+.03*math.sin(t*27+3*b))
def flammes(f,cle):
    for o,_ in FEU:
        if o.type=='LIGHT': continue
        i=int(o.name.rsplit('_',1)[1]) if o.name[-1].isdigit() else 16; b=i*2.399
        for F in(f-1,f,f+1): t=F/FPS; o.rotation_euler=(.10*math.sin(t*5.3+b)+.06*math.sin(t*11.9+2*b),.10*math.sin(t*6.1+3*b)+.05*math.sin(t*13.1+b),b+t*.9); o.scale=(1+.06*math.sin(t*10.3+b),1+.06*math.sin(t*8.7+2*b),1+.13*math.sin(t*7.9+b)+.08*math.sin(t*17.3+2*b)); cle(o,'rotation_euler',F); cle(o,'scale',F)
def allege(ph):
    """une seule partie du film par calcul : tout ce qu'elle ne montre pas quitte la memoire"""
    gard={o.name for o in [c,sol]+FL+ARC+[q for q,_ in CORDE]+CORPS+[q for q,_ in VAN]+[e[0] if isinstance(e,tuple) else e for e in EC]}; n=0
    proto={p.name for o in S.objects for m in o.modifiers if m.type=='NODES' for i in m.node_group.nodes for q in i.inputs if q.type=='OBJECT' and q.default_value for p in [q.default_value]}
    FEU[:]=[q for q in FEU if q[0].type=='LIGHT' or not q[0].hide_render]; proto|={ps.settings.instance_object.name for o in S.objects for ps in o.particle_systems if ps.settings.instance_object}
    for o in list(S.objects):
        if o.name in gard or o.type!='MESH' and o.type!='CURVE' or (ph<2 and o.name in proto) or o.instance_type!='NONE' and ph==0 or ph==0 and o.name.startswith('EP_'): continue
        if o.hide_render: 
            if o in EXT: EXT.remove(o)
            if o in INT0: INT0.remove(o)
            bpy.data.objects.remove(o); n+=1
    if ph==1:      # entree : la camera ne fait qu'avancer vers -X ; ce qui est au-dessus ou deja derriere elle ne sert plus
        cx=cam(IM[0]/FPS)[0][0]; S.render.use_simplify=True; S.cycles.texture_limit_render='1024'
        for o in list(EXT):
            if o.type!='MESH' or o.name in gard: continue
            b=[(o.matrix_world@V(q)).x for q in o.bound_box]; k=o.name
            if k.startswith(('E_toit','E_acro','E_fig','E_bouclier')) or k.startswith(('E_col_','E_aba_')) and max(b)<2 or cx<19 and not k.startswith(('E_col_','E_murs','E_porte')) or cx<19 and k.startswith('E_col_') and max(b)<18: EXT.remove(o); bpy.data.objects.remove(o); n+=1
    bpy.data.orphans_purge(do_recursive=True); print('FILM allege',n,flush=True)
def prepare():
    global CACHE; avant={o.name for o in S.objects if not o.hide_render}
    debut_corps(); debut_geste(); carte_armure(); debut_doigts(); CORPS.extend((MT,PT)); INT0.append(O['gousset_d']); portes(); eclats(); CACHE={n for n in avant if O[n].hide_render}; (ciel_reel if REEL else ciel)()
    global FEU; FEU=[]
    if REEL: habille(); FEU=[(o,o.data.energy if o.type=='LIGHT' else 0) for o in S.objects if o.name.startswith(('T_lum','T_flamme')) and not (o.type=='LIGHT' and o.hide_render) or o.name=='T_feu_autel']
    INT0.extend(o for o in ARC+[q for q,_ in CORDE]+FL if o not in INT0)
    e=math.radians(13.5); z=math.radians(25); s=V((math.cos(e)*math.cos(z),math.cos(e)*math.sin(z),math.sin(e))); sol.rotation_euler=(-s).to_track_quat('-Z','Y').to_euler(); sol.data.energy=6.; sol.data.color=(1,.86,.68) if REEL else (1,1,1)
    # cles : camera, fleche, portes, eclats (flou de mouvement)
    c.rotation_mode='QUATERNION'; c.data.type='PERSP'; c.data.clip_start=.01; c.data.clip_end=30000; S.frame_start=0; S.frame_end=int(DUR*FPS); S.render.fps=FPS
    for e_ in EC[:-1]: e_[0].rotation_mode='QUATERNION'
def cles(f):
    """etat objet aux images f-1,f,f+1 (coupe franche respectee)"""
    t=f/FPS
    def cle(o,d,F): o.keyframe_insert(d,frame=F)
    for F in(f-1,f,f+1):
        tt=F/FPS
        if (t>=T_CUT)!=(tt>=T_CUT): tt=T_CUT if t>=T_CUT else T_CUT-1e-3
        p,g,l,fs=cam(tt); c.location=p; c.rotation_quaternion=(g-p).to_track_quat('-Z','Y'); cle(c,'location',F); cle(c,'rotation_quaternion',F)
        x,y,z,i=fleche(tt)
        for o in FL: o.location=(x,y,z); o.rotation_euler=(0,-i,0); cle(o,'location',F)
        for o,sg in VAN: o.rotation_euler=(0,0,-sg*angle_porte(tt)*-1); cle(o,'rotation_euler',F)
        if t>=T_CUT:
            for e in EC[:-1]:
                q=pos_eclat(e,tt) or (V(e[1]),Quaternion()); e[0].location,e[0].rotation_quaternion=q; cle(e[0],'location',F); cle(e[0],'rotation_quaternion',F)
    flammes(f,cle); p,g,l,fs=cam(t); c.data.lens=l; c.data.dof.use_dof=fs>0
    if fs:
        c.data.dof.aperture_fstop=fs; c.data.dof.focus_object=None; x=fleche(t)[0]
        c.data.dof.focus_distance=(g-p).length if not 22.2<t<27.5 else (V((XN0,YA,ZA))-p).length*(1+2.2*dx_(t,24.,25.4)*(1-dx_(t,25.6,27.4)))
def oublie():
    for o in [c]+[q for q,_ in FEU if q.type!='LIGHT']+FL+[q for q,_ in VAN]+[e[0] for e in EC[:-1]]: o.animation_data_clear()
def main():
    W=int(a[1]); S.render.engine='CYCLES'; S.cycles.samples=int(a[2]); S.cycles.use_denoising=True; S.cycles.diffuse_bounces=2; S.render.resolution_x=W; S.render.resolution_y=int(round(W/2.39/2)*2); S.render.resolution_percentage=100; S.render.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'; os.makedirs(a[0],exist_ok=True)
    if os.environ.get('GPU'):      # carte graphique (Kaggle)
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=os.environ['GPU']; pr.get_devices()
        for d in pr.devices: d.use=d.type==os.environ['GPU']
        S.cycles.device='GPU'; S.cycles.denoising_use_gpu=True; print('FILM carte',[d.name for d in pr.devices if d.use],flush=True)
    z=time.time(); prepare(); print('FILM pret',round(time.time()-z,1),flush=True)
    t0=IM[0]/FPS; decor(t0); allege(phase(t0))
    for f in IM:
        if phase(f/FPS)!=phase(t0): raise SystemExit('une seule partie par calcul : 0-220, 220-366, 366-924')
        n=f'{a[0]}/{f:04d}.png'
        if os.path.exists(n): continue
        z=time.time(); t=f/FPS; oublie(); decor(t); phase(t) and corps(t); corps_fleche(t); cles(f); S.frame_set(f); S.render.filepath=n; bpy.ops.render.render(write_still=True); print('FILM',f,round(t,2),'s',round(time.time()-z,1),flush=True)
if __name__=='__main__': main()
