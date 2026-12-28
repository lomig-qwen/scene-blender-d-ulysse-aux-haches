exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
AY,AZ=-.10,1.59; xs=[1.55+.46*i for i in range(12)]
for o in list(S.objects):
    k=o.name.split('.')[0]
    if k in('oeil','lame') or (k=='l' and o.name!='l.001'): bpy.data.objects.remove(o)
T=Tas(); f=lambda u,x:np.exp(-(u/x)**2)
# anneau : meme ouverture que l'ancien (rayon libre 47 mm)
n,m=160,40; a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,2*np.pi,m,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij'); q=np.sign(np.cos(B))*abs(np.cos(B))**.75; w=np.sign(np.sin(B))*abs(np.sin(B))**.75; gor=-.0022*f(abs(np.sin(B))-1,.10)*0; rr=.0590+.0120*q; xx=.0165*w+.0012*np.sign(w)*(abs(abs(q)-.55)<.14)
X=np.stack((xx,rr*np.cos(A),rr*np.sin(A)),-1); X=np.concatenate([X,X[:1]]); T.add(X,True)
# lames courbes a tranchant
ns,nt=170,230; s=np.linspace(0,1,ns)[:,None]; t=np.linspace(-1,1,nt)[None]
u0=.066; ue=.262-.040*t**2; hs=.030+.138*(s**2.1); U=u0+s*(ue-u0); Wv=t*hs*(1-.0*s); d=(1-s)*(ue-u0); ep=np.interp(s,(0,.25,.7,1),(.0140,.0090,.0062,.0050))*np.ones_like(t); biseau=np.clip(d/.026,0,1); e=ep*(.05+.95*biseau**.85); bo=(1-abs(t))*hs; e=e+.0016*ss((.0085-bo)/.0015)*(d>.028); e=e*np.clip(bo/.0022+.25,0,1)**.5
def dist(P): P=np.asarray(P); q=np.full(U.shape,9.); 
def dist(P):
    P=np.asarray(P); q=np.full(U.shape,9.)
    for p in P: q=np.minimum(q,np.hypot(U-p[0],Wv-p[1]))
    return q
v=np.linspace(0,1,70); L=[]
for sg in(-1,1):
    k=2*np.pi*1.45*v; r=.021*(1-.86*v); c=(.170,sg*.040); L.append(np.c_[c[0]+r*np.cos(np.pi+sg*0-sg*k),c[1]+r*np.sin(np.pi-sg*k)]); L.append(np.c_[np.interp(v,(0,1),(.092,.149)),sg*(.004+.036*v**1.5)])
L.append(np.c_[np.interp(v,(0,1),(.092,.205)),0*v])
g=np.minimum.reduce([dist(p) for p in L]); e=e-.0011*np.clip(1.5-g/.0014,0,1)-.0010*np.clip(1.5-abs(d-.034)/.0010,0,1)-.0010*np.clip(1.5-abs(d-.040)/.0010,0,1)
ro=np.hypot(U-.206,Wv); e=e+.0016*np.sqrt(np.clip(1-(ro/.0065)**2,0,1)); e=np.maximum(e,.0003); e=e+.00025*np.sin(U*210+3*np.sin(Wv*90))*np.sin(Wv*230+2*np.sin(U*110))*biseau
for sg in(1,-1):
    P1=np.stack((e,sg*U,Wv),-1); P2=np.stack((-e,sg*U,Wv),-1); P1=np.concatenate([P1,P2[:,::-1]],1); T.add(P1,True); T.add(np.stack((P1[0,:nt],P1[0,nt:][::-1]))); T.add(np.stack((P1[-1,:nt],P1[-1,nt:][::-1])))
    c=np.array([(0,sg*y,0) for y in np.linspace(.062,.074,12)]); t_=np.linspace(0,2*np.pi,48,endpoint=False); T.add(np.array([(np.c_[.0165*np.cos(t_),0*t_+c_[1],.034*np.sin(t_)*1.])*(1,1,1) for c_ in c]),True,True)
