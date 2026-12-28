exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
O=[o for o in bpy.data.objects if o.name.startswith('oeil')]; print('N',len(O))
a=np.array((-.04,-.1,1.59))
for o in sorted(O,key=lambda o:o.location.x):
    M_=np.array(o.matrix_world); P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]
    print('H',o.name,round(o.location.x,2),'libre mm',round(np.hypot(P[:,1]+.1,P[:,2]-1.59).min()*1000,1),'bas z',P[:,2].min().round(3),'env x',(P[:,0].max()-P[:,0].min()).round(3),'y',(P[:,1].max()-P[:,1].min()).round(3))
