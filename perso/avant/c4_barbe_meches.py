exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
from mathutils import Matrix as M
O=bpy.data.objects; te=O['tete']; rng=np.random.default_rng(11); DY=.045; piv=np.array((-.004,.022,1.60)); TT=piv+np.array((.004,DY-.030,.004)); RT=np.array(M.Rotation(math.radians(4),3,'X')@M.Rotation(math.radians(84),3,'Z'))
monde=lambda P:(np.asarray(P)-piv)@RT.T+TT; local=lambda P:(np.asarray(P)-TT)@RT+piv
arb=lambda P,F:BVHTree.FromPolygons(np.asarray(P).tolist(),F)
F0=[p.vertices[:] for p in te.data.polygons]; L0=local(lire(te)); bv=arb(L0,F0); H=np.array((-.006,.022,1.752)); print('TETE locale',L0.min(0).round(3),L0.max(0).round(3))
dirc=lambda az,ps:np.stack((np.sin(ps)*np.sin(az),-np.sin(ps)*np.cos(az),np.cos(ps)),-1)     # az 0 = visage, + = sa gauche (x>0) ; ps = angle depuis le sommet
na,np_=240,150; AZ=np.linspace(-np.pi,np.pi,na,endpoint=False); PS=np.linspace(.0,math.radians(150),np_); Rh=np.zeros((np_,na))
for i,p in enumerate(PS):
    for j,a in enumerate(AZ): d=V(dirc(a,p)); h=bv.ray_cast(V(H)+d*.30,-d); Rh[i,j]=.30-h[3] if h[0] else np.nan
Rh=np.where(np.isnan(Rh),.10,Rh); Rh[0]=Rh[0].mean(); Rh=np.clip(Rh,.07,.185)
def ech(G,az,ps): x=((np.asarray(az)+np.pi)%(2*np.pi))/(2*np.pi)*na; y=np.clip(np.asarray(ps)/PS[-1]*(np_-1),0,np_-1.001); i,j=y.astype(int),x.astype(int)%na; f,g=y-i,x-np.floor(x); k=(j+1)%na; return (G[i,j]*(1-g)+G[i,k]*g)*(1-f)+(G[i+1,j]*(1-g)+G[i+1,k]*g)*f
Rf=lisse2(morpho(morpho(Rh,np.maximum,4),np.minimum,4),14)            # enveloppe de la chevelure
dgA=np.degrees(AZ); adg=abs(dgA)
# limite basse de la chevelure (angle depuis le sommet) selon l'azimut
lim=lambda a:np.radians(np.interp(abs((np.degrees(a)+180)%360-180),(0,12,22,30,37,46,60,76,90,104,125,180),(66,67,72,80,95,108,115,119,122,127,131,133)))
LB=lim(AZ); base=Rf-.0135
sk0=np.median([.3-bv.ray_cast(V(H)+V(dirc(np.array(a),np.array(1.37)))*.3,-V(dirc(np.array(a),np.array(1.37))))[3] for a in np.radians((-12,-8,-4,0,4,8,12))]); mod=lambda a:1/np.sqrt((np.sin(a)/.0715)**2+(np.maximum(np.cos(a),0)/sk0)**2+(np.minimum(np.cos(a),0)/.095)**2); print('FRONT',round(float(sk0),4))
kf=ss((PS[:,None]-np.radians(26))/np.radians(26))*ss((np.radians(66)-abs(AZ[None]))/np.radians(22)); ell=lambda a,p:1/np.sqrt((np.sin(p)/mod(a))**2+(np.cos(p)/.0925)**2); base=base*(1-kf)+(ell(AZ[None],PS[:,None])+.0050)*kf; P2=PS[:,None]; w=1-ss((P2-LB[None]+.10)/.12); 
print('RAYONS',[(int(math.degrees(PS[i])),(Rf[i,::30]*1000).astype(int).tolist()) for i in range(0,np_,15)])
# retire les filaments : tout ce qui depasse du crane sous la chevelure
az0=np.arctan2(L0[:,0]-H[0],-(L0[:,1]-H[1])); rh=np.hypot(L0[:,0]-H[0],L0[:,1]-H[1]); q=L0-H; r0=np.linalg.norm(q,axis=1); ps0=np.arccos(np.clip(q[:,2]/r0,-1,1)); rb0=ech(base,az0,np.minimum(ps0,PS[-1])); a_=abs(np.degrees(az0)); lb=lim(az0)
kill=(ps0<lb-.01)&(r0>rb0-.007); kill|=(a_>97)&(r0>np.interp(ps0,np.radians((80,100,120,140)),(.080,.072,.082,.110)))&(L0[:,2]>1.55)&(L0[:,2]<1.80); kill|=(a_>42)&(a_<112)&(ps0<lb+.55)&(abs(L0[:,0]+.006)>np.interp(L0[:,2],(1.64,1.68,1.74,1.80),(.071,.072,.0705,.069)))
kill|=(L0[:,2]<1.66)&(a_>70)&(np.hypot(L0[:,0]+.004,L0[:,1]-.03)>.066)&(L0[:,1]>.02); kill&=~((ps0>lb-.10)&(a_>70)&(a_<104)&(L0[:,2]>1.672)&(L0[:,2]<1.738)&(abs(L0[:,0]+.006)<.094)&(L0[:,1]<.050)); kill|=(a_<45)&(ps0<lb+.12)&(ps0>lb-.02)&(r0>np.quantile(r0[(a_<45)&(ps0<lb+.12)&(ps0>lb)],.35)+.006)
kill|=(a_<118)&(L0[:,2]>1.7745); kill|=(a_>23)&(a_<112)&(L0[:,2]>np.interp(a_,(23,45,55,60),(1.750,1.742,1.735,1.712)))&(rh>mod(az0)+np.interp(a_,(23,40),(.0005,.0020))); print('FILAMENTS',int(kill.sum())); supprime(te,kill)
def ilots(o,mini):
    e=aretes(o); n=len(o.data.vertices); l=np.arange(n)
    while 1:
        x=np.minimum(l[e[:,0]],l[e[:,1]]); l2=l.copy(); np.minimum.at(l2,e[:,0],x); np.minimum.at(l2,e[:,1],x); l2=l2[l2]; l2=l2[l2]
        if (l2==l).all(): break
        l=l2
    c=np.bincount(l,minlength=n)[l]; supprime(o,c<mini); print('RESTE',len(o.data.vertices))
