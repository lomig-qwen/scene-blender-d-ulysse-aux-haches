"""Arc, flèche et brassards d'après les planches. blender -b ulysse_bras_v2.blend -P equip1.py -- --preview | -b ulysse_equip1.blend -P equip1.py -- --rendu <vue>"""
import bpy,sys,math,numpy as np
from mathutils import Vector as V
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; CLAY=bpy.data.materials['argile']; AY,AZ=-.10,1.59; BY=-.131
def obj(name,verts,faces,m=CLAY,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return o
KEY=np.array([[int(c) for c in l] for l in ('11111110','10000010','10111010','10100010','10111110','10000000','11111111')])
def grid_mesh(name,P,ferme=True,bouts=True):
    r,n=P.shape[:2]; idx=np.arange(r*n).reshape(r,n); nx=np.roll(idx,-1,1); a,b,c,d=idx[:-1],nx[:-1],nx[1:],idx[1:]
    if not ferme: a,b,c,d=a[:,:-1],b[:,:-1],c[:,:-1],d[:,:-1]
    f=np.stack((a,b,c,d),-1).reshape(-1,4).tolist()
    if bouts and ferme: f+=[idx[0].tolist()[::-1],idx[-1].tolist()]
    return obj(name,P.reshape(-1,3).tolist(),f)
def fil(name,pts,r):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.use_fill_caps=True; cu.materials.append(CLAY)
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.points.foreach_set('co',np.c_[np.asarray(pts),np.ones(len(pts))].ravel()); sp.use_smooth=True
    S.collection.objects.link(bpy.data.objects.new(name,cu))
def branche():
    """ligne moyenne (x,z) d'une branche, volute comprise ; renvoie fonctions pour le haut et le bas"""
    out={}
    for sg in (1,-1):
        k=[(.735,0),(.7365,.05),(.7440,.10),(.7520,.16),(.7300,.235),(.6500,.330),(.5550,.430),(.4950,.520),(.4760,.600),(.4850,.650)] if sg>0 else [(.735,0),(.7415,.05),(.7480,.10),(.7540,.15),(.7330,.235),(.6500,.330),(.5550,.430),(.4950,.520),(.4760,.600),(.4850,.650)]
        k=np.array(k); 
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(k,axis=0),axis=1))]; M=np.gradient(k,t,axis=0); u=np.arange(0,t[-1],.0008); i=np.clip(np.searchsorted(t,u,'right')-1,0,len(t)-2)
        h=(t[i+1]-t[i])[:,None]; q=((u-t[i])[:,None])/h
        c=(2*q**3-3*q**2+1)*k[i]+(q**3-2*q**2+q)*h*M[i]+(-2*q**3+3*q**2)*k[i+1]+(q**3-q**2)*h*M[i+1]
        for _ in range(60): c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
        T=c[-1]-c[-2]; th0=math.atan2(T[1],T[0]); a=.150; R0=.0235; th=np.arange(0,1.70*2*math.pi,.03); rho=R0*np.exp(-a*th); tr=np.exp(-((th)/.5)**2)
        dir_=th0-th; ds=rho*.03; vol=c[-1]+np.cumsum(np.c_[np.cos(dir_)*ds,np.sin(dir_)*ds],0)
        C=np.r_[c,vol]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; L=s[len(c)-1]
        ip=lambda x,xs,ys:np.interp(x,xs,ys)
        ep=ip(s,(0,.055,.075,.105,.135,.20,.40,L-.06,L),(.0185,.0185,.0165,.0165,.0195,.0205,.0150,.0098,.0085)); la=ip(s,(0,.055,.075,.105,.135,.20,.40,L-.06,L),(.0185,.0185,.0165,.0165,.0185,.0190,.0145,.0105,.0100))
        n=len(vol); ep[-n:]=np.minimum(ep[-n:],.36*rho); la[-n:]=.0100*(rho/R0)**.35
        for A in (ep,la):
            for _ in range(40): A[1:-n-1]=(A[:-n-2]+2*A[1:-n-1]+A[2:-n])/4
        T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.c_[T[:,1],-T[:,0]]     # N : vers la cible pour le haut
        C3=np.c_[C[:,0],np.full(len(C),BY),AZ+sg*C[:,1]]; T3=np.c_[T[:,0],np.zeros(len(C)),sg*T[:,1]]; N3=np.c_[N[:,0],np.zeros(len(C)),sg*N[:,1]]
        out[sg]=(s,L,C3,T3,N3,ep,la)
    return out
