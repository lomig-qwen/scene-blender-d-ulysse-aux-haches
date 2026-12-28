"""Exterieur du temple (peristyle dorique 6 x 13) autour de la nef. scene.blend -> scene.blend"""
src=open('/home/user/scene-blender-d-ulysse-aux-haches/perso/temple.py').read(); i=src.index("# ---------- outils\n"); j=src.index("# ---------- colonnes : rangee")
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read()); rng=np.random.default_rng(11); YC=-.10
exec(src[i:j]); exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/vieille_pierre.py').read()); pierre('E_pierre',1.,1.,1.); pierre('E_sculpt',1.,1.,.32)
for o in list(S.objects):
    if o.name.startswith('E_'): bpy.data.objects.remove(o,do_unlink=True)
def vn(x,y,f,g):
    G_=np.random.default_rng(g).random((512,512)); u,v=x*f,y*f; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b); i,j=i%512,j%512; k,l=(i+1)%512,(j+1)%512; return (G_[i,j]*(1-a)+G_[k,j]*a)*(1-b)+(G_[i,l]*(1-a)+G_[k,l]*a)*b
# ---------- cotes
F0=.06; HC=6.0; A0=F0+HC; XA0,XA1=-11.7,24.3; W=8.3; YS=[-W,-5.44,-2.18,2.18,5.44,W]; XSs=np.linspace(XA0,XA1,13); OUT=.98; ZG=A0+2.01; TAN=2.65/(W+OUT); TH=math.atan(TAN); ZT=lambda y:ZG+.05+(W+OUT-abs(y))*TAN; SOL=-1.26
def cote(k):   # repere local (s le long, d vers l'exterieur, z) -> monde
    return {'av':lambda P:np.stack((XA1+P[:,1],YC+P[:,0],P[:,2]),-1),'ar':lambda P:np.stack((XA0-P[:,1],YC-P[:,0],P[:,2]),-1),'g':lambda P:np.stack((P[:,0],YC+W+P[:,1],P[:,2]),-1),'d':lambda P:np.stack((P[:,0],YC-W-P[:,1],P[:,2]),-1)}[k]
COTES={'av':(-W,W,YS),'ar':(-W,W,YS),'g':(XA0,XA1,list(XSs)),'d':(XA0,XA1,list(XSs))}
# ---------- marches et dallage
B=Pierres(); VM=Vieux(21)
for k in range(4):
    e=.92+.46*k; z1=F0-.33*k; z0=z1-.33
    for c,(s0,s1,_) in COTES.items():
        f=c in('av','ar'); a,b=(s0-e,s1+e) if f else (s0-e+.62,s1+e-.62); n=round((b-a)/1.45); u=np.linspace(a,b,n+1)
        for p,q in zip(u[:-1],u[1:]): VM.bloc((p+.001,e-.60,z0),(q-.001,e+.012+rng.normal()*.006,z1+.008+rng.normal()*.003),.026,cote(c),(1,0),1.15)
xs=np.arange(XA0-.34,XA1+.33,1.42); xs=np.append(xs[xs<XA1-.2],XA1+.33)
for p,q in zip(xs[:-1],xs[1:]):
    ys=np.linspace(-W-.33,W+.33,15)
    for a,b in zip(ys[:-1],ys[1:]):
        if p>-8.8 and q<20.8 and abs((a+b)/2)<5.3: continue
        if (q>-8.8 and p<20.8) and abs((a+b)/2)<5.0 and p>-8.8: continue
        zt=F0-.004 if not(q>-9 and p<20.9 and abs((a+b)/2)<5.5) else F0-.12
        VM.bloc((p+.002,YC+a+.002,-.27),(q-.002,YC+b-.002,zt+.008+rng.normal()*.002),.034,None,(2,0),.6)
