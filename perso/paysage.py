"""Paysage autour du temple : relief erode, mer, oliviers, cyprès, garrigue, rochers, ruines. scene.blend -> scene.blend (relancable, apres exterieur.py)"""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read()); exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/vieille_pierre.py').read()); import time; t0=time.time(); g=np.random.default_rng(5); YC=-.10; SOL=-1.26
for o in list(S.objects):
    if o.name.startswith('EP_') or o.name in('E_terrain','E_blocs') or o.name.startswith(('E_terrain.','E_blocs.')): bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.meshes):
    if not m.users and m.name.startswith('EP_'): bpy.data.meshes.remove(m)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vn(x,y,f,s):
    G=np.random.default_rng(s).random((256,256)); u,v=x*f+99,y*f+99; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*a*(a*(a*6-15)+10),b*b*b*(b*(b*6-15)+10); i,j=i&255,j&255; k,l=(i+1)&255,(j+1)&255; return (G[i,j]*(1-a)+G[k,j]*a)*(1-b)+(G[i,l]*(1-a)+G[k,l]*a)*b
fb=lambda x,y,f,s,o=4:sum(vn(x,y,f*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
# ---------- matieres : meme blanc partout + brume (seulement vue par la camera)
def matiere(nom,grain,voile=3000):
    m=bpy.data.materials.get(nom)
    if m: bpy.data.materials.remove(m)
    m=bpy.data.materials.new(nom); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; out=N['Material Output']; b.inputs['Base Color'].default_value=(.8,.8,.8,1); b.inputs['Roughness'].default_value=.85
    if grain:
        pos=N.new('ShaderNodeNewGeometry').outputs['Position']; h=None
        for f,a in grain:
            n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=f; n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.68; L.new(pos,n.inputs['Vector']); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; L.new(n.outputs[0],q.inputs[0]); q.inputs[1].default_value=a
            if h: L.new(h,q.inputs[2])
            else: q.inputs[2].default_value=0
            h=q.outputs[0]
        u=N.new('ShaderNodeBump'); u.inputs['Distance'].default_value=1; u.inputs['Strength'].default_value=1; L.new(h,u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    cd=N.new('ShaderNodeCameraData'); e=N.new('ShaderNodeEmission'); e.name='brume'; e.inputs[0].default_value=(1,1,1,1); e.inputs[1].default_value=.50; mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath')
    def ma(op,x,y): n=N.new('ShaderNodeMath'); n.operation=op; [L.new(v,n.inputs[i]) if not isinstance(v,(int,float)) else setattr(n.inputs[i],'default_value',v) for i,v in enumerate((x,y))]; return n.outputs[0]
    f=ma('SUBTRACT',1,ma('EXPONENT',ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',cd.outputs['View Distance'],60),0),-1/voile),0)); f=ma('MULTIPLY',ma('MULTIPLY',f,.94),lp.outputs['Is Camera Ray']); L.new(f,mx.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); return m
matiere('EP_sol',((.6,.25),(5,.055),(38,.012))); matiere('EP_loin',((.012,16),(.05,4.5),(.35,1.0),(2.2,.22))); matiere('EP_roche',((1.3,.12),(7,.035),(40,.007))); matiere('EP_plante',None); matiere('EP_ecorce',((14,.020),(60,.006))); mm=matiere('EP_mer',((.045,1.5),(.22,.42),(1.3,.09),(6,.015)),9000); mm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.38
# ---------- hauteur du terrain
RL=np.load('/home/user/scene-blender-d-ulysse-aux-haches/perso/relief.npz'); HR=RL['H']; x0,pas=float(RL['x0']),float(RL['pas']); MER=SOL-38.6
def lit(G,x,y):      # interpolation cubique
    n=G.shape[0]; u=np.clip((x-x0)/pas,1.001,n-2.002); v=np.clip((y-x0)/pas,1.001,n-2.002); i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j
    w=lambda t:(-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3); A,B=w(a),w(b); return sum(A[p]*B[q]*G[i+p-1,j+q-1] for p in range(4) for q in range(4))
CH=spline(np.array([(27.2,-.1,0),(33,-.5,0),(40,-3.5,0),(49,-9.5,0),(58,-13,0),(70,-12,0),(84,-4,0),(100,8,0),(122,14,0)],float),500)[:,:2]
def dch(x,y):        # distance au chemin
    s=x.shape; x,y=x.ravel(),y.ravel(); d=np.full(len(x),99.); w=np.where((x>20)&(x<130)&(abs(y)<40))[0]
    for k in range(0,len(w),60000): q=w[k:k+60000]; d[q]=np.sqrt(((x[q,None]-CH[None,::4,0])**2+(y[q,None]-CH[None,::4,1])**2).min(1))
    return d.reshape(s)
def haut(x,y,fin=True):
    r=np.hypot(np.maximum(abs(x-6.3)-20,0),np.maximum(abs(y-YC)-10,0)); f=ss(r,22,105); z0=SOL+.75*(fb(x,y,1/26,60)-.5)*ss(r,3,20)-.035*r*ss(r,10,40)*0; e=lit(HR,x,y)+MER; h=z0*(1-f)+e*f; am=ss(r,60,260); h=h+am*(9*(fb(x,y,1/55,70,5)-.5)+3.2*(1-abs(2*fb(x,y,1/18,80,4)-1)-.6))*(e>MER-2)
    if fin:
        p=dch(x,y)+.5*(vn(x,y,.6,91)-.5); c=1-ss(p,1.1,2.1); h=h+ss(r,1.,6)*(.20*(fb(x,y,.35,61)-.5)+.09*(1-abs(2*fb(x,y,1.3,64)-1)-.5)+.045*(fb(x,y,4.5,67,3)-.5))*(1-.75*c)-.11*c*ss(r,.3,3)+.07*np.exp(-((p-2.2)/.5)**2)*ss(r,1,4)+.10*np.exp(-r/.5)*fb(x,y,.8,68)
    return np.where((abs(x-6.3)<20.4)&(abs(y-YC)<10.6),SOL-.5,h)
def nappe(nom,xs,ys,mat,plus=None):
    X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=haut(X,Y); Z=Z if plus is None else plus(X,Y,Z); n,m=X.shape; i=np.arange(n*m).reshape(n,m); return maille(nom,np.stack((X,Y,Z),-1).reshape(-1,3),np.stack((i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]),-1).reshape(-1,4),mat)
PX0,PX1,PY0,PY1=-60,104,-66,66
nappe('EP_terrain_pres',np.linspace(PX0,PX1,1240),np.linspace(PY0,PY1,1000),'EP_sol')
def bas(X,Y,Z): d=np.minimum(np.minimum(X-PX0,PX1-X),np.minimum(Y-PY0,PY1-Y)); return Z-1.5*np.clip((d-1.5)/3,0,1)
t=np.linspace(-1,1,1050); t=np.sign(t)*(.30*abs(t)+.70*abs(t)**2.4); nappe('EP_terrain_loin',6+t*1270,t*1270,'EP_loin',bas)
a=np.linspace(0,2*np.pi,1501); rr=np.geomspace(1240,10500,430); A,Rr=np.meshgrid(a,rr,indexing='ij'); X,Y=6+Rr*np.cos(A),Rr*np.sin(A); dm=np.radians(238); c=np.cos(A-dm)
def plie(v): v=(v+1300)%5200; return np.where(v>2600,5200-v,v)-1300      # le relief erode se prolonge en miroir, sans couture
Zt=lit(HR,plie(X-6),plie(Y))*(1+1.3*ss(Rr,1350,4800))+14*(fb(X,Y,1/60,44)-.5)*ss(Rr,1300,1700); Z=(MER-30)+(Zt+30)*ss(-c,-.42,-.08); se=2.5      # en face : une ile, meme erosion, tournee vers nous
px,py=X-4300*math.cos(dm+.22),Y-4300*math.sin(dm+.22); qx,qy=-px/se,-py/se; bo=1-ss(np.maximum(abs(qx),abs(qy)),700,1240); Zi=lit(HR,np.clip(qx,-1290,1290),np.clip(qy,-1290,1290)); Z=np.maximum(Z,MER-30+(np.maximum(Zi,-14)*2.6+30)*bo)
hs=Z>MER+4; Z=Z+hs*ss(Z-MER,4,90)*ss(Rr,1240,1700)*(62*(1-abs(2*fb(X,Y,1/330,46,5)-1)-.72)+20*(1-abs(2*fb(X,Y,1/85,56,4)-1)-.72)); n,m=X.shape; i=np.arange(n*m).reshape(n,m); maille('EP_montagnes',np.stack((X,Y,Z),-1).reshape(-1,3),np.stack((i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]),-1).reshape(-1,4),'EP_loin')
maille('EP_mer',np.array([(-14000,-14000,MER),(14000,-14000,MER),(14000,14000,MER),(-14000,14000,MER)],float),np.array([[0,1,2,3]]),'EP_mer'); print('PAYS terrain',round(time.time()-t0,1))
# ---------- outils plantes
def feuilles(P,dirs,L,W,gg):      # une feuille = losange plie, 4 sommets
    n=len(P); d=dirs/np.linalg.norm(dirs,axis=1)[:,None]; s=np.cross(d,gg.normal(size=(n,3))); s/=np.linalg.norm(s,axis=1)[:,None]+1e-9; L=L*gg.uniform(.7,1.25,(n,1)); W=W*gg.uniform(.8,1.2,(n,1)); u=np.cross(s,d)*W*.35; return np.stack((P,P+d*L*.45+s*W+u,P+d*L,P+d*L*.45-s*W+u),1).reshape(-1,3),np.arange(4*n).reshape(-1,4)
class Q_:
    def __init__(s): s.P,s.F,s.M,s.n=[],[],[],0
    def add(s,P,F,m=0): s.P.append(P); s.F.append(F+s.n); s.M.append(np.full(len(F),m,np.int32)); s.n+=len(P)
    def tube(s,C,R,m=8,lob=0,ph=0):
        C=np.asarray(C,float); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; ref=np.array((.31,.95,.05)); e=np.cross(t,ref); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; f=np.cross(t,e); a=np.linspace(0,2*np.pi,m,endpoint=False)[None]; z=np.linspace(0,1,len(C))[:,None]; r=np.asarray(R)[:,None]*(1+lob*(.55*np.sin(3*a+5*z+ph)+.35*np.sin(5*a-7*z+2*ph)+.25*np.sin(11*a+6*z))); X=C[:,None]+e[:,None]*(r*np.cos(a))[...,None]+f[:,None]*(r*np.sin(a))[...,None]; n=len(C); i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,1); s.add(X.reshape(-1,3),np.stack((i[:-1],j[:-1],j[1:],i[1:]),-1).reshape(-1,4),0)
    def fin(s,nom,mats):
        o=maille(nom,np.concatenate(s.P),np.concatenate(s.F),mats[0]); [o.data.materials.append(bpy.data.materials[k]) for k in mats[1:]]; o.data.polygons.foreach_set('material_index',np.concatenate(s.M)); print('PAYS',nom,len(o.data.vertices)); return o
def soude(q0,vx=.030):      # tronc et charpentieres fondus en un seul bois noueux
    o=maille('EP_tmp',np.concatenate(q0.P),np.concatenate(q0.F),'EP_ecorce'); md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=vx; md=o.modifiers.new('l','SMOOTH'); md.iterations=5; md.factor=.5; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); Nn=np.empty(len(P)*3); me.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3); F=np.array([p.vertices[:] for p in me.polygons if len(p.vertices)==4]); bpy.data.meshes.remove(me); s=P+20.; tw=np.stack((s[:,0]*np.cos(P[:,2])-s[:,1]*np.sin(P[:,2]),s[:,0]*np.sin(P[:,2])+s[:,1]*np.cos(P[:,2]),s[:,2]*.16),-1); P=P-Nn*(.055*(1-abs(2*b3(tw,8.)-1))+.022*(1-abs(2*b3(tw+5,19.)-1))+.05*(b3(s,2.4)-.5)+.07*np.clip((b3(s+7,2.1)-.68)/.1,0,1))[:,None]*np.clip((1.9-P[:,2])/1.2,.25,1)[:,None]; return P,F
