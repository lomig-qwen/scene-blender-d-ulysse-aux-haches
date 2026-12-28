
# motifs en relief projetes : trait = (points 2D, largeur(t), hauteur)
VV,FF=[],[]
def arbre(o): return BVHTree.FromPolygons(lire(o).tolist(),[p.vertices[:] for p in o.data.polygons])
def trait(bvh,F,pts,w,h,n=None,ferme=False):
    """F(u,v)->(origine,direction) du rayon ; pts en metres"""
    p=np.array(pts,float); 
    if ferme: p=np.r_[p,p[:1]]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=n or max(8,int(s[-1]/.0018)); t=np.unique(np.r_[np.linspace(0,s[-1],n),s]); p=np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
    T=np.gradient(p,t,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; B=np.c_[-T[:,1],T[:,0]]; W=np.array([w(x) if callable(w) else w for x in t/s[-1]]); k=np.linspace(-1,1,9); base=sum(map(len,VV)); R=[]; last=None
    for i in range(len(t)):
        for a in k:
            q=p[i]+B[i]*a*W[i]; o,d=F(*q); H=bvh.ray_cast(o,d)
            pos=H[0] if H[0] is not None else last
            if pos is None: return
            last=pos; hh=h*(1-a**4)*min(1,W[i]/.0012)-.0012*(abs(a)>.99); R.append(tuple(pos-d*hh))
    VV.append(R); m=len(k)
    for i in range(len(t)-1):
        for a in range(m-1): b=base+i*m+a; FF.append((b,b+1,b+m+1,b+m))
feuille=lambda t:max(1e-5,math.sin(math.pi*min(1,t**.8))**.9)
def laurier(bv,F,o,ang,L,n=7,lf=.022,lw=.0042,h=.0022,courbe=.6):
    a=np.linspace(0,1,24); th=ang+courbe*(a-.3); st=np.cumsum(np.c_[np.cos(th),np.sin(th)]*L/24,axis=0)+o; trait(bv,F,st,.0011,h*.8)
    for i in range(n):
        q=(i+.7)/n; c=np.array([np.interp(q,a,st[:,0]),np.interp(q,a,st[:,1])]); g=np.interp(q,a,th); e=lf*(1.1-.45*q)
        for sg in(-1,1):
            f=g+sg*.62; x=np.linspace(0,1,9); trait(bv,F,c+np.c_[np.cos(f-sg*.35*x),np.sin(f-sg*.35*x)]*(x*e)[:,None],lambda t,e=e:lw*e/lf*feuille(t),h)
    trait(bv,F,st[-1]+np.c_[np.cos(th[-1])*np.linspace(0,lf*.7,8),np.sin(th[-1])*np.linspace(0,lf*.7,8)],lambda t:lw*.7*feuille(t),h)
def meandre(bv,F,c,n,p,h2,w,h,courbe=0):
    """grecque : n motifs de pas p, demi-hauteur h2"""
    L=n*p
    for i in range(n):
        x=-L/2+i*p; m=np.array([(0,-1),(0,1),(.82,1),(.82,-.35),(.42,-.35),(.42,.3)])*(p*.98,h2)+(x+p*.06,0); m=np.r_[m,[]] if 0 else m
        m[:,1]+=courbe*(1-(2*m[:,0]/L)**2); trait(bv,F,m+c,w,h)
    for sg in(-1,1):
        x=np.linspace(-L/2-.003,L/2+.003,30); trait(bv,F,np.c_[x,sg*(h2+w*3)+courbe*(1-(2*x/L)**2)]+c,w*.9,h)
cer=lambda c,r,n=40:np.c_[np.cos(np.linspace(0,2*np.pi,n)),np.sin(np.linspace(0,2*np.pi,n))]*r+c
def rivet(bv,F,c,r,h): trait(bv,F,np.array([c-np.array((r,0)),c+np.array((r,0))]),lambda t:max(1e-5,r*math.sqrt(max(0,1-(2*t-1)**2))),h,n=9)
import math
# --- repere image de la tenue -> monde
def im(u,v):
    zz=1-2*v/1000; xx=(u-338)/500; kk=np.interp(zz,[-1,-.3,.1,.35,.6,1],[.42,.42,.43,.46,.475,.475]); x0=np.interp(zz,[-1,0,.3,1],[0,-.02,-.035,-.02]); kk+=(.15 if xx>x0 else .05)*float(ss((-zz-.12)/.75))
    return np.array(((xx-x0)*kk,np.interp(zz,[-1,-.97,0,.95,1.0],[.652,.665,1.065,1.600,1.622])))
Ft=lambda u,v:(V((u,-1,v)),V((0,1,0))); bt=arbre(t)
# boucle : navire d'Ulysse
c=im(311,505); R=.0350; k=R/10
trait(bt,Ft,cer(c,R*1.02),.0028,.0030); trait(bt,Ft,cer(c,R*.86),.0009,.0014)
P2=lambda *a:np.array(a)*k+c
trait(bt,Ft,P2((-6.6,-.6),(-5.2,-2.6),(-2,-3.5),(2,-3.5),(5,-2.6),(6.4,.8)),lambda t:.0036*(.45+.55*math.sin(math.pi*t)),.0026)
trait(bt,Ft,P2((-6.6,-.6),(-6.9,1.2),(-5.9,1.9)),.0012,.0026); trait(bt,Ft,P2((0,-3),(0,6.6)),.0011,.0020)
for sx in(-1,1):
    trait(bt,Ft,P2((sx*2.1,5.4),(sx*2.4,2.6),(sx*2.0,-.4)),.0056,.0030)
trait(bt,Ft,P2((-4.6,5.7),(4.6,5.7)),.0011,.0028)
for i in range(6): trait(bt,Ft,P2((-4+i*1.6,-3.6),(-4.7+i*1.6,-5.6)),.0008,.0022)
trait(bt,Ft,P2((-6,-6.1),(-3,-5.7),(0,-6.3),(3,-5.7),(6,-6.1)),.0009,.0020)
# fibule d'epaule : etoile rayonnante du profil gauche
c=im(417,105); R=.0390
trait(bt,Ft,cer(c,R*1.0),.0030,.0032); trait(bt,Ft,cer(c,R*.82),.0009,.0014)
for i in range(16):
    a=i*math.pi/8; q=np.array((math.cos(a),math.sin(a))); trait(bt,Ft,np.array((q*R*.20,q*R*(.72 if i%2==0 else .5)))+c,lambda t,i=i:(.0040 if i%2==0 else .0024)*max(.02,1-t),.0024,n=14)
rivet(bt,Ft,c,.0078,.0052)
# plaques de ceinture : frise grecque
for (u,v,n) in((316,428,7),(313,574,7)): meandre(bt,Ft,im(u,v),n,.0205,.0092,.00165,.0026)
# lanieres : rivets et losanges
for u,v in((130,790),(232,802),(314,826),(398,802),(488,803)): rivet(bt,Ft,im(u,v),.0068,.0046)
for u,v in((238,695),(314,705),(389,692)):
    c=im(u,v); trait(bt,Ft,np.array(((0,.014),(.009,0),(0,-.014),(-.009,0),(0,.014)))+c,.0013,.0022); rivet(bt,Ft,c,.0034,.003)
# boucle du baudrier
c=im(315,200); a=math.radians(33); M2=np.array(((math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a)))); trait(bt,Ft,(np.array(((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1),(0,-1)))*(.0205,.0185))@M2+c,.0030,.0056); trait(bt,Ft,(np.array(((-1.1,0),(1.1,0)))*.0205)@M2+c,.0018,.0066)
# cuirasse : arete, palmette, lauriers
c=im(311,275)
for sx in(-1,1): laurier(bt,Ft,im(311+sx*12,392),math.pi/2-sx*.80,.135,9,.031,.0062,.0028,sx*.95)
trait(bt,Ft,np.array((im(311,300),im(311,385))),.0016,.0018)
for sx in(-1,0,1): trait(bt,Ft,np.array((im(311,300),im(311+sx*24,262 if sx else 240))),lambda t:.0056*feuille(t),.0024)
nt=len(FF)
# jambieres : arete, lauriers, liseres
for cote,(g,CL,d) in JAMB.items():
    bj=arbre(g); lat=np.array((-d[1],d[0]))
    def Fj(u,v,CL=CL,d=d,lat=lat):
        c0=CL(np.array([v]))[0]; a=u/.055; q=d*math.cos(a)+lat*math.sin(a); o=c0+q*.3; return V((o[0],o[1],v)),V((-q[0],-q[1],0))
    for sx in(-1,1): laurier(bj,Fj,np.array((sx*.007,.245)),math.pi/2-sx*.42,.130,8,.029,.0056,.0028,-sx*-.35)
    trait(bj,Fj,np.array(((0,.190),(0,.420))),lambda t:.0016*max(.1,math.sin(math.pi*t)**.5),.0022)
me=bpy.data.meshes.new('gravures'); me.from_pydata([p for q in VV for p in q],[],FF); me.update(); G=bpy.data.objects.new('gravures',me); S.collection.objects.link(G); me.materials.append(CLAY); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
print('GRAVURES',len(me.vertices),len(me.polygons))
