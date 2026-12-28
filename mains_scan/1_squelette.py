"""Scan de main (Artec Group, CC BY 3.0) -> maillage allégé + articulations + poids"""
import bpy,sys,numpy as np
from mathutils import Vector as V
src,out=sys.argv[-2:]
z=np.load(src); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
me=bpy.data.meshes.new('h'); me.from_pydata((z['P']/100).tolist(),[],z['F'].tolist()); o=bpy.data.objects.new('h',me); S.collection.objects.link(o)
m=o.modifiers.new('d','DECIMATE'); m.ratio=.2; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
px=lambda x,y:(-.17-(x-570)/600,.146-(y-570)/600)
J={'I':[(612,565),(622,315),(620,165),(622,72)],'M':[(487,575),(475,305),(458,150),(460,30)],'R':[(365,600),(305,365),(280,205),(285,108)],
   'L':[(285,680),(190,500),(150,365),(128,279)],'T':[(645,905),(790,742),(918,668),(1026,610)],'W':[(470,1075),(470,985)]}
def mid(x,y):
    hs=[]; p=V((x,y,-3)); 
    while True:
        ok,l,n,i=o.ray_cast(p,V((0,0,1)))
        if not ok: break
        hs.append(l.z); p=V((x,y,l.z+1e-4))
    return V((x,y,(hs[0]+hs[-1])/2)),hs[-1]-hs[0]
JJ={}; TH={}
for k,l in J.items():
    r=[mid(*px(*q)) for q in l]; JJ[k]=[a for a,_ in r]; TH[k]=[t for _,t in r]
print('INFO',{k:[round(t*100,1) for t in v] for k,v in TH.items()}); print('INFO long',{k:[round((b-a).length*100,1) for a,b in zip(v,v[1:])] for k,v in JJ.items()})
arm=bpy.data.armatures.new('a'); A=bpy.data.objects.new('a',arm); S.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
names=[]
def bone(n,a,b,p=None):
    e=arm.edit_bones.new(n); e.head=a; e.tail=b; names.append(n)
    if p: e.parent=arm.edit_bones[p]
w0,w1=JJ['W']; bone('W',w0,w1)
for k in 'IMRL': bone('m'+k,w1.lerp(JJ[k][0],.12),JJ[k][0],'W')       # métacarpiens (solidaires de la paume)
for k in 'IMRLT':
    for i in range(3): bone(k+str(i),JJ[k][i],JJ[k][i+1],(('m'+k if k!='T' else 'W') if i==0 else k+str(i-1)))
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active=A
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
n=len(o.data.vertices); Wt=np.zeros((n,len(names)))
gi={g.index:names.index(g.name) for g in o.vertex_groups}
for v in o.data.vertices:
    for g in v.groups: Wt[v.index,gi[g.group]]=g.weight
print('INFO verts',n,'sans poids',int((Wt.sum(1)<1e-6).sum()))
o.data.calc_loop_triangles()
np.savez(out,V=np.array([v.co for v in o.data.vertices])*.1,F=np.array([t.vertices for t in o.data.loop_triangles]),W=Wt,names=names,**{'J_'+k:np.array(v)*.1 for k,v in JJ.items()},**{'T_'+k:np.array(v)*.1 for k,v in TH.items()})