def olivier(nom,gr,H=5.2):
    gg=np.random.default_rng(gr); q=Q_(); q0=Q_(); bouts=[]
    def br(p,d,l,r,niv):
        n=9 if niv<2 else 6; C=[p]; w=d/np.linalg.norm(d); wa=(.20,.26,.30,.34,.36)[niv]
        for k in range(n-1): w=w+gg.normal(size=3)*wa+np.array((0,0,(.05,.10,.06,-.02,-.10)[niv])); w/=np.linalg.norm(w); C.append(C[-1]+w*l/(n-1))
        C=np.array(C); R=np.linspace(r,r*.55,n)
        if niv==1: c2=spline(C,n*3); c2=np.r_[c2[:1],c2,c2[-1:]]; c2[0]-=w*0+np.array((0,0,.004)); c2[-1]+=w*.01; q0.tube(c2,np.r_[.001,np.linspace(r,r*.55,n*3),.001],20,.12,gr+len(q0.P))
        else: q.tube(spline(C,n*3) if niv<3 else C,np.interp(np.linspace(0,1,n*3),np.linspace(0,1,n),R) if niv<3 else R,(20,12,7,4,3)[niv],(.16,.10,0,0,0)[niv],gr+len(q.P))
        if niv==4: bouts.append(C); return
        for k in range((4,5,5,5)[niv]):
            s=gg.uniform(.35,1) if k else 1; i=min(int(s*(n-1)),n-1); v=gg.normal(size=3); v-=w*v.dot(w); v/=np.linalg.norm(v); br(C[i],w*.55+v*(.75 if k else .25)+np.array((0,0,.12)),l*gg.uniform(.55,.8),max(R[i]*.62,.004),niv+1)
    tr=gg.uniform(.27,.34); h=gg.uniform(.9,1.5); z=np.linspace(-.35,1,26); a0=gg.uniform(0,6); C=np.stack((.22*np.sin(z*2.2+a0)*np.maximum(z,0),.22*np.cos(z*1.9+a0)*np.maximum(z,0),z*h),-1); C[:,:2]-=C[8,:2]; C=np.r_[C[:1]-(0,0,.01),C,C[-1:]+(0,0,.05)]; q0.tube(C,np.r_[.001,tr*(1+.65*np.exp(-np.maximum(z,0)*6))*(1-.18*np.maximum(z,0)),.001],56,.20,a0); top=C[-2]
    for k in range(4): a=a0+k*1.57+gg.uniform(-.4,.4); br(top-np.array((0,0,.22+.16*k))+np.array((math.cos(a),math.sin(a),0))*tr*.25,np.array((math.cos(a)*.8,math.sin(a)*.8,gg.uniform(.7,1.2))),gg.uniform(1.25,1.7)*H/5.2,tr*.55,1)
    q.add(*soude(q0),0); B=np.array(bouts); nb=len(B); nf=int(72000/nb); k=np.repeat(np.arange(nb),nf); s=gg.uniform(0,B.shape[1]-1.001,len(k)); i=s.astype(int); f=(s-i)[:,None]; P=B[k,i]*(1-f)+B[k,i+1]*f; T_=B[k,i+1]-B[k,i]; T_/=np.linalg.norm(T_,axis=1)[:,None]; P=P+gg.normal(size=P.shape)*.05; q.add(*feuilles(P,T_*.8+gg.normal(size=P.shape)*.75+np.array((0,0,.15)),.085,.0125,gg),1); return q.fin(nom,('EP_ecorce','EP_plante'))
