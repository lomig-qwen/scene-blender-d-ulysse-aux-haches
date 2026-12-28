"""Tête Hunyuan : yeux, cicatrice, cheveux arrière. blender -b -P tete.py -> hunyuan/tete_v2.blend (visage vers -Y, unités du GLB)"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D='/home/user/scene-blender-d-ulysse-aux-haches/hunyuan/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D+'tete_v1.glb')
o=[x for x in bpy.data.objects if x.type=='MESH'][0]; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.name='tete'
bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
# plus grand morceau + mèches d'une certaine taille
vu=set(); 
for v in bm.verts:
    if v in vu: continue
    pile=[v]; vu.add(v); c=[]
    while pile:
        a=pile.pop(); c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in vu: vu.add(b); pile.append(b)
    if len(c)<4000: bmesh.ops.delete(bm,geom=c,context='VERTS')
def lisse(vs,n,f=.5):
    for _ in range(n): bmesh.ops.smooth_vert(bm,verts=vs,factor=f,use_axis_x=True,use_axis_y=True,use_axis_z=True)
lisse(bm.verts[:],4)
YEUX=[(-.212,.150,1),(.232,.150,-1)]      # x,z, côté externe : -x pour 1
sel=[f for f in bm.faces if f.normal.y<.3 and f.calc_center_median().y<-.45 and -.05<f.calc_center_median().z<.30 and abs(f.calc_center_median().x)<.44]
bmesh.ops.subdivide_edges(bm,edges=list({e for f in sel for e in f.edges}),cuts=2,use_grid_fill=True,smooth=0)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.normal_update()
bv=BVHTree.FromBMesh(bm); front=lambda x,z:bv.ray_cast(V((x,-3,z)),V((0,1,0)))[0]
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
vs=[v for v in bm.verts if v.co.y<-.40 and -.10<v.co.z<.34 and abs(v.co.x)<.46]; P=np.array([v.co for v in vs])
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
    lim=np.where(zz>cz,.026,.070); w=1-ss((d-np.where(zz>cz,.012,.018))/lim); w*=1-ss((ou-.004)/.045); w*=ss((np.abs(P[:,0])-.062)/.035); w=np.where(vis,w,0); Wt=np.maximum(Wt,np.where((w>.02)&(w<.97)&(d>.012),1,0))
    P[:,1]=P[:,1]*(1-w)+cible*w
for v,p in zip(vs,P): v.co=p
an=[v for v,t in zip(vs,Wt) if t>0]; lisse(an,10); P=np.array([v.co for v in vs])
for sg in(-1,1):                     # sourcils froncés : l'intérieur descend et avance
    g=np.exp(-((P[:,0]-sg*.125)/.075)**2-((P[:,2]-.235)/.045)**2)*vis; P[:,2]-=.024*g; P[:,1]-=.016*g
# cicatrice joue droite
a,b=np.array((-.165,.030)),np.array((-.315,-.150)); L=np.linalg.norm(b-a); ax=(b-a)/L; pn=np.array((-ax[1],ax[0]))
def cicat(P,vis):
    e=np.c_[P[:,0],P[:,2]]-a; s=e@ax/L; dd=e@pn-.012*np.sin(s*3.1)-.003*np.sin(s*17); k=np.clip(s*(1-s)*4,0,None)**.5*(s>0)*(s<1)
    P[:,1]+=vis*k*(.017*np.exp(-(dd/.0075)**2)-.0075*np.exp(-((np.abs(dd)-.016)/.008)**2))
for v,p in zip(vs,P): v.co=p
sel=[f for f in bm.faces if (lambda c:c.y<-.35 and -.20<c.z<.06 and -.38<c.x<-.12 and f.calc_area()>1.2e-5)(f.calc_center_median())]
bmesh.ops.subdivide_edges(bm,edges=list({e for f in sel for e in f.edges}),cuts=2,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
vs=[v for v in bm.verts if v.co.y<-.3 and -.22<v.co.z<.08 and -.40<v.co.x<-.10]; P=np.array([v.co for v in vs]); cicat(P,1.)
for v,p in zip(vs,P): v.co=p
bm.normal_update(); bm.to_mesh(o.data)
# ---- cheveux arrière : mèches posées sur le crâne, depuis l'épi du sommet
cr=bm.copy(); bv=BVHTree.FromBMesh(cr); rng=np.random.default_rng(5); O=V((0,.10,.10))
def surf(d):
    h=bv.ray_cast(O+d*4,-d); return h[0]
# rayon lissé du crâne sur une grille (longitude, élévation)
nl,ne=120,60; LO=np.linspace(-np.pi,np.pi,nl,endpoint=False); EL=np.linspace(-.9,np.pi/2,ne); G=np.zeros((ne,nl))
for i,e in enumerate(EL):
    for j,l in enumerate(LO):
        d=V((math.sin(l)*math.cos(e),math.cos(l)*math.cos(e),math.sin(e))); h=surf(d); G[i,j]=(h-O).length if h else .8
for _ in range(14): 
    m=(np.roll(G,1,1)+np.roll(G,-1,1)+2*G)/4; m[1:-1]=(m[:-2]+2*m[1:-1]+m[2:])/4; G=m
def rad(l,e):
    x=((l+np.pi)/(2*np.pi)*nl)%nl; y=np.clip((e+.9)/(np.pi/2+.9)*(ne-1),0,ne-1.001); i,j=int(y),int(x); fy,fx=y-i,x-j; j2=(j+1)%nl
    return (G[i,j]*(1-fx)+G[i,j2]*fx)*(1-fy)+(G[i+1,j]*(1-fx)+G[i+1,j2]*fx)*fy
def pt(l,e,h): d=np.array((math.sin(l)*math.cos(e),math.cos(l)*math.cos(e),math.sin(e))); return np.array(O)+d*(rad(l,e)+h)
VV,FF=[],[]
def meche(l0,e0,L,w,h0,amp,fr,ph,der):
    n=34; pts=[]; l,e=l0,e0
    for k in range(n):
        t=k/(n-1); r=rad(l,e); on=amp*(.25+t)*math.sin(fr*t*6.28+ph)
        pts.append(pt(l+on/max(r*math.cos(e),.25),e,h0*(1-.35*t)+.02*math.sin(t*3.1)))
        st=L/(n-1); e-=st/r; l+=der*st/max(r*math.cos(e),.3)
    p=np.array(pts); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=p-np.array(O); N-=(N*T).sum(1,keepdims=True)*T; N/=np.linalg.norm(N,axis=1,keepdims=True); B=np.cross(T,N)
    m=18; th=np.linspace(0,2*np.pi,m,endpoint=False); t=np.linspace(0,1,n); W=w*np.clip(t/.10,.05,1)**.6*np.clip((1-t)/.55,.02,1)**.65; base=sum(len(x) for x in VV)
    tw=.5*np.sin(t*4+ph); prof=1+.16*np.cos(5*th+ph)[None,:]
    ring=p[:,None]+(W[:,None]*prof*np.cos(th+tw[:,None]))[...,None]*B[:,None]+(W[:,None]*.55*prof*np.sin(th+tw[:,None]))[...,None]*N[:,None]
    VV.append(ring.reshape(-1,3)); idx=base+np.arange(n*m).reshape(n,m); a_,b_=idx[:-1],idx[1:]
    FF.extend(np.stack((a_,np.roll(a_,-1,1),np.roll(b_,-1,1),b_),-1).reshape(-1,4).tolist()); FF.append(idx[0].tolist()[::-1]); FF.append(idx[-1].tolist())
# longitude 0 = arrière ; +-pi = face. rangées du bas vers le haut (tuiles)
for e0,nb,L in ((.05,30,.75),(.35,30,.85),(.62,28,.95),(.88,24,1.0),(1.10,20,1.05),(1.30,14,1.05),(1.44,9,1.0)):
    for k in range(nb):
        lim=2.05 if e0<1.0 else 2.35
        l=-lim+2*lim*(k+rng.uniform(.1,.9))/nb; meche(l,e0+rng.uniform(-.10,.08),L*rng.uniform(.8,1.12),rng.uniform(.034,.062),rng.uniform(.0,.03),rng.uniform(.045,.090),rng.uniform(1.3,2.3),rng.uniform(0,6.28),rng.uniform(-.12,.12))
me=bpy.data.meshes.new('meches'); me.from_pydata(np.concatenate(VV).tolist(),[],FF); me.update(); h=bpy.data.objects.new('meches',me); bpy.context.scene.collection.objects.link(h)
mt=bpy.data.materials.new('argile'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.55,.5,.45,1); b.inputs['Roughness'].default_value=.75
for x in(o,h):
    x.data.materials.clear(); x.data.materials.append(mt); x.data.polygons.foreach_set('use_smooth',[True]*len(x.data.polygons)); x.data.update()
bpy.ops.wm.save_as_mainfile(filepath=D+'tete_v2.blend'); print('FAIT',len(o.data.vertices),len(me.vertices))
