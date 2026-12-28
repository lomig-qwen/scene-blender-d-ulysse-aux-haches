"""Haches simples croisees par paires, liees par une corde : 6 paires = 12 haches. scene.blend -> scene.blend"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
AY,AZ=-.10,1.59; NP=6; XS=[1.55+.92*i for i in range(NP)]; ZX=1.385; TH=math.radians(19.); DX=.0205
for o in list(S.objects):
    k=o.name.split('.')[0]
    if k in('oeil','croix') or (k=='b' and o.type=='MESH' and any(m.name=='argile' for m in o.data.materials if m)): bpy.data.objects.remove(o)
f=lambda u,x:np.exp(-(u/x)**2)
def tube(T,C,r,brins=0,pas=.016,m=18,effile=0):
    """corde torsadee le long de C"""
    C=np.asarray(C,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=max(8,int(s[-1]/.0013)); u=np.linspace(0,s[-1],n); C=np.stack([np.interp(u,s,C[:,i]) for i in range(3)],-1); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12
    N=np.zeros((n,3)); v=np.array((1.,.13,.21)); v-=t[0]*(v@t[0]); N[0]=v/np.linalg.norm(v)
    for i in range(1,n): v=N[i-1]-t[i]*(N[i-1]@t[i]); N[i]=v/np.linalg.norm(v)
    B=np.cross(t,N); a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=r*(1 if not brins else .80+.24*np.sqrt(abs(np.cos((a*brins-u[:,None]/pas*2*np.pi)/2))))*np.ones((n,m))
    if effile: R=R*np.clip(np.minimum(u,s[-1]-u)/effile+.15,0,1)[:,None]**.5
    T.add(C[:,None]+(N[:,None]*np.cos(a)[...,None]+B[:,None]*np.sin(a)[...,None])*R[...,None],True,True)
def hache(rng,L0,L1):
    """manche de -L0 a +L1 autour du croisement, lame vers +y"""
    T=Tas(); zt=L1-.048; m=96; a=np.linspace(0,2*np.pi,m,endpoint=False); z=np.linspace(-L0,L1,700); r=.0172+.0012*np.sin(z*3.1+rng.uniform(0,6))+.0035*ss((z-(zt-.10))/.09)*(1-ss((z-zt-.03)/.03)*.45); g=z[:,None]; ph=rng.uniform(0,6)
    vei=.00004*np.sin(a*9+2.5*np.sin(g*5+ph)+ph)+.00010*np.sin(a*24+4*np.sin(g*3.3+ph)); R=r[:,None]+vei; bout=np.clip((L1-z)/.006,0,1)**.5; R=R*(.80+.20*bout)[:,None]; courb=.0035*np.sin(z*2.2+ph)*ss(abs(z)/.25); T.add(np.stack((R*np.cos(a)*.90,R*np.sin(a)*1.14+courb[:,None],np.repeat(g,m,1)),-1),True,True)
    # tete d'un seul tenant : barre etroite, un tranchant a chaque bout, oeil renfle au milieu
    ns,nw=340,120; yo=courb[np.argmin(abs(z-zt))]; HL=.128; y=np.linspace(-HL,HL,ns); u=abs(y)/HL; hh=.0285+.0045*u**2.2; ep=np.interp(u,(0,.13,.24,.55,.85,1),(.0268,.0262,.0205,.0150,.0098,.0062)); k_=np.ones(31)/31; ep=np.convolve(np.pad(ep,15,mode='edge'),k_,'valid')
    w=np.linspace(-1,1,nw); W=w[None]*hh[:,None]; Y=y[:,None]-np.sign(y)[:,None]*.0045*(w[None]**2)*ss((u[:,None]-.6)/.4); d=HL*(1-u)[:,None]; E=ep[:,None]*np.ones((1,nw)); E=E*(.05+.95*np.clip(d/.020,0,1)**.9)
    bord=(1-abs(w))[None]*hh[:,None]; E=E*np.sqrt(np.clip(1-(1-np.clip(bord/.0035,0,1))**2,0,1)); E-=.0007*np.clip(1.6-abs(d-.027)/.0010,0,1)*(bord>.004)
    cy_=rng.uniform(-HL,HL,90); cw_=rng.uniform(-.034,.034,90); rq=rng.uniform(.005,.012,90); E-=.00055*np.max([np.clip(1-((Y-p)**2+(W-q)**2)/c**2,0,1) for p,q,c in zip(cy_,cw_,rq)],0)*(bord>.002)*(d>.02)
    for q in rng.uniform(-.8,.8,3): Y=Y-np.sign(y)[:,None]*.0016*f(w[None]-q,.05)*ss((.012-d)/.012)
    E=np.maximum(E,.00025); X=np.concatenate([np.stack((E,Y+yo,W+zt),-1),np.stack((-E,Y+yo,W+zt),-1)[:,::-1]],1); T.add(X,True); T.add(np.stack((X[0,:nw],X[0,nw:][::-1]))); T.add(np.stack((X[-1,:nw],X[-1,nw:][::-1])))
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
        P,F=hache(rng,ZX/math.cos(t_)+.05,.340+.048+rng.uniform(-.006,.006)); b=T.n; T.P.append(pose(P,sg,t_)); T.F+=[[q+b for q in g] for g in F]; T.n+=len(P)
        # terre tassee et pierres au pied
        yb=-sg*ZX*math.tan(t_); n,m=50,90; q=np.linspace(0,1,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=(.115+.014*np.sin(a*3+i)+.008*np.sin(a*7+2*i))*q; h=.034*(1-q**1.7)-.010*f(q,.22)+.0035*np.sin(a*5+q*9+i)*np.sin(q*np.pi)+.0022*np.sin(a*11-q*17)*np.sin(q*np.pi)-.004
        T.add(np.stack((sg*DX+R*np.cos(a),yb+R*np.sin(a),h-ZX),-1),True)
        for k in range(6): u=2*np.pi*(k+rng.uniform(-.3,.3))/6; g=rng.uniform(.016,.030); T_=.058+rng.uniform(-.008,.024); caillou(T,rng,(sg*DX+T_*math.cos(u),yb+T_*math.sin(u),-ZX+.016),g)
    # ligature croisee, epaisse et serree : un paquet de tours autour de chaque manche
    rc=.0062; se=lambda q:np.sign(q)*abs(q)**.62; tb=math.tan(2*TH)
    for c_,sg in enumerate((1,-1)):
        e1=np.array((0,math.cos(TH),-sg*math.sin(TH))); e2=np.array((0,sg*math.sin(TH),math.cos(TH))); nt=5; u=np.linspace(0,nt,nt*150); k=(u-nt/2)*rc*1.98; hy=.0200+abs(k)*tb/2+rc*(.75+1.5*c_); hx=.0365+rc*(.75+1.75*c_); q=2*np.pi*u+(0 if c_ else np.pi)
        C=np.stack([hx*se(np.cos(q)),(hy*se(np.sin(q))-sg*k*tb/2),k],-1); C=C[:,:1]*np.array((1,0,0))+C[:,1:2]*e1+C[:,2:]*e2; C+=rng.normal(size=3)*.0004; tube(T,C,rc,3,pas=.021)
    q=np.linspace(0,1,50); a0=np.array((-.0365-rc*3.1,.010,.012)); tube(T,a0+np.c_[-.002*np.sin(q*3),-.004+.016*np.sin(q*2.2),-.052*q],rc*.95,3,pas=.021,effile=.003); e=a0+np.array((-.0003,-.004+.016*math.sin(2.2),-.052))
    for k in range(12): v=rng.normal(size=2)*.0045; tube(T,np.linspace(e+(0,0,.004),e+np.array((v[0]-.002,v[1],-.012-rng.uniform(0,.008))),12),.0011,0,m=6)
    P=np.concatenate(T.P); o=T.fin('croix' if i==0 else f'croix.{i:03d}'); o.location=(x,AY,ZX); q=abs(P[:,2]-(AZ-ZX))<.5; d=np.hypot(P[q,1],P[q,2]-(AZ-ZX)).min(); print('PAIRE',i,round(x,2),'libre mm',round(d*1000,1),'sommets',len(P),'haut',round(P[:,2].max()+ZX,2)); return o
for i,x in enumerate(XS): paire(i,x)
sauve('scene')