def cypres(nom,gr,H=11.,rm=1.05):
    gg=np.random.default_rng(gr); q=Q_(); z=np.linspace(-.3,H*.93,30); q.tube(np.stack((0*z,0*z,z),-1),np.interp(z,(0,H),(.20,.03)),12,.10); pr=lambda t:rm*np.clip(t/.10,0,1)**.7*(1-np.clip((t-.10)/.90,0,1)**1.7)**.9
    lob=lambda a,t:.92+.34*(b3(np.stack((np.cos(a)*2+9,np.sin(a)*2+9,t*H*.45),-1),1.9)-.5)*2+.24*(b3(np.stack((np.cos(a)*2+3,np.sin(a)*2+3,t*H*.8),-1),4.2)-.5)*2+.07*np.sin(a*5+t*9)
    t=np.linspace(.03,.985,70)[:,None]; a=np.linspace(0,2*np.pi,36,endpoint=False)[None]; ta,aa=np.broadcast_arrays(t,a); R_=(pr(ta).ravel()*lob(aa.ravel(),ta.ravel())*.62).reshape(ta.shape); X=np.stack((R_*np.cos(aa),R_*np.sin(aa),ta*H),-1); i=np.arange(X.shape[0]*36).reshape(-1,36); j=np.roll(i,-1,1); q.add(X.reshape(-1,3),np.stack((i[:-1],j[:-1],j[1:],i[1:]),-1).reshape(-1,4),1)
    n=120000; t=gg.uniform(.025,1,n*2); t=t[gg.random(n*2)<(pr(t)/rm*.95+.06)][:n]; a=gg.uniform(0,2*np.pi,len(t)); R_=pr(t)*lob(a,t)*(.62+.52*gg.random(len(t))**.8); P=np.stack((R_*np.cos(a),R_*np.sin(a),t*H),-1); q.add(*feuilles(P,np.stack((np.cos(a)*.42,np.sin(a)*.42,0*a+1),-1)+gg.normal(size=P.shape)*.22,.17,.013,gg),1); return q.fin(nom,('EP_ecorce','EP_plante'))
