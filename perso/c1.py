exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
R=importe(D+'ulysse_equip3.blend',[f'pied_{a}_{b}' for a in('avant','arriere') for b in('peau','lanieres','semelle')])
T=Tas()
for cote,nj in(('avant','jambe_g'),('arriere','jambe_d')):
    j=bpy.data.objects[nj]; J=lire(j); sem=lire(R[f'pied_{cote}_semelle']); ns=J[J[:,2]<.02]
    def axe(P): q=P[:,:2]-P[:,:2].mean(0); w,v=np.linalg.eigh(q.T@q); d=v[:,1]; return d*(-np.sign(d[1]))
    a0,a1=axe(sem),axe(ns); an=math.atan2(a1[1],a1[0])-math.atan2(a0[1],a0[0]); c,s=math.cos(an),math.sin(an); Ro=np.array(((c,-s),(s,c)))
    pe=lire(R[f'pied_{cote}_peau']); q=pe[abs(pe[:,2]-.20)<.004]; c0=(q.min(0)+q.max(0))[:2]/2; q=J[abs(J[:,2]-.20)<.004]; c1=(q.min(0)+q.max(0))[:2]/2; qs=J[abs(J[:,2]-.21)<.004]
    k=1.0; print(cote,'rotation',round(math.degrees(an)),'cheville',c0.round(3),'->',c1.round(3),'largeurs',np.ptp(qs,0).round(3),'long.',np.ptp(sem@np.r_[a0,0]).round(3),np.ptp(ns@np.r_[a1,0]).round(3))
    for b in('peau','lanieres','semelle'):
        o=R[f'pied_{cote}_{b}']; P=lire(o); P[:,:2]=(P[:,:2]-c0)@Ro.T*k+c1
        if b=='peau': # la cheville suit l'axe de la jambe
            for z0 in np.arange(.20,.42,.01):
                m=(P[:,2]>=z0)&(P[:,2]<z0+.01)
                if m.sum(): t=J[abs(J[:,2]-z0-.005)<.004]; pm=P[m]; d=(t.min(0)+t.max(0))[:2]/2-(pm.min(0)+pm.max(0))[:2]/2; P[m,:2]=c1+(P[m,:2]-c1)*.96
        ecrire(o,P); o.name={'peau':'pied_','lanieres':'sandale_','semelle':'semelle_'}[b]+nj[-1]
        if b=='peau': supprime(o,P[:,2]>.245)
        if b=='lanieres': supprime(o,P[:,2]>.126)
    supprime(j,J[:,2]<.208)
    # double bride de cheville sur le raccord
    bv=arbre(j,'pied_'+nj[-1]); t=np.linspace(0,2*np.pi,120,endpoint=False); z=np.linspace(.105,.222,48); F=np.zeros((48,120)); C=np.zeros((48,2))
    for i,z_ in enumerate(z):
        q=np.concatenate([lire(bpy.data.objects['pied_'+nj[-1]])[lambda:0] if 0 else pp[abs(pp[:,2]-z_)<.004] for pp in(lire(bpy.data.objects['pied_'+nj[-1]]),)]); C[i]=(q.min(0)+q.max(0))[:2]/2 if len(q) else c1
    C=np.c_[np.poly1d(np.polyfit(z,C[:,0],1))(z),np.poly1d(np.polyfit(z,C[:,1],1))(z)]
    for i,z_ in enumerate(z):
        for k_,a in enumerate(t):
            d=V((math.cos(a),math.sin(a),0)); h=bv.ray_cast(V((*C[i],z_))+d*.075,-d); F[i,k_]=.075-h[3] if h[0] else .03
    F=np.minimum(F,np.median(F)*1.45); F=lisse2(morpho(F,np.maximum,3),30)
    for iz,(z0,z1) in enumerate(((.112,.131),(.163,.182),(.187,.206))):
        v=np.linspace(0,1,14); zz=z0+(z1-z0)*v; f=np.array([np.interp(zz,z,F[:,k_]) for k_ in range(120)]).T; cc=np.stack([np.interp(zz,z,C[:,i]) for i in(0,1)],-1); pr=.0030+.0010*((v<.16)|(v>.84)); 
        X=lambda r:np.stack((cc[:,:1]+r*np.cos(t),cc[:,1:]+r*np.sin(t),np.repeat(zz[:,None],120,1)),-1)
        A,B=X(f+pr[:,None]),X(f-.004); T.add(np.concatenate([A,B[::-1],A[:1]]),True)
        # boucle sur l'exterieur
        if not iz: continue
        sg=1 if nj[-1]=='g' else -1; a=0 if sg>0 else np.pi; m=int(a/(2*np.pi)*120); rz=lambda x,y:np.array((cc[7,0],cc[7,1],0))+np.array((math.cos(a+x/.045),math.sin(a+x/.045),0))*(np.interp(a+x/.045,t,f[7],period=2*np.pi)+.0040)+np.array((0,0,zz[7]+y)); w,h=.0105,(z1-z0)*.62
        pts=[rz(*p) for p in((-w,-h),(w,-h),(w,h),(-w,h),(-w,-h))]; balaye(T,np.concatenate([np.linspace(pts[i],pts[i+1],8)[:-1] for i in range(4)]+[pts[-1:]]),.0016,.0016,m=8,ref=(math.cos(a),math.sin(a),0)); balaye(T,np.linspace(rz(-w,0),rz(w*1.1,0),8),.0012,.0012,m=8,ref=(math.cos(a),math.sin(a),0))
