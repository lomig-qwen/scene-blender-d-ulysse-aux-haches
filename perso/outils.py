"""Fonctions communes aux corrections c1..c5."""
import bpy,bmesh,math,sys,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); G_=np.exp
clay=bpy.data.objects['arc_bois'].data.materials[0]
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def ecrire(o,P): o.data.vertices.foreach_set('co',np.asarray(P,float).ravel()); o.data.update()
def normales(o): N=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',N); return N.reshape(-1,3)
def obj(n,P,F):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(P,float).tolist(),[],np.asarray(F).tolist() if not isinstance(F,list) else F); me.update(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(clay); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
def supprime(o,masque):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(masque)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
def grille(n,m,ferme=False,b=0):
    i=np.arange(n*m).reshape(n,m)+b; j=np.roll(i,-1,1) if ferme else i[:,1:]; k=i if ferme else i[:,:-1]; return np.stack((k[:-1],j[:-1],j[1:],k[1:]),-1).reshape(-1,4)
class Tas:                               # plusieurs grilles dans un objet
    def __init__(s): s.P,s.F,s.n=[],[],0
    def add(s,X,ferme=False,bout=False):
        n,m=X.shape[:2]; s.P.append(X.reshape(-1,3)); s.F+=grille(n,m,ferme,s.n).tolist()
        if bout: s.F.append(list(range(s.n+m-1,s.n-1,-1))); s.F.append(list(range(s.n+(n-1)*m,s.n+n*m)))
        s.n+=n*m
    def fin(s,nom): return obj(nom,np.concatenate(s.P),s.F)
def dalle(T,X,N,e):
    """nappe -> plaque epaisse e fermee"""
    Y=X-N*e; T.add(np.concatenate([X,Y[:,::-1]],1),True); n=X.shape[0]
    for k in(0,-1): T.add(np.stack((X[k],Y[k])))
def aretes(o): e=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def lap(P,e,w,it,mu=None,dg=None):
    dg=np.bincount(e.ravel(),minlength=len(P))[:,None]+1e-9; w=np.asarray(w)[:,None]
    for k in range(it):
        for f in((.6,) if mu is None else(.6,mu)): q=np.stack([np.bincount(e[:,0],P[e[:,1],i],len(P))+np.bincount(e[:,1],P[e[:,0],i],len(P)) for i in range(3)],-1)/dg; P=P+(q-P)*w*f
    return P
def arbre(*os):
    A,F,b=[],[],0
    for o in os: o=bpy.data.objects[o] if isinstance(o,str) else o; q=lire(o); A+=q.tolist(); F+=[[i+b for i in p.vertices] for p in o.data.polygons]; b+=len(q)
    return BVHTree.FromPolygons(A,F)
def lisse2(a,n,ferme=True,mask=None):
    for _ in range(n):
        q=np.pad(a,((1,1),(0,0)),mode='edge'); l,r=(np.roll(a,1,1),np.roll(a,-1,1)) if ferme else (np.pad(a,((0,0),(1,0)),mode='edge')[:,:-1],np.pad(a,((0,0),(0,1)),mode='edge')[:,1:]); b=(a*2+l+r+q[:-2]+q[2:])/6; a=b if mask is None else a+(b-a)*mask
    return a
def morpho(a,op,n,ferme=True):
    for _ in range(n): q=np.pad(a,((1,1),(0,0)),mode='edge'); l,r=(np.roll(a,1,1),np.roll(a,-1,1)) if ferme else (np.pad(a,((0,0),(1,0)),mode='edge')[:,:-1],np.pad(a,((0,0),(0,1)),mode='edge')[:,1:]); a=op.reduce([a,l,r,q[:-2],q[2:]])
    return a
def balaye(T,C,larg,ep,prof=None,m=16,ref=(0,0,1.),bout=True):
    """tube a section (larg,ep) le long de C ; prof(a)->facteur"""
    C=np.asarray(C,float); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; ref=np.broadcast_to(np.asarray(ref,float),C.shape); n=ref-(ref*t).sum(1)[:,None]*t; n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; b=np.cross(t,n); a=np.linspace(0,2*np.pi,m,endpoint=False); f=np.ones(m) if prof is None else prof(a); larg=np.broadcast_to(larg,len(C)); ep=np.broadcast_to(ep,len(C))
    T.add(C[:,None]+b[:,None]*(np.cos(a)*f*larg[:,None])[...,None]+n[:,None]*(np.sin(a)*f*ep[:,None])[...,None],True,bout)
def spline(p,n,it=0):
    p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); q=np.r_[2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]; i=np.clip(np.searchsorted(s,t,side='right')-1,0,len(p)-2); u=((t-s[i])/(s[i+1]-s[i]))[:,None]; a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]; return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3)
def importe(f,noms):
    with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n in noms]
    for o in b.objects: S.collection.objects.link(o)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); R={}
    for o in b.objects:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); n=o.name; bpy.data.objects.remove(o); q=bpy.data.objects.new(n,me); S.collection.objects.link(q); me.materials.clear(); me.materials.append(clay); R[n]=q
    return R
def sauve(n): bpy.ops.wm.save_as_mainfile(filepath=D+'perso/'+n+'.blend')