B.bloc((20.9,YC-1.9,F0),(21.75,YC+1.9,F0+.15),.016); B.bloc((20.9,YC-1.62,F0),(21.35,YC+1.62,F0+.30),.016)
for a,b in(((-9.6,YC+5.0,-.2),(21.6,YC+6.1,F0-.007)),((-9.6,YC-6.1,-.2),(21.6,YC-5.0,F0-.007)),((20.45,YC-6,-.2),(21.62,YC+6,F0-.009)),((-9.62,YC-6,-.2),(-8.6,YC+6,F0-.009))): B.bloc(a,b,.004)
B.fin('E_seuil','E_pierre'); VM.fin('E_marches','E_pierre')
# ---------- colonnes doriques : 20 cannelures, galbe, chapiteau
tf=np.array([0,.035,.14,.27,.40,.50,.60,.73,.86,.965]); a=np.concatenate([(k+tf)/20*2*np.pi for k in range(20)])[None]; can=np.tile(1-(2*tf-1)**2,20)[None]; hs=HC-.78; z=np.linspace(0,hs,420)[:,None]; q=z/hs; R=.655-.165*q+.020*np.sin(np.pi*q); T=Tas()
r=R-.052*can*(R/.655); tam=(z%1.045); tam=np.minimum(tam,1.045-tam); r=r-.006*np.exp(-(tam/.010)**2)*(z>.2)*(z<hs-.1); use=vn(a*3+40,z*1.0+7,3,1)*vn(a*3+90,z+3,1.1,2); r=r-.030*np.clip(use-.42,0,1)-.004*vn(a*8+50,z*3,4,3); Xc=np.stack((r*np.cos(a),r*np.sin(a),z+0*a),-1); q3=Xc.reshape(-1,3)+17.; f3=lambda f_,k_:b3(q3+k_,f_).reshape(r.shape); r=r-.010*f3(1.8,0)-.007*(1-abs(2*f3(6.,3)-1))-.005*f3(17.,6)-(1-can)**2*.050*np.clip((f3(3.4,9)-.62)/.16,0,1)-.030*np.clip((f3(1.9,12)-.76)/.1,0,1); T.add(np.stack((r*np.cos(a),r*np.sin(a),z+0*a),-1),True,True)
Rn=.49; pr=[(.40,hs-.02)]
for k in range(3): zz=hs-.10+k*.0; 
pr=dense([(.30,hs-.03),(Rn-.012,hs-.03),(Rn+.004,hs),(Rn+.004,hs+.035),(Rn+.022,hs+.045),(Rn+.022,hs+.070),(Rn+.040,hs+.080),(Rn+.040,hs+.105),(Rn+.058,hs+.115)]); ec=np.array([(Rn+.058+.265*math.sin(t)**.9,hs+.115+.235*(1-math.cos(t))**.95) for t in np.linspace(.05,1.45,22)]); fin_=np.array([(Rn+.31,hs+.40),(.30,hs+.405)]); tour(T,np.vstack((pr,ec,fin_)),96); co=T.fin('E_col'); net(co,'E_pierre',True)
B=Vieux(23); B.bloc((-.87,-.87,HC-.38),(.87,.87,HC+.004),.028); ab=B.fin('E_aba','E_pierre')
pos=[(x,s*W) for x in XSs for s in(1,-1)]+[(x,y) for x in(XA0,XA1) for y in YS[1:-1]]
for n,(x,y) in enumerate(pos):
    for m_ in(co,ab): o=bpy.data.objects.new(m_.name+f'_{n}',m_.data); S.collection.objects.link(o); o.location=(x,YC+y,F0); o.rotation_euler.z=(n*1.2566 if m_ is co else (n%4)*math.pi/2)
for o in(co,ab): bpy.data.objects.remove(o)
print('EXT colonnes',len(pos))
# ---------- entablement
B=Pierres(); VM=Vieux(24)
for c,(s0,s1,cs) in COTES.items():
    f=c in('av','ar'); M=cote(c); lo=(lambda d:d if f else -d-.0) ; d2=lambda d:(s0-(d if f else -.55),s1+(d if f else -.55))
    ax=[s0]+list(cs[1:-1])+[s1]; a,b=d2(.55); jo=[a]+list(cs[1:-1])+[b]
    for p,q in zip(jo[:-1],jo[1:]): VM.bloc((p+.001,-.55,A0-.004),(q-.001,.562+rng.normal()*.004,A0+.80),.034,M)
    a,b=d2(.61); a,b=(a,b) if f else (s0-.61+.02,s1+.61-.02); B.bloc((a,.40,A0+.80),(b,.61,A0+.89),.010,.001,M)
    tr=[]
    for p,q in zip(ax[:-1],ax[1:]): n=2 if q-p<3.6 else 3; tr+=list(np.linspace(p,q,n+1)[:-1])
    tr.append(ax[-1]); tr=np.array(tr); tr[0]-=.24; tr[-1]+=.24; z0,z1=A0+.89,A0+1.71; a,b=d2(.53); B.bloc((a,-.45,z0),(b,.50,z1),.004,0,M)
    for p,q in zip(tr[:-1],tr[1:]): B.bloc((p+.30,.3,z0+.002),(q-.30,.535+rng.normal()*.003,z1-.09),.010,.002,M); B.bloc((p+.30,.3,z1-.088),(q-.30,.565,z1),.008,0,M)
    for t in tr:
        B.bloc((t-.33,.3,z0),(t+.33,.560,z1-.05),.004,0,M)
        for k in(-1,0,1): B.bloc((t+k*.222-.090,.3,z0),(t+k*.222+.090,.615,z1-.115),.042,0,M)
        B.bloc((t-.338,.3,z1-.115),(t+.338,.630,z1),.010,0,M); B.bloc((t-.33,.3,A0+.735),(t+.33,.600,A0+.802),.008,0,M)
        for k in range(6): B.bloc((t-.30+k*.111,.50,A0+.685),(t-.255+k*.111,.592,A0+.737),.010,0,M)
    a,b=(s0-OUT,s1+OUT) if f else (s0+.45,s1-.45); n=round((b-a)/1.3); u=np.linspace(a,b,n+1); B.bloc((a+.1,-.5,z1),(b-.1,.70,z1+.07),.010,0,M)
    for p,q in zip(u[:-1],u[1:]): VM.bloc((p+.001,.35,z1+.07),(q-.001,OUT+.012+rng.normal()*.005,ZG+.006),.028,M,(1,0),1.1); B.bloc((p,-.5,z1+.07),(q,.45,ZG-.02),.004,0,M)
    mu=np.sort(np.concatenate((tr,(tr[:-1]+tr[1:])/2)))
    for t in mu:
        B.bloc((t-.31,.66,z1+.012),(t+.31,.93,z1+.075),.006,0,M)
        for k in range(6): 
            for dd in(.72,.80,.88): B.bloc((t-.27+k*.1,dd-.018,z1-.008),(t-.232+k*.1,dd+.018,z1+.014),.006,0,M)
