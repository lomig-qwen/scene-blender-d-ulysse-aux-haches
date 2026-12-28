exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
b=arbre('tete'); g=arbre('gorge')
for x in (.045,.055,.065,.075,.085,.095,.105):
    o=[]
    for y in (-.03,-.01,.01,.03,.05,.07,.09):
        h=b.ray_cast(V((x,y,1.56)),V((0,0,1))); k=g.ray_cast(V((x,y,1.70)),V((0,0,-1))); o.append((round(h[0].z,3) if h[0] else None, round(k[0].z,3) if k[0] else None))
    print('SM',x,o)
for x in(.030,.0346,.038):
    for z in (1.680,1.684,1.688,1.692): h=b.ray_cast(V((x,.2,z)),V((0,-1,0))); print('OR',x,z,h[0] and round(h[0].y,4))
