"""Personnage v2 : pieces Hunyuan replacees selon les pixels de la vue de face. blender -b -P perso/assemble.py"""
import bpy,math,numpy as np
D='/home/user/scene-blender-d-ulysse-aux-haches/hunyuan/'; s=1.86/1257; CX,SOL=582,1265
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
A=bpy.data.materials.new('argile'); A.use_nodes=True; b=A.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.62,.47,.36,1); b.inputs['Roughness'].default_value=.72
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def ecrire(o,P): o.data.vertices.foreach_set('co',P.ravel()); o.data.update()
def charge(f,nom):
    bpy.ops.import_scene.gltf(filepath=D+f); o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0]; o.data.transform(o.matrix_world); o.parent=None; o.matrix_world.identity(); o.name=nom; o.data.materials.clear(); o.data.materials.append(A); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def miroir(o,nom):
    g=o.copy(); g.data=o.data.copy(); g.name=nom; S.collection.objects.link(g); P=lire(o); P[:,0]*=-1; ecrire(g,P); g.data.flip_normals(); return g
def pose(P,x0,x1,y0,y1,ky,yc):
    """boite image (px) -> monde ; ky : facteur de profondeur ; yc : centre en profondeur"""
    a,b=P.min(0),P.max(0); Q=np.empty_like(P); Q[:,0]=((x0+(P[:,0]-a[0])/(b[0]-a[0])*(x1-x0))-CX)*s; Q[:,2]=(SOL-(y1-(P[:,2]-a[2])/(b[2]-a[2])*(y1-y0)))*s; e=(y1-y0)/(b[2]-a[2])*s if (b[2]-a[2])>(b[0]-a[0]) else (x1-x0)/(b[0]-a[0])*s; Q[:,1]=P[:,1]*e*ky+yc; return Q
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# tenue
t=charge('tenue_v1.glb','tenue'); P=lire(t); z=P[:,2]; y=P[:,1]; lim=np.interp(z,[-1,-.5,0,.5,.8,1],[.40,.38,.36,.36,.30,.22]); P[:,1]=np.where(y>lim,lim+(y-lim)*.12,y); ecrire(t,pose(P,394,808,172,784,.68,.0))
# jambes
j=charge('jambe_d.glb','jambe_d'); P=pose(lire(j),354,547,738,1265,1.0,-.005); ecrire(j,P); miroir(j,'jambe_g')
# bras
a=charge('bras_d.glb','bras_d'); P=pose(lire(a),4,464,198,311,.95,.01); ecrire(a,P); miroir(a,'bras_g')
# carquois : axe de la vue de dos
q=charge('carquois.glb','carquois'); P=lire(q)
ya=np.interp(P[:,2],[-.9,.9],[-.42,.37]); r=np.hypot(P[:,0]-.02,(P[:,1]-ya)*.9); lim=np.interp(P[:,2],[-1,-.5,.3,.45,1],[.15,.185,.235,.40,.45])
import bmesh
bm=bmesh.new(); bm.from_mesh(q.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(r>lim)[0]],context='VERTS'); vu=set()
for v in list(bm.verts):
    if v in vu: continue
    pile=[v]; vu.add(v); c=[]
    while pile:
        k=pile.pop(); c.append(k)
        for e in k.link_edges:
            o2=e.other_vert(k)
            if o2 not in vu: vu.add(o2); pile.append(o2)
    if len(c)<6000: bmesh.ops.delete(bm,geom=c,context='VERTS')
bm.to_mesh(q.data); bm.free(); P=lire(q)
def base(ax,face): ax=ax/np.linalg.norm(ax); f=face-ax*(face@ax); f/=np.linalg.norm(f); return np.c_[np.cross(ax,f),f,ax]
B0=base(np.array((0,.79,1.8)),np.array((0,-1.,0))); lo,hi=np.array((.056,.195,1.135)),np.array((-.185,.150,1.735)); B1=base(hi-lo,np.array((0,1.,0)))
U=(P-np.array((.02,-.025,0)))@B0; k=np.linalg.norm(hi-lo)/(U[:,2].max()-U[:,2].min()); U[:,2]-=U[:,2].min(); ecrire(q,U*k@B1.T+lo); print('CARQUOIS',round(k,3))
def grecque(a,b,p=.052,H=.036):
    x=(a%p)/p; y=b/H; e=.13; seg=lambda x0,x1,y0,y1:(x>x0)&(x<x1)&(y>y0)&(y<y1)
    m=seg(.04,.04+e,0,1)|seg(.04,.86,1-1.3*e,1)|seg(.86-e,.86,.28,1)|seg(.42,.86,.28,.28+1.3*e)|seg(.42,.42+e,.28,.68)|seg(.0,1,-.0,1.1*e*.8)&(x>.86-e)|seg(0,.17,0,1.3*e); return m&(y>0)&(y<1)
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/dos.py').read())
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/base.blend')
