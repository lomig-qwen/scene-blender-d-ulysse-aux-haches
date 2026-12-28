import sys
sys.argv=['x','--','/tmp/x','640','1','700']
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/film.py').read().replace("if __name__=='__main__': main()",""))
debut_corps(); from mathutils.kdtree import KDTree
kd=[]
for k in range(2):
    o=O['croix' if k==0 else f'croix.{k:03d}']; P=monde(o); q=(abs(P[:,1]-YA)<.12)&(abs(P[:,2]-ZA)<.12); P=P[q]; K_=KDTree(len(P)); [K_.insert(p,i) for i,p in enumerate(P)]; K_.balance(); kd.append((XS[k],K_))
m=[9,9]
for f in range(int(T_LACHE*24),int(T_RAL*24)+1,1):
    t=f/24; x=fleche(t)[0]
    if x+TIP<XS[0]-.1: continue
    corps_fleche(t)
    for o in FL:
        P=lire(o)[::3]+np.array(fleche(t)[:3])
        for k,(xs,K_) in enumerate(kd):
            q=P[abs(P[:,0]-xs)<.10]
            for p in q[::4]: m[k]=min(m[k],K_.find(p)[2])
print('VOL marge mini mm',[round(x*1000,1) for x in m])
