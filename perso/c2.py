exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
O=bpy.data.objects; C0=(0.,.04); te=O['tenue']; do=O['dos']
def grecque(a,b,p=.040,H=.028):
    x=(a%p)/p; y=b/H; e=.13; s=lambda x0,x1,y0,y1:(x>x0)&(x<x1)&(y>y0)&(y<y1)
    return (s(.04,.17,0,1)|s(.04,.86,1-1.3*e,1)|s(.73,.86,.28,1)|s(.42,.86,.28,.28+1.3*e)|s(.42,.55,.28,.68)|s(0,1,0,.114)&(x>.73)|s(0,.17,0,1.3*e))&(y>0)&(y<1)
# --- 8 : tunique d'un seul tenant sur 360 degres
P=lire(do); n0=len(P)-342000; m=np.arange(len(P))>=n0; print('ancienne tunique dos',m.sum(),P[m].min(0).round(3)); supprime(do,m)
P=lire(te); r=np.hypot(P[:,0]-C0[0],P[:,1]-C0[1]); fo=(P[:,1]>.045)|(r>.268); 
ang=np.radians(np.arange(-180,1,15)); Rf=np.array([250,243,238,201,163,153,146,147,159,207,237,250,252])/1000.
n,k=230,1500; a=np.linspace(-np.pi,np.pi,k,endpoint=False); Rt=np.where(a<=0,np.interp(a,ang,Rf),1/np.sqrt((np.cos(a)/.251)**2+(np.sin(a)/.176)**2))
for _ in range(500): Rt=(Rt*2+np.roll(Rt,1)+np.roll(Rt,-1))/4
z0=.895; hem=.707+.005*np.sin(a*9+1)+.003*np.sin(a*23); v=np.linspace(0,1,n)[:,None]; Z=z0-v*(z0-hem); s=np.cumsum(np.hypot(Rt,np.gradient(Rt,a))*2*np.pi/k)
pl=.62*np.sin(a*26+1.6*np.sin(a*4+.5))+.30*np.sin(a*43+1.1*np.sin(a*5)); pl=np.sign(pl)*abs(pl)**.85; am=.0115*ss((.850-Z)/.11)
R=Rt-.0060*ss((Z-.765)/.06)-.0060*ss((Z-.84)/.03)-.014*ss((Z-.85)/.03)+.010*ss((.80-Z)/.09)+am*pl
L=s[-1]; nb=round(L/.044); hh=Z-hem; fr=(grecque(s*(nb*.044/L),hh-.017,p=.044,H=.030)|(abs(hh-.010)<.0018)|(abs(hh-.053)<.0018)).astype(float); fr=lisse2(fr,1)
R=R+fr*.0019; fil=.0025*abs(np.sin(s*420))*(v>.995)
X=np.stack((C0[0]+R*np.cos(a),C0[1]+R*np.sin(a),Z-fil),-1); T=Tas(); Rn=R-.0028; Y=np.stack((C0[0]+Rn*np.cos(a),C0[1]+Rn*np.sin(a),Z),-1); T.add(np.concatenate([X,Y[::-1]]),True); T.fin('tunique'); P=lire(te); aa=np.arctan2(P[:,1]-C0[1],P[:,0]-C0[0]); rs=np.interp(aa,a,Rt,period=2*np.pi); r=np.hypot(P[:,0]-C0[0],P[:,1]-C0[1]); zv=P[:,2]; supprime(te,(((zv<.835)&(r<rs-.012))|((zv<.823)&(r<rs+.030)))&~((P[:,1]>.045)&(r>.262))&~(r>.268))
P=lire(te); aa=np.degrees(np.arctan2(P[:,1]-C0[1],P[:,0]-C0[0])); r=np.hypot(P[:,0]-C0[0],P[:,1]-C0[1]); supprime(te,(aa>10)&(aa<np.where((P[:,2]>1.20)&(P[:,2]<1.37),170,150))&(P[:,2]>np.where((aa>20)&(aa<155),.80,1.05))&(P[:,2]<1.45)&(r<.215))
def ilots(o,mini):
    e=aretes(o); n=len(o.data.vertices); l=np.arange(n)
    while 1:
        a_=np.minimum(l[e[:,0]],l[e[:,1]]); l2=l.copy(); np.minimum.at(l2,e[:,0],a_); np.minimum.at(l2,e[:,1],a_); l2=l2[l2]; l2=l2[l2]
        if (l2==l).all(): break
        l=l2
    c=np.bincount(l,minlength=n)[l]; print('ILOTS',o.name,int((c<mini).sum()),'sommets retires'); supprime(o,c<mini)
