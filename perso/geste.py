"""Geste de bander l'arc (charge par film.py) : le buste tourne, l'epaule reste dans son articulation, le coude balaie devant la cuirasse, et le bras est repousse hors de l'armure."""
AXE=np.array((.06,.06)); TETA=math.radians(30)      # torsion du buste, corde detendue -> 0 a pleine tension
BUSTE=('tenue','dos_lin','gorge','empiecement','encolure','bordures_cuirasse','gravures','torse_dessous','baudrier_dos','carquois','bord_carquois','gravures_carquois','fleches_carquois','cape','drape_epaule','manche_g','attache_g','bras_g','peau_g','lisere_ceinture')
BRASD=('bras_d','peau_d','main_corde','poignet_d','manche_d','attache_d','bourrelets_brassards')
TETE=('tete','crane','cheveux','chevelure_fond','bandeau','conque','sous_menton'); RT=.020
from mathutils.kdtree import KDTree
norm=lambda v:v/np.linalg.norm(v)
def torsion(P,th,bg=False):
    """rotation du haut du corps autour du cou ; nulle aux hanches et a la main gauche"""
    w=ss((P[:,2]-1.03)/.36)
    w=w*(1-ss((P[:,0]-.20)/.40)) if bg else w*(1-ss((P[:,2]-1.555)/.07)*(np.hypot(P[:,0]-.06,P[:,1]-.04)<.13))
    c_,s_=np.cos(w*th),np.sin(w*th); d=P[:,:2]-AXE; Q=P.copy(); Q[:,0]=AXE[0]+d[:,0]*c_-d[:,1]*s_; Q[:,1]=AXE[1]+d[:,0]*s_+d[:,1]*c_; return Q
def rotz(a_): return np.array([[math.cos(a_),-math.sin(a_),0],[math.sin(a_),math.cos(a_),0],[0,0,1.]])
def tourne(P,c0,R,w):
    """rotation fractionnaire (axe-angle) : garde le volume, contrairement a un melange de matrices"""
    q=Matrix(R).to_quaternion(); ax,an=q.to_axis_angle(); 
    if an>math.pi: an-=2*math.pi
    ax=np.array(ax); d=P-c0; A=(an*w)[:,None]; return c0+d*np.cos(A)+np.cross(ax,d)*np.sin(A)+ax*(d@ax)[:,None]*(1-np.cos(A))
def repere(u,n): u=norm(u); n=norm(n-u*(n@u)); return np.stack((u,n,np.cross(u,n)),1)
class Champ:
    """valeurs portees par une grille de 4 mm, floutees puis lues par interpolation"""
    h=.004
    def __init__(s,P,W):
        s.o=P.min(0)-.04; s.n=np.ceil((P.max(0)+.04-s.o)/s.h).astype(int)+2; A=np.zeros((*s.n,W.shape[1]+1)); X=np.c_[W,np.ones(len(P))]
        for ix,f in s.coins(P): np.add.at(A,tuple(ix.T),X*f[:,None])
        for _ in range(4):
            for ax in range(3): A=.25*np.roll(A,1,ax)+.5*A+.25*np.roll(A,-1,ax)
        s.A=A
    def coins(s,P):
        q=(P-s.o)/s.h; q=np.clip(q,0,s.n-1.001); i=q.astype(int); f=q-i
        for c_ in np.ndindex(2,2,2): c_=np.array(c_); yield i+c_,np.prod(np.where(c_,f,1-f),1)
    def lire(s,P):
        R=sum(s.A[tuple(ix.T)]*f[:,None] for ix,f in s.coins(P)); return R[:,:-1]/np.maximum(R[:,-1:],1e-12),R[:,-1]
