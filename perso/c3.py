exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/grav.py').read().split("# motifs en relief")[1].split("import math")[0].split("\n",1)[1])      # trait, feuille, laurier...
arbre=lambda *os:(lambda Q:BVHTree.FromPolygons(np.concatenate([lire(o) for o in Q]).tolist(),[[i+b for i in p.vertices] for o,b in zip(Q,np.r_[0,np.cumsum([len(o.data.vertices) for o in Q])].tolist()) for p in o.data.polygons]))([bpy.data.objects[x] if isinstance(x,str) else x for x in os])
O=bpy.data.objects; DY=.045
# --- 18 : carquois entierement retourne au tour : cuir, cerclages, meandres, laurier
lo,hi=np.array((.056,.195+DY,1.135)),np.array((-.185,.150+DY,1.735)); L=np.linalg.norm(hi-lo); ax=(hi-lo)/L; q=O['carquois']; P=lire(q); h=(P-lo)@ax; e1=np.cross(ax,(0,1.,0)); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); HC=.415
prof=[]
for z in np.arange(.02,.40,.02): b=P[abs(h-z)<.006]; b=b-lo-np.outer((b-lo)@ax,ax); c=(b.min(0)+b.max(0))/2; prof.append((round(z,2),round(np.quantile(np.linalg.norm(b-c,axis=1),.5),3),(c@e1).round(3),(c@e2).round(3)))
print('CARQUOIS',prof); bo=lire(O['bord_carquois'])[:72*5]; cb=bo.mean(0); cb=cb+ax*(HC-(cb-lo)@ax); rb=np.quantile(np.linalg.norm(bo-cb-np.outer((bo-cb)@ax,ax),axis=1),.9)-.008; print('bord',cb.round(3),rb.round(4))
c0=np.array([p[2:] for p in prof if .05<p[0]<.36]); z0=np.array([p[0] for p in prof if .05<p[0]<.36]); f1,f2=np.polyfit(z0,c0[:,0],1),np.polyfit(z0,c0[:,1],1); ct=np.array(((cb-lo)@e1,(cb-lo)@e2)); cz=lambda z:np.array((ct[0]+f1[0]*(z-HC)*.5,ct[1]+f2[0]*(z-HC)*.5))
bpy.data.objects.remove(q); m=420; t=np.linspace(0,2*np.pi,m,endpoint=False); Z=[]; R=[]
def pt(z,r): Z.append(z); R.append(r)
base=lambda z:.041+(rb-.041)*(z/HC)**.9
for z,r in((.0,.0005),(.0,.55),(.002,.80),(.006,.93),(.012,1.)): pt(z,r*base(.0))
def cercle(z,l,e):
    for k in np.linspace(0,1,9): pt(z-l/2+l*k,base(z)+e*min(1,8*min(k,1-k))**.6)
for a in np.linspace(.014,HC,170):
    if not any(abs(a-c)<l/2+.0015 for c,l in((.018,.008),(.058,.008),(.150,.006),(.262,.006),(.342,.008),(.386,.008))): pt(a,base(a))
Z,R=list(Z),list(R)
for c,l in((.018,.008),(.058,.008),(.150,.006),(.262,.006),(.342,.008),(.386,.008)): cercle(c,l,.0036)
k=np.argsort(np.array(Z)[5:],kind='stable')+5; Z=np.r_[Z[:5],np.array(Z)[k]]; R=np.r_[R[:5],np.array(R)[k]]
C=np.array([lo+ax*z+e1*cz(z)[0]+e2*cz(z)[1] for z in Z]); D_=np.cos(t)[:,None]*e1+np.sin(t)[:,None]*e2; T=Tas(); T.add(C[:,None]+R[:,None,None]*D_[None],True); T.fin('carquois')
# couture au dos, anneau, sangle
VV,FF=[],[]; bv=arbre('carquois'); ty=math.atan2(np.array((0,1.,0))@e2,np.array((0,1.,0))@e1)
Fq=lambda u,v:((lambda d,c:(V(c+d*.2),V(-d)))(math.cos(ty+u/rb)*e1+math.sin(ty+u/rb)*e2,lo+ax*v+e1*cz(v)[0]+e2*cz(v)[1]))
per=2*np.pi*rb; nm=12; p=per/nm
for zc in(.038,.364):
    for i in range(nm):
        x=-per/2+i*p; trait(bv,Fq,np.array([(0,-1),(0,1),(.82,1),(.82,-.35),(.42,-.35),(.42,.3)])*(p*.92,.0100)+(x+p*.06,zc),.0016,.0022)
