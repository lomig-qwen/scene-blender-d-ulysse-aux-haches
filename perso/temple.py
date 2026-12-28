"""Interieur du temple autour de la scene. scene.blend -> scene.blend (relancable)"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/vieille_pierre.py').read()); pierre('T_pierre',1.,1.,.8); pierre('T_pierre_mur',.52,.88,1.); pierre('T_use',1.,1.,.40); rng=np.random.default_rng(7); YC=-.10; YG=3.0; YD=2*YC-YG; X0,X1=-8.4,20.2; MG,MD=5.1,2*YC-5.1; ZS=.06; ZP=7.0
for o in list(S.objects):
    if o.name.startswith('T_'): bpy.data.objects.remove(o,do_unlink=True)
# ---------- argile plus sombre pour les murs et le plafond
m=bpy.data.materials.get('T_argile_mur')
if m: bpy.data.materials.remove(m)
m=bpy.data.materials['argile'].copy(); m.name='T_argile_mur'; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=.50; h.inputs['Saturation'].default_value=.88
if i.links: nt.links.new(i.links[0].from_socket,h.inputs['Color'])
else: h.inputs['Color'].default_value=i.default_value
nt.links.new(h.outputs[0],i)
# ---------- outils
CO=[(sx,sy,sz) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]; IC={c:i for i,c in enumerate(CO)}
def _faces():
    F=[]
    for ax in range(3):
        u,v=[k for k in range(3) if k!=ax]
        for s in(-1,1):
            q=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): c=[0,0,0]; c[ax],c[u],c[v]=s,a,b; q.append(IC[tuple(c)]*3+ax)
            F.append(q if (s>0)==(ax!=1) else q[::-1])
        for a in(-1,1):
            for b in(-1,1):
                c=[0,0,0]; c[u],c[v]=a,b; c[ax]=-1; i=IC[tuple(c)]; c[ax]=1; j=IC[tuple(c)]; F.append([i*3+u,j*3+u,j*3+v,i*3+v])
    return F+[[i*3,i*3+1,i*3+2] for i in range(8)]
FB=_faces()
class Pierres:
    """blocs chanfreines a facettes nettes"""
    def __init__(s): s.P,s.F,s.n=[],[],0
    def bloc(s,a,b,ch=.010,use=0.,M=None):
        a,b=np.minimum(a,b).astype(float),np.maximum(a,b).astype(float); c,h=(a+b)/2,(b-a)/2; ch=min(ch,h.min()*.45); P=np.empty((24,3))
        for i,q in enumerate(CO):
            for ax in range(3): p=np.array(q,float)*(h-ch); p[ax]=q[ax]*h[ax]; P[i*3+ax]=p
        if use: P+=np.repeat(rng.normal(size=(8,3))*use,3,0)
        P=P+c
        if M is not None: P=M(P)
        s.P.append(P); s.F+=[[k+s.n for k in f] for f in FB]; s.n+=24
    def fin(s,nom,mat='argile'): o=obj(nom,np.concatenate(s.P),s.F); return net(o,mat)
def net(o,mat='argile',lisse=False):
    me=o.data; me.materials.clear(); me.materials.append(bpy.data.materials[mat]); me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),lisse)); me.update(); return o
def tour(T,prof,m=64,ax=None):
    """revolution d'un profil (r,z)"""
    p=np.asarray(prof,float); a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; X=np.stack((p[:,:1]*np.cos(a),p[:,:1]*np.sin(a),np.repeat(p[:,1:],m,1)),-1); T.add(X if ax is None else ax(X),True,True)
def dense(p,n=9):   # garde les aretes vives en doublant les points
    p=np.asarray(p,float); O=[p[0]]
    for a,b in zip(p[:-1],p[1:]): l=np.linalg.norm(b-a)+1e-9; e=min(.0025/l,.3); O+=[a+(b-a)*e,a+(b-a)*(1-e),b]
    return np.array(O)
