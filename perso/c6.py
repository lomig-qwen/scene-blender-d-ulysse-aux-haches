"""Haches simples croisees par paires, liees par une corde : 6 paires = 12 haches. scene.blend -> scene.blend"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
AY,AZ=-.10,1.59; NP=12; XS=[1.55+.92*i for i in range(NP)]; ZX=1.366; TH=math.radians(17.); DX=-.0247
for o in list(S.objects):
    k=o.name.split('.')[0]
    if k in('oeil','croix') or (k=='b' and o.type=='MESH' and any(m.name=='argile' for m in o.data.materials if m)): bpy.data.objects.remove(o)
f=lambda u,x:np.exp(-(u/x)**2)
def tube(T,C,r,brins=0,pas=.016,m=18,effile=0,boucl=False):
    """corde torsadee le long de C"""
    C=np.asarray(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=max(8,int(s[-1]/.0013)); u=np.linspace(0,s[-1],n); C=np.stack([np.interp(u,s,C[:,i]) for i in range(3)],-1); t=np.gradient(C,axis=0); t[[0,-1]]=(C[1]-C[0]+C[-1]-C[-2]) if boucl else t[[0,-1]]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-12
    N=np.zeros((n,3)); v=np.array((1.,.13,.21)); v-=t[0]*(v@t[0]); N[0]=v/np.linalg.norm(v)
    for i in range(1,n): v=N[i-1]-t[i]*(N[i-1]@t[i]); N[i]=v/np.linalg.norm(v)
    B=np.cross(t,N)
    if boucl:   # referme la torsion sans raccord visible
        al=math.atan2(N[0]@B[-1],N[0]@N[-1])*u/s[-1]; N,B=N*np.cos(al)[:,None]+B*np.sin(al)[:,None],B*np.cos(al)[:,None]-N*np.sin(al)[:,None]; pas=s[-1]/round(s[-1]/pas)
    a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=r*(1 if not brins else .74+.31*np.sqrt(abs(np.cos((a*brins-u[:,None]/pas*2*np.pi)/2))))*np.ones((n,m))*(1+(.022*np.cos(a*21+u[:,None]/pas*2*np.pi*2) if m>30 else 0))
    if effile: R=R*np.clip(np.minimum(u,s[-1]-u)/effile+.15,0,1)[:,None]**.5
    T.add(C[:,None]+(N[:,None]*np.cos(a)[...,None]+B[:,None]*np.sin(a)[...,None])*R[...,None],True,not boucl)
RA=.0258
def vn(rng,a,b,na,nb):
    """bruit lisse ; a dans [0,1) periodique, b dans [0,1]"""
    G=rng.random((nb+2,na)); x=np.mod(a,1)*na; y=np.clip(b,0,1)*nb; i=np.floor(x).astype(int)%na; j=np.floor(y).astype(int); u=x-np.floor(x); v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v); i2=(i+1)%na; return (G[j,i]*(1-u)+G[j,i2]*u)*(1-v)+(G[j+1,i]*(1-u)+G[j+1,i2]*u)*v
def cr(P,n):
    """courbe de Catmull-Rom reechantillonnee a pas egal"""
    P=np.asarray(P,float); Q=np.vstack((2*P[0]-P[1],P,2*P[-1]-P[-2])); O=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,40,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; O.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return pas_egal(np.vstack(O+[P[-1:]]),n)
def pas_egal(C,n): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,C[:,k]) for k in range(C.shape[1])],-1)
def dist(X,C):
    s_=X.shape[:-1]; X=X.reshape(-1,2); return np.concatenate([np.sqrt(((X[i:i+4000,None]-C[None])**2).sum(-1).min(1)) for i in range(0,len(X),4000)]).reshape(s_)
def plaque(T,rng,haut,bas,bord,ep,nu,nv,z0,mors=.022,tranchant=True,grav=None,arr=.0022):
    """fer plat : haut/bas de la douille vers l'exterieur, bord de bas en haut"""
    H=pas_egal(haut,nu); B=pas_egal(bas,nu); R=pas_egal(bord,nv); L=np.linspace(B[0],H[0],nv); u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]; v=v+0
    P=(1-v)*B[:,None]+v*H[:,None]+(1-u)*L[None]+u*R[None]-((1-u)*(1-v)*B[0]+u*(1-v)*B[-1]+(1-u)*v*H[0]+u*v*H[-1]); dh=np.minimum(dist(P,pas_egal(H,500)),dist(P,pas_egal(B,500))); dr=dist(P,pas_egal(R,500)); E=ep(abs(P[...,0]))
    gu=np.random.default_rng(int(abs(P[-1,0,0])*1e5)+int(rng.bit_generator.state['state']['state']%9973)); vv=np.linspace(0,1,nv); br=np.zeros(nv)      # usure : entailles du tranchant, rayures, coups
    if tranchant:
        for _ in range(7): br=np.maximum(br,gu.uniform(.0025,.0085)*np.clip(1-abs(vv-gu.uniform(.06,.94))/gu.uniform(.010,.030),0,1)**.8)
        P=P.copy(); P[...,0]-=np.sign(P[...,0])*ss((.034-dr)/.034)*br[None]
    rays=[]
    for k in (0,1):
        w=np.zeros(P.shape[:-1])
        for _ in range(11):
            c0=P[gu.integers(20,nu-5),gu.integers(8,nv-8)]; an=gu.uniform(0,np.pi); lo=gu.uniform(.010,.045); t_=(P[...,0]-c0[0])*np.cos(an)+(P[...,1]-c0[1])*np.sin(an); n_=-(P[...,0]-c0[0])*np.sin(an)+(P[...,1]-c0[1])*np.cos(an); w=np.maximum(w,gu.uniform(.0005,.0013)*np.clip(1-abs(n_)/.0011,0,1)*np.clip((lo-abs(t_))/.006,0,1))
        for _ in range(4): c0=P[gu.integers(20,nu-5),gu.integers(8,nv-8)]; w=np.maximum(w,.0016*np.exp(-(np.hypot(P[...,0]-c0[0],P[...,1]-c0[1])/gu.uniform(.004,.009))**2))
        rays.append(w)
    if tranchant: E=E*(.06+.94*np.clip(dr/mors,0,1)**.85); E-=.0009*np.clip(1.5-abs(dr-mors-.001)/.0010,0,1)*(dh>.003)
    else: E-=arr*(1-np.sqrt(np.clip(1-(1-np.clip(dr/arr,0,1))**2,0,1)))
    E-=np.minimum(arr,E*.8)*(1-np.sqrt(np.clip(1-(1-np.clip(dh/arr,0,1))**2,0,1))); g=np.clip(np.minimum(dh,dr)/.004,0,1); faces=[]
    for k in(0,1):
        a,b=P[...,0]*4+.5,P[...,1]*4+.5; e=E-g*(.00045*ss((vn(rng,a,b,22,22)-.66)/.10)+.00035*ss((vn(rng,a,b,70,70)-.74)/.12)+.0010*(vn(rng,a,b,16,16)-.5)+.00016*vn(rng,a,b,170,170)+.00010*vn(rng,a,b,330,330))
        e-=np.minimum(rays[k],E*.45)*g
        if grav is not None: e-=grav(P)*g
        faces.append(np.maximum(e,.0004))
    q=np.zeros((nu,nv)); jag=vn(rng,np.linspace(0,.99,nv),np.full(nv,.5),46,1); q=ss((.010-dr)/.010)*(.0022*np.clip(jag-.62,0,1)/.38)[None]*tranchant; P=P.copy(); P[...,0]-=np.sign(P[...,0])*q
    X=np.concatenate([np.stack((faces[0],P[...,0],P[...,1]+z0),-1),np.stack((-faces[1],P[...,0],P[...,1]+z0),-1)[:,::-1]],1); T.add(X,True)
    for k in(0,-1): T.add(np.stack((X[k,:nv],X[k,nv:][::-1])))
