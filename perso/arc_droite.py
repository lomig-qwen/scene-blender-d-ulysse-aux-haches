"""La fleche passe a droite de l'arc : l'arc et la main gauche glissent de 58 mm, le bras gauche suit."""
exec(open('/home/user/scene-blender-d-ulysse-aux-haches/perso/outils.py').read())
DY=.058; assert not S.get('arc_droite'); bpy.context.view_layer.update(); n=0
for o in list(S.objects):
    b=o.name.split('.')[0]; num=int(o.name.split('.')[1]) if '.' in o.name else 0
    if b in('arc_bois','bague','laurier','tige','poignee_cuir','lacet','main_arc','poignet_g') or b=='ligature' and num<12: o.matrix_world.translation.y+=DY; n+=1
    elif b=='corde_toron' and num<6:      # la corde : fixe a l'encoche, suit les poupees
        for s in o.data.splines:
            for p in (s.bezier_points or s.points):
                M=o.matrix_world; Mi=M.inverted()
                def d(v): w=M@v.to_3d(); w.y+=DY*min(1,max(0,(w.x+.055)/.525)); return Mi@w
                if s.type=='BEZIER': p.handle_left_type=p.handle_right_type='FREE'; p.handle_left,p.co,p.handle_right=d(p.handle_left),d(p.co),d(p.handle_right)
                else: q=d(p.co); p.co=(q.x,q.y,q.z,p.co.w)
        n+=1
    elif b in('bras_g','peau_g','bourrelets_brassards'):
        M=np.array(o.matrix_world); P=lire(o)@M[:3,:3].T+M[:3,3]; P[:,1]+=DY*np.clip((P[:,0]-.23)/.37,0,1)**1.15; Mi=np.linalg.inv(M); ecrire(o,P@Mi[:3,:3].T+Mi[:3,3]); n+=1
S['arc_droite']=1; bpy.ops.wm.save_mainfile(); print('ARC',n)