# douille cerclee et manche tourne, legerement ovale
t_=np.linspace(0,2*np.pi,72,endpoint=False); z=[]; r=[]
z=np.r_[np.linspace(-1.59,-.128,240),np.linspace(-.127,-.060,60)]; r=np.where(z<-.1275,.0195+.0022*np.sin((z+1.59)*2.3)+.0018*f(z+.80,.25),.0262+.0035*np.clip((z+.127)/.067,0,1))
for zc in(-.120,-.112,-.072): r=r+.0030*f(z-zc,.0028)
cu=(z>-.92)&(z<-.66); r=r+np.where(cu,.0022+.0011*abs(np.sin((z+.92)*np.pi/.0105)),0); veine=np.where((~cu)&(z<-.128),1,0)[:,None]*(.00006*np.sin(t_*9+3*np.sin(z[:,None]*7))+.00012*np.sin(t_*29+5*np.sin(z[:,None]*4)))
R=r[:,None]+veine; T.add(np.stack((R*np.cos(t_)*1.0,R*np.sin(t_)*1.12,np.repeat(z[:,None],72,1)),-1),True,True)
o=T.fin('oeil'); o.location=(xs[0],AY,AZ); rng=np.random.default_rng(3)
for i,x in enumerate(xs[1:]): q=o.copy(); q.location=(x,AY,AZ); q.name=f'oeil.{i+1:03d}'; S.collection.objects.link(q)
P=lire(o); print('LIBRE',np.hypot(P[:,1],P[:,2]).min().round(4),'sommets',len(P)); # --- finitions : lisere de ceinture, encolure, conque de l'oreille
liss=lambda q,n:np.convolve(np.pad(q,n,mode='edge'),np.ones(2*n+1)/(2*n+1),'valid')
def cordon(nom,C,ray,bout=.0):
    n=len(C); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; r0=np.array((0,0,1.)); N=np.cross(t,r0); N/=np.linalg.norm(N,axis=1)[:,None]; B=np.cross(N,t); q=np.linspace(0,2*np.pi,20,endpoint=False); f=np.sqrt(np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/8,.02,1)); T=Tas(); T.add(C[:,None]+(N[:,None]*np.cos(q)[None,:,None]+B[:,None]*np.sin(q)[None,:,None])*(ray*f)[:,None,None],True); T.fin(nom)
bdo=arbre('dos'); aa=np.radians(np.linspace(38,173,260)); rr=np.full(260,np.nan)
for i,a in enumerate(aa):
    d=V((math.cos(a),math.sin(a),0)); h=bdo.ray_cast(V((0,.04,1.114))+d*.10,d); b_=None
    if h[0] and h[3]<.13: rr[i]=.10+h[3]
ok=~np.isnan(rr); print('LISERE',int(ok.sum()),np.nanmin(rr).round(3),np.nanmax(rr).round(3)); med=np.interp(aa,aa[ok],rr[ok]); med=np.array([np.median(med[max(0,i-9):i+10]) for i in range(260)]); med=liss(med,12)
cordon('lisere_ceinture',np.c_[med*np.cos(aa),.04+med*np.sin(aa),np.full(260,1.1245)],.0066)
bg=arbre('gorge'); bt=arbre('tenue'); aa=np.radians(np.linspace(-118,-50,240)); zc=np.full(240,np.nan); rc=np.full(240,np.nan)
for i,a in enumerate(aa):
    d=V((math.cos(a),math.sin(a),0))
    for z in np.arange(1.585,1.49,-.0015):
        o=V((0,.05,z)); hg=bg.ray_cast(o+d*.16,-d); ht=bt.ray_cast(o+d*.16,-d)
        if hg[0] and ht[0] and ht[3]<hg[3]-.0008: zc[i]=z; rc[i]=.16-hg[3]; break
ok=~np.isnan(zc); print('ENCOLURE',int(ok.sum()),zc[::20].round(3),rc[::20].round(3)); q=np.arange(240); zc=np.interp(q,q[ok],zc[ok]); rc=np.interp(q,q[ok],rc[ok]); zc=np.array([np.median(zc[max(0,i-12):i+13]) for i in q]); zc=liss(zc,14)
for i,a in enumerate(aa):
    d=V((math.cos(a),math.sin(a),0)); o=V((0,.05,zc[i]-.002)); h=[b.ray_cast(o+d*.16,-d) for b in(bg,bt)]; rc[i]=max([.16-x[3] for x in h if x[0]] or [rc[i]])
rc=np.array([np.median(rc[max(0,i-9):i+10]) for i in q]); cordon('encolure',np.c_[liss(rc,8)*np.cos(aa)+0,.05+liss(rc,8)*np.sin(aa),zc-.002]-np.c_[np.cos(aa),np.sin(aa),0*aa]*(.012*(1-ss(np.minimum(np.arange(240),np.arange(240)[::-1])/26.)))[:,None],.0042)
t,p=np.meshgrid(np.linspace(0,2*np.pi,48,endpoint=False),np.linspace(.02,3.12,30)); T=Tas(); T.add(np.stack((.0345+.0065*np.sin(p)*np.cos(t),.0880+.0050*np.sin(p)*np.sin(t),1.6985+.0095*np.cos(p)),-1),True); T.fin('conque')
# creux sous la machoire comble par l'interieur, sans toucher a la barbe
te=bpy.data.objects['tete']; P=lire(te); supprime(te,(P[:,0]<.0815)&(P[:,0]>.040)&(P[:,2]<1.6232)&(P[:,1]>-.030)&(P[:,1]<.078))
t,p=np.meshgrid(np.linspace(0,2*np.pi,96,endpoint=False),np.linspace(.02,3.12,60)); T=Tas(); T.add(np.stack((.072+.027*np.sin(p)*np.cos(t),.020+.029*np.sin(p)*np.sin(t),1.634+.0118*np.cos(p)),-1),True); T.fin('sous_menton')
sauve('scene')