def debut_geste():
    global GD,GB,GT,Js; GT=[(O[n],O[n].location.copy()) for n in TETE]
    P=monde(O['bras_d']); g=P[P[:,0]<-.445].mean(0); Js=dict(S=np.array((-.185,.085,1.495)),E=g+(.022,0,0),W=np.array((-.225,-.048,1.572))); s_,e_,w_=Js['S'],Js['E'],Js['W']; GD=[]; GB=[]
    r_=np.linspace(0,1,40)[:,None]; q=np.linspace(0,2*np.pi,96,endpoint=False)[None]; y=.041+.092*r_*np.cos(q); z=1.420+.092*r_*np.sin(q); x=-.163-.010*(1-r_**2)-.0022*np.sin(y*150+z*38+1.3*np.sin(z*60))*(1-r_**4)     # la tunique derriere l'emmanchure, sinon trou noir sous le bras leve
    T=Tas(); T.add(np.stack((x,y,z),-1),True); T.fin('gousset_d')
    for n in BUSTE+('gousset_d',):
        if n in O and not O[n].hide_render: GB.append((O[n],monde(O[n]),n in('bras_g','peau_g')))
    def ds(P,A,B): d=B-A; k=(P-A)@d/(d@d); return np.linalg.norm(P-A-np.clip(k,0,1)[:,None]*d,axis=1),k
    for n in BRASD:
        o=O[n]; P=monde(o); d1,k1=ds(P,s_,e_); d2,k2=ds(P,e_,w_); ce=np.linalg.norm(P-e_,axis=1)
        wf=ss(.5+(d1-d2)/.075); g=G_(-(ce/.05)**2); wf=wf*(1-g)+g*ss(.5-(P[:,1]-e_[1])/.09); wh=wf*ss((k2-.80)/.2); wu=ss((k1+.12)/.42); fixe=np.zeros(len(P),bool)
        if n in('main_corde','poignet_d'): wf[:]=wh[:]=wu[:]=1
        if n=='attache_d': wf[:]=wh[:]=0; wu[:]=.12
        if n=='manche_d': wf*=ss((-P[:,0]-.24)/.08); wh[:]=0; wu=ss((-.10-P[:,0])/.16)
        if n=='bourrelets_brassards': fixe=P[:,0]>.1; wu[:]=1
        ed=aretes(o); dg=np.bincount(ed.ravel(),minlength=len(P))[:,None]+1e-9; W=np.stack((wu,wf,wh),1)
        if n in('bras_d','peau_d','manche_d'):
            for _ in range(40): W=.4*W+.6*np.stack([np.bincount(ed[:,0],W[ed[:,1],i],len(P))+np.bincount(ed[:,1],W[ed[:,0],i],len(P)) for i in range(3)],-1)/dg
        if n=='bras_d': ref=(P,W); kd=KDTree(len(P)); [kd.insert(q,i) for i,q in enumerate(P.tolist())]; kd.balance()
        if n=='bras_d': champ=Champ(P,W)
        if n in('bras_d','peau_d','bourrelets_brassards','poignet_d'): W_,de=champ.lire(P); loin=np.where(de<1e-3)[0]; W=W_; W[loin]=ref[1][[kd.find(P[i])[1] for i in loin]] if len(loin) else W[loin]      # poids = fonction de la seule position : les couches superposees bougent ensemble
        if n in('peau_d','bourrelets_brassards','poignet_d'):
            vo=[kd.find_n(q,6) for q in P.tolist()]; id_=np.array([[h[1] for h in v] for v in vo]); pi=1/(np.array([[h[2] for h in v] for v in vo])**2+1e-8); pi/=pi.sum(1)[:,None]; COLLE[n]=(id_,pi)
        GD.append((o,P,W,np.clip(k2,0,1),fixe,ed,dg))