# plafond du portique
for (a,b,c_,d) in((XA0-.4,XA1+.4,5.5,W-.4),(XA0-.4,XA1+.4,-W+.4,-5.5),(20.9,XA1+.4,-5.5,5.5),(XA0-.4,-8.9,-5.5,5.5)): B.bloc((a,YC+c_,A0+1.0),(b,YC+d,A0+1.2),.004)
for x in np.linspace(XA0,XA1,25):
    for s in(1,-1): B.bloc((x-.15,YC+s*5.45,A0+.72),(x+.15,YC+s*(W-.5),A0+1.02),.012)
for y in np.linspace(-5,5,8):
    for p,q in((20.95,XA1-.5),(XA0+.5,-8.95)): B.bloc((p,YC+y-.15,A0+.72),(q,YC+y+.15,A0+1.02),.012)
B.fin('E_entablement','E_pierre'); VM.fin('E_architrave','E_pierre')
# ---------- murs exterieurs
B=Pierres(); VM=Vieux(25); zs=[F0,1.15]+[1.15+.52*k for k in range(1,12)]; PO=(1.35,4.55)
for c,a0,a1,g in(('g',-9.05,21.05,lambda P:np.stack((P[:,0],YC+5.6+P[:,1],P[:,2]),-1)),('d',-9.05,21.05,lambda P:np.stack((P[:,0],YC-5.6+.0-P[:,1],P[:,2]),-1)),('av',-5.76,5.76,lambda P:np.stack((20.9+P[:,1],YC+P[:,0],P[:,2]),-1)),('ar',-5.76,5.76,lambda P:np.stack((-8.9-P[:,1],YC+P[:,0],P[:,2]),-1))):
    for k,(z0,z1) in enumerate(zip(zs[:-1],zs[1:])):
        if z0>7.1: continue
        L=1.55 if k==0 else 1.12; x=a0-(k%2)*L*.5
        while x<a1-1e-6:
            p,q=max(x,a0),min(x+L,a1); x+=L
            for u,v in(((a0,-PO[0]-.0),(PO[0],a1)) if c=='av' and z0<PO[1] else ((a0,a1),)):
                u_,v_=max(p,u),min(q,v)
                if v_-u_>.03: VM.bloc((u_+.001,-.18,z0+.001),(v_-.001,.175+(.05 if k==0 else 0)+rng.normal()*.008,z1-.001),.022,g,(1,0),1.15)
w,h=PO
for d,e in((.42,.24),(.28,.29),(.13,.33)):
    for s in(1,-1): B.bloc((20.9,YC+s*(w-.040-(e-.24)*.25),F0),(20.9+e,YC+s*(w+d),h+d-.002),.012)
    B.bloc((20.9,YC-w-d-.004,h-.040-(e-.24)*.25),(20.9+e+.004,YC+w+d+.004,h+d+.004),.012)