T.fin('brides_cheville')
# haut des cuisses : prolonge le contour reel de la jambe sous la tunique
t=np.linspace(0,2*np.pi,160,endpoint=False)
for n,sg in(('jambe_g',1),('jambe_d',-1)):
    bv=arbre(n); J=lire(bpy.data.objects[n]); zr=np.linspace(.640,.698,30); sl=[J[abs(J[:,2]-z)<.004] for z in zr]; cr=np.array([(q.min(0)+q.max(0))[:2]/2 for q in sl]); px_=[np.polyfit(zr,cr[:,i],1) for i in(0,1)]; R=np.zeros((30,160))
    for i,z in enumerate(zr):
        for k,a in enumerate(t): d=V((math.cos(a),math.sin(a),0)); h=bv.ray_cast(V((np.polyval(px_[0],z),np.polyval(px_[1],z),z))+d*.2,-d); R[i,k]=.2-h[3] if h[0] else np.nan
    R=np.where(np.isnan(R),np.nanmedian(R),R); R=lisse2(R,2); r=R[-6:].mean(0); r0=r.copy()
    for _ in range(40): r=(r*2+np.roll(r,1)+np.roll(r,-1))/4
    supprime(bpy.data.objects[n],J[:,2]>.692); X=[]
    for i,z in enumerate(zr): X.append((z,R[i]+(R[-3:].mean(0)-R[i])*0-.0012+.0017*ss((z-.645)/.04)))
    for z in np.linspace(.701,.98,34): X.append((z,(X[29][1])*(1-(k:=ss((z-.698)/.05)))+(r+.0006)*k))
    Y=[]
    for z,rr in X: cx=np.polyval(px_[0],min(z,.72)); cy=np.polyval(px_[1],min(z,.72)); g=ss((z-.74)/.2); Y.append(np.stack((cx+(sg*.095-cx)*g+rr*np.cos(t),cy+rr*np.sin(t),np.full(160,z)),-1))
    T=Tas(); T.add(np.array(Y),True); T.fin('haut_'+n)
# sol : contact des semelles, sans les anciennes empreintes
o=bpy.data.objects['terre']; P=lire(o); pas=len(np.unique(P[:,0].round(5))); print('TERRE',pas,P[:3].round(3))
Q=np.concatenate([lire(bpy.data.objects['semelle_'+c]) for c in'gd']); Q=Q[Q[:,2]<.004]; lo=np.array((-1.1,-1.05)); occ=np.zeros((660,520)); k=((Q[:,:2]-lo)/.004).astype(int); occ[k[:,0],k[:,1]]=1; from_=occ
for a in(0,1):
    f=np.maximum.accumulate(occ,a); b=np.flip(np.maximum.accumulate(np.flip(occ,a),a),a); occ_=f*b; from_=np.maximum(from_,0) if a==0 else from_; occ=occ if a==0 else occ
f1=np.maximum.accumulate(occ,0)*np.flip(np.maximum.accumulate(np.flip(occ,0),0),0); f2=np.maximum.accumulate(occ,1)*np.flip(np.maximum.accumulate(np.flip(occ,1),1),1); occ=f1*f2; w=lisse2(morpho(occ,np.maximum,2,False),6,False); i=((P[:,:2]-lo)/.004).astype(int); ok=(i[:,0]>=0)&(i[:,0]<660)&(i[:,1]>=0)&(i[:,1]<520); g=np.zeros(len(P)); g[ok]=w[i[ok,0],i[ok,1]]
P[:,2]=P[:,2]*(1-g)+np.minimum(P[:,2],.0012)*g; ecrire(o,P); print('SEMELLES z',Q[:,2].min().round(4))
# les gravures de jambiere suivent deja la jambe (pose.py)
sauve('s1')
