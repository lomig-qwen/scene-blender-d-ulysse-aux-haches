"""Pose de la tenue Hunyuan. blender -b ulysse_equip2.blend -P equip3.py -> ulysse_equip3.blend"""
import bpy,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D='/home/user/scene-blender-d-ulysse-aux-haches/'; S=bpy.context.scene; CLAY=bpy.data.materials['argile']
for n in('tunique_fine','ceinture_cuir','baudrier_cuir'):
    o=bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
def lire(o):
    a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def ecrire(o,P): o.data.vertices.foreach_set('co',P.ravel()); o.data.update()
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
bpy.ops.import_scene.gltf(filepath=D+'hunyuan/tenue_v1.glb'); t=bpy.context.selected_objects[0]; t.name='tenue'
t.data.transform(t.matrix_world); mw=t.matrix_world.copy(); t.parent=None; t.matrix_world.identity(); t.data.materials.clear(); t.data.materials.append(CLAY)
P=lire(t); x,y,z=P.T.copy()
# hauteur : ceinture (z=0) a 1.065, encolure (.95) a 1.60, ourlet (-.97) a .665
Z=np.interp(z,[-1,-.97,0,.95,1.0],[.652,.665,1.065,1.600,1.622])
# tissu arriere invente par Hunyuan : plaque contre le dos
lim=np.interp(z,[-1,-.5,0,.5,.8,1],[.40,.38,.36,.36,.30,.22]); y=np.where(y>lim,lim+(y-lim)*.12,y)
kx=np.interp(z,[-1,-.3,.1,.35,.6,1],[.42,.42,.43,.46,.475,.475]); xc=np.interp(z,[-1,0,.3,1],[0,-.02,-.035,-.02])
kf=np.interp(z,[-1,-.4,.0,.25,.5,.7,1],[.36,.34,.285,.262,.275,.27,.27]); kb=np.interp(z,[-1,0,.5,1],[.38,.36,.36,.34])
kx=kx+np.where(x>xc,.15,.05)*ss((-z-.12)/.75); Y=np.where(y<0,y*kf,y*kb)+.004; X=(x-xc)*kx
# la corde (droite A->B) appuie sur le tissu sans le traverser
A,B=np.array((-.055,-.100,1.551)),np.array((.4705,-.131,.967)); q=B[[0,2]]-A[[0,2]]; L2=q@q; w=np.c_[X-A[0],Z-A[2]]; k=np.clip(w@q/L2,0,1); dl=np.hypot(*(w-k[:,None]*q).T); yc=A[1]+(B[1]-A[1])*k+.0055-np.maximum(0,dl-.004)**2*14
av=(dl<.045)&(Y<0)&(Y>-.2); print('CREUSE',int((av&(Y<yc)).sum()),(yc-Y)[av].max().round(4)); Y=np.where(av,np.maximum(Y,yc),Y)
P=np.c_[X,Y,Z]; ecrire(t,P); t.data.polygons.foreach_set('use_smooth',[True]*len(t.data.polygons))
bv=BVHTree.FromPolygons(P.tolist(),[p.vertices[:] for p in t.data.polygons])
# le corps cache sous la tenue est rentre de quelques millimetres
for n in('buste','cuisse_avant','cuisse_arriere'):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); Q=lire(o)@M[:3,:3].T+M[:3,3]; c=0
    N=np.empty(len(Q)*3); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3)@M[:3,:3].T; push=np.zeros(len(Q))
    for i in np.where((Q[:,2]<1.60)&(Q[:,2]>.68))[0]:
        p,nn=V(Q[i]),V(N[i]); h=bv.ray_cast(p-nn*.030,nn,.075)
        if h[0] is not None: push[i]=max(0,.030-h[3]+.012); c+=1
    if n=='buste': push*=1-ss((np.abs(Q[:,0])-.165)/.062)
    Q-=N*np.minimum(push,.040)[:,None]; I=np.linalg.inv(M); ecrire(o,Q@I[:3,:3].T+I[:3,3]); print('RENTRE',n,c,push.max().round(3))
q=bpy.data.objects
for o in q:
    if o.name.startswith(('carquois','fleche_c','penne.','b.')) and not o.name.startswith('b.') or o.name=='penne': o.location.y+=.035

# ---------------- jambieres : relief Hunyuan reporte sur le tibia reel
class nd:                                  # remplace scipy, absent du Python de Blender
    @staticmethod
    def gaussian_filter1d(A,q,axis=0,mode='nearest'):
        n=int(4*q)+1; k=np.exp(-.5*(np.arange(-n,n+1)/q)**2); k/=k.sum(); A=np.moveaxis(np.asarray(A,float),axis,0); p=np.pad(A,[(n,n)]+[(0,0)]*(A.ndim-1),mode='wrap' if mode=='wrap' else 'edge')
        return np.moveaxis(sum(w*p[i:i+len(A)] for i,w in enumerate(k)),0,axis)
    @staticmethod
    def gaussian_filter(A,q,mode):
        q=(q,q) if np.isscalar(q) else q; return nd.gaussian_filter1d(nd.gaussian_filter1d(A,q[0],0,mode[0]),q[1],1,mode[1])
    @staticmethod
    def map_coordinates(A,c,order=1,mode='nearest'):
        a,b=[np.clip(np.asarray(v,float),0,n-1.0001) for v,n in zip(c,A.shape)]; i,j=a.astype(int),b.astype(int); f,g=a-i,b-j
        return (A[i,j]*(1-g)+A[i,j+1]*g)*(1-f)+(A[i+1,j]*(1-g)+A[i+1,j+1]*g)*f
