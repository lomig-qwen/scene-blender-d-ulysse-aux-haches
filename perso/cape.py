"""Cape sculptee en grands plis d'apres la vue de dos. blender -b perso/base.blend -P perso/cape.py"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=bpy.context.scene; A=bpy.data.materials['argile']; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def arbre(*n):
    P,F,b=[],[],0
    for k in n: o=bpy.data.objects[k]; q=lire(o); P+=q.tolist(); F+=[[i+b for i in p.vertices] for p in o.data.polygons]; b+=len(q)
    return BVHTree.FromPolygons(P,F)
corps=arbre('tenue','dos','jambe_g'); qv=arbre('carquois')
nu,nv=900,900; W=.74; u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); U,Vv=np.meshgrid(u,v)
def lis(a,k,ax): 
    f=np.ones(k)/k; p=[(0,0)]*a.ndim; p[ax]=(k//2,k-1-k//2); return np.apply_along_axis(lambda r:np.convolve(r,f,'valid'),ax,np.pad(a,p,mode='edge'))
Lh=np.interp(u,[0,.10,.28,.50,.66,.80,.92,1],[.70,.74,.93,1.13,1.02,.90,.70,.62])+.018*np.sin(u*24); Lh=lis(Lh,41,0)
xh=.010+.275*u; zh=np.interp(xh,[0,.12,.20,.29],[1.560,1.562,1.545,1.500])
Z=zh-Lh*Vv; X=.10+(xh-.10)*(1+.42*ss(Vv*1.05)**.8)+.035*Vv
# appui sur le corps (grille grossiere), puis chute d'aplomb
gx,gz=np.linspace(-.02,.42,45),np.linspace(1.57,.38,60); H=np.full((60,45),-.2)
for i,z in enumerate(gz):
    for j,x in enumerate(gx):
        h=corps.ray_cast(V((x,.40,z)),V((0,-1,0)))[0]
        if h: H[i,j]=max(-.05,min(h.y,.20))
H=np.maximum.accumulate(np.maximum(H,-.05)*1.,axis=0); H=lis(lis(H,9,0),9,1)
def bil(A,x,z): 
    j=np.clip((x-gx[0])/(gx[-1]-gx[0])*44,0,43.999); i=np.clip((gz[0]-z)/(gz[0]-gz[-1])*59,0,58.999); a,b=i.astype(int),j.astype(int); f,g=i-a,j-b; return (A[a,b]*(1-g)+A[a,b+1]*g)*(1-f)+(A[a+1,b]*(1-g)+A[a+1,b+1]*g)*f
base=bil(H,X,Z)
# grands plis : 6 au total, irreguliers, qui s'ouvrent vers le bas
ph=2*math.pi*(6.2*U+.30*np.sin(U*7+1.0)+.10*np.sin(U*17)+.16*Vv*np.sin(U*5+2)+.05*np.sin(Vv*6+U*9)); am=(.007+.021*ss(Vv*1.5))*(1+.35*np.sin(U*13+.7))
pli=np.sin(ph)+.22*np.sin(2*ph+.6); Y=base+.012+am*(1.15+pli); X=X+am*.85*np.sin(2*ph+.3)*ss(Vv*2.5)
Y+=.0035*np.sin(U*62+Vv*5+3*np.sin(Vv*4))*ss(Vv*2)*(1-.4*Vv)+.004*np.sin((Z*22+U*9))*np.exp(-((Vv-.12)/.10)**2)     # plis secondaires et tiraillements a l'epaule
Y+=.030*ss((Vv-.55)/.45)*(.4+U)
# ne traverse ni le corps ni le carquois
st=6; Yc=Y[::st,::st].copy(); mn=np.full(Yc.shape,-1.); mx=np.full(Yc.shape,9.)
for i in range(Yc.shape[0]):
    for j in range(Yc.shape[1]):
        x,z=X[i*st,j*st],Z[i*st,j*st]; h=corps.ray_cast(V((x,.40,z)),V((0,-1,0)))[0]
        if h and h.y<.22: mn[i,j]=h.y+.007
        h=qv.ray_cast(V((x,-.05,z)),V((0,1,0)))[0]
        if h: mx[i,j]=h.y-.006
print('CORPS',int((Yc<mn).sum()),'CARQUOIS',int((Yc>mx).sum()),'/',Yc.size)
d=np.where(Yc>mx,mx-Yc,0); d=lis(lis(d,9,0),9,1)*1.0; d=np.minimum(d,np.where(Yc>mx,mx-Yc,0)); Yc+=d; e=np.where(Yc<mn,mn-Yc,0); Yc+=np.maximum(e,lis(lis(e,7,0),7,1)); D=Yc-Y[::st,::st]
ii,jj=np.arange(nv)/st,np.arange(nu)/st; D=np.array([np.interp(jj,np.arange(D.shape[1]),r) for r in D]); D=np.array([np.interp(ii,np.arange(D.shape[0]),r) for r in D.T]).T; Y+=lis(lis(D,7,0),7,1)
P=np.stack((X,Y,Z),-1); N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12; N*=np.sign(np.median(N[...,1]))
a,h=(U*W).ravel(),((1-Vv)*Lh).ravel(); n=len(a); X_=P.reshape(-1,3); N=N.reshape(-1,3)
def grecque(a,b,p=.052,H=.036):
    x=(a%p)/p; y=b/H; e=.13; seg=lambda x0,x1,y0,y1:(x>x0)&(x<x1)&(y>y0)&(y<y1)
    m=seg(.04,.04+e,0,1)|seg(.04,.86,1-1.3*e,1)|seg(.86-e,.86,.28,1)|seg(.42,.86,.28,.28+1.3*e)|seg(.42,.42+e,.28,.68)|seg(.0,1,-.0,1.1*e*.8)&(x>.86-e)|seg(0,.17,0,1.3*e); return m&(y>0)&(y<1)
ar=lambda ax:np.concatenate([np.zeros_like(np.take(P,[0],ax)[...,0]),np.linalg.norm(np.diff(P,axis=ax),axis=-1)],ax).cumsum(ax)
aU,aV=ar(1),ar(0); LH=aV[-1:]-aV; hem=lis(LH*0+LH,9,1); aH=np.broadcast_to(aU[-30:].mean(0,keepdims=True),aU.shape); hE=np.broadcast_to(LH[:,8:9],LH.shape)     # longueurs vraies sur le tissu plisse
a0,h0=a,h; a,h=aH.ravel(),hem.ravel(); rel=np.zeros(n); b1=h-.030; rel[grecque(a,b1,p=.074,H=.054)]=1;  rel[(abs(b1+.010)<.0032)|(abs(b1-.064)<.0032)]=1
ab=aU.ravel(); he=hE.ravel(); side=(h>.115)&(Vv.ravel()>.30)&(ab<.088); m=side&grecque(he,ab-.022,p=.058,H=.040); rel[side]=0; rel[m]=1; rel[side&((abs(ab-.013)<.0026)|(abs(ab-.071)<.0026))]=1; bord=np.minimum(ab,(aU[:,-1:]-aU).ravel()); R_=rel.reshape(nv,nu); R_=(R_*2+np.roll(R_,1,0)+np.roll(R_,-1,0)+np.roll(R_,1,1)+np.roll(R_,-1,1))/6; rel=R_.ravel()
trame=0.; X_=X_+N*(rel*.0034+trame)[:,None]
rr=np.random.default_rng(8); kk=np.arange(0,W+.01,.0045); dent=.003; dh=.003+.005*np.abs(np.sin(a*70+1.3*np.sin(a*31)))*(.5+.5*np.sin(a*9)**2); dv=.0015+.0015*np.sin(he*60+2*np.sin(he*23))**2
i=np.arange(n).reshape(nv,nu); F=np.stack((i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]),-1).reshape(-1,4); ok=~((h<dh)|(bord<dv)); F=F[ok[F].all(1)]; r=np.full(n,-1); us=np.unique(F); r[us]=np.arange(len(us))
me=bpy.data.meshes.new('cape'); me.from_pydata(X_[us].tolist(),[],r[F].tolist()); me.update(); c=bpy.data.objects.new('cape',me); S.collection.objects.link(c); me.materials.append(A); bpy.context.view_layer.objects.active=c
k=c.modifiers.new('ep','SOLIDIFY'); k.thickness=.0035; k.offset=0; bpy.ops.object.modifier_apply(modifier='ep'); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); print('CAPE',len(me.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/corps.blend')