B.bloc((20.9,YC-w-.62,h+.424),(21.30,YC+w+.62,h+.54),.014); B.bloc((20.9,YC-w-.70,h+.54),(21.40,YC+w+.70,h+.66),.018)
for a,b in((20.9,20.52),): 
    for s in(1,-1): B.bloc((20.16,YC+s*(w-.035),F0),(20.98,YC+s*(w+.10),h+.05),.006)
    B.bloc((20.163,YC-w-.05,h-.035),(20.977,YC+w+.05,h+.10),.006); B.bloc((20.42,YC-w,-.2),(20.95,YC+w,F0+.30),.01)
user(B.fin('E_porte','E_pierre'),'E_pierre',.016,eclat=.05); VM.fin('E_murs','E_pierre')
# ---------- frontons
B=Pierres(); VM=Vieux(26)
for c in('av','ar'):
    M=cote(c); n=0; z=ZG
    while z<ZT(0)-.35:
        z1=z+.44; x=-9.-(n%2)*.6; n+=1
        while x<9: 
            def g(P,M=M): P=P.copy(); P[:,2]=np.minimum(P[:,2],np.maximum(ZT(P[:,0])-.30,ZG-.05)); return M(P)
            if ZT(min(abs(x),abs(x+1.2)) if x*(x+1.2)>0 else 0)-.30>z: VM.bloc((x+.001,-.30,z+.001),(x+1.199,.075+rng.normal()*.006,z1-.001),.028,g,(1,0))
            x+=1.2
        z=z1
    Lr=(W+OUT)/math.cos(TH); m_=round(Lr/1.25)
    for s in(1,-1):
        def rk(P,s=s,M=M): l,d,t=P[:,0],P[:,1],P[:,2]; y=(W+OUT)-l*math.cos(TH)+t*math.sin(TH); y=np.maximum(y,0) if True else y; return M(np.stack((s*y,d,ZG+.05+l*math.sin(TH)+t*math.cos(TH)),-1))
        u=np.linspace(0,Lr,m_+1)
        for p,q in zip(u[:-1],u[1:]):
            q_=q+(.12 if q==u[-1] else 0); VM.bloc((p+.001,.05,-.30),(q_-.001,OUT-.01+rng.normal()*.004,-.10),.028,rk,(1,0),1.1); B.bloc((p,-.45,-.30),(q_,.15,-.12),.004,0,rk); B.bloc((p+.002,-.45,-.36),(q_-.002,.72,-.298),.012,0,rk); B.bloc((p+.002,.40,-.10),(q_-.002,OUT+.04,-.02),.012,.002,rk); VM.bloc((p+.001,.55,-.03),(q_-.001,OUT+.10+rng.normal()*.004,.14),.028,rk,None,1.1)
B.fin('E_frontons','E_pierre'); VM.fin('E_corniches','E_pierre')
# ---------- toiture : tuiles plates et couvre-joints
T=Tas(); x0,x1=XA0-OUT+.32,XA1+OUT-.32; nr=88; px=(x1-x0)/nr; Ls=(W+OUT+.10)/math.cos(TH); nt_=16; pt=Ls/nt_
an=np.linspace(0,np.pi,17)[None]; LR=np.array([0,0,.05,.12,.2,.32,.5,.8,1.10]); gt=np.random.default_rng(77)
def casse(t):      # bord bas de tuile : irregulier, parfois ebreche ou casse
    c=.010*gt.random(t.size)+.012*np.sin(t*gt.uniform(3,7)+gt.uniform(0,6)); k=gt.random()
    if k<.42: c=c+gt.uniform(.05,.10 if k>.12 else .22)*np.clip(1.15-abs(t-gt.uniform(0,1)*t.max())/(t.max()*gt.uniform(.12,.30)),0,1)
    return c[None]
for s in(1,-1):
    def tp(x,l,t): x,l,t=np.broadcast_arrays(x,l,t); return np.stack((x,YC+s*((W+OUT+.10)-l*math.cos(TH)+t*math.sin(TH)),ZG+.02+l*math.sin(TH)+t*math.cos(TH)),-1)
    for i in range(nr+1):
        xc=x0+i*px
        for j in range(nt_):
            l0=j*pt-.0; dz=rng.normal()*.006; dx=rng.normal()*.011; gl=-gt.uniform(.03,.09) if gt.random()<.07 and j else 0; tw=gt.normal()*.014; l=LR[:,None]*pt+l0+rng.normal()*.012+gl+casse(an[0])*np.clip(1-LR/.55,0,1)[:,None]; dx=dx+tw*(LR[:,None]-.5); rr=np.r_[.072,np.interp(LR[1:],(0,.5,1.1),(.100,.093,.084))][:,None]; h_=np.interp(LR,(0,.5,1.1),(.055,.045,.030))[:,None]
            T.add(tp(xc+dx-rr*np.cos(an),l+0*an,h_-.02+dz+rr*np.sin(an)*.95))
            if i<nr: u=np.linspace(0,1,15)[None]; l=LR[:,None]*pt*.98+l0+casse(u[0])*np.clip(1-LR/.55,0,1)[:,None]; T.add(tp(xc+u*px,l,np.r_[.004,np.interp(LR[1:],(0,1.08),(.040,.012))][:,None]+.030*(2*u-1)**2+dz+gt.normal()*.006*(2*u-1)))
    T.add(tp(np.array([[x0-.2,x1+.2]]*2),np.array([[0,0],[Ls,Ls]]),np.full((2,2),-.015)))
