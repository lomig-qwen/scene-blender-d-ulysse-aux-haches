"""Greffe de la tête Hunyuan. blender -b ulysse_equip1.blend -P equip2.py -> ulysse_equip2.blend"""
import bpy,math,numpy as np
from mathutils import Vector as V,Matrix,kdtree
from mathutils.bvhtree import BVHTree
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; CLAY=bpy.data.materials['argile']
for n in('tete','cheveux','barbe'):
    o=bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
with bpy.data.libraries.load(D+'hunyuan/tete_v2.blend') as (a,b): b.objects=['tete','meches']
K=.133; BASE=V((.012,-.004,1.700))      # échelle ; position du centre du crâne
M=Matrix.Translation(BASE)@Matrix.Rotation(math.radians(2),4,'Y')@Matrix.Rotation(math.radians(86),4,'Z')@Matrix.Scale(K,4)@Matrix.Translation(V((0,-.05,0)))
obs=[]
for o in b.objects:
    S.collection.objects.link(o); o.data.transform(M@o.matrix_world); o.matrix_world=Matrix(); o.data.materials.clear(); o.data.materials.append(CLAY); obs.append(o)
dg=bpy.context.evaluated_depsgraph_get()
def bvh(n):
    e=bpy.data.objects[n].evaluated_get(dg); m=e.to_mesh(); return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
buste=bvh('buste')
o=obs[0]; n=len(o.data.vertices); P=np.empty(n*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
ax=np.array((.0,-.0)); r=np.hypot(P[:,0]-ax[0],P[:,1]-ax[1]); k=0
for i in np.where((P[:,2]<1.632)&(r<.088))[0]:            # base du cou fondue dans le buste
    h=buste.find_nearest(V(P[i]),.035)
    if h[0] is None: continue
    w=1-ss((P[i,2]-1.596)/.034); q=np.array(h[0]-h[1]*.0012*w); P[i]=P[i]*(1-w)+q*w; k+=1
print('COU',k); o.data.vertices.foreach_set('co',P.ravel()); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_equip2.blend')