def section(B,s_,ph,off=0.):
    s,L,C,T,N,e,l=B; f=lambda A:np.stack([np.interp(s_,s,A[:,i]) for i in range(3)],-1); c,n=f(C),f(N); ee=np.interp(s_,s,e); ll=np.interp(s_,s,l)
    ca,sa=np.cos(ph),np.sin(ph); m=2.5; g=(np.abs(ca)**m+np.abs(sa)**m)**(-1/m); rond=np.clip((.078-s_)/.012,0,1); g=g*(1-rond)+rond
    return c+n*((ee*g+off)*ca)[...,None]+np.array((0,1.,0))*((ll*g+off)*sa)[...,None]
def feuille(P0,ax,cote,nor,Lg,la,h):
    u=np.linspace(0,1,15); v=np.linspace(-1,1,11); U,W=np.meshgrid(u,v,indexing='ij'); prof=np.sin(np.pi*U**.80)**.85*la
    z=h*(1-np.abs(W)**2.2)*np.sin(np.pi*np.clip(U*.96+.02,0,1))**.5 - .28*h*np.exp(-(W/.13)**2) - .0009
    P=P0+ax*(U*Lg)[...,None]+cote*(W*prof)[...,None]+nor*z[...,None]; grid_mesh('laurier',P,False)