an=np.linspace(-.15,np.pi+.15,13)[None]; nf=60; pf=(x1-x0)/nf
for i in range(nf): x=x0+i*pf+np.array([0,0,1.08])[:,None]*pf; rr=np.array([.13,.200,.175])[:,None]+rng.normal()*.004; T.add(np.stack((x+0*an,YC-rr*np.cos(an)*1.15,ZT(0)-.07+rr*np.sin(an)),-1))
o=T.fin('E_toit'); m=bpy.data.materials.get('E_tuile')
if m: bpy.data.materials.remove(m)
m=pierre('E_tuile',1.,1.,.75)
for n_ in m.node_tree.nodes:
    if n_.type=='HUE_SAT': n_.inputs['Value'].default_value=.62; n_.inputs['Saturation'].default_value=1.05
user(o,'E_tuile',amp=1.5,eclat=.0,it=0); print('EXT toit',len(o.data.vertices))
# ---------- acroteres
def ruban(T,C,w,D,g,m=22):
    """bande sculptee dans le plan (s,z), largeur w, epaisseur D"""
    C=np.asarray(C,float); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; N=np.stack((-t[:,1],t[:,0]),-1); a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; se=lambda q:np.sign(q)*abs(q)**.6; w=np.broadcast_to(w,len(C))[:,None]; D=np.broadcast_to(D,len(C))[:,None]; P=C[:,None]+N[:,None]*(w*se(np.cos(a)))[...,None]; T.add(g(np.stack((P[...,0],D*se(np.sin(a))*(1-.35*np.cos(a)**2),P[...,1]),-1)),True,True)
def spirale(c,r,tours,a0,sens,n=110): q=np.linspace(0,1,n); R_=r*(1-q)**.85+r*.06; a=a0+sens*q*tours*2*np.pi; return np.c_[c[0]+R_*np.cos(a),c[1]+R_*np.sin(a)]
def palme(T,g,ech=1.):
    for k in range(-3,4): a=k*.40; q=np.linspace(0,1,40); L=(.80-.055*k*k)*ech; ruban(T,np.c_[L*q*np.sin(a*(.55+.55*q)),.20*ech+L*q*np.cos(a*(.55+.55*q))],ech*(.020+.080*np.sin(np.pi*q**1.3)**.9),ech*(.09+.03*np.sin(np.pi*q)),g)
    for s in(1,-1): C=np.vstack((np.c_[np.linspace(.05,.36,26)*s*ech,ech*(.10+.02*np.sin(np.linspace(0,3,26)))],spirale((s*.40*ech,.27*ech),.17*ech,1.6,-np.pi/2,s))); ruban(T,C,np.linspace(.055,.028,len(C))*ech,.115*ech,g)
    ruban(T,np.c_[[-.12*ech,.12*ech],[.14*ech]*2],.09*ech,.13*ech,g)
def volute(T,g):      # angle : grande console en S ; s>0 vers l'exterieur du temple
    q=np.linspace(0,1,70); S1=np.c_[-.34+.30*q+.16*np.sin(q*np.pi),.06+.86*q]; C=np.vstack((S1,spirale((.17,.92),.22,1.55,np.pi,-1)[4:])); ruban(T,C,np.r_[np.linspace(.13,.085,70),np.linspace(.085,.035,len(C)-70)],.15,g)
    C=np.vstack((np.c_[np.linspace(-.20,.22,30),.10+.10*np.sin(np.linspace(0,1.5,30))],spirale((.30,.33),.17,1.4,-np.pi/2,1))); ruban(T,C,np.linspace(.08,.03,len(C)),.14,g); ruban(T,spirale((-.36,.24),.15,1.3,-np.pi/2+.4,-1),np.linspace(.06,.026,110),.13,g)
    for k,(a,b,L) in enumerate(((-.16,.95,.46),(-.30,.72,.36),(-.38,.52,.28))): q=np.linspace(0,1,30); ruban(T,np.c_[a-L*.55*q-.05*q*q,b+L*.8*q-.30*L*q**3],.012+.055*np.sin(np.pi*q**1.2)**.9,.10,g)