NA,NZ=540,150; Z0,Z1=1.30,1.64
def retrait():
    """peau, bandes et main sont superposees au dixieme de millimetre : la couche deja cachee rentre de 2,5 mm pendant le geste pour ne pas ressortir en points"""
    L=[n for n in('bras_d','peau_d','main_corde','bourrelets_brassards')]; B={n:arbre(n) for n in L}
    for o,P,w,*_ in GD:
        if o.name not in L: continue
        N=normales(o); r=np.zeros(len(P))
        for n in L:
            if n==o.name: continue
            for i in np.where(w[:,1]>.15)[0]:
                h=B[n].find_nearest(V(P[i]),.006)
                if h[0] is not None: s=(V(P[i])-h[0])@h[1]; r[i]=max(r[i],float(ss(-s/.0004)) if -s>.5*h[3] else 0)
        RET[o.name]=N*(r*.0025)[:,None]; print('RETRAIT',o.name,int((r>.5).sum()),len(P))
RET={}
def carte_armure():
    """rayon exterieur du buste (cuirasse, drape, gravures, gorge) par angle et hauteur, au repos ; le buste tourne d'un bloc au-dessus de 1,39 m, la carte tourne avec lui"""
    global RAY; B=arbre(*[n for n in('tenue','bordures_cuirasse','gravures','dos_lin','gorge','drape_epaule','baudrier_dos','empiecement','attache_g','encolure') if n in O and not O[n].hide_render]); RAY=np.zeros((NZ,NA))
    for i,z in enumerate(np.linspace(Z0,Z1,NZ)):
        for j in range(NA):
            q=2*math.pi*j/NA; d=V((math.cos(q),math.sin(q),0)); h=B.ray_cast(V((*AXE,z))+d*.30,-d,.30)
            if h[0]: RAY[i,j]=.30-h[3]
    RAY=lisse2(morpho(RAY,np.maximum,2),4)
def enfonce(Q,th):
    """de combien chaque point est dans l'armure, et la direction pour en sortir"""
    d=Q[:,:2]-AXE; r=np.hypot(d[:,0],d[:,1]); q=((np.arctan2(d[:,1],d[:,0])-th)%(2*np.pi))/(2*np.pi)*NA; z=(Q[:,2]-Z0)/(Z1-Z0)*(NZ-1); ok=(z>0)&(z<NZ-1.01); z=np.clip(z,0,NZ-1.01); i=z.astype(int); f=z-i; j=q.astype(int)%NA; g=q-np.floor(q); k=(j+1)%NA
    R=(RAY[i,j]*(1-g)+RAY[i,k]*g)*(1-f)+(RAY[i+1,j]*(1-g)+RAY[i+1,k]*g)*f; av=ss(-(np.sin(np.arctan2(d[:,1],d[:,0])-th)+.02)/.22); return np.where(ok&(R>0),(R+.004-r)*av-.004,-1.),np.c_[d/np.maximum(r,1e-6)[:,None],0*r]