ilots(te,9000)
bm=bmesh.new(); bm.from_mesh(te.data); zone=lambda q:(lambda a:(10<a<60) and q.z>1.725)(abs(math.degrees(math.atan2(q.x-H[0],-(q.y-H[1])))))
MI=M(RT.T.tolist()); loc=lambda c:MI@(c-V(TT))+V(piv)
be=[e for e in bm.edges if e.is_boundary and all(zone(loc(v.co)) for v in e.verts)]; av=len(bm.faces); f_=bmesh.ops.holes_fill(bm,edges=be,sides=160)['faces']; bmesh.ops.triangulate(bm,faces=f_); print('TROUS tempes combles',len(f_)); bm.to_mesh(te.data); bm.free(); te.data.polygons.foreach_set('use_smooth',[True]*len(te.data.polygons))
P=lire(te); L=local(P); a__=abs(np.degrees(np.arctan2(L[:,0]-H[0],-(L[:,1]-H[1])))); ecrire(te,lap(P,aretes(te),ss((a__-9)/5)*ss((58-a__)/8)*ss((L[:,2]-np.interp(a__,(15,30,45),(1.750,1.742,1.736)))/.006),160))
# pointes parasites du front, paupieres gauches trop saillantes (27)
L=local(lire(te)); e_=aretes(te)
for c in ((.1297,.0449,1.7685),(.1287,.0503,1.7622)): c=local(np.array(c)[None])[0]; L=lap(L,e_,ss((.0075-np.linalg.norm(L-c,axis=1))/.003),120)
c=local(np.array((.1272,.0480,1.733))[None])[0]; dl=np.linalg.norm((L-c)*np.array((.75,.6,1)),axis=1); w=ss((.017-dl)/.006)*(L[:,1]<c[1]+.03); S_=lap(L,e_,w,60); pr=np.maximum(S_[:,1]-L[:,1],0); print('PAUPIERES saillie max',pr.max().round(4),int((pr>.0008).sum())); L[:,1]+=.75*np.maximum(pr-.0003,0); L=lap(L,e_,w*ss((pr-.0003)/.0006),4); ecrire(te,monde(L))
# champ de coiffure : raie au milieu, retombe sur les cotes puis vers la nuque
def chemin(a0,p0,p1,n):
    u=np.linspace(0,1,n); p=p0+(p1-p0)*u; s=np.sign(a0) if a0 else 1.; A0=abs(a0); c=np.radians(78); az=np.where(A0<c,A0+(c-A0)*ss((p-.02)/1.15)*.55,A0+.10*np.sin(A0*2)*ss(p/1.5)); return s*az,p
