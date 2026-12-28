"""Met le personnage en position de tir dans la scene des haches. blender -b ulysse_equip3.blend -P perso/pose.py"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
D='/home/user/scene-blender-d-ulysse-aux-haches/'; S=bpy.context.scene; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); DY=.045
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def ecrire(o,P): o.data.vertices.foreach_set('co',P.ravel()); o.data.update()
pre=('pied_','cuisse_','buste','bras_','carquois_cuir','brassard_','tete','meches','tenue','jambiere_','gravures','fleche_c','penne')
for o in list(bpy.data.objects):
    n=o.name
    if n.startswith(pre) and not n.startswith('penne_fl'): bpy.data.objects.remove(o)
with bpy.data.libraries.load(D+'perso/ulysse_perso.blend') as (a,b): b.objects=list(a.objects)
O={}; clay=bpy.data.objects['arc_bois'].data.materials[0]
for o in b.objects:
    if o is None or o.type!='MESH': continue
    S.collection.objects.link(o); O[o.name.split('.')[0]]=o; o.data.materials.clear(); o.data.materials.append(clay)
print('PIECES',sorted(O))
def obj(n,P,F): me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in P],[],[list(map(int,f)) for f in F]); me.update(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(clay); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
# ---------- bras : balayage le long d'un os plie
def rot(ax,an):                      # Rodrigues vectorise, an (n,)
    ax=np.asarray(ax)/np.linalg.norm(ax); K=np.array(((0,-ax[2],ax[1]),(ax[2],0,-ax[0]),(-ax[1],ax[0],0))); an=np.atleast_1d(an)[:,None,None]; return np.eye(3)+np.sin(an)*K+(1-np.cos(an))*(K@K)
def entre(a,b): a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=np.cross(a,b); return c/(np.linalg.norm(c)+1e-12),math.atan2(np.linalg.norm(c),a@b)
A0,E0,W0=np.array((.17,.038,1.482)),np.array((.41,.040,1.470)),np.array((.685,.012,1.472)); XS=np.linspace(-.1,1.,1101)
def sweep(E1,W1,zone=.045,ep0=.17,ep1=.27):
    """coordonnees 'cote gauche' (x>0), deja decalees de DY"""
    d=np.array((0,DY,0)); a,e,w=A0+d,E0+d,W0+d
    ax1,an1=entre(e-a,E1-a); Rf=rot(ax1,an1)[0]; ax2,an2=entre(Rf@(w-e),W1-E1)
    w1=ss((XS-ep0)/(ep1-ep0)); w2=ss((XS-(.41-zone))/(2*zone)); R=rot(ax2,an2*w2)@rot(ax1,an1*w1)
    ka,kw=a+(a-e)*(.27/.24),w+(w-e)*(.315/.275); C0=np.stack([np.interp(XS,(-.1,.17,.41,.685,1.),(ka[i],a[i],e[i],w[i],kw[i])) for i in range(3)],-1)
    dC=np.diff(C0,axis=0); i0=int(np.searchsorted(XS,.17)); C=np.zeros_like(C0); C[:i0+1]=C0[:i0+1]
    for i in range(i0,len(XS)-1): C[i+1]=C[i]+R[i]@dC[i]
    iw=int(np.searchsorted(XS,.685)); err=W1-C[iw]; C+=err*ss((XS-.20)/.485)[:,None]; print('  correction poignet',err.round(3),'flexion',round(math.degrees(an2)))
    inner=np.cross(ax2,np.array((1.,0,0))); Rb=2*zone/max(an2,1e-3)      # direction interieure du pli
    def f(P,poids=1.):
        x=P[:,0]; k=np.clip((x+.1)/.001,0,1099.999); i=k.astype(int); g=(k-i)[:,None]; c0=C0[i]*(1-g)+C0[i+1]*g; c1=C[i]*(1-g)+C[i+1]*g; o=P-c0; Ri=R[i]
        # os incline : repere amont deja tourne par ax1 ; limite interieure du pli
        n=np.einsum('nij,j->ni',rot(ax1,-an1*w1[i]),np.cross(ax2,(E1-a)/np.linalg.norm(E1-a))) if an2>.6 else None
        if n is not None:
            z=np.exp(-((x-.41)/(zone*1.1))**2); q=(o*n).sum(1); lim=Rb*.93; q2=np.where(q>lim*.5,lim*.5+(lim*.5)*np.tanh((q-lim*.5)/(lim*.5)),q); o=o+n*((q2-q)*z)[:,None]; o=o-n*(.010*np.exp(-((x-.415)/.018)**2)*np.clip(-q/.045,0,1)**2)[:,None]
        Q=c1+np.einsum('nij,nj->ni',Ri,o); return P+(Q-P)*(poids if np.isscalar(poids) else poids[:,None])
    return f
mir=np.array((-1,1,1.))
for o in O.values():
    if o.name.split('.')[0] in('tete',): continue
    P=lire(o); P[:,1]+=DY; ecrire(o,P)
WG=np.array((.636,-.098,1.518)); WD=np.array((.222,-.083,1.585))                       # poignets des scans
a=A0+(0,DY,0); u=WG-a; EG=a+u*(.24/.515)+np.array((0,.012,-.012)); fG=sweep(EG,WG)
ED=np.array((.408,.088,1.552)); fD=sweep(ED,WD)
for n,f,m in(('bras_g',fG,1),('bras_d',fD,mir)):
    o=O[n]; P=lire(o)*m
    x=P[:,0]; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(x>.700)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free()
    e_=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e_); e_=e_.reshape(-1,2); P=lire(o); x=abs(P[:,0]); w=(ss((x-.17)/.02)*ss((.45-x)/.03)*.6)[:,None]; dg=np.bincount(e_.ravel(),minlength=len(P))[:,None]+1e-9
    for _ in range(14):      # peau lisse (pores parasites de Hunyuan)
        q=np.stack([np.bincount(e_[:,0],P[e_[:,1],i],len(P))+np.bincount(e_[:,1],P[e_[:,0],i],len(P)) for i in range(3)],-1)/dg; P=P+(q-P)*w
    ecrire(o,P)
    # peau continue par-dessus les pores : surface polaire refermee
    Q_=lire(o)*m; bp=BVHTree.FromPolygons(Q_.tolist(),[p_.vertices[:] for p_ in o.data.polygons]); xg=np.arange(.185,.452,.002); tg=np.linspace(0,2*math.pi,200,endpoint=False); cy=np.interp(xg,(.17,.41,.46),(.038,.040,.039))+DY; cz=np.interp(xg,(.17,.41,.46),(1.482,1.470,1.470)); F_=np.full((len(xg),200),.03)
    for i_,x_ in enumerate(xg):
        for j_,t_ in enumerate(tg):
            d_=V((0,math.cos(t_),math.sin(t_))); h_=bp.ray_cast(V((x_,cy[i_],cz[i_]))+d_*.12,-d_)
            if h_[0]: F_[i_,j_]=.12-h_[3]
    def fil(a_,op,n_):
        for _ in range(n_): e2_=np.pad(a_,((1,1),(0,0)),mode='edge'); a_=op.reduce([a_,np.roll(a_,1,1),np.roll(a_,-1,1),e2_[:-2],e2_[2:]])
        return a_
    F_=fil(fil(F_,np.maximum,4),np.minimum,4)
    for _ in range(4): e2_=np.pad(F_,((1,1),(0,0)),mode='edge'); F_=(F_*2+np.roll(F_,1,1)+np.roll(F_,-1,1)+e2_[:-2]+e2_[2:])/6
    F_=F_+.0009-.006*(1-ss((xg-.185)/.02)*ss((.452-xg)/.012))[:,None]; K_=np.stack((np.repeat(xg[:,None],200,1),cy[:,None]+F_*np.cos(tg),cz[:,None]+F_*np.sin(tg)),-1).reshape(-1,3); nn=len(xg); obj('peau_'+n[-1],f(K_)*m,[(a_*200+j_,a_*200+(j_+1)%200,a_*200+200+(j_+1)%200,a_*200+200+j_) for a_ in range(nn-1) for j_ in range(200)])
    P=lire(o)*m; x=P[:,0]; c=np.array((0,.012+DY,1.472)); k=1-.66*ss((x-.672)/.026); P[:,1:]=c[1:]+(P[:,1:]-c[1:])*k[:,None]; ecrire(o,f(P)*m)
    # poignet : prolonge le scan dans le brassard
    h=bpy.data.objects['main_arc' if m is not mir else 'main_corde']; H=lire(h); W1=(WG if m is not mir else WD*mir); el=(EG if m is not mir else ED*mir); d=(el-W1)/np.linalg.norm(el-W1); s_=np.quantile((H-W1)@d,.9995); t=np.linspace(0,2*math.pi,48,endpoint=False)
    b=H[abs((H-W1)@d-s_+.006)<.004]; cc=b.mean(0); e1=np.cross(d,(0,0,1.)); e1/=np.linalg.norm(e1); e2=np.cross(e1,d); r1,r2=[np.quantile(abs((b-cc)@e),.97) for e in(e1,e2)]; print(n,'poignet scan',cc.round(3),r1.round(3),r2.round(3))
    L=[cc+d*q+(np.outer(np.cos(t),e1)*r1+np.outer(np.sin(t),e2)*r2)*g for q,g in((-.012,.90),(-.004,.985),(.004,1.01),(.02,1.03),(.05,1.05))]; i=np.arange(48); obj('poignet_'+n[-1],np.concatenate(L),[(k*48+j,k*48+(j+1)%48,k*48+48+(j+1)%48,k*48+48+j) for k in range(4) for j in i])
def zz(P,z0,z1): return ss((P[:,2]-z0)/(z1-z0))
for n,z0,z1 in(('tenue',1.34,1.44),('gravures',1.34,1.44),('cape',1.15,1.50)):
    o=O[n]; P=lire(o); g=P[:,0]>.17
    P[g]=fG(P[g],zz(P[g],z0,z1)); 
    if n!='cape': g=P[:,0]<-.17; P[g]=fD(P[g]*mir,zz(P[g],z0,z1))*mir
    ecrire(o,P)
# la draperie recouvre le bras, elle ne le traverse pas
for n in('bras_g','bras_d'):
    b_=O[n]; bv_=BVHTree.FromPolygons(lire(b_).tolist(),[p.vertices[:] for p in b_.data.polygons]); o=O['tenue']; P=lire(o); N=np.empty(P.size); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); sg=1 if n=='bras_g' else -1; k_=0
    for i in np.where((P[:,0]*sg>.12)&(P[:,2]>1.36))[0]:
        l_,n_,_,d_=bv_.find_nearest(V(P[i]),.03)
        if l_ is None or n_.dot(V(N[i]))<.15: continue
        h_=(V(P[i])-l_).dot(n_)
        if h_<.005: P[i]+=np.array(n_)*(.005-max(h_,-.02)); k_+=1
    e_=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e_); e_=e_.reshape(-1,2); dg=np.bincount(e_.ravel(),minlength=len(P))[:,None]+1e-9; w=(ss((P[:,0]*sg-.165)/.03)*ss((P[:,2]-1.39)/.03)*.6)[:,None]
    for _ in range(30): q=np.stack([np.bincount(e_[:,0],P[e_[:,1],i],len(P))+np.bincount(e_[:,1],P[e_[:,0],i],len(P)) for i in range(3)],-1)/dg; P=P+(q-P)*w
    ecrire(o,P); N=np.empty(P.size); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); q=ss((P[:,0]*sg-.18)/.05)*ss((P[:,2]-1.40)/.03); P=P+N*(q*.004)[:,None]; ecrire(o,P); print('DRAPERIE relevee',n,k_)
# torse sous la cuirasse : ferme les emmanchures
t=np.linspace(0,2*math.pi,96,endpoint=False); Zs=np.linspace(1.27,1.545,40); obj('torse_dessous',np.concatenate([np.c_[(ax_:=np.interp(z,(1.2,1.35,1.44,1.50,1.545),(.140,.160,.172,.165,.09)))*np.sign(np.cos(t))*abs(np.cos(t))**.8,DY+.012+np.interp(z,(1.2,1.4,1.5,1.545),(.050,.068,.066,.045))*np.sign(np.sin(t))*abs(np.sin(t))**.9,np.full(96,z)] for z in Zs]),[(k*96+j,k*96+(j+1)%96,k*96+96+(j+1)%96,k*96+96+j) for k in range(39) for j in range(96)])
# ---------- jambes : ecart et pied avant ouvert vers la cible
def jambe(P,sg,ec,yaw):
    z=P[:,2]; c=np.stack((sg*np.interp(z,(0,.08,.2,.32,.44,.56,.68,.78),(.243,.243,.232,.22,.201,.179,.151,.135)),DY+np.interp(z,(0,.08,.14,.2,.44,.56,.68,.78),(.055,.055,.06,.067,.07,.056,.043,.03))),-1); an=math.radians(yaw)*ss((.76-z)/.50); q=P[:,:2]-c; q=q*(1-.22*ss((z-.695)/.075))[:,None]; C,Z=np.cos(an),np.sin(an); P=P.copy(); P[:,0]=c[:,0]+q[:,0]*C-q[:,1]*Z+sg*ec*ss((.80-z)/.95)*1.12; P[:,1]=c[:,1]+q[:,0]*Z+q[:,1]*C; return P
JG,JD=(1,.115,38),(-1,.115,-8)
for n,j in(('jambe_g',JG),('jambe_d',JD)): ecrire(O[n],jambe(lire(O[n]),*j))
P=lire(O['gravures']); b=P[:,2]<.60
for j in(JG,JD): g=b&(np.sign(P[:,0])==j[0]); P[g]=jambe(P[g],*j)
ecrire(O['gravures'],P)
t=np.linspace(0,2*math.pi,96,endpoint=False)
for sg in(1,-1):          # haut des cuisses sous la tunique
    L=[]; Zs=np.linspace(.64,.98,30)
    for z in Zs: g=np.interp(z,(.64,.72,.78,.98),(.70,.95,1.,1.08)); L.append(np.c_[sg*np.interp(z,(.64,.68,.78,.98),(.170,.163,.143,.095))+.084*g*np.cos(t),DY+.030+.082*g*np.sin(t),np.full(96,z)])
    obj('haut_cuisse',np.concatenate(L),[(k*96+j,k*96+(j+1)%96,k*96+96+(j+1)%96,k*96+96+j) for k in range(29) for j in range(96)])
# ---------- tete tournee vers la cible, penchee sur la corde
o=O['tete']; P=lire(o); piv=np.array((-.004,.022,1.60)); q=P-piv; rr=np.hypot(q[:,0],q[:,1]); bas=(P[:,2]<1.612)&(rr>.064)&(P[:,1]<.075)|(P[:,2]<1.585)
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(bas)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free()
R=np.array(M.Rotation(math.radians(4),3,'X')@M.Rotation(math.radians(84),3,'Z')); TT=piv+np.array((.004,DY-.030,.004)); P=(lire(o)-piv)@R.T+TT
P0=P.copy(); c0,c1=np.array((-.055,-.100,1.60)),np.array((.471,-.131,2.211)); d=c1-c0; k=np.clip((P-c0)@d/(d@d),0,1); c=c0+k[:,None]*d; dist=np.hypot(*(P-c)[:,[0,2]].T); y=c[:,1]+.0045; pr=(dist<.022)&(P[:,1]<y+.004); P[:,1]=np.where(pr,P[:,1]+np.maximum(y-P[:,1],0)*np.exp(-(np.maximum(dist-.004,0)/.008)**2),P[:,1]); print('TETE',P.min(0).round(3),P.max(0).round(3),'pousse par la corde',int(pr.sum()),(P-P0).max().round(3)); ecrire(o,P)
P=lire(O['gorge']); w=ss((P[:,2]-1.50)/.11)[:,None]; P=P+w*np.array((.004,-.030,0))
Q=lire(O['tete']); ctr=np.array((0.,.022+DY-.030)); q=Q[(Q[:,2]>1.592)&(Q[:,2]<1.625)]; dq=q[:,:2]-ctr; rq=np.hypot(*dq.T); tq=np.arctan2(dq[:,1],dq[:,0]); bins=np.linspace(-math.pi,math.pi,37); mid=(bins[1:]+bins[:-1])/2
rv=[]
for i in range(36): e=rq[(tq>=bins[i])&(tq<bins[i+1])&(rq>.045)&(rq<.078)]; rv.append(np.quantile(e,.6) if len(e)>8 else np.nan)
rv=np.array(rv); ok=~np.isnan(rv); rv=np.interp(np.arange(-36,72),np.r_[np.where(ok)[0]-36,np.where(ok)[0],np.where(ok)[0]+36],np.tile(rv[ok],3))[36:72]; rv=np.convolve(np.r_[rv[-3:],rv,rv[:3]],np.ones(7)/7,'valid'); print('COU rayon',rv.min().round(3),rv.max().round(3))
d2=P[:,:2]-ctr; r2=np.hypot(*d2.T); t2=np.arctan2(d2[:,1],d2[:,0]); cible=np.interp(t2,mid,rv,period=2*math.pi)+.0030; w=ss((P[:,2]-1.535)/.055); r3=r2+(cible-r2)*w-.012*ss((P[:,2]-1.618)/.02); P[:,:2]=ctr+d2*(r3/r2)[:,None]; ecrire(O['gorge'],P)
# muscle du cou en rotation (sterno-cleido-mastoidien droit, bien visible quand la tete tourne a gauche)
def tube(n,pts,ra,m=20):
    pts=np.array(pts,float); u=np.linspace(0,1,len(pts)); v=np.linspace(0,1,40); C=np.stack([np.interp(v,u,pts[:,i]) for i in range(3)],-1)
    for _ in range(20): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; r=np.interp(v,np.linspace(0,1,len(ra)),ra); a_=np.linspace(0,2*math.pi,m,endpoint=False); L=[]
    for k in range(40): e=np.cross(T[k],(0,1.,0)); e/=np.linalg.norm(e); f=np.cross(e,T[k]); L.append(C[k]+r[k]*(np.outer(np.cos(a_),e)+np.outer(np.sin(a_),f)*.7))
    return obj(n,np.concatenate(L),[(k*m+j,k*m+(j+1)%m,k*m+m+(j+1)%m,k*m+m+j) for k in range(39) for j in range(m)])
# ---------- carquois : fleches nettes
o=O['carquois']; P=lire(o); lo,hi=np.array((.056,.195+DY,1.135)),np.array((-.185,.150+DY,1.735)); L=np.linalg.norm(hi-lo); ax=(hi-lo)/L; h=(P-lo)@ax; ray=np.linalg.norm(P-lo-h[:,None]*ax,axis=1)
prof=[(round(z,2),round(float(np.quantile(ray[abs(h-z)<.006],.9)),3)) for z in np.arange(.30,.64,.02)]; print('PROFIL carquois',prof)
HC=.415; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(h>HC)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free()
P=lire(o); h=(P-lo)@ax; b=P[abs(h-HC+.008)<.006]; cb=b.mean(0); cb+=ax*(HC-(cb-lo)@ax); e1=np.cross(ax,(0,1.,0)); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); rb=float(np.quantile(np.linalg.norm(b-b.mean(0),axis=1),.6)); print('BORD',cb.round(3),round(rb,3))
t=np.linspace(0,2*math.pi,72,endpoint=False); cer=lambda c,r:c+r*(np.outer(np.cos(t),e1)+np.outer(np.sin(t),e2)); A=[cer(cb+ax*q,r) for q,r in((-.03,rb+.002),(-.026,rb+.007),(.0,rb+.008),(.006,rb+.005),(.004,rb-.003),(-.03,rb-.005),(-.045,rb*.5),(-.045,.0005))]; obj('bord_carquois',np.concatenate(A),[(k*72+j,k*72+(j+1)%72,k*72+72+(j+1)%72,k*72+72+j) for k in range(7) for j in range(72)])
rng=np.random.default_rng(5); VV,FF=[],[]; nb=0
def add(P,F):
    global nb
    VV.append(P); FF.extend((np.array(F)+nb).tolist()); nb+=len(P)
pos=[(0,0)]+[(.62*math.cos(q),.62*math.sin(q)) for q in np.arange(5)*2*math.pi/5+.3]+[(.80*math.cos(q),.80*math.sin(q)) for q in np.arange(4)*2*math.pi/4+.9]
for i,(p,q) in enumerate(pos):
    c=cb+(rb-.004)*(p*e1+q*e2); d=ax+.10*(p*e1+q*e2)+rng.normal(0,.018,3); d/=np.linalg.norm(d); H=.175+rng.uniform(-.018,.022); f1=np.cross(d,(.3,1.,.1)); f1/=np.linalg.norm(f1); f2=np.cross(d,f1); a_=np.linspace(0,2*math.pi,10,endpoint=False)
    A=[c+d*z+r*(np.outer(np.cos(a_),f1)+np.outer(np.sin(a_),f2)) for z,r in((-.05,.0033),(H,.0033),(H+.002,.0042),(H+.011,.0042),(H+.012,.0005))]; add(np.concatenate(A),[(k*10+j,k*10+(j+1)%10,k*10+10+(j+1)%10,k*10+10+j) for k in range(4) for j in range(10)])
    ph=rng.uniform(0,6)
    for g in range(3):
        n=math.cos(ph+g*2.094)*f1+math.sin(ph+g*2.094)*f2; m=np.cross(d,n); z=np.linspace(0,1,24); la=.0130*np.minimum(1,(z*2.6))**.8*np.clip((1-z)*9,0,1)**.5+.0008*np.sin(z*70); base=c+d*(H-.085+.075*z[:,None]); X=np.concatenate([base+n*.002+m*.0007,base+n*(.002+la)[:,None]+m*.0003,base+n*(.002+la)[:,None]-m*.0003,base+n*.002-m*.0007]); add(X,[(a1*24+k,a1*24+k+1,((a1+1)%4)*24+k+1,((a1+1)%4)*24+k) for a1 in range(4) for k in range(23)])
obj('fleches_carquois',np.concatenate(VV),FF)
# ---------- sol : la terre passe sous les semelles
T=bpy.data.objects['terre']; P=lire(T); sy=np.where(abs(np.diff(P[:,1]))>1e-5)[0]; sx=np.where(abs(np.diff(P[:,0]))>1e-5)[0]; pas=int((sy if len(sy)<len(sx) else sx)[0])+1; gz=P[:,2].reshape(-1,pas); gX=P[:,0].reshape(-1,pas); gY=P[:,1].reshape(-1,pas); print('TERRE grille',gz.shape)
ref=np.roll(np.roll(gz,gz.shape[0]//4,0),gz.shape[1]//5,1)          # efface les empreintes de l'ancienne pose
for q in((.42,-.07),(-.41,-.03)): w=1-ss((np.hypot(gX-q[0],gY-q[1])-.19)/.06); gz=gz*(1-w)+ref*w
P[:,2]=gz.ravel()
for n in('jambe_g','jambe_d'):
    q=lire(O[n]); q=q[q[:,2]<.03]; lo2,hi2=q.min(0)-.03,q.max(0)+.03; occ=np.zeros((int((hi2[0]-lo2[0])/.006)+1,int((hi2[1]-lo2[1])/.006)+1)); occ[((q[:,0]-lo2[0])/.006).astype(int),((q[:,1]-lo2[1])/.006).astype(int)]=1
    for _ in range(3): occ=np.maximum.reduce([occ,np.roll(occ,1,0),np.roll(occ,-1,0),np.roll(occ,1,1),np.roll(occ,-1,1)])
    w=(P[:,0]>lo2[0])&(P[:,0]<hi2[0])&(P[:,1]>lo2[1])&(P[:,1]<hi2[1]); i=np.where(w)[0]; k=occ[((P[i,0]-lo2[0])/.006).astype(int),((P[i,1]-lo2[1])/.006).astype(int)]>0; P[i[k],2]=np.minimum(P[i[k],2],.0015)
e_=np.minimum(np.minimum(P[:,0]-P[:,0].min(),P[:,0].max()-P[:,0]),np.minimum(P[:,1]-P[:,1].min(),P[:,1].max()-P[:,1])); w=ss(e_/.30); P[:,2]=P[:,2]*w-.004*(1-w); ecrire(T,P)
# ---------- colonnes du palais
def colonne(x,y):
    m_=240; t=np.linspace(0,2*math.pi,m_,endpoint=False); fl=abs(np.sin(t*10)); A=[]
    for z,r_,c_ in [(0,.50,0),(.12,.50,0),(.13,.49,0),(.13,.43,0),(.22,.43,0),(.24,.40,0),(.27,.355,0),(.31,.355,1)]+[(z,.355-.055*(z/5)**1.4,1) for z in np.linspace(.4,5.2,20)]+[(5.21,.30,0),(5.24,.32,0),(5.26,.30,0),(5.40,.42,0),(5.44,.45,0)]: rr=r_-(.020*(fl)**.7 if c_ else 0); A.append(np.c_[x+rr*np.cos(t),y+rr*np.sin(t),np.full(m_,z)])
    n_=len(A); o=obj('colonne',np.concatenate(A),[(k*m_+j,k*m_+(j+1)%m_,k*m_+m_+(j+1)%m_,k*m_+m_+j) for k in range(n_-1) for j in range(m_)]); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); return o
for x in(-6.4,-2.9,.6,4.1,7.6,11.1): colonne(x,3.0)
# ---------- controles
def arb(*ns): 
    A,F,b=[],[],0
    for n in ns: q=lire(O[n]); A+=q.tolist(); F+=[[i+b for i in p.vertices] for p in O[n].data.polygons]; b+=len(q)
    return BVHTree.FromPolygons(A,F)
bv=arb('tenue','gravures','tete','bras_g','bras_d','gorge')
for n,a_,b_ in(('corde haute',c0,c1),('corde basse',np.array((-.055,-.1,1.55)),np.array((.469,-.131,.967))),('fleche',np.array((-.04,-.1,1.59)),np.array((.95,-.1,1.59)))):
    d_=[(bv.find_nearest(V(a_+(b_-a_)*k))[3],round(float(k),2)) for k in np.linspace(.02,.98,90)]; av=[bv.ray_cast(V(a_+(b_-a_)*k),V((0,-1,0)))[3] for k in np.linspace(.02,.98,90)]; print('MARGE',n,'min mm',round(min(d_)[0]*1000,1),'a',min(d_)[1],'points derriere une surface',sum(x is not None and x<.12 for x in av))
bpy.ops.wm.save_as_mainfile(filepath=D+'perso/scene.blend')