def build():
    ex=S.objects
    for o in list(ex):
        n=o.name.split('.')[0]
        if n in ('arc','poignee','corde') or (n=='penne' and o.type=='MESH'): bpy.data.objects.remove(o); continue
        if n=='l' and len(o.data.vertices)==12: bpy.data.objects.remove(o)
    BR=branche(); rng=np.random.default_rng(2)
    for sg,B in BR.items():
        s,L=B[0],B[1]; n=112; ph=np.linspace(0,2*np.pi,n,endpoint=False); SS,PP=np.meshgrid(s,ph,indexing='ij')
        g=np.zeros_like(SS)                                      # veinage du bois + arêtes sculptées
        for k in range(46):
            p0,w,a=rng.uniform(0,2*np.pi),rng.uniform(.025,.07),rng.uniform(.0002,.00060); d=(PP-p0-.10*np.sin(SS*rng.uniform(9,22)+k)+np.pi)%(2*np.pi)-np.pi
            c0,lg=rng.uniform(.05,L),rng.uniform(.06,.30); g-=a*np.exp(-(d/w)**2)*np.exp(-((SS-c0)/lg)**2)
        for p0 in (math.pi/2-.62,math.pi/2+.62,-math.pi/2-.62,-math.pi/2+.62):
            d=(PP-p0+np.pi)%(2*np.pi)-np.pi; g-=.0012*np.exp(-(d/.055)**2)*np.clip((SS-.16)/.02,0,1)*np.clip((L-.01-SS)/.03,0,1)
        grid_mesh('arc_bois',section(B,SS,PP,g))
        # bagues à méandre
        for s0,s1 in ((.112,.150),(L-.050,L-.036)):
            grand=s0<.2; ss=np.arange(s0,s1,.00035); ph=np.linspace(0,2*np.pi,560,endpoint=False); SS,PP=np.meshgrid(ss,ph,indexing='ij'); x=(SS-s0)/(s1-s0)
            h=.0022*np.minimum(1,np.minimum(x,1-x)/.03)**.5
            if grand:
                h+=.0024*(np.clip(1-((x-.075)/.075)**2,0,1)**.5+np.clip(1-((x-.925)/.075)**2,0,1)**.5)
                nb=6; u=(PP/(2*np.pi)*nb*8).astype(int)%8; row=np.floor((x-.20)/.60*7).astype(int); k=np.where((row>=0)&(row<7),KEY[np.clip(row,0,6),u],0).astype(float)
                for _ in range(3): k=(k+np.roll(k,1,1)+np.roll(k,-1,1)+np.roll(k,1,0)+np.roll(k,-1,0))/5
                h+=.0015*k
            else: h+=.0014*np.abs(np.sin(x*np.pi*3))
            grid_mesh('bague',section(B,SS,PP,h))
        # rameaux de laurier sur les deux flancs
        def rameau(a,b,nf,Lf):
            for cote in (-1,1):
                q=np.linspace(a,b,40); p=section(B,q,np.full(40,cote*np.pi/2)); fil('tige',p+np.array((0,cote*.0002,0)),.0009)
                for i in range(nf):
                    t=i/(nf-1); s_=a+(b-a)*(.05+.92*t); f=lambda A:np.array([np.interp(s_,s,A[:,j]) for j in range(3)]); T,N=f(B[3]),f(B[4]); sc=1-.38*t
                    for c in ((1,-1) if i<nf-1 else (0,)):
                        an=c*(.62-.12*t); ax=T*math.cos(an)+N*math.sin(an); la=N*math.cos(an)-T*math.sin(an); P0=section(B,np.array([s_+(.004 if c<0 else 0)]),np.array([cote*np.pi/2]))[0]
                        feuille(P0+N*c*.0008,ax,la,np.array((0,float(cote),0)),Lf*sc,Lf*.20*sc,.0026)
        rameau(.156,.232,6,.0165); rameau(L-.034,L+.012,4,.0100)
        # ligature de la corde
        sn=L-.030
        for j in range(5):
            q=np.linspace(0,2*np.pi,60); fil('ligature',section(B,sn-.0062+j*.0029+.0016*np.sin(q+j),q,.0010),.00155)
        att=section(B,np.array([sn]),np.array([np.pi]))[0]; doigt=np.array((-.055,AY,AZ+(.024 if sg>0 else -.040)))
        V_=doigt-att; Lc=np.linalg.norm(V_); d=V_/Lc; e1=np.cross(d,(0,1,0)); e1/=np.linalg.norm(e1); e2=np.cross(d,e1)
        t=np.arange(0,Lc,.0011)
        for j in range(3): a=t/.0125*2*np.pi+j*2*np.pi/3; fil('corde_toron',att+d*t[:,None]+(e1*np.cos(a)[:,None]+e2*np.sin(a)[:,None])*.00125,.00135)
        q=np.linspace(0,2*np.pi*9,300); fil('ligature',att+d*(.004+q/(2*np.pi*9)*.024)[:,None]+(e1*np.cos(q)[:,None]+e2*np.sin(q)[:,None])*.0030,.00135)
    t=np.arange(-.040,.0245,.0011)
    for j in range(3): a=t/.0125*2*np.pi+j*2.0944; fil('corde_toron',np.c_[-.055+.00125*np.cos(a),AY+.00125*np.sin(a),AZ+t],.00135)
    # poignée de cuir plissée, lacée, rivetée
    z=np.arange(1.462,1.600,.0005); ph=np.linspace(0,2*np.pi,240,endpoint=False); ZZ,PP=np.meshgrid(z,ph,indexing='ij'); h=np.zeros_like(ZZ)
    for zc in np.arange(1.468,1.596,.0088):
        zc+=rng.uniform(-.0015,.0015); h-=rng.uniform(.0006,.0013)*np.exp(-((ZZ-zc-.0022*np.sin(PP+rng.uniform(0,6))-.0010*np.sin(2*PP+rng.uniform(0,6)))/.0011)**2)
    for zb in (1.4645,1.5975): h+=.0018*np.clip(1-((ZZ-zb)/.0027)**2,0,1)**.5
    cx=lambda z:np.where(z<AZ,.735+.13*(AZ-z),.735+.02*(z-AZ)); r=.0197+h; r[0]=r[-1]=.0175
    grid_mesh('poignee_cuir',np.stack((cx(ZZ)+r*np.cos(PP),BY+r*np.sin(PP),ZZ),-1))
    for c in (1,-1):
        t=np.linspace(0,1,260); zz=1.470+t*.122; a=-np.pi/2+c*.52*np.cos(t*np.pi*7); rr=.0212; fil('lacet',np.c_[cx(zz)+rr*np.cos(a),BY+rr*np.sin(a),zz],.0012)
    # flèche : pointe foliacée à nervure, ligatures, empennage strié
    x=np.linspace(0,1,60); la=np.interp(x,(0,.12,.20,.42,1),(.0050,.0050,.0058,.0125,.0003)); ep=np.interp(x,(0,.12,.30,.6,1),(.0050,.0050,.0036,.0030,.0003)); a=np.linspace(0,2*np.pi,48,endpoint=False)
    for A in (la,ep):
        for _ in range(4): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
    w=np.clip((x-.12)/.12,0,1)[:,None]; m=2-w*.92; g=(np.abs(np.cos(a))**m+np.abs(np.sin(a))**m)**(-1/m); ty=np.array((0,.35,.937)); tz=np.array((0,-.937,.35))
    P=np.array((.865,AY,AZ))+np.stack((x*.088,0*x,0*x),-1)[:,None]+ty*(la[:,None]*g*np.cos(a))[...,None]+tz*(ep[:,None]*g*np.sin(a))[...,None]; grid_mesh('pointe',P)
    for x0,x1 in ((.845,.866),(-.036,-.026),(.078,.090)):
        q=np.linspace(0,2*np.pi*(x1-x0)/.0019,int((x1-x0)/.0019)*24); fil('ligature',np.c_[x0+q/(2*np.pi)*.0019,AY+.0050*np.cos(q),AZ+.0050*np.sin(q)],.0010)
    for ang in (90,210,330):
        o=np.array((0,math.cos(math.radians(ang)),math.sin(math.radians(ang)))); u=np.linspace(0,1,150); v=np.linspace(0,1,10); U,W=np.meshgrid(u,v,indexing='ij')
        hh=.0165*np.minimum(1,U/.10)**.6*np.clip((1-U)/.75,0,1)**.55*(1-.10*((U*9.3)%1>.93)); n=np.cross((1,0,0),o)
        for c in (1,-1): grid_mesh('penne_fl',np.array((-.026,AY,AZ))+np.array((1.,0,0))*(U*.104+W*.010)[...,None]+o*(.0040+W*hh)[...,None]+n*(c*(.0005+.00022*np.sin(U*330)))[...,None],False)
    brassards()
    from mathutils.bvhtree import BVHTree; import bmesh          # lanière : retirer ce qui s'est plaqué sur le bras et la main
    dg=bpy.context.evaluated_depsgraph_get(); arbres=[BVHTree.FromObject(S.objects[n],dg) for n in ('main_corde','bras_corde','brassard_corde')]
    for o in list(S.objects):
        if o.type!='MESH' or not o.name.startswith('baudrier'): continue
        bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world
        mal=[v for v in bm.verts if (M@v.co).y<-.060 and (M@v.co).x<0 and any((h:=t.find_nearest(M@v.co))[0] is not None and h[3]<.020 for t in arbres)]
        print('LANIERE',o.name,len(bm.verts),'retirés',len(mal)); bmesh.ops.delete(bm,geom=mal,context='VERTS'); bm.to_mesh(o.data); bm.free()
    bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_equip1.blend')