def flou(x,k): return np.sin(x*k+1.3)+.6*np.sin(x*k*2.3+.4)
T=Tas(); zb=lambda az:1.7805-.010*np.cos(az)*0-.006*(1-np.cos(az))/2
c0_,c1_=np.array((-.055,-.100,1.60)),np.array((.471,-.131,2.211)); dc=c1_-c0_
def corde(P):
    k=np.clip((P-c0_)@dc/(dc@dc),0,1); c=c0_+k[...,None]*dc; dist=np.hypot((P-c)[...,0],(P-c)[...,2]); y=c[...,1]+.0065; e=np.maximum(y-P[...,1],0)*(dist<.035)*(P[...,1]<y+.004)*G_(-(np.maximum(dist-.007,0)/.012)**2); P=P.copy(); P[...,1]+=e; return P
def meche(a0,p0,p1,lg,ep,couche,amp=1.,n=44,m=22,poin=.0):
    az,p=chemin(a0,p0,p1,n); u=np.linspace(0,1,n); s=(p-p0)*.115; ph=flou(a0,3.1)*1.3+rng.normal(0,.35); on=np.sin(s/.0088+ph)*(.0030+.0040*u)*amp+np.sin(s/.0052+ph*2)*.0010; az=az+on/(.105*np.maximum(np.sin(p),.35)); p=p+.25*on/.105*np.cos(s/.01+ph)
    r=ech(base,az,p); D_=dirc(az,p); z=H[2]+r*D_[:,2]; serre=1-.80*G_(-((z-zb(az))/.0085)**2)*(abs(np.degrees(az))>32); hors=(couche+.0035*np.sin(s/.0088+ph+1.4)*u)*serre+.010*poin*u**4+.0015
    C=H+D_*(r+hors)[:,None]; f=np.minimum(1,(u/.10))**.6*np.clip((1-u)/.55,0,1)**.62; f=np.maximum(f,.03); k=rng.integers(3,5); fa=rng.uniform(0,6); prof=lambda a:1+.13*np.cos(a*2*k+fa)*(np.sin(a)>-.2)+.05*np.cos(a*13+fa)
    C=local(corde(monde(C))); balaye(T,C,lg*f,ep*f*(.55+.45*serre),prof,m,ref=D_)
nb=0
for sx in(-1,1):
    for k in range(75):
        couche=rng.choice((.001,.0045,.008)); p0=.06+.92*rng.random(); pf=min(p0+rng.uniform(.45,.75),1.32); a1=math.radians(rng.uniform(28,62)); u=np.linspace(0,1,34); p=p0+(pf-p0)*u**1.15; az=sx*(math.radians(1.5)+a1*(1-(1-u)**1.7)*np.minimum(1,.35/np.maximum(np.sin(p0),.2)+.45)+.05*np.sin(u*7+k)*u); r_=ech(base,az,p); D_=dirc(az,p); C=H+D_*(r_+couche+.0045*np.sin(np.pi*u)+.002*np.sin(u*8+k))[:,None]; f=np.maximum(np.minimum(1,u/.12)**.6*np.clip((1-u)/.6,0,1)**.62,.03); balaye(T,local(corde(monde(C))),.0072*f*rng.uniform(.8,1.2),.0042*f,lambda q,fa=rng.uniform(0,6):1+.13*np.cos(q*7+fa),20,ref=D_); nb+=1