def buisson(nom,gr,n=9000,lf=.045,wf=.011):
    gg=np.random.default_rng(gr); q=Q_(); c=gg.normal(size=(7,3))*np.array((.26,.26,.07)); rc=gg.uniform(.20,.36,7); k=gg.integers(0,7,n); d=gg.normal(size=(n,3)); d[:,2]=abs(d[:,2])*.9; d/=np.linalg.norm(d,axis=1)[:,None]; P=c[k]+d*(rc[k]*gg.uniform(.55,1.05,n)**.6)[:,None]; P[:,2]=np.maximum(P[:,2]*.85,-.02); q.add(*feuilles(P,d+gg.normal(size=P.shape)*.5+np.array((0,0,.35)),lf,wf,gg),0)
    for e in range(60): d_=d[e*7]; p=c[k[e*7]]*.3; q.tube(np.array([p-(0,0,.1),p*.6+P[e*7]*.4+(0,0,.03),P[e*7]]),(.009,.006,.003),4)
    return q.fin(nom,('EP_plante',))
def touffe(nom,gr,n=75,h=.34):
    gg=np.random.default_rng(gr); a=gg.uniform(0,2*np.pi,n); r=gg.uniform(0,.075,n); p=np.stack((r*np.cos(a),r*np.sin(a),0*a-.02),-1); b=a+gg.normal(size=n)*.7; L=h*gg.uniform(.45,1.2,n); pen=gg.uniform(.15,.95,n); s=np.linspace(0,1,5)[None]; X=np.stack((p[:,:1]+np.cos(b)[:,None]*(L*pen)[:,None]*s**1.8,p[:,1:2]+np.sin(b)[:,None]*(L*pen)[:,None]*s**1.8,p[:,2:]+L[:,None]*s*(1-.38*pen[:,None]*s)),-1); w=(.0042*(1-s**2*.92))[...,None]*np.stack((-np.sin(b),np.cos(b),0*b),-1)[:,None]; V_=np.stack((X-w,X+w),2).reshape(-1,3); i=np.arange(n)[:,None]*10+np.arange(4)[None]*2; F=np.stack((i,i+1,i+3,i+2),-1).reshape(-1,4); q=Q_(); q.add(V_,F,0); return q.fin(nom,('EP_plante',))