def entrelacs(c,rx,ry,rot,queues=True):
    t=np.linspace(0,2*np.pi,900); L=[np.c_[np.cos(t),np.sin(t)],.86*np.c_[np.cos(t),np.sin(t)]]
    for w in(-.045,.045): r=.50+.27*np.cos(5*t)+w; L.append(np.c_[r*np.cos(3*t),r*np.sin(3*t)])
    if queues:
        for sg in(1,-1): q=np.linspace(0,1,300); r=.30*(1-q*.85); L.append(sg*np.c_[1.12+.05*q+r*np.cos(q*9-2.6),.42+r*np.sin(q*9-2.6)])
    M=np.vstack(L)*(rx,ry); C_=np.c_[M[:,0]*math.cos(rot)-M[:,1]*math.sin(rot),M[:,0]*math.sin(rot)+M[:,1]*math.cos(rot)]+c; R_=1.6*max(rx,ry)
    def g(P):
        o=np.zeros(P.shape[:-1]); k=np.hypot(P[...,0]-c[0],P[...,1]-c[1])<R_; o[k]=.0014*np.clip(1.5-dist(P[k],C_)/.00080,0,1); return o
    return g
def manchon(T,rng,z0,z1,rx,ry,levre=.0018,m=220,ex=2.5,ri=.80):
    """douille : tole epaisse martelee autour du manche"""
    n=170; z=np.linspace(z0,z1,n); d=np.minimum(z-z0,z1-z); a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; k=(abs(np.cos(a))**ex+abs(np.sin(a))**ex)**(-1/ex); g=z[:,None]
    off=-.0022*(1-np.sqrt(np.clip(1-(1-np.clip(d/.0022,0,1))**2,0,1)))+levre*ss((.007-(z-z0))/.002)+levre*.6*ss((.005-(z1-z))/.002); b=(g-z0)/(z1-z0); A=a/(2*np.pi); nz=-.0005*ss((vn(rng,A,b,18,10)-.66)/.1)-.0009*vn(rng,A,b,14,8)-.0003*ss((vn(rng,A,b,60,32)-.72)/.1)-.00015*vn(rng,A,b,130,70); q=off[:,None]+nz*np.clip(d/.003,0,1)[:,None]
    X=np.stack(((rx*k+q)*np.cos(a),(ry*k+q)*np.sin(a),np.repeat(g,m,1)),-1); r0,r1=X[:1].copy(),X[-1:].copy(); r0[...,:2]*=ri; r1[...,:2]*=ri; T.add(np.concatenate((r0,X,r1)),True)