for couche,npt,lg,ep in((.0008,150,.0088,.0050),(.0042,150,.0078,.0046),(.0075,120,.0066,.0040)):
    for i in range(npt):
        a0=((i+rng.uniform(.1,.9))/npt*2-1)*np.pi; az1=abs(chemin(a0,.05,1.2,5)[0][-1])
        for r_ in range(3):
            pm=float(lim(np.array(az1))); d1=pm*(.52+.24*r_)+rng.uniform(-.10,.10); d0=max(.03+.10*rng.random(),d1-rng.uniform(.95,1.35)) if r_ else .03+.14*rng.random()
            if abs(math.degrees(a0))<14 and r_==0: d0=.10
            if r_==2: d1=pm+rng.uniform(-.06,.05)*(1 if az1>1.75 else .5)
            meche(a0,d0,d1,lg*rng.uniform(.8,1.2),ep*rng.uniform(.85,1.15),couche*rng.uniform(.8,1.2),1.15 if az1>1.7 else .75,poin=rng.uniform(-.2,1) if r_==2 and az1>1.75 else 0); nb+=1
for sx in(-1,1):        # tempes et devant des oreilles
    for k in range(64):
        a0=math.radians(rng.uniform(20,66)); p0=math.radians(rng.uniform(42,72)); pf=min(float(lim(np.array(a0+.18)))+rng.uniform(-.05,.09),2.15); u=np.linspace(0,1,40); p=p0+(pf-p0)*u; az=sx*(a0+.20*u+.045*np.sin(u*8+a0*6)*u); r_=ech(base,az,np.minimum(p,lim(az)-.12)); D_=dirc(az,p); C=H+D_*(r_+rng.choice((.0005,.0035,.0065))*(1-.8*G_(-((H[2]+r_*np.cos(p)-zb(az))/.0085)**2))+.0015*np.sin(u*9+k))[:,None]; f=np.maximum(np.minimum(1,u/.12)**.6*np.clip((1-u)/.6,0,1)**.62,.03); balaye(T,local(corde(monde(C))),.0068*f*rng.uniform(.8,1.2),.0040*f,lambda q,fa=rng.uniform(0,6):1+.13*np.cos(q*7+fa),20,ref=D_); nb+=1
# franges sur le front
for a0,l in((-9,20),(-14,26),(-5,11),(7,16),(12,26),(17,30),(-20,34),(24,38),(-27,40),(-11,6),(9,8),(3,3),(-3,2),(15,12),(-17,14),(20,22),(-23,26)):
    a=math.radians(a0); az=np.linspace(a,a*1.9+.05*np.sign(a),30)+.05*np.sin(np.linspace(0,5,30)); p=np.radians(np.linspace(22,60+l*.55,30)); D_=dirc(az,p); 
    r=ech(base,az,p); u=np.linspace(0,1,30); f=np.minimum(1,u/.15)**.6*np.clip((1-u)/.7,0,1)**.7; balaye(T,H+D_*(r+.0035+.0045*np.sin(u*3))[:,None],.0052*np.maximum(f,.04),.0030*np.maximum(f,.04),lambda q:1+.13*np.cos(q*7),18,ref=D_)
