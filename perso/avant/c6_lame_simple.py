"""Haches simples croisees par paires, liees par une corde : 6 paires = 12 haches. scene.blend -> scene.blend"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
AY,AZ=-.10,1.59; NP=6; XS=[1.55+.92*i for i in range(NP)]; ZX=1.17; TH=math.radians(17.5); DX=.0200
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
    T=Tas(); zt=L1-.062; m=96; a=np.linspace(0,2*np.pi,m,endpoint=False); z=np.linspace(-L0,L1,700); r=.0172+.0012*np.sin(z*3.1+rng.uniform(0,6))+.0035*ss((z-(zt-.10))/.09)*(1-ss((z-zt-.03)/.03)*.45); g=z[:,None]; ph=rng.uniform(0,6)
    vei=.00004*np.sin(a*9+2.5*np.sin(g*5+ph)+ph)+.00010*np.sin(a*24+4*np.sin(g*3.3+ph)); R=r[:,None]+vei; bout=np.clip((L1-z)/.006,0,1)**.5; R=R*(.80+.20*bout)[:,None]; courb=.0035*np.sin(z*2.2+ph)*ss(abs(z)/.25); T.add(np.stack((R*np.cos(a)*.90,R*np.sin(a)*1.14+courb[:,None],np.repeat(g,m,1)),-1),True,True)
    # tete d'un seul tenant : talon, oeil, col, lame evasee
    ns,nw=230,150; s=np.linspace(0,1,ns); y=-.046+s*.226; yb=y; yo=courb[np.argmin(abs(z-zt))]
    hh=np.interp(y,(-.046,-.030,0,.030,.060,.095,.130,.160,.180),(.0290,.0300,.0315,.0290,.0270,.0350,.0560,.0820,.1020)); hb=np.interp(y,(-.046,-.030,0,.030,.060,.095,.130,.160,.180),(.0290,.0300,.0315,.0290,.0285,.0420,.0740,.1080,.1330))
    ep=np.interp(y,(-.046,-.030,-.012,.012,.034,.060,.100,.150,.180),(.0200,.0215,.0262,.0262,.0200,.0120,.0075,.0048,.0040))
    lis=lambda q,k=15:np.convolve(np.pad(q,k,mode='reflect',reflect_type='odd'),np.ones(2*k+1)/(2*k+1),'valid'); hh,hb,ep=[lis(lis(q)) for q in(hh,hb,ep)]
    w=np.linspace(-1,1,nw); W=np.where(w[None]>0,w[None]*hh[:,None],w[None]*hb[:,None]); Y=y[:,None]-.034*(w[None]**2)*ss((y[:,None]-.05)/.13); d=(1-s)[:,None]*.226; E=ep[:,None]*np.ones((1,nw)); E=E*(.06+.94*np.clip(d/.030,0,1)**.8)
    bord=np.minimum((1-abs(w))[None]*np.where(w[None]>0,hh[:,None],hb[:,None]),y[:,None]+.046); E=E*np.sqrt(np.clip(1-(1-np.clip(bord/.0050,0,1))**2,.0,1)); pl=ss((d-.034)/.004)
    E-=.0008*np.clip(1.6-abs(d-.040)/.0010,0,1)*(bord>.004); E+=.0010*f(Y-.040,.0035)*(bord>.002)+.0010*f(Y+.030,.0030)*(bord>.002)
    mart=-.00022*np.max([np.clip(1-((Y-cy_)**2+(W-cw_)**2)/.0085**2,0,1) for cy_,cw_ in zip(rng.uniform(-.04,.16,110),rng.uniform(-.12,.09,110))],0); E+=mart*pl*(bord>.004); q=rng.uniform(-.7,.7,3); E=np.maximum(E,.00025); Y=Y-sum(.0012*f(w[None]-k_,.02)*ss((.02-d)/.02) for k_ in q)    # petites ebrechures
    X=np.concatenate([np.stack((E,Y+yo,W+zt),-1),np.stack((-E,Y+yo,W+zt),-1)[:,::-1]],1); T.add(X,True); T.add(np.stack((X[0,:nw],X[0,nw:][::-1]))); T.add(np.stack((X[-1,:nw],X[-1,nw:][::-1])))
    # lien de cuir sous la tete
    t=np.linspace(0,2*np.pi*13,1500); zz=zt-.044-t/(2*np.pi)*.0062; rr=np.interp(zz,z,r)+.0018; tube(T,np.c_[rr*np.cos(t)*.92,rr*np.sin(t)*1.14+np.interp(zz,z,courb),zz],.0033,0,m=10)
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
        P,F=hache(rng,ZX/math.cos(t_)+.05,.80+rng.uniform(-.015,.015)); b=T.n; T.P.append(pose(P,sg,t_)); T.F+=[[q+b for q in g] for g in F]; T.n+=len(P)
        # terre tassee et pierres au pied
        yb=-sg*ZX*math.tan(t_); n,m=50,90; q=np.linspace(0,1,n)[:,None]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R=(.115+.014*np.sin(a*3+i)+.008*np.sin(a*7+2*i))*q; h=.034*(1-q**1.7)-.010*f(q,.22)+.0035*np.sin(a*5+q*9+i)*np.sin(q*np.pi)+.0022*np.sin(a*11-q*17)*np.sin(q*np.pi)-.004
        T.add(np.stack((sg*DX+R*np.cos(a),yb+R*np.sin(a),h-ZX),-1),True)
        for k in range(6): u=2*np.pi*(k+rng.uniform(-.3,.3))/6; g=rng.uniform(.016,.030); T_=.058+rng.uniform(-.008,.024); caillou(T,rng,(sg*DX+T_*math.cos(u),yb+T_*math.sin(u),-ZX+.016),g)
    # ligature croisee : tours horizontaux, tours verticaux, noeud, deux bouts
    rc=.0052; t=np.linspace(0,2*np.pi,90); se=lambda q:np.sign(q)*abs(q)**.55; C=[]; nh=6; ta=math.tan(TH)
    for k in np.linspace(0,1,nh*90): pass
    u=np.linspace(0,nh,nh*90); dz=(u-nh/2)*.0104; hy=.0215+abs(dz)*ta+rc*.8; C=np.c_[(.0365+rc*.9)*se(np.cos(2*np.pi*u)),hy*se(np.sin(2*np.pi*u)),dz]; tube(T,C,rc,3)
    nv=3; u=np.linspace(0,nv,nv*140); dy=(u-nv/2)*.0098; C=np.c_[(.0365+rc*2.6)*se(np.cos(2*np.pi*u)),dy,(.064)*se(np.sin(2*np.pi*u))]; tube(T,C,rc,3)
    c0=np.array((-.0365-rc*4.0,.0,.004)); t=np.linspace(0,2*np.pi,160); tube(T,c0+np.c_[.0065*np.cos(3*t)*1.0,(.0115+.0045*np.cos(3*t))*np.cos(2*t),(.0115+.0045*np.cos(3*t))*np.sin(2*t)],rc*.95,3)
    for sg in(-1,1):
        l=.13+rng.uniform(0,.05); q=np.linspace(0,1,60); tube(T,c0+np.c_[-.004*np.sin(q*3)-.004,sg*(.008+.030*q**.7+.006*np.sin(q*7+i)),-.008-l*q**1.2],rc*.95,3,effile=.004); 
        e=c0+np.array((-.004*math.sin(3)-.004,sg*(.038+.006*math.sin(7+i)),-.008-l)); 
        for k in range(9): v=rng.normal(size=2)*.0045; tube(T,np.linspace(e+(0,0,.004),e+np.array((v[0],v[1],-.016-rng.uniform(0,.008))),12),.0011,0,m=6)
    P=np.concatenate(T.P); o=T.fin('croix' if i==0 else f'croix.{i:03d}'); o.location=(x,AY,ZX); q=abs(P[:,2]-(AZ-ZX))<.5; d=np.hypot(P[q,1],P[q,2]-(AZ-ZX)).min(); print('PAIRE',i,round(x,2),'libre mm',round(d*1000,1),'sommets',len(P),'haut',round(P[:,2].max()+ZX,2)); return o
for i,x in enumerate(XS): paire(i,x)
sauve('scene')