def rivet(T,c,ax,r):
    p=np.linspace(0,np.pi/2,14)[:,None]; a=np.linspace(0,2*np.pi,36,endpoint=False)[None]; h=np.cos(p)*r*.62; rr=np.sin(p)*r; ax=np.asarray(ax,float); e=np.array((0,0,1.)); f_=np.cross(ax,e); X=np.asarray(c)+ax*h[...,None]+(f_*np.cos(a)[...,None]+e*np.sin(a)[...,None])*rr[...,None]; T.add(np.concatenate((X,X[-1:]-ax*.006)),True,True)
def hache(rng,L0,zt,grande):
    """manche rond en bois fendu de -L0 au fer (axe zt), embout de fer au pied"""
    T=Tas(); k=1. if grande else .92; r=RA*k; L1=zt+.044*k+.012; m,n=230,1500; A=np.arange(m)[None]/m; a=A*2*np.pi; z=np.linspace(-L0,L1,n)[:,None]; b=(z+L0)/(L1+L0); w=A+.012*np.sin(z*7+rng.uniform(0,6))+.006*np.sin(z*23)
    fente=lambda na,nb,p,s_:np.clip((1-abs(2*vn(rng,w,b,na,nb)-1)-s_)/(1-s_),0,1)**p
    R=r+.0011*(vn(rng,w,b,7,9)-.5)-.0019*fente(15,16,2.2,.72)-.0011*fente(34,34,1.6,.60)-.0006*fente(78,60,1.2,.4)-.0013*ss((vn(rng,w,b,24,38)-.66)/.05)
    dm=L1-z; R=R-.004*(1-np.sqrt(np.clip(1-(1-np.clip(dm/.004,0,1))**2,0,1))); cou=.0035*np.sin(z*2.1+rng.uniform(0,6))*ss(abs(z)/.3)*ss((zt-z)/.25+.0); T.add(np.stack((R*np.cos(a),R*np.sin(a)+cou,np.repeat(z,m,1)),-1),True,True)
    manchon(T,rng,zt-.044*k,zt+.044*k,.0318*k,.0338*k)
    for sx in(1,-1):
        for dz in(.019,-.019): rivet(T,(sx*.0312*k,0,zt+dz*k),(sx,0,0),.0076*k)
    if grande:
        haut=cr([(.012,.036),(.0377,.0335),(.085,.0275),(.125,.0215),(.165,.0235),(.2105,.0400)],700); bord=cr([(.164,-.150),(.187,-.112),(.203,-.0765),(.214,-.042),(.2193,-.0050),(.2105,.0400)],700); bas=np.vstack((cr([(.012,-.036),(.0377,-.0385),(.074,-.0450),(.096,-.0590),(.1055,-.0775),(.1027,-.0940)],400)[:-1],cr([(.1027,-.0940),(.131,-.1105),(.150,-.1290),(.164,-.150)],300)))
        plaque(T,rng,haut,bas,bord,lambda y:.0052+.0052*np.clip((.13-y)/.10,0,1)+.0150*np.exp(-np.clip(y-.030,0,9)/.0075),330,360,zt,.030,True,entrelacs((.134,-.030),.034,.027,-.45))
        f2=lambda q:[(-y_,z_) for y_,z_ in q]; plaque(T,rng,cr(f2([(.012,.036),(.040,.0355),(.075,.0390),(.116,.0460)]),300),cr(f2([(.012,-.036),(.040,-.0365),(.075,-.0390),(.112,-.0440)]),300),cr(f2([(.112,-.0440),(.1155,0),(.116,.0460)]),300),lambda y:.0135+.0080*np.exp(-np.clip(y-.030,0,9)/.0060),190,170,zt,0,False,entrelacs((-.082,.004),.017,.014,.3,False),.0030)
    else:
        haut=cr([(.010,.030),(.036,.0270),(.062,.0290),(.108,.0430)],300); bas=cr([(.010,-.030),(.036,-.0290),(.062,-.0330),(.100,-.0480)],300); plaque(T,rng,haut,bas,cr([(.100,-.0480),(.1085,0),(.108,.0430)],300),lambda y:.0066+.0135*np.exp(-np.clip(y-.028,0,9)/.0065),190,190,zt,.016,True)
        f2=lambda q:[(-y_,z_) for y_,z_ in q]; plaque(T,rng,cr(f2([(.010,.030),(.034,.0290),(.066,.0370),(.112,.0560)]),300),cr(f2([(.010,-.030),(.034,-.0250),(.066,-.0210),(.112,-.0190)]),300),cr(f2([(.112,-.0190),(.117,.020),(.112,.0560)]),300),lambda y:.0070+.0135*np.exp(-np.clip(y-.028,0,9)/.0065),170,150,zt,.012,True)
    zs=-L0+.058+.082; manchon(T,rng,-L0-.004,zs,.0290*k,.0290*k,.0014,ex=2.0)
    for sx in(1,-1): rivet(T,(sx*.0285*k,0,zs-.032),(sx,0,0),.0066)
    return np.concatenate(T.P),T.F