# lanieres de cuir de l'avant, refaites comme celles du dos
AG=np.radians(np.arange(-180,1,15)); ZT=np.array((.80,.90,1.0,1.06)); TB=np.array(((246,240,234,199,161,152,146,147,158,205,234,247,250),(222,217,206,186,159,146,144,148,161,188,214,226,234),(196,190,179,161,143,135,133,137,147,165,185,196,202),(186,180,169,153,137,131,129,132,139,151,172,186,192)))/1000.
def Rp(a,z):
    a=np.clip(a,-np.pi,0); z=np.clip(z,.78,1.06); Q=np.stack([np.interp(a,AG,t_) for t_ in TB]); k=np.clip((z-.80)/.10,0,1.999); k=np.where(z>1.0,2+(z-1.0)/.06*.999,k); i=k.astype(int); f=k-i; return np.take_along_axis(Q,i[None],0)[0]*(1-f)+np.take_along_axis(Q,i[None]+1,0)[0]*f
af=np.linspace(-np.pi,0,4000); rf=np.convolve(np.pad(Rp(af,0*af+.9),200,mode='edge'),np.ones(401)/401,'valid'); lf=np.r_[0,np.cumsum(np.hypot(np.diff(rf),rf[1:]*np.diff(af)))]; T=Tas(); nbp=11; l0=np.interp(np.radians(-90),af,lf); pasl=.0455
P=lire(te); aa=np.arctan2(P[:,1]-C0[1],P[:,0]-C0[0]); r=np.hypot(P[:,0]-C0[0],P[:,1]-C0[1]); supprime(te,(P[:,2]<np.where(aa>-.70,.888,.860))&(aa<0)&(aa>-np.pi)&(r<Rp(aa,P[:,2])+np.interp(np.degrees(aa),(-140,-132,-124,-45,-32,-8,-2),(.0045,.010,.015,.015,.023,.021,.015)))); gr=O['gravures']; supprime(gr,lire(gr)[:,2]<1.040)
P=lire(te); aa=np.arctan2(P[:,1]-C0[1],P[:,0]-C0[0]); r=np.hypot(P[:,0]-C0[0],P[:,1]-C0[1]); rp=Rp(aa,P[:,2]); w_=ss((1.05-P[:,2])/.03)*(aa>-.80)*(aa<-.03)*ss((aa+.80)/.06)*ss((rp+.030-r)/.012)*(r>rp-.02)*(P[:,2]<1.05); rn_=np.minimum(r,rp+.001-.007*ss((.93-P[:,2])/.04)); k_=1+w_*(rn_/r-1); P[:,0]=C0[0]+(P[:,0]-C0[0])*k_; P[:,1]=C0[1]+(P[:,1]-C0[1])*k_; ecrire(te,P)
for i in range(-(nbp//2),nbp//2+1):
    n_,m_=150,51; v,u=np.meshgrid(np.linspace(0,1,n_),np.linspace(-1,1,m_),indexing='ij'); z1,z0=1.064,.805+(.012 if i%2 else 0)-.004*(i==0); po=.027*(1-abs(u)); z=z1-v*(z1-z0-.027+po); la=.0205*(.80+.24*v); th_=np.interp(l0+i*pasl*(.80+.22*v)+u*la,lf,af); R_=Rp(th_,z); R_=lisse2(R_,12,False)
    e_=np.minimum((1-abs(u))*la,(z-(z0+.027-po))*.80); rel=.0016*ss((e_-.0022)/.0010)*ss((.0060-e_)/.0010); rel+=.0010*(abs(np.sin(z*420))>.55)*(e_>.0072)*(e_<.0084)*0; q=np.hypot(u*la,z-(z0+.037)); rel+=.0050*np.sqrt(np.clip(1-(q/.0072)**2,0,1))+.0012*ss((.0105-q)/.001)*ss((q-.0078)/.001)
    if abs(i)<=2:
        dz=z-(.955-.006*abs(i)); lo_=abs(u*la)/.0092+abs(dz)/.0150; rel+=.0019*ss((lo_-.80)/.06)*ss((1.06-lo_)/.06)+.0024*np.sqrt(np.clip(1-(np.hypot(u*la,dz)/.0030)**2,0,1))
    bomb=.0022*(1-u**2); pousse=.0065+(.0022 if i%2 else 0)+.0030*ss((v-.75)/.25)*np.sin(i*2.3)**2; pousse=pousse-.018*(1-ss(v/.06)); q_=R_+bomb+rel+pousse; X=np.stack((C0[0]+q_*np.cos(th_),C0[1]+q_*np.sin(th_),z),-1); N=np.stack((np.cos(th_),np.sin(th_),0*z),-1); dalle(T,X,N,.0050)
T.fin('lanieres_avant')
ilots(te,2500)
# --- 10,12,15 : dos de la tunique, blouse au-dessus de la ceinture
bt=arbre(te); bc=arbre('cape'); bd=arbre('dos'); bq=arbre('carquois')
k=720; a=np.linspace(np.radians(-30),np.radians(210),k); zs=np.linspace(1.045,1.500,300); Z,A_=np.meshgrid(zs,a,indexing='ij')
ax=np.interp(zs,(1.045,1.12,1.165,1.22,1.30,1.40,1.47,1.5),(.186,.196,.194,.178,.172,.174,.168,.150))[:,None]; ay=np.interp(zs,(1.045,1.12,1.165,1.22,1.30,1.40,1.47,1.5),(.140,.150,.142,.112,.090,.090,.086,.075))[:,None]
q=.86; R=(np.abs(np.cos(a)/ax)**(2/q)+np.abs(np.sin(a)/ay)**(2/q))**(-q/2); R=lisse2(R,10,False)
st=6; PE=(6,174); lim=np.full(Z[::st,::st].shape,9.); mini=np.zeros(lim.shape); dga=np.degrees(a)
for i in range(lim.shape[0]):
    for j in range(lim.shape[1]):
        z,an=Z[i*st,j*st],a[j*st]; d=V((math.cos(an),math.sin(an),0)); o=V((*C0,z))
        for b,mg in((bc,.007),(bq,.006)):
            h=b.ray_cast(o+d*.06,d)
            if h[0]: lim[i,j]=min(lim[i,j],.06+h[3]-mg)
        h=bd.ray_cast(o+d*.10,d) if z<1.136 else (None,)
        if h[0]: lim[i,j]=min(lim[i,j],.10+h[3]-.003-.010*(z<1.10))
        h=bt.ray_cast(o+d*.45,-d)
        if h[0]: mini[i,j]=.45-h[3]
dedans=(dga[::st]>PE[0]-1)&(dga[::st]<PE[1]+1); plaf=np.where(z_:=Z[::st,::st]<1.13,.212,.200); m2=np.where(dedans&(mini<plaf),mini+.005,0); m2=morpho(m2,np.maximum,1,False)
def etire(q): q=np.array([np.interp(np.arange(k)/st,np.arange(q.shape[1]),r_) for r_ in q]); return np.array([np.interp(np.arange(300)/st,np.arange(q.shape[0]),r_) for r_ in q.T]).T
lim,m2=etire(morpho(lim,np.minimum,1,False)),etire(lisse2(m2,2,False)*dedans); u=a*.17
pli=.0042*np.sin(u*80+Z*9+1.5*np.sin(Z*16+a*2))*(.45+.55*G_(-((Z-1.15)/.07)**2))+.0032*np.sin((Z*48+a*6+1.2*np.sin(a*5)))*ss((1.40-Z)/.2)+.0022*np.sin(Z*38-a*15)
R=np.minimum(np.maximum(lisse2(np.maximum(R,m2),8,False)+pli,m2),lim); R=lisse2(R,4,False); av=1-ss((dga-PE[0]+3)/3)*ss((PE[1]+3-dga)/3); R=R*(1-av)+np.minimum(R,.140)*av; R-=.02*ss((Z-1.44)/.06)
X=np.stack((C0[0]+R*np.cos(a),C0[1]+R*np.sin(a),Z),-1); T=Tas(); T.add(X); T.fin('dos_lin'); Rd=R.copy(); print('DOS_LIN y max',X[...,1].max().round(3))
def sur_dos(an,z): i=np.clip((z-zs[0])/(zs[-1]-zs[0])*299,0,298.99); j=np.clip((an-a[0])/(a[-1]-a[0])*(k-1),0,k-1.01); p,q_=int(i),int(j); f,g=i-p,j-q_; return (Rd[p,q_]*(1-g)+Rd[p,q_+1]*g)*(1-f)+(Rd[p+1,q_]*(1-g)+Rd[p+1,q_+1]*g)*f
# baudrier dans le dos : du flanc droit a l'epaule gauche, sous le carquois
T=Tas(); n=140; aa=np.interp(np.linspace(0,1,n),(0,.25,.6,1),np.radians((177,155,120,62))); zz=np.interp(np.linspace(0,1,n),(0,.25,.6,1),(1.228,1.262,1.365,1.485))
for _ in range(60): aa[1:-1]=(aa[:-2]+2*aa[1:-1]+aa[2:])/4; zz[1:-1]=(zz[:-2]+2*zz[1:-1]+zz[2:])/4
rr=np.array([max(sur_dos(x,z+dz) for dz in(-.012,0,.012)) for x,z in zip(aa,zz)]); rr=np.convolve(np.pad(rr,8,mode='edge'),np.ones(17)/17,'valid'); C=np.stack((C0[0]+rr*np.cos(aa),C0[1]+rr*np.sin(aa),zz),-1); N=np.stack((np.cos(aa),np.sin(aa),0*aa),-1); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; B=np.cross(N,t); w=np.linspace(-1,1,25); rel=.0030+.0012*(abs(w)>.80)*(abs(w)<.98)-.0008*(abs(abs(w)-.68)<.05)*1.
dalle(T,C[:,None]+B[:,None]*(w*.0165)[:,None]+N[:,None]*rel[:,None],np.repeat(N[:,None],25,1),.006); T.fin('baudrier_dos')
def bande(T,C,N,larg,e,bord=True,m=25):
    t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; B=np.cross(N,t); B/=np.linalg.norm(B,axis=1)[:,None]+1e-9; w=np.linspace(-1,1,m); rel=e*.65+e*.35*(abs(w)>.62)*(abs(w)<.95) if bord else e*np.sqrt(1-.8*w**2); dalle(T,C[:,None]+B[:,None]*(w*larg)[:,None]+N[:,None]*rel[:,None],np.repeat(N[:,None],m,1),e+.004)
T=Tas(); bt0=bt; bt=arbre(te,'dos_lin')                                   # bordure des flancs de la cuirasse
for g_ in PE:
    zc_=np.linspace(1.085,1.335,90); an=math.radians(g_); d=np.array((math.cos(an),math.sin(an),0)); C=[]
    for z in zc_:
        c=[]
        for dg in(-5,-3,0,3,5):
            q=math.radians(g_+dg); dd=V((math.cos(q),math.sin(q),0)); h=bt.ray_cast(V((*C0,z))+dd*.45,-dd); c.append(min(.45-h[3],.205) if h[0] else .16)
        C.append(max(c))
    C=np.convolve(np.pad(C,10,mode='edge'),np.ones(21)/21,'valid'); C=C+.0045; bande(T,np.c_[C0[0]+C*d[0],C0[1]+C*d[1],zc_],np.repeat(d[None],90,0),.013,.0050)
bt=bt0
# 13 : bordure des emmanchures
for sg in(1,-1):
    cy,cz=.050,1.415; t=np.linspace(0,2*np.pi,72,endpoint=False); ro=np.zeros(72); xx=np.zeros(72)
    for q_,a_ in enumerate(t):
        ro[q_]=.15; xx[q_]=np.nan
        for rho in np.arange(.02,.15,.0025):
            h=bt.ray_cast(V((sg*.32,cy+rho*math.cos(a_),cz+rho*math.sin(a_))),V((-sg,0,0)))
            if h[0] and h[0].x*sg>.105: ro[q_]=rho; xx[q_]=h[0].x*sg; break
    print('EMMANCHURE',sg,ro.round(3)[::4],xx.round(3)[::4]); ok=~np.isnan(xx)&(np.sin(t)<.55); 
    ro=np.interp(np.arange(-72,144),np.concatenate([np.where(ok)[0]+72*b_ for b_ in(-1,0,1)]),np.tile(ro[ok],3)); xx=np.interp(np.arange(-72,144),np.concatenate([np.where(ok)[0]+72*b_ for b_ in(-1,0,1)]),np.tile(xx[ok],3)); K=G_(-(np.arange(-9,10)/4.)**2); K/=K.sum(); ro,xx=[np.convolve(q,K,'same')[72:144] for q in(ro,xx)]
    tt=np.linspace(-np.pi-.55,.55,160); C=np.c_[sg*(.0030+np.interp(tt,t,xx,period=2*np.pi)),cy+(np.interp(tt,t,ro,period=2*np.pi)+.004)*np.cos(tt),cz+(np.interp(tt,t,ro,period=2*np.pi)+.004)*np.sin(tt)]; bande(T,C,np.repeat(np.array(((sg*1.,0,0),)),160,0)*np.array((1,1,1))+np.c_[0*tt,-.25*np.cos(tt),-.25*np.sin(tt)],.0095,.0052)
T.fin('bordures_cuirasse')
# --- 13,16 : manches de lin
def manche(nom,br,sg,A,E,L,haut):
    A,E=np.array(A),np.array(E); d=(E-A)/np.linalg.norm(E-A); bv=arbre(br,'peau_'+br[-1]); t=np.linspace(0,2*np.pi,360,endpoint=False); U=np.linspace(0,1,150); e2=np.array((0,1.,0)); e2-=d*(e2@d); e2/=np.linalg.norm(e2); e3=np.cross(d,e2); e3*=np.sign(e3[2]); X=np.zeros((150,360,3)); D_=np.cos(t)[:,None]*e2+np.sin(t)[:,None]*e3
    Rb=np.zeros((40,360)); sb=np.linspace(.0,.13,40)
    for i,s_ in enumerate(sb):
        for j in range(0,360,3):
            h=bv.ray_cast(V(A+d*s_+D_[j]*.14),V(-D_[j])); Rb[i,j]=min(.14-h[3],.085) if h[0] and h[3]<.13 else np.nan
    Rb=Rb[:,::3]
    ok_=~np.all(np.isnan(Rb),1); i0_=np.where(ok_)[0][0]; Rb[:i0_]=Rb[i0_]; i1_=np.where(ok_)[0][-1]; Rb[i1_:]=Rb[i1_]
    md=np.nanmedian(Rb,axis=1)[:,None]; Rb=np.where(np.isnan(Rb),md,Rb); Rb=lisse2(morpho(Rb,np.maximum,2),12)
    Rb=np.array([np.interp(np.arange(360)/3,np.arange(121),np.r_[q,q[:1]]) for q in Rb]); bas=np.clip(-np.sin(t),0,1); ho=np.clip(np.sin(t),0,1)
    for i,u_ in enumerate(U):
        s_=-.045+u_*(.045+L)+0; long_=1+.0*bas; f=ss((s_+.045)/.075); r1=np.array([np.interp(max(s_,.0),sb,Rb[:,j]) for j in range(0,360,3)]); r1=np.interp(np.arange(360)/3,np.arange(121),np.r_[r1,r1[:1]])
        ouv=ss((s_-.01)/L); pl=.5*np.sin(t*9+3*u_+1.2*np.sin(t*2))+.35*np.sin(t*17+2*u_); r1=r1+.007+.017*bas*ouv+.0035*pl*(.35+ouv)*(1-.55*ho)
        r0=1/np.sqrt((np.cos(t)/.066)**2+(np.sin(t)/np.where(np.sin(t)<0,.128,.060))**2)+.0045*np.sin(t*11+1)      # couvre l'emmanchure
        r_=r0*(1-f)+r1*f
        if haut: r_=np.where(np.sin(t)>-.15,r_-.026*ss((np.sin(t)+.15)/.35),r_)
        X[i]=A+d*(s_+.002*np.sin(t*7)*u_**3+.006*bas*u_**3)[:,None]+D_*r_[:,None]
    ferm=np.concatenate([X,(X[::-1]+0)]); c=A+d*np.linspace(-.045,L,150)[:,None]; Y=X-(X-c[:,None])/np.linalg.norm(X-c[:,None],axis=-1,keepdims=True)*.0028; T=Tas(); T.add(np.concatenate([X,Y[::-1]]),True); T.fin(nom); cu=Tas(); cu.add(np.array([A+d*q+D_*(np.maximum(Rb[13:16].mean(0),.03)*g)[:,None] for q,g in((-.075,.70),(-.03,.90),(.01,.97),(.04,.985))]),True,True); cu.fin('attache_'+br[-1]); print(nom,X.reshape(-1,3).min(0).round(3),X.reshape(-1,3).max(0).round(3))
manche('manche_d','bras_d',-1,(-.158,.080,1.480),(-.408,.088,1.552),.098,False)
manche('manche_g','bras_g',1,(.158,.078,1.482),(.387,.012,1.487),.075,True)
# --- 20,21 : empiecement de lin, du cou a l'epaule droite
def coque(noms,xs,th,yc,zc,st=4,ferme=3,li=18):
    bv=arbre(*noms); nt,nx=len(th),len(xs); xi=np.linspace(0,nx-1,nx//st+1).astype(int); ti=np.linspace(0,nt-1,nt//st+1).astype(int); Rg=np.zeros((len(ti),len(xi)))
    for p,i in enumerate(ti):
        for q_,j in enumerate(xi):
            d=V((0,math.sin(th[i]),math.cos(th[i]))); h=bv.ray_cast(V((xs[j],yc[j],zc[j]))+d*.22,-d); Rg[p,q_]=.22-h[3] if h[0] and h[3]<.19 else np.nan
    Rg=np.where(np.isnan(Rg),np.nanmedian(Rg,axis=0)[None],Rg); Rg=lisse2(morpho(morpho(Rg,np.maximum,ferme,False),np.minimum,max(0,ferme-2),False),li,False)
    R=np.array([np.interp(np.arange(nx),xi,r_) for r_ in Rg]); return np.array([np.interp(np.arange(nt),ti,r_) for r_ in R.T]).T
def lx_(xs,a,b,n=60): return np.convolve(np.pad(np.interp(xs,a,b),n,mode='edge'),np.ones(2*n+1)/(2*n+1),'valid')
xs=np.linspace(-.172,.100,380); th=np.radians(np.linspace(-20,112,260)); yc=np.full(380,.052); zc=np.full(380,1.440); R=coque(('tenue','dos_lin','torse_dessous'),xs,th,yc,zc); dg=np.degrees(th)[:,None]; deb=lx_(xs,(-.17,-.085,-.06,-.03,.03,.07,.1),(-12,-10,12,40,42,24,10),25); w=(dg-deb)/(106-deb); ux=np.linspace(0,1,380); fo=.0032*np.sin(ux*40+3*w+1.3*np.sin(w*6))+.0024*np.sin(ux*23-7*w); enc=.0035*G_(-((w-.03)/.022)**2)
bo=ss((w+.035)/.04)*ss((1-w)/.10)*ss(ux/.05)*ss((1-ux)/.05); R=R+(.006+fo*ss(w/.2)+enc)*bo-.012*(1-bo); X=np.stack((np.repeat(xs[None],260,0),yc+R*np.sin(th)[:,None],zc+R*np.cos(th)[:,None]),-1); print('EMPIECEMENT z',X[...,2].max().round(3),'y',X[...,1].max().round(3)); T=Tas(); T.add(X); T.fin('empiecement')
# --- 14 : drape roule sur l'epaule, de la fibule au milieu du dos
bv=arbre('cape','tenue','bras_g','dos_lin','manche_g','empiecement'); nx,nt=460,300; xs=np.linspace(-.030,.300,nx); th=np.radians(np.linspace(-46,128,nt)); lx=lambda *v:(lambda q:np.convolve(np.pad(q,60,mode='edge'),np.ones(121)/121,'valid'))(np.interp(xs,v[0],v[1])); yc=lx((-.03,.1,.3),(.055,.050,.052)); zc=lx((-.03,.12,.2,.3),(1.455,1.455,1.448,1.440)); st=4; Rg=np.zeros((nt//st+1,nx//st+1)); xi=np.linspace(0,nx-1,Rg.shape[1]).astype(int); ti=np.linspace(0,nt-1,Rg.shape[0]).astype(int)
for p,i in enumerate(ti):
    for q_,j in enumerate(xi):
        d=V((0,math.sin(th[i]),math.cos(th[i]))); h=bv.ray_cast(V((xs[j],yc[j],zc[j]))+d*.22,-d); Rg[p,q_]=.22-h[3] if h[0] and h[3]<.18 else np.nan
Rg=np.where(np.isnan(Rg),np.nanmedian(Rg,axis=0)[None],Rg); Rg=lisse2(morpho(Rg,np.maximum,6,False),45,False); print('EPAULE rayon',Rg.min().round(3),Rg.max().round(3))
R=np.array([np.interp(np.arange(nx),xi,r_) for r_ in Rg]); R=np.array([np.interp(np.arange(nt),ti,r_) for r_ in R.T]).T
ux=np.linspace(0,1,nx); dg=np.degrees(th)[:,None]; deb=lx((-.03,.03,.08,.13,.3),(66,50,16,-10,2)); fin_=lx((-.03,.03,.12,.20,.27,.3),(86,100,116,110,92,80)); w=np.clip((dg-deb)/(fin_-deb),-.15,1.15); w_=np.clip(w,0,1)
ph=6.3*w_+.55*np.sin(ux*3.2+.6)*w_*(1-w_)*4*.45+.22*np.sin(ux*8+2.5*w_)+.10*np.sin(ux*15-3*w_)
pr=lambda q:np.sqrt(np.clip(1-(2*(q%1)-1)**2,0,1)); a1=.74+.26*np.sin(ph*1.3+ux*5.0); H=.003+.0125*pr(ph)*a1+.0030*pr(ph*2.0+.35+.5*np.sin(ux*6))*(1-a1*.6); H=lisse2(H,6,False)
bo=ss((w+.02)/.09)*ss((1.03-w)/.07)*ss(ux/.06)*ss((1-ux)/.16); R=R+H*bo-.014*(1-bo)-.030*ss((ux-.84)/.16)-.030*ss((-.05-w)/.09)
X=np.stack((np.repeat(xs[None],nt,0),yc+R*np.sin(th)[:,None],zc+R*np.cos(th)[:,None]),-1); print('DRAPE',X.reshape(-1,3).min(0).round(3),X.reshape(-1,3).max(0).round(3)); T=Tas(); T.add(X); T.fin('drape_epaule')
# --- 11 : ceinture d'etoffe nouee a la hanche : plis souples qui partent du noeud
P=lire(te); x,y,z=P.T; w=ss((-.158-x)/.02)*ss((z-.80)/.02)*ss((1.13-z)/.03); e=aretes(te); P=lap(P,e,w,14); N=normales(te).copy(); N=lap(N,e,np.ones(len(P)),12); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
q=P[w>.5]; print('ETOFFE',q.min(0).round(3),q.max(0).round(3)); x,y,z=P.T; zb=.965; h=np.where(z>zb,np.clip((1.125-z)/.16,0,1),np.clip((zb-z)/.13,0,1)); cyo=np.interp(z,(.80,.95,1.0,1.12),(.02,.015,.0,.0)); an=np.arctan2(y-cyo,-(x+.17)); ph=an*5.5+.9*np.sin(z*31)+.5*np.sin(an*3+z*17); f=(1-abs(np.sin(ph))**1.0*1.6); P=P+N*(w*.0042*f*ss(h/.25)*ss((1.02-h)/.10))[:,None]; ecrire(te,lap(P,e,w,2))
sauve('s2')