# ---------- colonnes : rangee de gauche gardee, rangee de droite jumelle
G=[o for o in S.objects if o.name.split('.')[0]=='colonne']; XC=[]
for o in G:
    if 'z0' not in o: o['z0']=o.location.z
    o.location.z=o['z0']+ZS; d=o.copy(); d.name='T_'+o.name; S.collection.objects.link(d); bb=[(o.matrix_world@V(c)).x for c in o.bound_box]; XC.append((min(bb)+max(bb))/2); d.location.y=o.location.y-YG+YD
for k in(1,2):      # nef rallongee : deux colonnes de plus par rangee
    x_=max(XC)+3.5; ref=max(G,key=lambda o:o.location.x if o.location.x else (o.matrix_world@V(o.bound_box[0])).x); bb=[(ref.matrix_world@V(c)).x for c in ref.bound_box]; dx=x_-(min(bb)+max(bb))/2; XC.append(x_)
    for yy in(0,YD-YG): d=ref.copy(); d.name=f'T_colonne_p{k}'; S.collection.objects.link(d); d.location=ref.location+V((dx,yy,0))
P=lire(G[0]); q=abs(P[:,2]-2.2)<.35; RC=np.hypot(P[q,0]-(P[:,0].min()+P[:,0].max())/2,P[q,1]-(P[:,1].min()+P[:,1].max())/2).max() if q.any() else .40; HC=5.44+ZS; print('TEMPLE colonnes x',np.round(XC,2),'rayon',round(float(RC),3))
# ---------- sol : dalles, tranchee de terre au milieu
B=Vieux(5); TX0,TX1,TW=-1.75,12.87,1.16; ly=.98
def dalles(x0,x1,y0,y1,lx=1.42):
    n=max(1,round((y1-y0)/ly)); w=(y1-y0)/n
    for j in range(n):
        x=x0-(j%2)*lx*.5
        while x<x1-1e-6:
            a,b=max(x,x0),min(x+lx,x1); x+=lx
            if b-a>.05: dz=rng.normal()*.0018; B.bloc((a+.004,y0+j*w+.004,-.12),(b-.004,y0+(j+1)*w-.004,ZS+dz),.034,dos=(2,0),force=.55)
dalles(X0,X1,YC+TW+.22,MG); dalles(X0,X1,MD,YC-TW-.22); dalles(X0,TX0-.22,YC-TW-.22,YC+TW+.22); dalles(TX1+.22,X1,YC-TW-.22,YC+TW+.22)
for sg in(1,-1):      # margelle de la tranchee
    x=TX0-.22
    while x<TX1+.2: b=min(x+1.3,TX1+.22); B.bloc((x+.003,YC+sg*TW,-.12),(b-.003,YC+sg*(TW+.215),ZS+.012+rng.normal()*.001),.030,dos=(2,0),force=.8); x=b