def pose(P,sg,th):
    y,z=sg*P[:,1],P[:,2]; c,s=math.cos(th),math.sin(th); return np.c_[P[:,0]+sg*DX,y*c+sg*z*s,-sg*y*s+z*c]
def caillou(T,rng,c,r):
    n,m=22,30; p=np.linspace(.03,3.11,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; D_=np.stack((np.sin(p)*np.cos(a),np.sin(p)*np.sin(a),np.cos(p)*np.ones_like(a)),-1); k=np.ones((n,m))
    for _ in range(9): v=rng.normal(size=3); v/=np.linalg.norm(v); k=np.minimum(k,rng.uniform(.70,.93)/np.maximum(D_@v,.05))
    k=lisse2(k,1); T.add(np.asarray(c)+D_*k[...,None]*r*np.array((rng.uniform(.8,1.25),rng.uniform(.8,1.25),rng.uniform(.6,.85))),True,True)

def cordage(T,rng):
    """turban de corde : chaque tour est tendu autour des manches et des tours deja poses"""
    rc=.0066; S_=[]; AX=[(np.array((sg*DX,0,0)),np.array((0,sg*math.sin(TH),math.cos(TH))),RA*(1 if sg>0 else .92)) for sg in(1,-1)]; dirs=np.linspace(0,2*np.pi,420,endpoint=False); D=np.c_[np.cos(dirs),np.sin(dirs)]
    def tour(phi,k,dec=0.):
        e=np.array((0,-math.cos(phi),math.sin(phi))); nn=np.array((0,math.sin(phi),math.cos(phi))); o=nn*k; P,R=[],[]
        for c,ax,r in AX:      # coupe du manche par le plan du tour : ellipse
            t=((o-c)@nn)/(ax@nn); p=c+ax*t; g=r+rc*.93; q=np.linspace(0,2*np.pi,160); al=1/abs(ax@nn); P.append(np.c_[p[0]+g*np.cos(q),(p-o)@e+g*al*np.sin(q)]); R.append(np.zeros(160))
        for C in S_:
            d=(C-o)@nn; m_=abs(d)<1.94*rc; P.append(np.c_[C[m_,0],(C[m_]-o)@e]); R.append(np.sqrt((1.94*rc)**2-d[m_]**2))
        P=np.vstack(P); R=np.concatenate(R); i=np.argmax(P@D.T+R[:,None],0); Q=P[i]+R[i][:,None]*D; Q=pas_egal(np.vstack((Q,Q[:1])),500)[:-1]; ker=np.hanning(19); ker/=ker.sum(); Q=np.stack([np.convolve(np.r_[Q[-9:,j],Q[:,j],Q[:9,j]],ker,'valid') for j in(0,1)],-1)
        C=o+Q[:,:1]*np.array((1.,0,0))+Q[:,1:]*e; th=np.linspace(0,2*np.pi,len(C),endpoint=False); C=C+nn*(.0012*np.sin(th*2+rng.uniform(0,6))+.0009*np.sin(th*3+rng.uniform(0,6)))[:,None]; S_.append(C); C=np.vstack((C,C[:1])); tube(T,C,rc,3,pas=.026,m=54,boucl=True)
        for _ in range(46):    # fibres echappees
            j=rng.integers(len(C)-1); v=rng.normal(size=3); t_=C[j+1]-C[j]; t_/=np.linalg.norm(t_)+1e-9; v-=t_*(v@t_); v/=np.linalg.norm(v); l=rng.uniform(.004,.011); q=np.linspace(0,1,7)[:,None]; tube(T,C[j]+v*(rc*.85+l*q*.75)+t_*l*q**1.7*rng.choice((-1,1)),.00024,0,m=4)
    j=lambda a:rng.uniform(-a,a); d2=math.radians
    for k in np.arange(6)*.0136-.034: tour(d2(-8+j(5)),k)              # fond du turban
    for k in(.030,.0435): tour(d2(-27+j(3)),k)                        # boucles hautes, a droite
    for k in(-.034,-.0475): tour(d2(-27+j(3)),k)                      # brins bas, a gauche
    for k in np.arange(6)*.0136-.036: tour(d2(20+j(3)),k+j(.0006))    # bande serree devant
    tour(d2(8+j(3)),.006+j(.004))
def paire(i,x):
    rng=np.random.default_rng(140+i); T=Tas(); zt=.292
    for sg in(1,-1):
        P,F=hache(rng,ZX/math.cos(TH)+.058,zt,sg>0); b=T.n; T.P.append(pose(P,sg,TH)); T.F+=[[q+b for q in g] for g in F]; T.n+=len(P)
        yb=-sg*ZX*math.tan(TH); n,m=50,90; q=np.linspace(0,1,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=(.105+.014*np.sin(a*3+i)+.008*np.sin(a*7+2*i))*q; h=.017*(1-q**1.7)+.0030*np.sin(a*5+q*9+i)*np.sin(q*np.pi)+.0018*np.sin(a*11-q*17)*np.sin(q*np.pi)-.004
        T.add(np.stack((sg*DX+R*np.cos(a),yb+R*np.sin(a),h-ZX),-1),True)
        for k in range(7): u=2*np.pi*(k+rng.uniform(-.35,.35))/7; g=rng.uniform(.007,.015); T_=.066+rng.uniform(-.010,.030); caillou(T,rng,(sg*DX+T_*math.cos(u),yb+T_*math.sin(u),-ZX+.006),g)
    cordage(T,rng); return T,np.concatenate(T.P)
MOD=[]
TEST=__import__('os').environ.get('TEST')
for i,x in enumerate(XS[:1] if TEST else XS):     # 3 paires modelees, reprises deux fois
    nom='croix' if i==0 else f'croix.{i:03d}'
    if i<3: T,P=paire(i,x); o=T.fin(nom); q=abs(P[:,2]-(AZ-ZX))<.4; MOD.append((o.data,np.hypot(P[q,1],P[q,2]-(AZ-ZX)).min(),len(P),P[:,2].max()+ZX))
    else: o=bpy.data.objects.new(nom,MOD[i%3][0]); S.collection.objects.link(o)
    o.location=(x,AY,ZX); M_=MOD[i%3]; print('PAIRE',i,round(x,2),'libre mm',round(M_[1]*1000,1),'sommets',M_[2],'haut',round(M_[3],2))
sauve('test' if TEST else 'scene')
