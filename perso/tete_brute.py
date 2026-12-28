"""Tete multi-vues posee sur le corps. blender -b perso/corps_grave.blend -P perso/tete.py"""
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
K=.133; s=1.86/1257; CX,SOL=582,1265; ZO=(SOL-87.5)*s/K; S=bpy.context.scene; YC=.0
def lire(o): a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
bpy.ops.import_scene.gltf(filepath='/home/user/scene-blender-d-ulysse-aux-haches/hunyuan/tete_mv.glb'); o=[x for x in bpy.context.selected_objects if x.type=='MESH'][0]; o.data.transform(o.matrix_world); o.parent=None; o.matrix_world.identity(); o.name='tete'
P=lire(o); a_,b_=P.min(0),P.max(0); print('TETE brute',a_.round(3),b_.round(3)); k=(212.38-8.32)/(b_[2]-a_[2]); print('ECHELLES px/unite x',(660.62-498.9)/(b_[0]-a_[0]),'z',k); Q=np.c_[(((498.9+660.62)/2-CX)+(P[:,0]-(a_[0]+b_[0])/2)*k)*s,P[:,1]*k*s+YC,(SOL-212.38+(P[:,2]-a_[2])*k)*s]
o.data.vertices.foreach_set('co',(Q/K).ravel()); o.data.update(); YF=np.quantile(Q[:,1]/K,.0)+.42
bm=bmesh.new(); bm.from_mesh(o.data)
bm.normal_update(); bm.to_mesh(o.data); P=lire(o)*K; o.data.vertices.foreach_set('co',P.ravel()); o.data.update(); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['argile']); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); print('TETE',P.min(0).round(3),P.max(0).round(3))
for z in(1.50,1.53,1.56,1.60): q=P[abs(P[:,2]-z)<.004]; q=q[abs(q[:,0])<.05]; print('COU',z,q.min(0).round(3) if len(q) else '',q.max(0).round(3) if len(q) else '')
bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/perso/brute.blend')