o=T.fin('cheveux'); ecrire(o,monde(lire(o))); print('MECHES',nb,len(o.data.vertices))
# cuir chevelu / masse sous les meches, stries dans le sens de la coiffure
n1,n2=300,720; a2=np.linspace(-np.pi,np.pi,n2,endpoint=False); lm=lim(a2); X=np.zeros((n1,n2,3)); 
for i,u in enumerate(np.linspace(0,1,n1)): p=u*(lm+.03)+.0005; r=ech(base,a2,p); e=ss((1-u)/.10); r=r-.013*(1-e)+.0011*np.sin(a2*95+4*np.sin(p*7+a2*3))*ss(p/.4)*e; X[i]=H+dirc(a2,p)*r[:,None]
T=Tas(); T.add(X,True); o=T.fin('chevelure_fond'); ecrire(o,corde(monde(lire(o))))
# front et crane sous les meches
a3=np.linspace(math.radians(-112),math.radians(112),420); X=[]; da=abs(np.degrees(a3)); pe=np.radians(np.interp(da,(0,8,16,24,37,112),(81,84,92,100,106,116))); sk=np.array([(lambda h:.3-h[3])(bv.ray_cast(V(H)+V(dirc(a,p))*.3,-V(dirc(a,p)))) for a in a3 for p in np.radians((78,80,82))]).reshape(-1,3).min(1); sk=np.minimum(sk,mod(a3)+.004); sk=np.where(da>30,np.minimum(sk,mod(a3)),sk); sk=lisse2(sk[None],80,False)[0]
for u in np.linspace(0,1,120): p=np.radians(38)+(pe+.03-np.radians(38))*u; ho=np.where(p<1.36,1/np.sqrt(np.sin(p)**2+(np.cos(p)/.0925)**2*sk**2)*np.sqrt(np.sin(1.36)**2+(np.cos(1.36)/.0925)**2*sk**2),np.where(p>1.75,1/np.sqrt(np.sin(p)**2+(np.cos(p)/.16)**2*sk**2),1.)); X.append(H+dirc(a3,p)*((sk*ho+.0012*np.where(da<16,1,0)-.0015*ss((da-13)/6)-.004*ss((p-pe)/.03)))[:,None])
X=np.array(X); Q=X-H; rq=np.linalg.norm(Q,axis=-1); Dq=Q/rq[...,None]; from mathutils.bvhtree import BVHTree as BV_; bf_=BV_.FromPolygons(local(lire(te)).tolist(),[list(q.vertices) for q in te.data.polygons])      # la piece de front epouse la peau existante
de=np.zeros(rq.shape); ha=np.zeros(rq.shape,bool)
for i in range(0,120):
    for j in range(0,420,2):
        h=bf_.ray_cast(V(H)+V(Dq[i,j])*.3,-V(Dq[i,j]))
        if h[0]:
            q=.3-h[3]-rq[i,j]
            if abs(q)<.009: de[i,j]=q; ha[i,j]=True
ha[:,1::2]=ha[:,::2]; de[:,1::2]=de[:,::2]; F=np.where(ha,de,0.)
for _ in range(900):
    G=np.pad(F,1,mode='edge'); G=(G[:-2,1:-1]+G[2:,1:-1]+G[1:-1,:-2]+G[1:-1,2:])/4; F=np.where(ha,de,G); F[0]=0
F=lisse2(F,3,False)-.0006*ha; print('FRONT raccord',int(ha.sum()),F.min().round(4),F.max().round(4)); X=X+Dq*F[...,None]
T=Tas(); T.add(X); X=[]
for p in np.linspace(.01,3.1,50): X.append(H+dirc(a2[::6],p+0*a2[::6])*np.array((.064,.080,.090)))
T.add(np.array(X),True); o=T.fin('crane'); ecrire(o,monde(lire(o)))
# bandeau noue
T=Tas(); a=np.linspace(-np.pi,np.pi,400,endpoint=False); pz=np.zeros(400); rr=np.zeros(400)
for i,x in enumerate(a):
    z=zb(np.array(x)); p=1.3
    for _ in range(12): r_=float(ech(base,x,p)); p=math.acos(np.clip((z-H[2])/r_,-1,1))
    d=V(dirc(np.array(x),np.array(p))); h=bv.ray_cast(V(H)+d*.3,-d); pz[i]=p; rr[i]=r_+.0062 if abs(math.degrees(x))>42 else min(.3-h[3],float(mod(x))+.006)+.0018