for sx in(-1,1): laurier(bv,Fq,np.array((sx*.003,.172)),math.pi/2-sx*.95,.084,8,.018,.0042,.0026,sx*1.5)
for i in range(13): trait(bv,Fq,np.array(((-.058-.004,.158+i*.008),(-.058+.004,.161+i*.008))),.0009,.0018)
trait(bv,Fq,np.array(((-.058,.154),(-.058,.258))),.0008,-.0010+.002)
trait(bv,Fq,np.array(((0,.284),(0,.322))),.0011,.0018)
for sx in(-1,1): trait(bv,Fq,np.array(((0,.300),(sx*.010,.311),(sx*.016,.303),(sx*.010,.297))),.0011,.0018)
obj('gravures_carquois',np.array([p for q in VV for p in q]),FF)
# --- 17 : coude : olecrane, creux du cubitus, epicondyles
E_=np.array((-.408,.088,1.552)); A_=np.array((-.17,.083,1.482)); W_=np.array((-.222,-.083,1.585)); u1=(A_-E_)/np.linalg.norm(A_-E_); u2=(W_-E_)/np.linalg.norm(W_-E_); bi=-(u1+u2); bi/=np.linalg.norm(bi); nz=np.cross(u1,u2); nz/=np.linalg.norm(nz); bv=arbre('peau_d'); hit=bv.ray_cast(V(E_+bi*.2),V(-bi))[0]; tip=np.array(hit); print('COUDE',tip.round(3))
for n in('bras_d','peau_d'):
    o=O[n]; P=lire(o); d=P-tip; a=d@bi; b=d@u2; c=d@nz; b1=d@u1; r2=np.linalg.norm(d,axis=1); w=ss((.12-r2)/.05)
    pl=(P-E_)@bi; k=w*G_(-(c/.030)**2)
    P=P+bi*(.0095*G_(-((d-u2*.010)**2).sum(1)/.0165**2))[:,None]                                         # pointe
    P=P-(bi*.0055)[None]*(G_(-(((d-u1*.040)@bi)**2/.02**2+((d-u1*.040)@u1)**2/.018**2+(c/.018)**2)))[:,None]    # fossette au-dessus
    for sg in(1,-1): e=d-(nz*sg*.030-bi*.022+u1*.006); P=P+(nz*sg)*(.0045*G_(-(e**2).sum(1)/.015**2))[:,None]                 # epicondyles
    q=(P-tip)@nz; al=((P-tip)@u2); arr=.0032*G_(-((q+.002)/.006)**2)*ss(al/.02)*ss((.095-al)/.04)*(a>-.035); P=P+bi*arr[:,None]                          # arete du cubitus
    P=P-nz*(q*.16*w*ss((a+.045)/.03))[:,None]                                                    # articulation plus etroite que haute
    ecrire(o,P)
# --- 19 : bourrelets de cuir aux deux bouts des brassards
T=Tas()
def bourrelet(noms,c,d,l,ep,rmax=.06,cl=True):
    bv=arbre(*noms); c,d=np.array(c),np.array(d)/np.linalg.norm(d); f1=np.cross(d,(0,0,1.)); f1/=np.linalg.norm(f1); f2=np.cross(f1,d); t=np.linspace(0,2*np.pi,96,endpoint=False); w=np.linspace(-1,1,21); F=np.zeros((21,96))
    for i,x in enumerate(w):
        for j,a_ in enumerate(t): e=math.cos(a_)*f1+math.sin(a_)*f2; h=bv.ray_cast(V(c+d*x*l+e*rmax),V(-e)); F[i,j]=rmax-h[3] if h[0] else np.nan
    F=np.where(np.isnan(F),np.nanmedian(F),F); F=np.repeat(F.max(0)[None],21,0); F=lisse2(F,20); D_=np.cos(t)[:,None]*f1+np.sin(t)[:,None]*f2; pr=ep*np.sqrt(1-.92*w**2)+.0012*(abs(abs(w)-.55)<.10); X=c+(d*l)[None,None]*w[:,None,None]+D_[None]*(F+pr[:,None]-.0015)[...,None]; Y=c+(d*l)[None,None]*w[:,None,None]+D_[None]*(F-.008)[...,None]; T.add(np.concatenate([X,Y[::-1],X[:1]]),True); print('BOURRELET r',F.mean().round(3))
for n,s_ in(('g',1),('d',-1)):
    W=np.array((.636,-.098,1.518)) if s_>0 else np.array((-.222,-.083,1.585)); a=np.array((.17,.083,1.482)); E=a+(W-a)*(.24/.515)+np.array((0,.012,-.012)) if s_>0 else E_; d=(W-E)/np.linalg.norm(W-E); b=lire(O['bras_'+n]); s=(b-W)@d; near=np.linalg.norm(b-W-np.outer(s,d),axis=1)<.06; fin=np.quantile(s[near&(s<.05)],.999); print('fin brassard',n,fin.round(3))
    for off in(-.012,): bourrelet(['bras_'+n,'poignet_'+n],W+d*(fin+off),d,.0065,.0042)
T.fin('bourrelets_brassards')
sauve('s3')