T=Tas(); B=Pierres()
for c in('av','ar'):
    M=cote(c); g0=lambda X,s,z:M(np.stack((s+X[...,0],OUT-.30+X[...,1],z+X[...,2]),-1).reshape(-1,3)).reshape(X.shape)
    zt=ZT(0)+.10; B.bloc((-.52,OUT-.66,zt-.35),(.52,OUT+.06,zt+.06),.02,.004,M); B.bloc((-.42,OUT-.56,zt+.06),(.42,OUT-.04,zt+.16),.016,.003,M); palme(T,lambda X:g0(X,0,zt+.12),1.12)
    for s in(1,-1):
        y=W+OUT-.42; zt=ZT(y)+.12; B.bloc((s*y-.50,OUT-.70,zt-.30),(s*y+.50,OUT+.08,zt+.08),.02,.004,M); volute(T,lambda X,s=s:g0(np.stack((s*X[...,0],X[...,1],X[...,2]),-1),s*(y-.05),zt+.06))
B.fin('E_acro_socles','E_pierre'); net(T.fin('E_acroteres'),'E_sculpt',True)
# ---------- sculptures du fronton principal
def cap(T,p,q,r0,r1,m=18,ap=1.):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d)+1e-9; d/=L; e=np.array((0,1.,0)) if abs(d[1])<.8 else np.array((1.,0,0)); u=np.cross(d,e); u/=np.linalg.norm(u); v=np.cross(d,u); t=np.linspace(-np.pi/2,np.pi/2,14); pr=[(r0*math.cos(x),r0*math.sin(x)) for x in t if x<=0]+[(r1*math.cos(x),L+r1*math.sin(x)) for x in t if x>=0]; a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; R_=np.array([[max(x,.0005)] for x,_ in pr]); Z=np.array([[y] for _,y in pr]); T.add(p+d*Z[...,None]+(u*np.cos(a)[...,None]*ap+v*np.sin(a)[...,None])*R_[...,None],True,True)
def figure(nom,y0,H,J,robe=0,casque=False,arme=None,dep=.36,mir=1):
    """J : articulations (y,z[,d]) en fraction de taille ; robe : 0 aucune, 1 tunique, 2 longue"""
    D=dict(pel=(0,.52),tho=(0,.71),cou=(0,.82),tet=(0,.905),eg=(-.12,.785),ed=(.12,.785),cg=(-.17,.63),cd=(.17,.63),mg=(-.15,.49,.08),md=(.15,.49,.08),hg=(-.055,.50),hd=(.055,.50),gg=(-.07,.28,.03),gd=(.07,.28,.03),pg=(-.08,.03),pd=(.08,.03)); D.update(J); K={k:np.array((v[0],v[2] if len(v)>2 else 0.,v[1])) for k,v in D.items()}; T=Tas(); c=lambda a,b,r0,r1,ap=1.:cap(T,K[a],K[b],r0,r1,ap=ap)
    c('pel','tho',.088,.112,1.0); cap(T,K['eg'],K['ed'],.056,.056); cap(T,K['tho']+(-.045,.055,.02),K['tho']+(-.02,.06,.015),.052,.050); cap(T,K['tho']+(.045,.055,.02),K['tho']+(.02,.06,.015),.052,.050); c('tho','cou',.085,.044); cap(T,K['cou'],K['tet'],.040,.044); cap(T,K['tet']-(0,-.012,.020),K['tet']+(0,0,.022),.052,.064); cap(T,K['tet']+(0,.050,-.045),K['tet']+(0,.058,-.060),.032,.024); cap(T,K['tet']+(0,.060,.012),K['tet']+(0,.076,-.012),.009,.012)
    for s in'gd':
        c('e'+s,'c'+s,.047,.035); c('c'+s,'m'+s,.036,.025); cap(T,K['m'+s],K['m'+s]+(K['m'+s]-K['c'+s])*.22,.028,.020); c('h'+s,'g'+s,.075,.050); c('g'+s,'p'+s,.052,.029); f_=K['p'+s]; cap(T,f_,f_+np.array((.03*(1 if s=='d' else -1),.075,-.012)),.030,.022)
    if robe:
        a=np.linspace(0,2*np.pi,90,endpoint=False)[None]; q=np.linspace(0,1,40)[:,None]; bas=((K['gg']+K['gd'])/2*.80+K['pel']*.20) if robe==1 else (K['pg']+K['pd'])/2; ec=abs(K['gg'][0]-K['gd'][0])/2 if robe==1 else abs(K['pg'][0]-K['pd'][0])/2; cx=K['pel']+(0,0,.05)+(bas-K['pel']-(0,0,.05-.02))*q[...,None]; R_=.104+(ec*(.62 if robe==1 else .9)+.040)*q**.8+.015*np.sin(a*10+q*1.5+.8*np.sin(a*3))*q**.5+.007*np.sin(a*17+1)*q; T.add(cx+np.stack((R_*np.cos(a),R_*1.0*np.sin(a),.018*np.sin(a*5+1)*q+0*R_),-1),True,True); cap(T,K['pel']+(-.07,0,.055),K['pel']+(.07,0,.055),.066,.066)
        for k in range(4): x=-.06+k*.040; cap(T,K['tho']+(x*1.3,.088,.045-.02*(k%2)),K['pel']+(x*.55,.079,.07),.010,.016)
        if robe==2: q=np.linspace(0,1,12); [cap(T,K['ed']+(K['pel']-(.10,0,.1)-K['ed'])*u0+(0,.095,0),K['ed']+(K['pel']-(.10,0,.1)-K['ed'])*u1+(0,.10,0),.030,.030) for u0,u1 in zip(q[:-1],q[1:])]
    if casque:
        for t in np.linspace(-.5,2.6,16): cap(T,K['tet']+(0,.075*math.cos(t),.02+.075*math.sin(t)),K['tet']+(0,.110*math.cos(t),.02+.128*math.sin(t)),.014,.020)
    else:
        for k in range(26): t,u=rng.uniform(0,2*np.pi),rng.uniform(.1,1.2); p=K['tet']+np.array((math.sin(u)*math.cos(t)*.062,-abs(math.sin(u)*math.sin(t))*.058,.018+.064*math.cos(u))); cap(T,p,p,.022,.022,8)
    if arme=='lance': d=K['md']-K['cd']; p=K['md']; cap(T,p+(-.10,0,-.42),p+(.085,0,.36),.010,.010); cap(T,p+(.085,0,.36),p+(.105,0,.45),.022,.003)
    if arme=='epee': p=K['md']; cap(T,p+(-.02,0,-.03),p+(.10,.02,.25),.014,.007)
    o=T.fin(nom); P=lire(o)*H; P[:,0]*=mir; ecrire(o,P); r_=o.modifiers.new('r','REMESH'); r_.mode='VOXEL'; r_.voxel_size=.0105; r_.use_smooth_shade=True; s_=o.modifiers.new('s','SMOOTH'); s_.factor=.5; s_.iterations=2; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; P=lire(o); P=np.stack((XA1+dep+P[:,1]*.95,YC+y0+P[:,0],ZG+P[:,2]),-1); ecrire(o,P); net(o,'E_sculpt',True); return o