K=np.ones(41)/41; rr=np.convolve(np.r_[rr[-20:],rr,rr[:20]],K,'valid'); C=H+dirc(a,pz)*rr[:,None]; C[:,2]=zb(a); N=dirc(a,pz); N[:,2]=0; N/=np.linalg.norm(N,axis=1)[:,None]; w=np.linspace(-1,1,17); rel=.0016*(1-w**8)+.0008*(abs(abs(w)-.72)<.12); X=np.stack([C+N*(rel[k]-0)+np.array((0,0,1.))*w[k]*.0062 for k in range(17)]); Y=np.stack([C-N*.0035+np.array((0,0,1.))*w[k]*.0060 for k in range(17)]); T.add(np.concatenate([X,Y[::-1],X[:1]]),True)
kn=C[0]; nn=N[0]; t=np.linspace(0,2*np.pi,40); balaye(T,kn+nn*.004+np.c_[.0085*np.cos(t),0*t,.0075*np.sin(t)]+np.outer(np.sin(2*t)*.0025,nn),.0040,.0032,lambda q:1+.08*np.cos(q*6),14,ref=nn)
for sx,l in((-1,.085),(1,.070)):
    u=np.linspace(0,1,40); z=kn[2]-.004-l*u; x=kn[0]+sx*(.004+.016*u+.004*np.sin(u*6)); rmax=[]
    for zz_,xx_ in zip(z,x): pp=np.array((xx_,H[1]+.12,zz_))-H; a_=math.atan2(pp[0],-pp[1]); 
    yy=np.array([max(H[1]+float(ech(Rf,math.atan2(xx_-H[0],-.12),math.acos(np.clip((zz_-H[2])/.13,-1,1))))*.93*math.sin(math.acos(np.clip((zz_-H[2])/.13,-1,1))),0) for zz_,xx_ in zip(z,x)]); yy=np.convolve(np.pad(yy,6,mode='edge'),np.ones(13)/13,'valid')+.016+.002*np.sin(u*7); yy[0]=kn[1]+.004
    Cq=np.c_[x,yy,z]; nq=np.array((0,1.,.15)); B=np.array((1.,0,0)); w=np.linspace(-1,1,13); dalle(T,Cq[:,None]+B*(w*.0070*1.)[None,:,None]*(1+.25*u)[:,None,None]+nq*(.0012*np.cos(w*5+u[:,None]*3))[...,None],np.broadcast_to(nq,(40,13,3)),.0018)
