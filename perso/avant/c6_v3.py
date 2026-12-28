"""Haches simples croisees par paires, liees par une corde : 6 paires = 12 haches. scene.blend -> scene.blend"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
AY,AZ=-.10,1.59; NP=6; XS=[1.55+.92*i for i in range(NP)]; ZX=1.395; TH=math.radians(19.); DX=-.0162
for o in list(S.objects):
    k=o.name.split('.')[0]
    if k in('oeil','croix') or (k=='b' and o.type=='MESH' and any(m.name=='argile' for m in o.data.materials if m)): bpy.data.objects.remove(o)
f=lambda u,x:np.exp(-(u/x)**2)
def tube(T,C,r,brins=0,pas=.016,m=18,effile=0,boucl=False):
    """corde torsadee le long de C"""
    C=np.asarray(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=max(8,int(s[-1]/.0013)); u=np.linspace(0,s[-1],n); C=np.stack([np.interp(u,s,C[:,i]) for i in range(3)],-1); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12
    N=np.zeros((n,3)); v=np.array((1.,.13,.21)); v-=t[0]*(v@t[0]); N[0]=v/np.linalg.norm(v)
    for i in range(1,n): v=N[i-1]-t[i]*(N[i-1]@t[i]); N[i]=v/np.linalg.norm(v)
    B=np.cross(t,N)
    if boucl:   # referme la torsion sans raccord visible
        al=math.atan2(N[0]@B[-1],N[0]@N[-1])*u/s[-1]; N,B=N*np.cos(al)[:,None]+B*np.sin(al)[:,None],B*np.cos(al)[:,None]-N*np.sin(al)[:,None]; pas=s[-1]/round(s[-1]/pas)
    a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=r*(1 if not brins else .80+.24*np.sqrt(abs(np.cos((a*brins-u[:,None]/pas*2*np.pi)/2))))*np.ones((n,m))
    if effile: R=R*np.clip(np.minimum(u,s[-1]-u)/effile+.15,0,1)[:,None]**.5
    T.add(C[:,None]+(N[:,None]*np.cos(a)[...,None]+B[:,None]*np.sin(a)[...,None])*R[...,None],True,True)
def hache(rng,L0,L1):
    """bois equarri de -L0 a +L1 autour du croisement, tete a deux tranchants"""
    T=Tas(); zt=L1-.050; ph=rng.uniform(0,6)
    # section rectangulaire a aretes abattues
    c=.0032; pts=[]; 
    for (sx,sy) in((1,1),(-1,1),(-1,-1),(1,-1)):
        a0={(1,1):0,(-1,1):90,(-1,-1):180,(1,-1):270}[(sx,sy)]
        for a in np.linspace(a0+4,a0+86,6): pts.append((sx,sy,math.cos(math.radians(a)),math.sin(math.radians(a))))
    S_=np.array(pts); K=[]                      # points de coin + points de face
    for q in range(4):
        a_=S_[q*6:q*6+6]; b_=S_[((q+1)%4)*6]; K+=[tuple(v)+(0,)*4+(0.,) for v in a_]; K+=[tuple(a_[-1])+tuple(b_)+(u,) for u in np.linspace(0,1,14)[1:-1]]
    K=np.array(K); z=np.linspace(-L0,L1,900)[:,None]; hx=.0148-.0016*ss(-z/1.4)+.0004*np.sin(z*9+ph); hy=.0200-.0032*ss(-z/1.4)+.0006*np.sin(z*6+ph*2)
    def pt(o): return K[:,o]*(hx-c)+c*K[:,o+2],K[:,o+1]*(hy-c)+c*K[:,o+3]
    ax_,ay_=pt(0); bx_,by_=pt(4); u=K[:,8][None]; X_=ax_*(1-u)+bx_*u; Y_=ay_*(1-u)+by_*u; fac=(u>0)*np.sin(np.pi*np.clip(u,0,1))**.5
    face=np.repeat(np.arange(4),18)[None]; planes=.0007*np.sin(z*(17+3*face)+ph+face*2.1+1.5*np.sin(z*7+face))+.00016*np.sin(u*46+3*np.sin(z*4+face+ph)+z*6)+.0004*np.sin(z*41+face*1.3+4*u); d=-abs(planes)*fac; nrm=np.sqrt(X_**2+Y_**2); X_=X_*(1+d/nrm); Y_=Y_*(1+d/nrm)
    bout=1-.10*np.clip((z-L1+.004)/.004,0,1)**2; courb=.0030*np.sin(z*2.2+ph)*ss(abs(z)/.3); T.add(np.stack((X_*bout,Y_*bout+courb,np.repeat(z,72,1)),-1),True,True)
    # tete : faces plates, aretes nettes ; bout interieur droit, bout exterieur evase vers le bas
    yo=float(np.interp(zt,z[:,0],courb[:,0])); ns,nw=360,130; y=np.linspace(-.126,.126,ns); hh=np.interp(y,(-.126,-.06,0,.06,.126),(.0385,.0350,.0340,.0335,.0320)); hb=np.interp(y,(-.126,-.08,-.03,.03,.075,.105,.126),(.0370,.0335,.0315,.0315,.0345,.0405,.0475)); ep=np.interp(y,(-.126,-.110,-.055,-.030,.030,.055,.105,.126),(.0042,.0062,.0120,.0158,.0158,.0120,.0062,.0016))
    li=lambda q,k:np.convolve(np.pad(q,k,mode='reflect',reflect_type='odd'),np.ones(2*k+1)/(2*k+1),'valid'); hb=li(li(hb,17),17); hh=li(hh,17); ep=li(ep,9)
    bague=.0034*ss((.0255-abs(y))/.0022); w=np.linspace(-1,1,nw); w=np.sign(w)*(1-(1-abs(w))**1.35); W=np.where(w[None]>0,w[None]*(hh+bague*.9)[:,None],w[None]*(hb+bague*.9)[:,None]); wb=np.clip(-w,0,1)[None]
    Y=y[:,None]*np.ones((1,nw)); ex=ss((y[:,None]-.07)/.056); Y=Y-ex*(.0120*np.clip((wb-.50)/.50,0,1)**2+.0030*np.clip(w[None],0,1)**2)      # coin bas arrondi
    E=(ep+bague)[:,None]*np.ones((1,nw)); bord=(1-abs(w))[None]*np.where(w[None]>0,hh[:,None],hb[:,None]); E=E-.0013*(1-np.sqrt(np.clip(1-(1-np.clip(bord/.0013,0,1))**2,0,1)))
    cy_,cw_,rq=rng.uniform(-.126,.126,26),rng.uniform(-.045,.034,26),rng.uniform(.008,.022,26); E-=.00045*np.max([ss(1.25-np.hypot(Y-p,(W-q)*1.3)/c_) for p,q,c_ in zip(cy_,cw_,rq)],0)*np.clip(bord/.004,0,1)
    for q in range(5): p,a=rng.uniform(-.11,.11),rng.uniform(-1.2,1.2); dl=abs((Y-p)*math.cos(a)+(W-rng.uniform(-.02,.02))*math.sin(a)); E-=.00035*np.clip(1-dl/.0011,0,1)*np.clip(bord/.004,0,1)*(abs((Y-p)*math.sin(a)-W*math.cos(a))<rng.uniform(.012,.03))
    for q in(-.1,.55): Y=Y-ex*.0011*f(w[None]-q-rng.uniform(-.15,.15),.045)
    E=np.maximum(E,.0006); X=np.concatenate([np.stack((E,Y+yo,W+zt),-1),np.stack((-E,Y+yo,W+zt),-1)[:,::-1]],1); T.add(X,True); T.add(np.stack((X[0,:nw],X[0,nw:][::-1]))); T.add(np.stack((X[-1,:nw],X[-1,nw:][::-1])))
    P=np.concatenate(T.P); return P,T.F
def pose(P,sg,th):
    y,z=sg*P[:,1],P[:,2]; c,s=math.cos(th),math.sin(th); return np.c_[P[:,0]+sg*DX,y*c+sg*z*s,-sg*y*s+z*c]
def caillou(T,rng,c,r):
    n,m=22,30; p=np.linspace(.03,3.11,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; D_=np.stack((np.sin(p)*np.cos(a),np.sin(p)*np.sin(a),np.cos(p)*np.ones_like(a)),-1); k=np.ones((n,m))
    for _ in range(9): v=rng.normal(size=3); v/=np.linalg.norm(v); k=np.minimum(k,rng.uniform(.70,.93)/np.maximum(D_@v,.05))
    k=lisse2(k,1); T.add(np.asarray(c)+D_*k[...,None]*r*np.array((rng.uniform(.8,1.25),rng.uniform(.8,1.25),rng.uniform(.6,.85))),True,True)
def paire(i,x):
    rng=np.random.default_rng(40+i); T=Tas(); th=[TH+math.radians(rng.uniform(-.7,.7)) for _ in(0,1)]
    for sg,t_ in zip((1,-1),th):
        P,F=hache(rng,ZX/math.cos(t_)+.05,.300+.050+rng.uniform(-.005,.005)); b=T.n; T.P.append(pose(P,sg,t_)); T.F+=[[q+b for q in g] for g in F]; T.n+=len(P)
        # terre tassee et pierres au pied
        yb=-sg*ZX*math.tan(t_); n,m=50,90; q=np.linspace(0,1,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=(.115+.014*np.sin(a*3+i)+.008*np.sin(a*7+2*i))*q; h=.034*(1-q**1.7)-.010*f(q,.22)+.0035*np.sin(a*5+q*9+i)*np.sin(q*np.pi)+.0022*np.sin(a*11-q*17)*np.sin(q*np.pi)-.004
        T.add(np.stack((sg*DX+R*np.cos(a),yb+R*np.sin(a),h-ZX),-1),True)
        for k in range(6): u=2*np.pi*(k+rng.uniform(-.3,.3))/6; g=rng.uniform(.016,.030); T_=.058+rng.uniform(-.008,.024); caillou(T,rng,(sg*DX+T_*math.cos(u),yb+T_*math.sin(u),-ZX+.016),g)
    # ligature : bande serree sur le manche de devant, boucles de part et d'autre, noeud en bas a gauche
    rc=.0043; ta=math.tan(TH); cs,sn=math.cos(TH),math.sin(TH); he=.0200/cs
    def boucle(Q,ray=rc):
        Q=np.array(Q,float); m=len(Q); C=spline(np.concatenate([Q[-3:],Q,Q[:4]]),(m+7)*40); n=len(C); d_=np.linalg.norm(C-Q[0],axis=1); a_=int(np.argmin(d_[:n//2])); b_=n//2+int(np.argmin(d_[n//2:])); C=C[a_:b_+1].copy(); k_=np.linspace(0,1,len(C))[:,None]; C-=(C[-1]-C[0])*k_; C=C*np.array((1,-1,1)); tube(T,C,ray,3,pas=.0145,m=20,boucl=True)
    xf=-.0318-rc*.75; xb=.0318+rc*.75
    for k in (np.arange(6)-2.5)*rc*1.93:
        jx=rng.uniform(-.0004,.0004); A=lambda e:(-k*sn+e*cs,k*cs+e*sn); B=lambda e:(k*sn+e*cs,k*cs-e*sn); al,ar,bl,br=A(-.0200),A(.0200),B(-.0205),B(.0205)
        zr,zl=(ar[1]+br[1])/2,(al[1]+bl[1])/2; R_=max(ar[0]+.0008,br[0],zr*ta+he)+rc*.75; L_=min(al[0]-.0008,bl[0],zl*ta-he)-rc*.75
        boucle([(xb,.0,k*cs),(xb,bl[0]*.6,bl[1]*.6+k*cs*.4),(xb-.003,bl[0]-.001,bl[1]),(.012,L_,zl),(-.010,min(L_,al[0]-rc),(zl+al[1])/2),(xf+.004,al[0]-rc*.55,al[1]),(xf+jx,al[0]*.62+A(0)[0]*.38,al[1]*.62+A(0)[1]*.38),(xf+jx,)+A(0),(xf+jx,ar[0]*.62+A(0)[0]*.38,ar[1]*.62+A(0)[1]*.38),(xf+.004,ar[0]+rc*.55,ar[1]),(-.010,max(R_,ar[0]+rc),(zr+ar[1])/2),(.012,R_,zr),(xb-.003,br[0]+.001,br[1]),(xb,br[0]*.6,br[1]*.6+k*cs*.4)])
    for i_ in range(4):
        o_=i_*rc*2.05; g=lambda v:v+rng.uniform(-.0009,.0009); x0=-rc*1.0-.0012-(i_%2)*.0016; x2=xb+rc*1.9
        D_=[(x0+.006,.002,.0640+o_*.55),(x0,.0150,g(.0610+o_*.75)),(x0,.0300,g(.0500+o_*.75)),(x0+.002,.0395+o_*.45,g(.0300+o_*.4)),(.010,.0430+o_*.75,g(.0080+o_*.3)),(.028,.0385+o_*.75,-.0120-o_*.35),(x2,.0220+o_*.5,-.0300-o_*.75),(x2,.0060+o_*.15,-.0500-o_*.95)]
        boucle(D_+[(a,-b,-c_) for a,b,c_ in D_])
    kn=np.array((-.0125,.0400,-.0440)); t=np.linspace(0,2*np.pi,200); tube(T,kn+np.c_[.0060*np.cos(3*t),(.0100+.0042*np.cos(3*t))*np.cos(2*t),(.0115+.0042*np.cos(3*t))*np.sin(2*t)],rc*.98,3,pas=.0145)
    for l_,dy in((.060,-.010),(.034,.012)):
        q=np.linspace(0,1,50); C=kn+np.c_[-.003*np.sin(q*3),dy*q**.8+.004*np.sin(q*5+i),-.008-l_*q]; tube(T,C,rc*.95,3,pas=.0145,effile=.002); e=C[-1]
        for k in range(12): v=rng.normal(size=2)*.0040; tube(T,np.linspace(e+(0,0,.003),e+np.array((v[0],v[1],-.010-rng.uniform(0,.007))),10),.0009,0,m=6)
    P=np.concatenate(T.P); o=T.fin('croix' if i==0 else f'croix.{i:03d}'); o.location=(x,AY,ZX); q=abs(P[:,2]-(AZ-ZX))<.5; d=np.hypot(P[q,1],P[q,2]-(AZ-ZX)).min(); print('PAIRE',i,round(x,2),'libre mm',round(d*1000,1),'sommets',len(P),'haut',round(P[:,2].max()+ZX,2)); return o
for i,x in enumerate(XS): paire(i,x)
sauve('scene')