def geste(k,dep,controle=False):
    """k : 1 = debut du geste, 0 = pleine tension ; dep : deplacement de la main"""
    s_,e_,w_=Js['S'],Js['E'],Js['W']; th=TETA*float(ss(k)); Rt=rotz(th)
    rt=RT*float(ss(k/.3)); 
    if GEO.get('rt')!=rt:
        for o,l0 in GT: o.location=l0+V((-.2*rt,rt,0))
        GEO['rt']=rt; GEO.pop('th',None)
    if GEO.get('th')!=round(th,6):
        for o,P,bg in GB:
            Q=torsion(P,th,bg) if th else P
            if o.name=='gorge' and rt: Q=Q+np.array((-.2*rt,rt,0))*ss((P[:,2:]-1.50)/.12)
            pose_(o,Q)
        GEO['th']=round(th,6)
    gl=GL*float(ss(k*1.6)); s1=torsion(s_[None],th)[0]+gl; W=w_+dep; l1,l2=np.linalg.norm(e_-s_),np.linalg.norm(w_-e_); d=W-s1; L=min(np.linalg.norm(d),(l1+l2)*.985); d=norm(d); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x))
    p0=e_-s_; d0=norm(w_-s_); p0=norm(p0-d0*(p0@d0)); a0=math.atan2(p0[1],p0[0]); a1=math.radians(-100); a0=a0-2*math.pi if a0>0 else a0      # le coude passe de l'avant vers l'arriere, a hauteur d'epaule
    an=a0+(a1-a0)*k; po=np.array((math.cos(an),math.sin(an),p0[2]*(1-k)+PZ*k)); po=norm(po-d*(po@d)); E=s1+d*x+po*h; W=s1+d*L
    n0=np.cross(e_-s_,w_-e_); n1=np.cross(E-s1,W-E); R1=repere(E-s1,n1)@repere(e_-s_,n0).T; Rm=rot(norm(w_-e_),norm(W-E)); R2=repere(W-E,n1)@repere(w_-e_,n0).T
    tq=Matrix(R2.T@Rm).to_quaternion(); u2=norm(w_-e_); tw=2*math.atan2(np.array(tq.axis if tq.angle else (0,0,1))@u2*math.sin(tq.angle/2),math.cos(tq.angle/2)); tw=(tw+math.pi)%(2*math.pi)-math.pi      # pronation repartie le long de l'avant-bras
    GEO.update(S=s1,E=E,W=W,tw=math.degrees(tw)); B=COLL and k>0; R=[]
    for o,P,w,k2,fixe,ed,dg in GD:
        n=o.name; P0=P
        if n=='manche_d' and k>0:      # la manche ample se resserre autour du bras qui avance
            u=norm(e_-s_); t_=(P-s_)@u; ra=P-s_-t_[:,None]*u; r=np.linalg.norm(ra,axis=1); P=s_+t_[:,None]*u+ra*(np.where(r>.064,.064+(r-.064)*(1-.80*float(ss(k/.45))),r)/r)[:,None]
        if n in RET and k>0: P=P-RET[n]*float(ss(k/.04))
        r1=R1@Rt.T; Pt=torsion(P,th)+gl*ss(w[:,:1]*2.5+.15); c1=s1
        if k==0 and np.abs(dep).max()<1e-6: pose_(o,P); continue
        Q=tourne(Pt,c1,r1,w[:,0]); e1=E; pw=tourne(P,e_,np.eye(3),w[:,1])
        if n=='main_corde': Q=P+dep
        else:
            wt=ss((k2-.1)/.8)*w[:,1]; ax=norm(W-E); r2=R2@R1.T; Q=tourne(Q,E,r2,w[:,1])
            dd=Q-E; A=(tw*wt)[:,None]; Q=E+dd*np.cos(A)+np.cross(ax,dd)*np.sin(A)+ax*(dd@ax)[:,None]*(1-np.cos(A)); Q=Q*(1-w[:,2:])+(P+dep)*w[:,2:]
        if fixe.any(): Q[fixe]=P[fixe]
        if B and n!='attache_d' and n!='main_corde':
            e,dr=enfonce(Q,th); x_=np.clip(e+.004,0,None); x_=x_*(1-ss((x_-.050)/.025))*ss((w[:,0]-.55)/.25)*ss(k/.12)*~fixe; Z=x_.copy()
            for _ in range(30): Z=np.maximum(x_,.4*Z+.6*(np.bincount(ed[:,0],Z[ed[:,1]],len(Q))+np.bincount(ed[:,1],Z[ed[:,0]],len(Q)))/dg[:,0])
            if n=='bras_d': zb=Z
            if n in COLLE: Z=(zb[COLLE[n][0]]*COLLE[n][1]).sum(1)*~fixe
            Q=Q+dr*Z[:,None]; R.append((n,int((x_>0).sum()),round(float(x_.max())*1000,1)))
        pose_(o,Q)
    GEO['col']=R
COLLE={}; GEO={}; COLL=os.environ.get('COLL','1')=='1'; PZ=float(os.environ.get('PZ','.42')); GL=np.array(eval(os.environ.get('GL','(0,-.05,.02)')))      # hauteur du coude ; glissement de l'omoplate vers l'avant