o=T.fin('bandeau'); ecrire(o,corde(monde(lire(o))))
# --- 24 : moustache et barbe en meches fines
bf=arb(local(lire(te)),[p.vertices[:] for p in te.data.polygons]); T=Tas()
def poil(p0,p1,courbe,lg,ep,h=.0010,n=16,m=12):
    p0,p1=np.array(p0),np.array(p1); u=np.linspace(0,1,n); d=p1-p0; nrm=np.array((-d[1],d[0])); q=p0+d*u[:,None]+nrm*(courbe*np.sin(np.pi*u))[:,None]; C=[]; N=[]
    for x,z in q:
        a=np.arctan2(x+.006,.09); dd=V((-math.sin(a)*.9,math.cos(a),0)).normalized(); h_=bf.ray_cast(V((x,H[1],z))-dd*.25,dd)
        if h_[0] is None: return
        if h_[0].z<1.668 and h_[0].y>-.022: return
        C.append(h_[0]); N.append(h_[1] if h_[1].dot(dd)<0 else -h_[1])
    C,N=np.array(C),np.array(N); 
    if np.linalg.norm(np.diff(C,axis=0),axis=1).max()>.012: return
    for _ in range(3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4; N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    f=np.maximum(np.minimum(1,u/.18)**.6*np.clip((1-u)/.65,0,1)**.65,.05); balaye(T,C+N*(h+.0016*np.sin(np.pi*u*.8))[:,None],lg*f,ep*f,lambda q:1+.12*np.cos(q*6),m,ref=N)
xc=-.0064; zn,zl=1.6885,1.6705
for sx in(-1,1):
    for k in range(15):
        t_=k/14; x0=xc+sx*(.0012+.0195*t_+rng.normal(0,.0006)); z0=zn-.0010-.0060*t_**1.5+rng.normal(0,.0005); L=.0165+.006*t_; an=math.radians(np.interp(t_,(0,.5,1),(62,44,52))+rng.normal(0,4)); poil((x0,z0),(x0+sx*L*math.cos(an),z0-L*math.sin(an)),-sx*.16,.0024,.0021)
    for k in range(9): t_=k/8; x0=xc+sx*(.003+.016*t_); z0=zn-.004-.004*t_; an=math.radians(50+rng.normal(0,7)); L=.014; poil((x0,z0),(x0+sx*L*math.cos(an),z0-L*math.sin(an)),-sx*.12,.0021,.0018,.0022)
nbp=0
for _ in range(520):
    x=xc+rng.uniform(-.068,.068); ax_=abs(x-xc); haut=np.interp(ax_,(0,.012,.022,.030,.045,.060,.068),(1.657,1.657,1.664,1.680,1.689,1.704,1.712)); basb=np.interp(ax_,(0,.03,.05,.068),(1.618,1.624,1.654,1.690)); 
    z=basb+(haut-basb)*rng.random()**.85; s=np.sign(x-xc) or 1; L=rng.uniform(.013,.020); an=math.radians(90-np.interp(ax_,(0,.02,.05,.068),(0,8,-10,-18))+rng.normal(0,6)); poil((x,z),(x+s*L*math.cos(an),z-L*math.sin(an)),rng.normal(0,.10),rng.uniform(.0021,.0031),rng.uniform(.0014,.0022),.0004); nbp+=1
o=T.fin('barbe'); ecrire(o,monde(lire(o))); print('BARBE',len(o.data.vertices))
# --- 20,21 : cou continu
bvt=arbre('tete'); g=O['gorge']; m_=200; t=np.linspace(0,2*np.pi,m_,endpoint=False); zs=np.linspace(1.440,1.690,170); cy=np.interp(zs,(1.44,1.52,1.60,1.69),(.063,.056,.040,.036)); cx=np.interp(zs,(1.44,1.60,1.69),(-.004,.0,.006)); G=lire(g).reshape(60,160,3); R=np.zeros((170,m_)); tr=np.full((170,m_),np.nan)
for i,z in enumerate(zs):
    for j in range(0,m_,2):
        d=V((math.cos(t[j]),math.sin(t[j]),0))
        if 1.592<z<1.655: h=bvt.ray_cast(V((cx[i],cy[i],z)),d); tr[i,j]=h[3] if h[0] and .040<h[3]<.074 else np.nan
rn=np.nanmedian(tr[(zs>1.595)&(zs<1.64)],axis=0); ok=~np.isnan(rn); print('COU rayons',np.nanmin(rn).round(3),np.nanmax(rn).round(3),int(ok.sum())); rn=np.interp(np.arange(m_),np.where(ok)[0],rn[ok],period=m_); rn=lisse2(rn[None],60)[0]+.0030; rn=np.clip(rn,.054,.072)
aT,bT=.156,.083
for i,z in enumerate(zs):
    k=np.clip((1.598-z)/.115,0,1); k=k**1.7; re=1/np.sqrt((np.cos(t)/aT)**2+(np.sin(t)/bT)**2); R[i]=rn*(1-k)+re*k-.004*ss((z-1.655)/.03)
fr=lambda a0,wd:G_(-(((t-a0+np.pi)%(2*np.pi)-np.pi)/wd)**2)
for i,z in enumerate(zs):
    u=np.clip((1.660-z)/.135,0,1); e=ss((z-1.505)/.02)*ss((1.675-z)/.02)
    R[i]+=1.35*e*(.0062*fr(-1.95+u*.42,.20)-.0030*fr(-1.42,.16)*(z>1.52)+.0045*fr(.55-u*1.6,.22)+.0028*fr(-1.2,.10)*G_(-((z-1.590)/.011)**2)); R[i]-=.0065*fr(-1.50,.17)*G_(-((z-1.508)/.010)**2)    # sterno-mastoidiens, pomme d'Adam, fourchette sternale
    R[i]+=.0045*(fr(-2.2,.5)+fr(-.85,.5))*G_(-((z-1.497)/.007)**2)
R=lisse2(R,25); T=Tas(); T.add(np.stack((cx[:,None]+R*np.cos(t),cy[:,None]+R*np.sin(t),np.repeat(zs[:,None],m_,1)),-1),True); bpy.data.objects.remove(g); T.fin('gorge')
P=lire(te); yc_,xc_=np.interp(P[:,2],zs,cy),np.interp(P[:,2],zs,cx); th_=np.arctan2(P[:,1]-yc_,P[:,0]-xc_); rt=np.hypot(P[:,1]-yc_,P[:,0]-xc_); ii=np.clip((P[:,2]-zs[0])/(zs[-1]-zs[0])*169,0,169).astype(int); jj=((th_%(2*np.pi))/(2*np.pi)*m_).astype(int)%m_; supprime(te,(P[:,2]<1.662)&(rt<R[ii,jj]+.0030)); ilots(te,4000)
td=O['torse_dessous']; supprime(td,lire(td)[:,2]>1.495)
ca=O['cape']; supprime(ca,lire(ca)[:,2]>1.500); tn=O['tenue']; P=lire(tn); supprime(tn,(np.hypot(P[:,0]-.0,P[:,1]-.05)<.112)&(P[:,2]>1.500)&(P[:,1]>.03))
sauve('s4')
