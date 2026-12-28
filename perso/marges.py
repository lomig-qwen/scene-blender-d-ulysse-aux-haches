exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
excl=('main_','poignet','arc_','bague','laurier','penne','pointe','oeil','sol','terre','colonne','b','poignee','l')
N=[o for o in S.objects if o.type=='MESH' and not o.hide_render and not any(o.name.split('.')[0]==e or (len(e)>3 and o.name.startswith(e)) for e in excl)]
L=(('corde haute',(-.055,-.100,1.60),(.471,-.073,2.211)),('corde basse',(-.055,-.1,1.55),(.469,-.073,.967)),('fleche',(-.04,-.1,1.59),(.95,-.1,1.59)))
for n,a,b in L:
    a,b=np.array(a),np.array(b); R=[]
    for o in N:
        P=lire(o) if o.matrix_world.is_identity else None
        if P is None or not len(P): continue
        d=b-a; k=np.clip((P-a)@d/(d@d),.02,.98); q=np.linalg.norm(P-a-k[:,None]*d,axis=1); i=q.argmin(); R.append((q[i]*1000,o.name,P[i].round(3).tolist()))
    print('MARGE',n,[(round(float(x),1),m) for x,m,_ in sorted(R)[:4]])
print('SOL',[(o.name,lire(o)[:,2].min().round(4)) for o in N if o.name.startswith('semelle')])
