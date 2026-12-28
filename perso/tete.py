"""Tete multi-vues posee sur le corps. blender -b perso/corps_grave.blend -P perso/tete.py"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
K=.133; s=1.86/1257; CX,SOL=582,1265; ZO=1.7285/K; S=bpy.context.scene; YC=.0
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
bpy.ops.import_scene.gltf(filepath='/home/user/scene-blender-d-ulysse-aux-haches/hunyuan/tete_mv.glb'); o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0]; o.data.transform(o.matrix_world); o.parent=None; o.matrix_world.identity(); o.name='tete'
P=lire(o); a_,b_=P.min(0),P.max(0); print('TETE brute',a_.round(3),b_.round(3)); k=(212.38-8.32)/(b_[2]-a_[2]); print('ECHELLES px/unite x',(660.62-498.9)/(b_[0]-a_[0]),'z',k); Q=np.c_[(((498.9+660.62)/2-CX)+(P[:,0]-(a_[0]+b_[0])/2)*k)*s,P[:,1]*k*s+YC,(SOL-212.38+(P[:,2]-a_[2])*k)*s]
o.data.vertices.foreach_set('co',(Q/K).ravel()); o.data.update(); YF=np.quantile(Q[:,1]/K,.0)+.42
bm=bmesh.new(); bm.from_mesh(o.data); vu=set()
for v in list(bm.verts):      # meches detachees
    if v in vu: continue
    pile=[v]; vu.add(v); c=[]
    while pile:
        k_=pile.pop(); c.append(k_)
        for e in k_.link_edges:
            o2=e.other_vert(k_)
            if o2 not in vu: vu.add(o2); pile.append(o2)
    if len(c)<20000: bmesh.ops.delete(bm,geom=c,context='VERTS')
def lisse(vs,n,f=.5):
    for _ in range(n): bmesh.ops.smooth_vert(bm,verts=vs,factor=f,use_axis_x=True,use_axis_y=True,use_axis_z=True)
YEUX=[(-.0330/K,ZO,1),(.0205/K,ZO,-1)]      # x,z, côté externe : -x pour 1
sel=[f for f in bm.faces if f.normal.y<.3 and f.calc_center_median().y<YF and ZO-.20<f.calc_center_median().z<ZO+.15 and abs(f.calc_center_median().x)<.44]
bmesh.ops.subdivide_edges(bm,edges=list({e for f in sel for e in f.edges}),cuts=2,use_grid_fill=True,smooth=0)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.normal_update()
bv=BVHTree.FromBMesh(bm); front=lambda x,z:bv.ray_cast(V((x,-3,z)),V((0,1,0)))[0]
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
vs=[v for v in bm.verts if v.co.y<YF and ZO-.25<v.co.z<ZO+.19 and abs(v.co.x)<.46]; P=np.array([v.co for v in vs])
vis=np.array([ (lambda h:h is not None and p[1]-h.y<.03)(front(p[0],p[2])) for p in P])
R=.098; A=.122; HU=.029; HL=.034
Wt=np.zeros(len(P))
for cx,cz,sg in YEUX:
    y=np.median([front(cx+dx,cz-.045+dz).y for dx in(-.05,0,.05) for dz in(-.02,0,.02)]); print('OEIL',cx,y)
    C=np.array((cx,y+R-.006,cz)); q=P-C; s=(P[:,0]-cx)/A; tilt=-.010*sg*s
    u=np.clip(1-np.abs(s)**2.2,0,None); zu=cz+tilt+HU*u**.75; zl=cz+tilt-HL*u**.9; zz=P[:,2]
    ou=np.maximum(0,np.abs(s)-1)*A; d=np.where(np.abs(s)<1,np.maximum(zz-zu,zl-zz),np.hypot(ou,zz-cz-tilt))      # <0 : dans l'ouverture
    r2=q[:,0]**2+q[:,2]**2
    sph=lambda r:C[1]-np.sqrt(np.clip(r*r-r2,(r*.35)**2,None))
    rr=np.sqrt(r2); glob=sph(R)
    glob=glob+.0045*np.exp(-((rr-.047)/.0045)**2)+.004*(rr<.044)*ss((.047-rr)/.006)+.020*ss((.0215-rr)/.006)*(1-ss((.012-np.hypot(q[:,0]+.010,q[:,2]-.012))/.005))
    paup=sph(R+.017)-.004*np.exp(-((d-.007)/.006)**2)+.007*np.exp(-((d-.027)/.006)**2)*(zz>cz)
    t=ss((d+.001)/.007); cible=glob*(1-t)+paup*t
    lim=np.where(zz>cz,.026,.070); w=1-ss((d-np.where(zz>cz,.012,.018))/lim); w*=1-ss((ou-.004)/.045); w*=ss((np.abs(P[:,0]+.048)-.062)/.035); w=np.where(vis,w,0); Wt=np.maximum(Wt,np.where((w>.02)&(w<.97)&(d>.012),1,0))
    P[:,1]=P[:,1]*(1-w)+cible*w
for v,p in zip(vs,P): v.co=p
an=[v for v,t in zip(vs,Wt) if t>0]; lisse(an,10); P=np.array([v.co for v in vs])
for sg in(-1,1):                     # sourcils froncés : l'intérieur descend et avance
    g=np.exp(-((P[:,0]+.048-sg*.125)/.075)**2-((P[:,2]-.085-ZO)/.045)**2)*vis; P[:,2]-=.024*g; P[:,1]-=.016*g
# cicatrice joue droite
a,b=np.array((-.225,ZO-.125)),np.array((-.345,ZO-.300)); L=np.linalg.norm(b-a); ax=(b-a)/L; pn=np.array((-ax[1],ax[0]))
def cicat(P,vis):
    e=np.c_[P[:,0],P[:,2]]-a; s=e@ax/L; dd=e@pn-.012*np.sin(s*3.1)-.003*np.sin(s*17); k=np.clip(s*(1-s)*4,0,None)**.5*(s>0)*(s<1)
    P[:,1]+=vis*k*(.0042*np.exp(-(dd/.0055)**2)-.0065*np.exp(-((np.abs(dd)-.011)/.0075)**2))
for v,p in zip(vs,P): v.co=p
sel=[f for f in bm.faces if (lambda c:c.y<YF+.1 and ZO-.36<c.z<ZO-.05 and -.38<c.x<-.12 and f.calc_area()>1.2e-5)(f.calc_center_median())]
bmesh.ops.subdivide_edges(bm,edges=list({e for f in sel for e in f.edges}),cuts=2,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
vs=[v for v in bm.verts if v.co.y<YF+.1 and ZO-.38<v.co.z<ZO-.03 and -.40<v.co.x<-.10]; P=np.array([v.co for v in vs]); cicat(P,1.)
for v,p in zip(vs,P): v.co=p
bm.normal_update(); bm.to_mesh(o.data); P=lire(o)*K; o.data.vertices.foreach_set('co',P.ravel()); o.data.update(); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['argile']); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); print('TETE',P.min(0).round(3),P.max(0).round(3))
for z in(1.50,1.53,1.56,1.60): q=P[abs(P[:,2]-z)<.004]; q=q[abs(q[:,0])<.05]; print('COU',z,q.min(0).round(3) if len(q) else '',q.max(0).round(3) if len(q) else '')
# gorge et haut du thorax sous le col
zz=np.linspace(1.44,1.66,60); th=np.linspace(0,2*np.pi,160,endpoint=False); t=np.clip((1.625-zz)/.10,0,1); t=t*t*(3-2*t); ax=.056+.100*t; ay=.057+.026*t; cy=.022-.004*t; Z,TT=np.meshgrid(zz,th,indexing='ij')
X=ax[:,None]*np.cos(TT)-.004; Y=cy[:,None]+ay[:,None]*np.sin(TT); fr=np.clip(-np.sin(TT),0,1); an=np.cos(TT)
Y+=fr*(.010*np.exp(-(an/.16)**2)*np.exp(-((Z-1.540)/.016)**2)-.006*np.exp(-((np.abs(an)-.42-(Z-1.55)*1.5)/.13)**2)*np.exp(-((Z-1.565)/.03)**2)-.007*np.exp(-((Z-1.528-.03*np.abs(an))/.007)**2)*(np.abs(an)>.14)*(np.abs(an)<.95))   # fourchette sternale, tendons, clavicules
i=np.arange(60*160).reshape(60,160); F=np.stack((i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]),-1).reshape(-1,4); me=bpy.data.meshes.new('gorge'); me.from_pydata(np.stack((X,Y,Z),-1).reshape(-1,3).tolist(),[],F.tolist()); me.update(); g=bpy.data.objects.new('gorge',me); S.collection.objects.link(g); me.materials.append(bpy.data.materials['argile']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/ulysse_perso.blend')
