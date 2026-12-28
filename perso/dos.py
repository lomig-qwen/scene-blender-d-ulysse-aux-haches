"""Bas du dos (exec depuis assemble.py) : retire les lambeaux de Hunyuan, pose ceinture, lanieres et tunique."""
def ptsell(phi,a,b,y0): return np.stack((a*np.cos(phi),y0+b*np.sin(phi)),-1)
P=lire(t); w=(P[:,2]>1.085)&(P[:,2]<1.42)&(P[:,1]>.045)&~((P[:,0]>.195)&(P[:,1]<.09)&(P[:,2]<1.25)); f=np.interp(P[:,2],[1.09,1.2,1.42],[1.0,1.0,1.12]); rho=np.hypot(P[:,0]/(.176*f),(P[:,1]+.005)/(.134*f)); k=np.where(w&(rho>1),(1+.05*(rho-1))/rho,1.); P[:,0]*=k; P[:,1]=(P[:,1]+.005)*k-.005; ecrire(t,P); bm=bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table()
kill=(P[:,2]<1.105)&(P[:,1]>.045+.0*P[:,2])&~((P[:,0]>.185)&(P[:,1]<.135-.25*np.clip(P[:,2]-.85,0,1))&(P[:,2]<1.12)); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(kill)[0]],context='VERTS'); vu=set()
for v in list(bm.verts):
    if v in vu: continue
    pile=[v]; vu.add(v); c=[]
    while pile:
        k=pile.pop(); c.append(k)
        for e in k.link_edges:
            o2=e.other_vert(k)
            if o2 not in vu: vu.add(o2); pile.append(o2)
    if len(c)<3000: bmesh.ops.delete(bm,geom=c,context='VERTS')
bm.to_mesh(t.data); bm.free()
VV,FF=[],[]
def nappe(X,dos=None):
    """grille (n,m,3) ; dos : epaisseur -> volume ferme"""
    n,m=X.shape[:2]; b=sum(len(v) for v in VV); i=b+np.arange(n*m).reshape(n,m); q=lambda i:np.stack((i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]),-1).reshape(-1,4)
    VV.append(X.reshape(-1,3)); FF.extend(q(i).tolist())
    if dos is not None:
        VV.append((X-dos).reshape(-1,3)); j=i+n*m; FF.extend(q(j)[:,::-1].tolist())
        for a,b2 in((i[:,0],j[:,0]),(i[-1],j[-1]),(i[::-1,-1],j[::-1,-1]),(i[0,::-1],j[0,::-1])): FF.extend(np.stack((a[:-1],b2[:-1],b2[1:],a[1:]),-1)[:,::-1].tolist())
Y0=-.005
def corps(phi,z,sup=0.):
    w=ss((1.10-z)/.10)*.012+np.clip((1.06-z)/.33,0,1.1); a=.172+.095*w+sup; b=.128+.052*w+sup; return np.stack((a*np.cos(phi),Y0+b*np.sin(phi),np.broadcast_to(z,phi.shape)),-1)
def normale(phi): n=np.stack((np.cos(phi)*.7,np.sin(phi),0*phi),-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def lisere(e,w=.10): return ((e>.06)&(e<.06+w)).astype(float)
# lanieres : deux rangs
def laniere(phc,dph,z1,z0,sup,ep=.005,rivet=True):
    n,m=70,31; vv,uu=np.meshgrid(np.linspace(0,1,n),np.linspace(-1,1,m),indexing='ij'); L=z1-z0; pointe=.030*(1-abs(uu)); z=z1-vv*(L-.030+pointe); larg=(1+.10*vv)
    ph=phc+uu*dph*larg; X=corps(ph,z,sup); N=normale(ph); lw=dph*.2
    bord=np.minimum((1-abs(uu))*lw,(z-(z0+.030-pointe))*1.0); rel=.0020*(bord>.0035)*(bord<.0065)+.0012*np.exp(-(uu/.75)**8)*0+.0016*np.sin(phc*7+vv*5)*vv
    if rivet: r=np.hypot(uu*lw,(z-(z0+.034))); rel=rel+.0055*np.sqrt(np.clip(1-(r/.0085)**2,0,1))
    nappe(X+N*(rel+ep)[...,None],N*ep)
nb=9; d=(math.pi-.10)/nb
for i in range(nb):
    p=.05+d*(i+.5); L0=.80-.030*math.sin(i*2.1)-(.016 if i%2 else 0); laniere(p,d*.455,1.075,L0,.010+(.0035 if i%2 else 0))
for i in range(nb+1): laniere(.05+d*i if 0<i<nb else .05+d*i+(.2 if i==0 else -.2)*d*2,d*.40,1.075,.985+.006*(i%2),.021)
# ceinture
n,m=26,240; vv,ph=np.meshgrid(np.linspace(0,1,n),np.linspace(-.12,math.pi+.12,m),indexing='ij'); z=1.128-vv*.066; X=corps(ph,np.full_like(z,1.075),.022); X[...,2]=z; N=normale(ph); rel=.004*((vv<.13)|(vv>.87))+.0035*np.sqrt(np.clip(1-(((ph*9.5/math.pi)%1-.5)/.10)**2-((vv-.5)/.12)**2,0,1)); nappe(X+N*rel[...,None],N*.012)
# tunique plissee avec frise
n,m=190,900; vv,ph=np.meshgrid(np.linspace(0,1,n),np.linspace(-.16,math.pi+.16,m),indexing='ij'); hem=.722+.006*np.sin(ph*13)+.004*np.sin(ph*31); z=1.07-vv*(1.07-hem); pl=.55*np.sin(ph*21+1.2*np.sin(ph*3))+.3*np.sin(ph*37+1); X=corps(ph,z,-.004); N=normale(ph); aa=ph*.215; hh=z-hem; fr=grecque(aa,hh-.016,p=.036,H=.026)|(abs(hh-.010)<.0018)|(abs(hh-.048)<.0018)
nappe(X+N*(pl*.013*ss(vv*1.6)+fr*.0018+.0004*np.sin(aa*1100)*np.sin(z*1100))[...,None],N*.003)
me=bpy.data.meshes.new('dos'); me.from_pydata(np.concatenate(VV).tolist(),[],FF); me.update(); o=bpy.data.objects.new('dos',me); S.collection.objects.link(o); me.materials.append(A); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); print('DOS',len(me.vertices))
