"""Gravures nettes. blender -b perso/corps.blend -P perso/grav.py"""
import bpy,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=bpy.context.scene; CLAY=bpy.data.materials['argile']; s_=1.86/1257
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)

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

px=lambda x,y:np.array(((x-582)*s_,(1265-y)*s_))          # pixel de la vue de face -> monde
im=lambda u,v:px(394+u*.612,172+v*.612)
Ft=lambda u,v:(V((u,-1,v)),V((0,1,0))); bt=arbre(bpy.data.objects['tenue'])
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

# cuirasse : arete, palmette, rinceaux graves comme sur l'image
trait(bt,Ft,np.array((im(311,292),im(311,392))),.0011,.0016)
for sx in(-1,0,1): trait(bt,Ft,np.array((im(311,312),im(311+sx*26,262 if sx else 236))),lambda t:.0056*feuille(t),.0024)
def spirale(c,r,a0,tours,sg,w=.0013,h=.0019):
    t=np.linspace(0,1,40); a=a0+sg*t*tours*2*math.pi; q=r*(1-.86*t); trait(bt,Ft,np.c_[c[0]+q*np.cos(a),c[1]+q*np.sin(a)],lambda t:w*(1.15-.5*t),h)
def tige_(P,w=.0013,h=.0019):
    P=np.array([im(*p) for p in P]); t=np.linspace(0,1,len(P)); q=np.linspace(0,1,40); C=np.c_[np.interp(q,t,P[:,0]),np.interp(q,t,P[:,1])]
    for _ in range(12): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    trait(bt,Ft,C,lambda t:w*(.5+.6*math.sin(math.pi*t)),h); return C
def pousse(C,k,sg,L=.018):
    i=int(k*(len(C)-3))+1; d=C[i+1]-C[i-1]; a=math.atan2(d[1],d[0])+sg*.8; x=np.linspace(0,1,8); trait(bt,Ft,C[i]+np.c_[np.cos(a+sg*.4*x),np.sin(a+sg*.4*x)]*(x*L)[:,None],lambda t:.0046*feuille(t),.0024)
for P in([(300,385),(262,392),(225,372),(190,385),(160,372)],[(322,385),(355,392),(385,372),(405,350)],[(330,282),(365,268),(385,288),(378,325),(402,345)],[(215,250),(190,215),(165,205),(158,165),(172,130)],[(222,118),(205,150),(232,172),(258,158)]):
    C=tige_(P)
    for q in range(5): pousse(C,(q+.6)/5,1 if q%2 else -1)
for c,r,a,sg in((im(205,340),.017,1.2,1),(im(170,320),.012,0,-1),(im(362,322),.015,2.0,-1),(im(245,345),.013,2.6,-1),(im(190,180),.012,.5,1)): spirale(c,r,a,1.35,sg)
# fourreau et poignee de l'epee
for u0,v0 in((497,445),(505,478)): trait(bt,Ft,np.array((im(u0-17,v0+7),im(u0+17,v0-5))),.0022,.0018)
# jambieres
for nom,sg in(('jambe_d',1),('jambe_g',-1)):
    bj=arbre(bpy.data.objects[nom]); Fj=lambda u,v,sg=sg:(V((sg*u,-1,v)),V((0,1,0)))
    P=lire(o_:=bpy.data.objects[nom]); e_=np.empty(len(o_.data.edges)*2,int); o_.data.edges.foreach_get('vertices',e_); e_=e_.reshape(-1,2); N=np.empty(P.size); o_.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3)
    X=sg*P[:,0]/s_+582; Y=1265-P[:,2]/s_; g0=np.interp(Y,(905,950,1030,1100),(412,414,418,419)); g1=np.interp(Y,(905,950,1030,1100),(496,494,480,460)); st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); w=st((X-g0)/7)*st((g1-X)/7)*st((Y-916)/8)*st((1094-Y)/8)*(N[:,1]<.1)*(P[:,1]<.05); dg=np.bincount(e_.ravel(),minlength=len(P))[:,None]+1e-9
    for it in range(260):
        for f_ in(.62,-.64): q=np.stack([np.bincount(e_[:,0],P[e_[:,1],i],len(P))+np.bincount(e_[:,1],P[e_[:,0],i],len(P)) for i in range(3)],-1)/dg; P=P+(q-P)*(w*f_)[:,None]
    o_.data.vertices.foreach_set('co',P.ravel()); o_.data.update(); print('JAMBIERE lissee',int((w>.5).sum()))
    bj=arbre(o_); Fj=lambda u,v,sg=sg:(V((sg*u,-1,v)),V((0,1,0)))
    for sx in(-1,1): laurier(bj,Fj,px(452+sx*2,1030),math.pi/2-sx*.86,.118,8,.021,.0052,.0026,sx*1.35)
    trait(bj,Fj,np.array((px(450,1046),px(441,1096))),lambda t:.0022*max(.1,math.sin(math.pi*t)**.5),.0016)
    for a_ in(-1.05,-.5,0,.5,1.05): b_=math.pi/2+.18+a_; trait(bj,Fj,px(446,1070)+np.c_[np.cos(b_)*np.linspace(0,.018,10),np.sin(b_)*np.linspace(0,.018,10)],lambda t:.0030*feuille(t),.0022)
me=bpy.data.meshes.new('gravures'); me.from_pydata([p for q in VV for p in q],[],FF); me.update(); G=bpy.data.objects.new('gravures',me); S.collection.objects.link(G); me.materials.append(CLAY); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); print('GRAVURES',len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/corps_grave.blend')