def brassards():
    import openvdb
    src=open(D+'pieds_modele.py').read(); g=globals(); exec(src[:src.index('def sole2d')].replace('VX=0.0012','VX=0.0008'),g); globals()['obj']=OBJ
    def smooth01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
    for c,b in (('arc',(.450,-.045,1.500)),('corde',(-.445,.050,1.612))):
        m=np.load(D+f'mains_scan/main_{c}.npz'); b=np.array(b); h=m['coupe']; L=np.linalg.norm(h-b); d=(h-b)/L; u=np.array((0,0,1.)); u-=d*(u@d); u/=np.linalg.norm(u); w=np.cross(d,u); w=-w if w[1]>0 else w
        p0,p1=b+d*L*.24,b+d*L*.98; lo=np.minimum(p0,p1)-.062; hi=np.maximum(p0,p1)+.062; vx=VX; i0=np.floor(lo/vx).astype(int); n=np.ceil(hi/vx).astype(int)-i0; F=None
        for nom in ('bras_'+c,'main_'+c):
            o=S.objects[nom]; me=o.data; me.calc_loop_triangles(); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T)
            gr=openvdb.FloatGrid.createLevelSetFromPolygons(P.reshape(-1,3),triangles=T.reshape(-1,3).astype(np.uint32),transform=openvdb.createLinearTransform(voxelSize=vx),halfWidth=14)
            A=np.empty(tuple(n),np.float32); gr.copyToArray(A,ijk=tuple(int(i) for i in i0)); F=A if F is None else np.minimum(F,A)
        X=[((np.arange(n[i])+i0[i])*vx-b[i]).astype(np.float32).reshape([-1 if j==i else 1 for j in range(3)]) for i in range(3)]
        dot=lambda e:sum(X[i]*np.float32(e[i]) for i in range(3)); t=dot(d); a=dot(w); q=dot(u); ph=np.arctan2(q,a); R=.032-.010*np.clip(t/L,0,1); v=ph*R            # v=0 : face visible
        t0=L*.30-.016*np.exp(-(ph/.75)**2); t1=L*.93; x=np.minimum(t-t0,t1-t)               # bord côté coude en pointe
        H=np.full(F.shape,.0034,np.float32)
        H+=.0024*np.clip(1-((x-.0035)/.0035)**2,0,1)**.5+.0013*np.clip(1-((x-.0125)/.0016)**2,0,1)**.5
        pas=.0042; H+=.0009*np.clip(1-((x-.0092)**2+((v/pas-np.round(v/pas))*pas)**2)/.0011**2,0,1)**.5     # couture
        cy=(t0+t1)/2; ax=t-(L*.62); lau=np.zeros_like(H)                                  # rameau de laurier en relief
        lau=np.maximum(lau,.0016*np.clip(1-(v/.0010)**2,0,1)**.5*(np.abs(ax)<.036))
        for i in range(6):
            s0=-.036+i*.0125; sc=1-.05*i
            for k in ((1,-1) if i<5 else (0,)):
                an=k*.72; e=ax-s0; al=e*math.cos(an)+v*math.sin(an); tr=-e*math.sin(an)+v*math.cos(an); Lf=.0165*sc; z=np.clip(al/Lf,0,1); la=.0029*sc*np.sin(np.pi*z**.8)**.85+1e-6
                lau=np.maximum(lau,np.where((al>0)&(al<Lf),.0024*np.clip(1-(tr/la)**2,0,1)**.5-.0008*np.exp(-(tr/.0005)**2),0))
        H+=lau
        dos=np.abs(ph)>1.15                                                                # sangles + boucles sur l'autre face
        for f in (.42,.62,.82):
            z=t-L*f; H+=np.where(dos,.0022*smooth01((.0062-np.abs(z))/.0008),0)
            for sgn in (1,-1):
                k=v-sgn*1.75*R; bo=np.maximum(np.abs(z)/.0100,np.abs(k)/.0085); H+=.0026*np.clip(1-((bo-.86)/.16)**2,0,1)**.5
        rngv=np.sin(t*410+3*np.sin(v*160))*np.sin(v*370+2*np.sin(t*230)); H+=.00010*rngv      # grain du cuir
        G=smax(F-H,-x,.0016); G=smax(G,-(F+.0012),.0005); G=smax(G,np.sqrt(a*a+q*q)-(.060-.010*np.clip(t/L,0,1)),.002)
        mesh_from(np.ascontiguousarray(G),i0*vx,'brassard_'+c,lambda p:p)