deb=dict(gd=(.13,.30,.06),pd=(.16,.03),gg=(-.09,.27),pg=(-.15,.03)); gen=dict(pel=(0,.36),tho=(.03,.55),cou=(.04,.66),tet=(.05,.745),eg=(-.08,.63),ed=(.15,.63),hg=(-.05,.34),hd=(.05,.34),gd=(.20,.30,.05),pd=(.19,.03),gg=(-.05,.06,.08),pg=(-.26,.04),cg=(-.13,.48),mg=(-.02,.37,.10),cd=(.25,.53,.05),md=(.33,.62,.06)); ass=dict(pel=(-.06,.22),tho=(-.10,.41),cou=(-.10,.52),tet=(-.08,.605),eg=(-.21,.49),ed=(.02,.49),hg=(-.09,.20),hd=(-.02,.20),gd=(.18,.33,.05),pd=(.25,.03),gg=(.13,.20,.10),pg=(.30,.04,.08),cg=(-.27,.34),mg=(-.30,.17),cd=(.10,.38,.06),md=(.19,.42,.07)); cou=dict(pel=(-.12,.10),tho=(-.28,.21),cou=(-.36,.30),tet=(-.41,.375),eg=(-.39,.20),ed=(-.24,.30),hg=(-.10,.08),hd=(-.10,.13),gg=(.13,.09,.06),pg=(.36,.05),gd=(.10,.27),pd=(.27,.05),cg=(-.44,.06),mg=(-.32,.03,.10),cd=(-.10,.29,.06),md=(.03,.26,.08))
ST=[(.62,1.72,{**deb,'cd':(.25,.86),'md':(.22,1.02),'cg':(-.24,.68),'mg':(-.33,.62,.1)},1,True,'lance',1),(-1.98,1.52,{**deb,'cd':(.23,.70,.08),'md':(.34,.74,.1),'cg':(-.20,.64),'mg':(-.10,.55,.12)},2,False,None,1),
 (1.62,1.50,{**deb,'cd':(.22,.66),'md':(.30,.80,.05)},1,True,'epee',-1),(2.42,1.38,{'cd':(.21,.67,.05),'md':(.30,.60,.1)},2,False,None,-1),(-3.02,1.42,gen,1,False,None,1),(3.42,1.36,gen,1,True,'epee',-1),(-4.05,1.28,ass,1,False,None,1),(4.50,1.20,ass,2,False,None,-1),(-5.35,1.24,cou,1,False,None,-1),(5.80,1.16,cou,1,False,None,1)]