for a,b in((TX0-.215,TX0),(TX1,TX1+.215)): B.bloc((a,YC-TW,-.12),(b,YC+TW,ZS+.012),.030,dos=(2,0),force=.8)
B.fin('T_dalles','T_pierre')
nx,ny=2300,390; x=np.linspace(TX0,TX1,nx)[:,None]; y=np.linspace(YC-TW,YC+TW,ny)[None]; z=np.zeros((nx,ny))
for f_,am in((3,.006),(9,.0045),(26,.0026),(70,.0012)):
    H=rng.random((int((TX1-TX0)*f_)+3,int(2*TW*f_)+3)); u,v=(x-TX0)*f_,(y-YC+TW)*f_; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b); z+=am*((H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b)
dedans=np.clip(np.minimum(np.minimum(x+1.05,1.45-x),np.minimum(y+1.0,.95-y))/.12,0,1); z=z*(1-dedans)-.0035-.012*dedans; z+=.030*np.exp(-(TW-abs(y-YC))/.05); T=Tas(); T.add(np.stack((x+0*y,y+0*x,z),-1)); net(T.fin('T_terre'),'sol',True)
# ---------- murs en grand appareil
B=Pierres(); VM=Vieux(6); PO=(1.35,4.55)    # demi-largeur et hauteur de la porte
def mur(axe,c,a0,a1,sens,porte=False):
    zs=[ZS,1.05]+[1.05+.55*k for k in range(1,12)]
    for k,(z0,z1) in enumerate(zip(zs[:-1],zs[1:])):
        L=1.75 if k==0 else 1.30; x=a0-(k%2)*L*.5
        while x<a1-1e-6:
            p,r=max(x,a0),min(x+L,a1); x+=L
            if r-p<.02: continue
            bs=[(p,r)]
            if porte and z0<PO[1]: bs=[(u,min(v,w)) if False else (max(p,u),min(r,v)) for u,v in((a0,YC-PO[0]),(YC+PO[0],a1))]
            for p_,r_ in bs:
                if r_-p_<.02: continue
                e=(.05 if k==0 else 0)+rng.normal()*.004; q0,q1=c,c+sens*(.10+e)
                if axe=='x': VM.bloc((p_+.002,q0-sens*.16,z0+.002),(r_-.002,q1+sens*.012,z1-.002),.025,dos=(1,0 if sens>0 else 1))
                else: VM.bloc((q0-sens*.16,p_+.002,z0+.002),(q1+sens*.012,r_-.002,z1-.002),.025,dos=(0,0 if sens>0 else 1))
mur('x',MG+.1,X0,X1,-1); mur('x',MD-.1,X0,X1,1); mur('y',X1+.1,MD,MG,-1,True); mur('y',X0-.1,MD,MG,1)
for a,b in(((X0-.3,MG+.08,-.2),(X1+.6,MG+.4,8)),((X0-.3,MD-.4,-.2),(X1+.6,MD-.08,8)),((X1+.32,MD-.3,-.2),(X1+.7,YC-PO[0]-.02,8)),((X1+.32,YC+PO[0]+.02,-.2),(X1+.7,MG+.3,8)),((X1+.324,YC-PO[0]-.05,PO[1]+.02),(X1+.696,YC+PO[0]+.05,8)),((X0-.5,MD-.3,-.2),(X0-.08,MG+.3,8))): B.bloc(a,b)
# bandeau et grecque sur les murs
def greque(x0,x1,z,yy,s,h=.30):
    n=round((x1-x0)/(h*1.25)); w=(x1-x0)/n; e=h*.125; q=.035
    M=[(0,0,1,.125),(0,0,.125,1),(0,.875,.80,1),(.675,.30,.80,1),(.32,.30,.80,.425),(.32,.30,.445,.68)]
    for i in range(n):
        for k_,(a,b,c_,d) in enumerate(M): B.bloc((x0+(i+a)*w+.0006*k_,yy,z+b*h+.0006*k_),(x0+(i+c_)*w+.001,yy+s*(q+.0016*k_),z+d*h-.0006*k_),.004)
for yy,s in((MG,-1),(MD,1)):
    for z0,z1,d in((3.24,3.32,.075),(3.76,3.84,.075),(ZP-.55,ZP-.42,.08),(ZP-.42,ZP-.25,.14)): B.bloc((X0,yy,z0),(X1,yy+s*d,z1),.012)
    greque(X0+.1,X1-.1,3.39,yy+s*-.0,s*1,.30)
B.fin('T_murs','T_pierre_mur'); VM.fin('T_murs_blocs','T_pierre_mur')
# ---------- entablement au-dessus des colonnes, plafond a caissons
B=Pierres()
for yc in(YG,YD):
    for x in XC: B.bloc((x-.60,yc-.60,HC-.01),(x+.60,yc+.60,HC+.15),.018)
    z=HC+.15; ed=[X0]+[(a+b)/2*0+a for a,b in zip(XC,XC[1:]+[0])]+[X1]
    for a,b in zip(ed[:-1],ed[1:]):
        for dz0,dz1,w in((0,.22,.44),(.22,.46,.46)): B.bloc((a+.002,yc-w,z+dz0),(b-.002,yc+w,z+dz1),.008)
    B.bloc((X0,yc-.51,z+.46),(X1,yc+.51,z+.53),.010); z+=.53; B.bloc((X0,yc-.43,z),(X1,yc+.43,z+.50),.004); n=round((X1-X0)/.875)
    for i in range(n):
        x=X0+(i+.5)*(X1-X0)/n
        for s in(1,-1):
            for k in(-1,0,1): B.bloc((x+k*.115-.045,yc+s*.42,z),(x+k*.115+.045,yc+s*.475,z+.44),.018)
            B.bloc((x-.18,yc+s*.42,z+.44),(x+.18,yc+s*.485,z+.50),.006)
            for k in range(6): B.bloc((x-.15+k*.05,yc+s*.50,z-.115),(x-.115+k*.05,yc+s*.465,z-.072),.006)
    B.bloc((X0,yc-.60,z+.50),(X1,yc+.60,z+.60),.012); ZB=z+.60
print('TEMPLE dessous du plafond',round(ZB,2)); xs=np.linspace(X0,X1,18); 
for x in xs: B.bloc((x-.19,MD,ZB),(x+.19,MG,ZB+.34),.016)
for y0,y1 in((MD,YD-.6),(YD+.6,YG-.6),(YG+.6,MG)):
    n=max(1,round((y1-y0)/1.7)); ys=np.linspace(y0,y1,n+1)
    for y in ys[1:-1]: B.bloc((X0,y-.14,ZB+.05),(X1,y+.14,ZB+.34),.014)
    for xa,xb in zip(xs[:-1],xs[1:]):
        for ya,yb in zip(ys[:-1],ys[1:]):
            for r,zz in((.0,.16),(.11,.25)):
                a0,a1,b0,b1=xa+.19+r,xb-.19-r,ya+.14+r,yb-.14-r
                for p,q,dd in(((a0,b0),(a1,b0+.11),0),((a0,b1-.11),(a1,b1),0),((a0+.002,b0+.105),(a0+.11,b1-.105),.003),((a1-.11,b0+.105),(a1-.002,b1-.105),.003)): B.bloc((*p,ZB+zz+dd),(*q,ZB+.42),.008)
B.bloc((X0-.3,MD-.3,ZB+.40),(X1+.3,MG+.3,ZB+.7)); B.fin('T_plafond','T_pierre_mur')
# ---------- porte monumentale au fond
B=Pierres(); w,h=PO; xf=X1
for s in(1,-1):
    for k,(d,e) in enumerate(((.30,.10),(.20,.15),(.09,.19))): B.bloc((xf-e,YC+s*(w-.006-.012*k),ZS),(xf+.2,YC+s*(w+d),h+d),.010)
for d,e in((.30,.10),(.20,.15),(.09,.19)): B.bloc((xf-e-.004,YC-w-d-.004,h-.006-.20*(e-.10)),(xf+.2,YC+w+d+.004,h+d+.004),.010)
B.bloc((xf-.30,YC-w-.52,h+.30),(xf+.2,YC+w+.52,h+.40),.012); B.bloc((xf-.38,YC-w-.60,h+.40),(xf+.2,YC+w+.60,h+.52),.016)
for i,(e,z1) in enumerate(((.95,ZS+.15),(.55,ZS+.30))): B.bloc((xf-e,YC-w-.75+i*.18,0),(xf+.3,YC+w+.75-i*.18,z1),.016)
zp=ZS+.30; user(B.fin('T_porte','T_argile_mur'),'T_pierre_mur',.014,eclat=.045); B=Pierres(); T=Tas()
for s in(1,-1):
    y0,y1=YC+s*.006,YC+s*w; B.bloc((xf+.10,y0,zp),(xf+.2,y1,h),.006); H=(h-zp)/4
    for y in(0,1): a=YC+s*(.01+y*(w-.21)); B.bloc((xf+.050,a,zp+.004),(xf+.12,a+s*.186,h-.004),.008)
    for k in range(5):
        z=zp+k*H-(.10 if 0<k<4 else 0)-(.19 if k==4 else 0); B.bloc((xf+.045,YC+s*.02,z),(xf+.12,YC+s*(w-.02),z+.19),.008)
        for j in range(7): c=(xf+.045,YC+s*(.105+j*(w-.21)/6),z+.095); tour(T,[(.034*math.sin(a),.026*math.cos(a)) for a in np.linspace(.01,1.57,8)],20,lambda X,c=c:np.stack((c[0]-X[...,2],c[1]+X[...,0],c[2]+X[...,1]),-1))
    for k in range(4): B.bloc((xf+.075,YC+s*.28,zp+k*H+.27),(xf+.12,YC+s*(w-.28),zp+(k+1)*H-.18),.020)
    c=np.array((xf-.01,YC+s*.42,zp+1.25)); a=np.linspace(0,2*np.pi,72); balaye(T,np.stack((c[0]+0*a,c[1]+.13*np.sin(a),c[2]-.13+.13*np.cos(a)),-1),.032,.032); tour(T,[(.001,.10),(.035,.095),(.05,.07),(.07,.03),(.075,0)],32,lambda X,c=c:np.stack((c[0]+.05-X[...,2],c[1]+X[...,0],c[2]+X[...,1]),-1))
user(B.fin('T_vantaux','T_argile_mur'),'T_use',.010,amp=1.15,eclat=.050,bois=True); user(T.fin('T_porte_clous'),'T_use',sub=1,amp=.35,eclat=.006,it=3)
# ---------- autel et brasero derriere Ulysse
B=Pierres(); ax_=-6.55
for e,z0,z1 in((.62,0,.20),(.40,.20,.34),(.12,.34,.44),(.05,.44,.50),(.0,.50,1.18),(.05,1.18,1.24),(.13,1.24,1.36)): B.bloc((ax_-.42-e,YC-.85-e,z0),(ax_+.42+e,YC+.85+e,z1),.012)
B.fin('T_autel','T_pierre'); T=Tas(); tour(T,dense([(.002,1.36),(.24,1.36),(.24,1.40),(.10,1.45),(.07,1.52),(.09,1.58),(.20,1.60),(.36,1.68),(.46,1.80),(.49,1.86),(.52,1.87),(.52,1.90),(.47,1.90),(.42,1.80),(.002,1.76)]),96,lambda X:X+np.array((ax_,YC,0))); net(T.fin('T_brasero'),lisse=True)
# ---------- boucliers aux murs
T=Tas()
for yy,s in((MG,-1),(MD,1)):
    for x in(np.array(XC[:-1])+np.array(XC[1:]))/2:
        f=lambda X,x=x,yy=yy,s=s:np.stack((x+X[...,0],yy+s*(X[...,2]+.02),2.25+X[...,1]),-1); tour(T,dense([(.62,.0),(.62,.03),(.60,.045),(.53,.045),(.52,.035)])[:],96,f); tour(T,[(.525*math.sin(a),.035+.15*math.cos(a)) for a in np.linspace(.005,1.57,26)],96,f)
        for r in(.17,.40): a=np.linspace(0,2*np.pi+.13,99); balaye(T,f(np.stack((r*np.cos(a),r*np.sin(a),0*a+.035+.15*math.sqrt(1-(r/.525)**2)),-1)),.016,.016)
        for k in range(12):
            a=k*np.pi/6; q=np.linspace(0,1,14); r=.20+.17*q; w_=.040*np.sin(np.pi*np.clip(q,.02,.98))**.8; zz=.035+.15*np.sqrt(1-(r/.525)**2)
            T.add(np.stack([f(np.stack((r*np.cos(a)-c*w_*np.sin(a),r*np.sin(a)+c*w_*np.cos(a),zz+h_),-1)) for c,h_ in((-1,-.004),(-.5,.008),(0,.013),(.5,.008),(1,-.004))],1))
gb=np.random.default_rng(12); XB=(np.array(XC[:-1])+np.array(XC[1:]))/2; CP=[[(gb.uniform(-.3,.3),gb.uniform(-.3,.3),gb.uniform(0,np.pi),gb.uniform(.10,.30),gb.uniform(.010,.022)) for _ in range(6)] for _ in range(2*len(XB))]
def coups(P,N):      # bord mordu, enfoncements et coups de lame, differents sur chaque bouclier
    k=np.argmin(abs(P[:,:1]-XB[None]),1); u=P[:,0]-XB[k]; v=P[:,2]-2.25; h=(P[:,1]>YC).astype(int); s=np.where(h==1,-1.,1.); r=np.hypot(u,v)+1e-9; id_=k*2+h; bo=np.clip((r-.50)/.07,0,1); q=np.stack((u+id_*3.7,v+id_*1.9,0*u),-1)+20.; m=bo*(.085*np.clip((b3(q,3.6)-.66)/.30,0,1)*(.45+1.1*b3(q+2,15.))+.012*b3(q+5,11.)+.007*b3(q+6,30.)); P=P.copy(); P[:,0]-=u/r*m; P[:,2]-=v/r*m; dy=.050*np.clip((b3(q+9,3.)-.62)/.16,0,1)*(1-bo)
    for i,C in enumerate(CP):
        w=id_==i; uu,vv=u[w],v[w]; e=np.zeros(w.sum())
        for x,y,a,l,pr in C: t=(uu-x)*np.cos(a)+(vv-y)*np.sin(a); n=-(uu-x)*np.sin(a)+(vv-y)*np.cos(a); e=np.maximum(e,pr*np.clip(1-abs(n)/.011,0,1)*np.clip((l-abs(t))/.06,0,1))
        dy[w]+=e
    P[:,1]-=s*np.minimum(dy,.07); return P
user(T.fin('T_boucliers'),'T_use',sub=2,amp=.7,eclat=.02,it=4,plus=coups)
# ---------- flambeaux : modele face a -y, base en (0,0,0) = axe de la colonne
ZT=2.32; T=Tas(); r=RC+.004
for z in(-.16,.0): tour(T,dense([(r-.03,z-.032),(r+.014,z-.032),(r+.020,z-.024),(r+.020,z+.024),(r+.014,z+.032),(r-.03,z+.032)]),120)
for z in(-.16,0):
    for a in np.linspace(0,2*np.pi,16,endpoint=False): c=np.array(((r+.018)*math.cos(a),(r+.018)*math.sin(a),z)); n_=np.array((math.cos(a),math.sin(a),0)); t_=np.array((-n_[1],n_[0],0)); tour(T,[(.013*math.sin(b),.010*math.cos(b)) for b in np.linspace(.01,1.57,6)],14,lambda X:c+n_*X[...,2:]+t_*X[...,:1]+np.array((0,0,1.))*X[...,1:2])
th=math.radians(20); ux=np.array((1.,0,0)); uz=np.array((0,-math.sin(th),math.cos(th))); uy=np.cross(uz,ux); o0=np.array((0,-r-.255,-.02)); rep=lambda X:o0+ux*X[...,:1]+uy*X[...,1:2]+uz*X[...,2:]
q=np.linspace(0,1,40); a=q*np.pi*1.35; bras=np.stack((0*q,-r-.01-.25*q,-.16+.02*np.sin(q*np.pi)*0-.10*np.sin(q*np.pi)+.12*q),-1); balaye(T,bras,.034,.016); balaye(T,np.stack((0*q,-r-.22*q,0*q-.0),-1),.034,.016)
for z in(-.03,.10): tour(T,dense([(.030,z-.016),(.046,z-.016),(.046,z+.016),(.030,z+.016)]),48,rep)
tour(T,dense([(.030,.27),(.040,.27),(.062,.30),(.085,.35),(.098,.36),(.098,.375),(.086,.375),(.060,.33)]),64,rep)      # coupelle
for k in range(8): a=k*np.pi/4; q=np.linspace(0,1,24); R_=.090+.018*np.sin(q*np.pi)-.012*q**3; balaye(T,rep(np.stack((R_*np.cos(a),R_*np.sin(a),.365+.17*q),-1)),.011,.006)
tour(T,dense([(.092,.49),(.103,.49),(.103,.503),(.092,.503)]),64,rep); fer=T.fin('T_flambeau_fer'); net(fer,lisse=True); T=Tas()
z=np.linspace(-.42,.36,160)[:,None]; a=np.linspace(0,2*np.pi,72,endpoint=False)[None]; R_=.021+.012*(z+.42)/.78+.0011*np.sin(a*9+3*np.sin(z*9))+.0007*np.sin(a*21+5*np.sin(z*6)); T.add(rep(np.stack((R_*np.cos(a),R_*np.sin(a),z+0*a),-1)),True,True)
z=np.linspace(.32,.50,150)[:,None]; R_=.052+.016*np.sin((z-.32)/.18*np.pi)**.6+.0045*abs(np.sin((z*95+a*1.0)/1.0)); T.add(rep(np.stack((R_*np.cos(a),R_*np.sin(a),z+0*a),-1)),True,True); bois=T.fin('T_flambeau_bois'); net(bois,lisse=True)
# flammes : langues torsadees, claires
m=bpy.data.materials.get('T_flamme') or bpy.data.materials.new('T_flamme'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1); e.inputs[1].default_value=1.5; ou=nt.nodes.new('ShaderNodeOutputMaterial'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(1,1,1,1); rp.color_ramp.elements[1].color=(.55,.55,.55,1); nt.links.new(lw.outputs[1],rp.inputs[0]); nt.links.new(rp.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],ou.inputs[0])
def flamme(nom,s,n_,graine):
    g=np.random.default_rng(graine); T=Tas()
    for k in range(n_):
        a0=k*2.4+g.uniform(-.3,.3); d=0 if k==0 else s*.17*g.uniform(.6,1.1); h_=s*(1.0 if k==0 else g.uniform(.45,.80)); r_=s*(.20 if k==0 else g.uniform(.10,.14)); q=np.linspace(0,1,60)[:,None]; a=np.linspace(0,2*np.pi,40,endpoint=False)[None]; R_=r_*(np.sin(np.pi*np.clip(q,0,1)**.62)**.85)*(1-q)**.25*(1+.16*np.sin(a*3+q*7+k)*(1-q))+.0004; cx=d*math.cos(a0)*(1-.35*q)+s*.10*q**1.3*np.sin(q*6.5+k*1.7); cy=d*math.sin(a0)*(1-.35*q)+s*.08*q**1.3*np.cos(q*5.6+k*2.1); T.add(np.stack((cx+R_*np.cos(a),cy+R_*np.sin(a),q*h_+0*a),-1),True,True)
    o=T.fin(nom); net(o,'T_flamme',True); o.visible_shadow=False; o.visible_diffuse=False; return o
FL=[flamme(f'T_flamme_m{k}',.40,6,20+k) for k in range(3)]; Pf=rep(np.array((0,0,.46))); n=0
def lampe(nom,p,W,r_=.09): l=bpy.data.objects.new(nom,bpy.data.lights.new(nom,'POINT')); S.collection.objects.link(l); l.location=p; l.data.energy=W; l.data.color=(1,1,1); l.data.shadow_soft_size=r_; return l
for x in XC:
    for yc,rz in((YG,0),(YD,math.pi)):
        for src in(fer,bois): o=bpy.data.objects.new(src.name+f'_{n}',src.data); S.collection.objects.link(o); o.location=(x,yc,ZT); o.rotation_euler.z=rz
        s_=1 if rz==0 else -1; p=V((x-s_*Pf[0]*0,yc+s_*Pf[1],ZT+Pf[2])); o=bpy.data.objects.new(f'T_flamme_{n}',FL[n%3].data); S.collection.objects.link(o); o.location=p; o.rotation_euler.z=n*1.9; o.visible_shadow=False; o.visible_diffuse=False; lampe(f'T_lum_{n}',p+V((0,-s_*.02,.19)),60*(1.25,.85,1.05,.75,1.15,.9,1.)[n%7]); n+=1
for o in(fer,bois,*FL): bpy.data.objects.remove(o)
o=flamme('T_feu_autel',.85,11,5); o.location=(ax_,YC,1.80); lampe('T_lum_autel',(ax_+.1,YC,2.45),90,.18)
# eclairage : uniquement les flammes, aucun appoint, aucun ciel
for o in S.objects:
    if o.type=='LIGHT' and not o.name.startswith('T_lum'): o.hide_render=True
for n_ in S.world.node_tree.nodes:
    if n_.type=='BACKGROUND': n_.inputs['Strength'].default_value=0
S.world.color=(0,0,0); S['feu_seul']=1; S.view_settings.exposure=.85
bpy.data.objects['soleil'].hide_render=True; bpy.data.objects['sol'].location.z=-.03
S.cycles.max_bounces=6; S.cycles.diffuse_bounces=1; S.cycles.sample_clamp_indirect=4; S.cycles.use_light_tree=True
for k in(2,4,6,8,3,7):      # torches eteintes pres d'Ulysse : une seule source forte devant lui, le mur du fond reste sombre
    for q in('T_lum_','T_flamme_'): S.objects[q+str(k)].hide_render=True
print('TEMPLE torches',n); # colonnes de la nef : memes colonnes, cannelures usees et ebrechees
for m_ in list(bpy.data.meshes):
    if m_.name.startswith('colonne_usee') and not m_.users: bpy.data.meshes.remove(m_)
me0=G[0].data
tmp=bpy.data.objects.new('tmp',me0.copy()); S.collection.objects.link(tmp); md=tmp.modifiers.new('s','SUBSURF'); md.subdivision_type='SIMPLE'; md.levels=md.render_levels=2; bpy.context.view_layer.update(); mu=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp); mu.name='colonne_usee'; tmp=bpy.data.objects.new('tmp',mu); P=lire(tmp); N=normales(tmp); c_=(P.min(0)+P.max(0))/2; R_=np.hypot(P[:,0]-c_[0],P[:,1]-c_[1]); aP=np.arctan2(P[:,1]-c_[1],P[:,0]-c_[0]); q=P+9.
ar_=np.clip((R_-.30)/.05,0,1); P=P-N*(.006*b3(q,2.2)+.005*(1-abs(2*b3(q+4,6.)-1))+.004*b3(q+8,15.)+ar_*.034*np.clip((b3(q+12,4.2)-.66)/.16,0,1))[:,None]; P=P-np.array((c_[0],c_[1],0)); ecrire(tmp,P); bpy.data.objects.remove(tmp); mu.materials.clear(); mu.materials.append(bpy.data.materials['T_pierre'])
zc=G[0].location.z
for o in list(S.objects):      # les originales (position dans le maillage) restent cachees, les usees prennent leur place
    if o.name.startswith('T_colonne'): bpy.data.objects.remove(o)
for o in G: o.hide_render=True; o.hide_viewport=True
for k,x in enumerate(sorted(XC)):
    for j,yc in enumerate((YG,YD)): o=bpy.data.objects.new(f'T_col_{k}_{j}',mu); S.collection.objects.link(o); o.location=(x,yc,zc); o.rotation_euler.z=(k*2+j)*2.4
print('TEMPLE objets',sum(o.name.startswith('T_') for o in S.objects)); sauve('scene')