OBJ=obj
if '--rendu' not in sys.argv: build()
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
co=S.camera; cam=co.data; prev='--preview' in sys.argv; cam.dof.aperture_fstop=11
VUES={'arc':((1.35,-3.6,1.62),(.36,-.12,1.59),72,(.70,-.14,1.6),(1080,1350)),'main':((.98,-1.02,1.66),(.655,-.10,1.545),62,(.735,-.16,1.55),(1920,1080)),'volute':((.80,-.72,2.36),(.500,-.13,2.215),85,(.49,-.14,2.23),(1920,1080)),'corde':((-.06,-1.22,1.70),(-.225,-.08,1.560),80,(-.20,-.13,1.58),(1920,1080))}
S.cycles.samples=16 if prev else 64; S.cycles.adaptive_threshold=.04
for k,(p,t,l,f,rs) in VUES.items():
    if ('--rendu' in sys.argv or '--vue' in sys.argv) and k not in sys.argv: continue
    co.location=p; cam.lens=l; look(co,t); cam.dof.focus_distance=(V(f)-co.location).length
    S.render.resolution_x,S.render.resolution_y=[r//2 for r in rs] if prev else rs; S.render.filepath=D+(f'preview_{k}.png' if prev else f'ulysse_equip_{k}.png'); bpy.ops.render.render(write_still=True)