def polaire(P,C,nz,nt,z0,z1,q):
    """rayon max (z,theta) lisse"""
    iz=((P[:,2]-z0)/(z1-z0)*(nz-1)).round().astype(int); c=C(P[:,2]); d=P[:,:2]-c; r=np.hypot(*d.T); th=np.arctan2(d[:,1],d[:,0]); it=((th+np.pi)/(2*np.pi)*nt).astype(int)%nt
    ok=(iz>=0)&(iz<nz); G=np.zeros((nz,nt)); np.maximum.at(G,(iz[ok],it[ok]),r[ok]); m=G>0; w=nd.gaussian_filter(m.astype(float),q,mode=('nearest','wrap')); return nd.gaussian_filter(G,q,mode=('nearest','wrap'))/np.maximum(w,1e-6)
def lit(G,z,th,z0,z1): return nd.map_coordinates(np.c_[G,G[:,:1]],[np.clip((z-z0)/(z1-z0),0,1)*(G.shape[0]-1),((th+np.pi)/(2*np.pi)%1)*G.shape[1]],order=1,mode='nearest')
bpy.ops.import_scene.gltf(filepath=D+'hunyuan/jambiere_v1.glb'); j=bpy.context.selected_objects[0]; j.data.transform(j.matrix_world); j.parent=None; j.matrix_world.identity(); J0=lire(j)
a=np.radians(29); J0=np.c_[J0[:,0],J0[:,1]*np.cos(a)-J0[:,2]*np.sin(a),J0[:,1]*np.sin(a)+J0[:,2]*np.cos(a)]; jz0,jz1=J0[:,2].min(),J0[:,2].max()
zz=np.linspace(jz0,jz1,40); cc=[]
for q0 in zz:
    k=J0[abs(J0[:,2]-q0)<.06]; cc.append((k[:,:2].min(0)+k[:,:2].max(0))/2)
cc=nd.gaussian_filter1d(np.array(cc),4,axis=0,mode='nearest'); CJ=lambda z:np.c_[np.interp(z,zz,cc[:,0]),np.interp(z,zz,cc[:,1])]
GJ=polaire(J0,CJ,90,120,jz0,jz1,(5,6)); JAMB={}
for cote,dirp in(('avant',(.55,-.83)),('arriere',(-.10,-1.))):
    Q=[]
    for n in('pied_'+cote+'_peau','cuisse_'+cote):
        o=bpy.data.objects[n]; M=np.array(o.matrix_world); Q.append(lire(o)@M[:3,:3].T+M[:3,3])
    Q=np.concatenate(Q); Q=Q[(Q[:,2]>.09)&(Q[:,2]<.56)]; z0,z1=.10,.55; zs=np.linspace(z0,z1,30); c=[]
    for q0 in zs:
        k=Q[abs(Q[:,2]-q0)<.006]; c.append((k[:,:2].min(0)+k[:,:2].max(0))/2)
    c=nd.gaussian_filter1d(np.array(c),2,axis=0,mode='nearest'); CL=lambda z,zs=zs,c=c:np.c_[np.interp(z,zs,c[:,0]),np.interp(z,zs,c[:,1])]
    GL=polaire(Q,CL,70,90,z0,z1,(1.5,2)); rot=np.arctan2(dirp[1],dirp[0])+np.pi/2
    d=J0[:,:2]-CJ(J0[:,2]); r=np.hypot(*d.T); th=np.arctan2(d[:,1],d[:,0]); rel=(r-lit(GJ,J0[:,2],th,jz0,jz1)); h_=(J0[:,2]-jz0)/(jz1-jz0); rel=np.where(rel>-.03,rel*(1-.9*ss((h_-.16)/.05)*(1-ss((h_-.70)/.06))*(rel>-.02)),rel)
    zw=np.interp(J0[:,2],[jz0,jz1],[.125,.515]); tw=th+rot; base=lit(GL,zw,(tw+np.pi)%(2*np.pi)-np.pi,z0,z1)
    rr=np.maximum(base+.0075+np.clip(rel,-.06,.12)*.20,base+.0015); W=np.c_[CL(zw)+np.c_[np.cos(tw),np.sin(tw)]*rr[:,None],zw]
    g=j.copy(); g.data=j.data.copy(); g.name='jambiere_'+cote; S.collection.objects.link(g); g.data.materials.clear(); g.data.materials.append(CLAY); ecrire(g,W); g.data.polygons.foreach_set('use_smooth',[True]*len(g.data.polygons))
    JAMB[cote]=(g,CL,np.array(dirp)/np.hypot(*dirp))
    import bmesh                       # lanieres cachees sous la jambiere
    for n in('pied_'+cote+'_lanieres',):
        o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); mz=o.matrix_world; bmesh.ops.delete(bm,geom=[v for v in bm.verts if (mz@v.co).z>.150],context='VERTS'); bm.to_mesh(o.data); bm.free()
bpy.data.objects.remove(j)
exec(open(D+'gravure.py').read())
bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_equip3.blend')