for k,(y,H,J,ro,ca_,ar,mi) in enumerate(ST): figure(f'E_fig_{k}',y,H,J,ro,ca_,ar,.36,mi)
T=Tas(); f=lambda X:np.stack((XA1+.24+X[...,2],YC-.72+X[...,0],ZG+.80+X[...,1]),-1); tour(T,dense([(.79,0),(.79,.05),(.76,.075),(.68,.075),(.665,.055)]),110,f); tour(T,[(.67*math.sin(a),.05+.20*math.cos(a)) for a in np.linspace(.005,1.57,24)],110,f)
for k in range(24): a=k*np.pi/12; r0,r1=.16,.60; zz=lambda r:.05+.20*math.sqrt(1-(r/.67)**2); pts=[f(np.array([r*math.cos(a),r*math.sin(a),zz(r)])) for r in np.linspace(r0,r1,7)]; [cap(T,p,q,.012,.012,8) for p,q in zip(pts[:-1],pts[1:])]
for r in(.14,.62): pts=[f(np.array([r*math.cos(a),r*math.sin(a),.05+.20*math.sqrt(1-(r/.67)**2)])) for a in np.linspace(0,2*np.pi,49)]; [cap(T,p,q,.017,.017,8) for p,q in zip(pts[:-1],pts[1:])]
user(T.fin('E_bouclier'),'E_sculpt',sub=1,amp=.8,eclat=.03,it=4)
# ---------- terrain, collines, blocs epars
n=420; u=np.linspace(-1,1,n); u=np.sign(u)*abs(u)**2.1; X,Y=np.meshgrid(6+u*230,u*230,indexing='ij'); r=np.maximum(abs(X-6.3)-21,abs(Y)-12); loin=np.clip(r/40,0,1); Rr=np.hypot(X-6,Y); Z=SOL-.02+.10*(vn(X+300,Y+300,.16,5)-.5)*np.clip(r/3,0,1)+.05*(vn(X+300,Y+300,.7,6)-.5)*np.clip(r/1.5,0,1)+1.0*(vn(X+300,Y+300,.035,7)-.5)*loin; mt=np.clip((Rr-95)/85,0,1); mt=mt*mt*(3-2*mt); rel=sum(vn(X+400,Y+400,f_,20+k)*a_ for k,(f_,a_) in enumerate(((.012,1.),(.026,.5),(.055,.26),(.12,.12),(.25,.05)))); Z+=mt*34*np.clip(rel-.45,0,2)
T=Tas(); T.add(np.stack((X,Y,Z),-1)); net(T.fin('E_terrain'),'sol',True); B=Vieux(27)
for k in range(30):
    s=rng.choice((-1,1)); x=rng.uniform(-24,38); y=s*rng.uniform(14.5,24); 
    if rng.random()<.35: x=rng.choice((-1,1))*rng.uniform(22,30)+6.3; y=rng.choice((-1,1))*rng.uniform(5.5,20)
    w_=rng.uniform(.2,.62,3)*(1,1,.55); a=rng.uniform(0,3.14); t=rng.uniform(-.12,.12)
    def pl(P,x=x,y=y,a=a,t=t): c_,s_=math.cos(a),math.sin(a); z=P[:,2]+t*P[:,0]; return np.stack((x+c_*P[:,0]-s_*P[:,1],y+s_*P[:,0]+c_*P[:,1],SOL+z),-1)
    B.bloc((-w_[0],-w_[1]*.6,-.15),(w_[0],w_[1]*.6,w_[2]),.03,pl,None,1.8)
B.fin('E_blocs','E_pierre')
l=bpy.data.objects.new('E_soleil',bpy.data.lights.new('E_soleil','SUN')); S.collection.objects.link(l); l.data.energy=4.2; l.data.angle=.012; l.data.color=(1,1,1); l.hide_render=True
for o in S.objects:
    if o.name.startswith('E_'): o.hide_render=True     # l'exterieur ne s'active que pour ses vues
print('EXT objets',sum(o.name.startswith('E_') for o in S.objects)); sauve('scene')