def rocher(nom,gr,n=46,plat=.7):
    gg=np.random.default_rng(gr); I,F=_gabarit((n,n,n),None); d=I/(n-1)*2-1; d=np.tan(d*np.pi/4*.98); d/=np.linalg.norm(d,axis=1)[:,None]; pl=gg.normal(size=(17,3)); pl/=np.linalg.norm(pl,axis=1)[:,None]; di=gg.uniform(.50,.95,17); c=d@pl.T; r=np.where(c>.05,di/np.maximum(c,.05),9).min(1); r=np.minimum(r,1.15); P=d*r[:,None]; q=P*1.0+gr*3.1; st=b3(q*np.array((.5,.5,3.2)),2.6); P=P-d*(.10*(b3(q,1.7)-.3)+.060*(1-abs(2*b3(q+4,3.6)-1))+.05*st+.030*b3(q+9,9.)+.10*np.clip((b3(q+6,2.6)-.62)/.12,0,1))[:,None]; P=P*np.array((1,gg.uniform(.7,1),plat*gg.uniform(.7,1.1)))*.5; o=maille(nom,P,F,'EP_roche'); return o
def seme(nom,objet,P,taille,yaw=None):       # un carre par exemplaire : Blender y pose une copie de l'objet
    n=len(P); taille=np.broadcast_to(taille,n); yaw=g.uniform(0,2*np.pi,n) if yaw is None else yaw; c,s=np.cos(yaw)*taille/2,np.sin(yaw)*taille/2; z=P[:,2]; V_=np.stack([np.stack((P[:,0]+a*c-b*s,P[:,1]+a*s+b*c,z),-1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3); o=maille('EP_sem_'+nom,V_,np.arange(4*n).reshape(-1,4),'EP_plante',False); objet.parent=o; o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1; o.show_instancer_for_render=False; o.show_instancer_for_viewport=False; print('PAYS seme',nom,n); return o
pente=lambda x,y:np.hypot(haut(x+1.5,y,False)-haut(x-1.5,y,False),haut(x,y+1.5,False)-haut(x,y-1.5,False))/3
rt=lambda x,y:np.hypot(np.maximum(abs(x-6.3)-21,0),np.maximum(abs(y-YC)-11.4,0))
def degage(x,y):      # couloirs laisses libres devant les vues principales
    k=np.ones(len(x),bool)
    for (cx,cy),(tx,ty),l0,l1 in(((47,-25),(24,2),1.5,13),((47,-25),(-10,-10),1,3),((82,-.1),(24,-.1),2,11),((-70,-.1),(-12,-.1),2,11),((6.3,92),(6.3,8),3,24),((6.3,-92),(6.3,-8),3,24)): dx,dy=tx-cx,ty-cy; L=math.hypot(dx,dy); s=((x-cx)*dx+(y-cy)*dy)/L; w=abs((x-cx)*dy-(y-cy)*dx)/L; k&=~((s>-6)&(s<L)&(w<l0+(l1-l0)*np.clip(s/L,0,1)))
    return k
def tire(n,R0,R1,dens,rmin=9,arbre=False):      # points au hasard, densite dens(x,y)
    m=n*14; r=np.sqrt(g.uniform(R0**2,R1**2,m)); a=g.uniform(0,2*np.pi,m); x,y=6+r*np.cos(a),r*np.sin(a); k=(rt(x,y)>rmin)&(g.random(m)<dens(x,y)); x,y=x[k],y[k]
    if arbre: k=(dch(x,y)>3.2)&degage(x,y); x,y=x[k],y[k]
    z=haut(x,y); k=(z>MER+2.5); return np.stack((x,y,z),-1)[k][:n]
def ecarte(P,d):
    K=[]
    for p in P:
        if all((p[0]-q[0])**2+(p[1]-q[1])**2>d*d for q in K[-900:]): K.append(p)
    return np.array(K)
# ---------- arbres
OL=[olivier(f'EP_olivier_{k}',100+k,(5.4,4.8,5.9,5.1)[k]) for k in range(4)]; CY=[cypres(f'EP_cypres_{k}',200+k,(11.5,9.6)[k],(1.05,.95)[k]) for k in range(2)]
bosq=lambda x,y:ss(fb(x,y,1/34,120,3),.42,.62)
main=np.array([(-13,-27),(-22,-19),(-31,-26),(-38,-8),(-30,16),(-20,24),(34,19),(43,24),(52,15),(60,27),(64,6),(23,33),(36,37),(-6,36),(66,-30),(28,-41),(74,14),(-34,-15),(-43,-21),(-55,-13),(-50,-30),(-70,-24),(-64,-4),(21,27),(15,31)],float); main=np.c_[main,haut(main[:,0],main[:,1])]
P=np.concatenate((main,ecarte(tire(230,34,130,lambda x,y:.75*bosq(x,y)*(pente(x,y)<.5),14,True),6.5),ecarte(tire(2600,130,620,lambda x,y:bosq(x,y)*(1-ss(pente(x,y),.45,.95)),14,True),7.5)))
k=np.arange(len(P))%4
for j in range(4): seme(f'olivier_{j}',OL[j],P[k==j]-np.array((0,0,.05)),g.uniform(.8,1.22,(k==j).sum()))
Pc=np.array([(-19,31),(-23.5,33),(-28,31.5),(-33,34),(27,46),(33,48),(-44,-20),(-47,-14.5),(40,-46),(80,24),(85,27)],float); Pc=np.c_[Pc,haut(Pc[:,0],Pc[:,1])]; Pc=np.concatenate((Pc,ecarte(tire(520,120,560,lambda x,y:.8*ss(fb(x,y,1/40,150,3),.56,.70)*(pente(x,y)<.8),14,True),4.5))); k=np.arange(len(Pc))%2
for j in range(2): seme(f'cypres_{j}',CY[j],Pc[k==j]-np.array((0,0,.05)),g.uniform(.72,1.2,(k==j).sum()))
# ---------- garrigue et herbes
BU=[buisson(f'EP_buisson_{k}',300+k) for k in range(3)]; TO=[touffe(f'EP_touffe_{k}',320+k,(75,55,95)[k],(.34,.46,.24)[k]) for k in range(3)]
lib=lambda x,y,m:np.where(dch(x,y)>m,1,.0)
for j in range(3):
    P=np.concatenate((tire(420,15,75,lambda x,y:lib(x,y,2.4)*.8*ss(fb(x,y,1/9,160+j,3),.50,.64),1.0),tire(9000,75,520,lambda x,y:ss(fb(x,y,1/22,170+j,3),.40,.60)*(1-ss(pente(x,y),.9,1.5)),2))); seme(f'buisson_{j}',BU[j],P,g.uniform(.6,1.7,len(P))*np.where(np.hypot(P[:,0]-6,P[:,1])>150,1.5,1))
    P=tire(17000,12,88,lambda x,y:lib(x,y,1.7)*(.05+.95*ss(fb(x,y,1/6,180+j,4),.44,.66)),.15); seme(f'touffe_{j}',TO[j],P,g.uniform(.55,1.35,len(P)))
# ---------- rochers, pierres, cailloux
RO=[rocher(f'EP_rocher_{k}',400+k) for k in range(6)]; GR=[rocher(f'EP_caillou_{k}',420+k,9) for k in range(3)]
for j in range(6):
    P=tire(46,22,80,lambda x,y:lib(x,y,3.0)*degage(x,y)*ss(fb(x,y,1/11,190,3),.52,.68),3); t_=.45+1.7*g.random(len(P))**2.6; Q2=tire(900,80,560,lambda x,y:.25*ss(fb(x,y,1/30,195,3),.46,.62)+.8*ss(pente(x,y),.5,1.1),3); t2=.8+4.2*g.random(len(Q2))**3; P=np.concatenate((P,Q2)); t_=np.r_[t_,t2]; P[:,2]+=t_*.05; seme(f'rocher_{j}',RO[j],P,t_)
for j in range(3):
    P=tire(15000,12,80,lambda x,y:.10+.9*ss(fb(x,y,1/5,200+j,4),.46,.64)+.25*(dch(x,y)<2.6),.1); t_=.025+.22*g.random(len(P))**5; P[:,2]+=t_*.12; seme(f'caillou_{j}',GR[j],P,t_)
# ---------- ruines : blocs tombes et tambours de colonne
B=Vieux(27); nb=0
for k in range(24):
    x=g.uniform(-22,42); y=g.choice((-1,1))*g.uniform(13.5,22)
    if k%3==0: x=6.3+g.choice((-1,1))*g.uniform(24,31); y=g.uniform(-18,18)
    if dch(np.array([x]),np.array([y]))[0]<2.6: continue
    w=g.uniform((.35,.25,.16),(.75,.42,.32)); a,b_,c_=g.uniform(0,6.3),g.normal()*.16,g.normal()*.13; R_=np.array(((math.cos(a),-math.sin(a),0),(math.sin(a),math.cos(a),0),(0,0,1.)))@np.array(((1,0,0),(0,math.cos(b_),-math.sin(b_)),(0,math.sin(b_),math.cos(b_))))@np.array(((math.cos(c_),0,math.sin(c_)),(0,1,0),(-math.sin(c_),0,math.cos(c_)))); z=float(haut(np.array([x]),np.array([y]))[0])+w[2]*g.uniform(.35,.75); B.bloc(-w,w,.03,lambda P,R_=R_,x=x,y=y,z=z:P@R_.T+np.array((x,y,z)),None,1.7); nb+=1
B.fin('EP_blocs','E_pierre'); T=Q_()
for x,y,a,co in((33.2,-13.2,-.25,1),(35.2,-15.0,.75,1),(31.0,14.8,2.2,1),(33.0,16.4,2.0,1),(-18.,-15.5,1.1,1),(-20.5,-16.,1.3,1),(38.5,12.8,0,0)):
    R_=.62; h=.95; m=200; n=40; al=np.linspace(0,2*np.pi,m,endpoint=False)[None]; can=abs(np.sin(al*10)); s=np.linspace(-1,1,n)[:,None]; r=R_*(1-.10*(1-can))*np.minimum(1,1.0-.05*np.clip((abs(s)-.93)/.07,0,1)); X=np.stack((r*np.cos(al),r*np.sin(al),s*h/2+0*al),-1); ca=[X[:1]*np.array((f,f,1)) for f in(.001,.25,.5,.75,.93)]; cb=[X[-1:]*np.array((f,f,1)) for f in(.93,.75,.5,.25,.001)]; X=np.concatenate(ca+[X]+cb); q=X.reshape(-1,3)+np.array((x,y,3.)); d=.016*b3(q,2.)+.012*(1-abs(2*b3(q+3,5.)-1))+.015*b3(q+7,15.)+.09*np.clip((b3(q+5,1.7)-.62)/.2,0,1); X=X*(1-(d/R_).reshape(X.shape[:2])[...,None]*np.array((1,1,.35))); z=float(haut(np.array([x]),np.array([y]))[0])
    X=np.stack((X[...,2],X[...,0],X[...,1]),-1) if co else X; X=np.stack((X[...,0]*math.cos(a)-X[...,1]*math.sin(a),X[...,0]*math.sin(a)+X[...,1]*math.cos(a),X[...,2]),-1)+np.array((x,y,z+(R_*.72 if co else h*.40))); n=X.shape[0]; i=np.arange(n*m).reshape(n,m); j=np.roll(i,-1,1); T.add(X.reshape(-1,3),np.stack((i[:-1],j[:-1],j[1:],i[1:]),-1).reshape(-1,4),0)
T.fin('EP_tambours',('E_pierre',))
for o in S.objects:
    if o.name.startswith('EP_'): o.hide_render=True
print('PAYS fini',round(time.time()-t0,1),'s'); sauve('scene')
