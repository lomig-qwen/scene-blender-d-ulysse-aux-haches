import sys; KS=sys.argv[-1]; sys.argv[-1]='1'
src=open('/home/user/scene-blender-d-ulysse-aux-haches/perso/film.py').read().split('# ---------- portes')[0]; exec(src)

XDEB=float(os.environ.get('XD0',XDEB)); debut_corps()
debut_geste(); carte_armure()
POLY={}
def bv(noms,masque=None):
    A,F,b,id_=[],[],0,[]
    for n in noms:
        if n not in O or O[n].hide_render: continue
        o=O[n]; q=monde(o)
        if n not in POLY:
            L=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',L); st=np.empty(len(o.data.polygons),int); o.data.polygons.foreach_get('loop_start',st); POLY[n]=np.split(L,st[1:])
        m=masque[n] if masque else (q[:,2]>1.0)
        F+=[(t+b).tolist() for t in POLY[n] if m[t[0]]]; A+=q.tolist(); b+=len(q)
    return BVHTree.FromPolygons(A,F),np.array(A),F
M={o.name:w[:,0]>.97 for o,P,w,*_ in GD}; M['main_corde'][:]=True
G1={'cuirasse':('tenue','bordures_cuirasse','gravures','dos_lin'),'drape+baudrier':('drape_epaule','baudrier_dos','empiecement','attache_g'),'tete':('tete','cheveux','gorge','sous_menton'),'bras gauche':('bras_g','peau_g','manche_g',),'corde/fleche':()}
for ks in KS.split(','):
    k=float(ks); geste(k,np.array(((XDEB-XN0)*k,0,0))); B,A,F=bv(('bras_d','peau_d','main_corde'),M); r=[]
    for g,ns in G1.items():
        if not ns: continue
        C,A2,F2=bv(ns); ov=B.overlap(C)
        if ov:
            p=np.array([A[F[i]].mean(0) for i,_ in ov]); 
            # profondeur : sommets du bras derriere la surface
            v=np.unique([j for i,_ in ov for j in F[i]]); pr=0
            r.append((g,len(ov),p.min(0).round(2).tolist(),p.max(0).round(2).tolist()))
        else: r.append((g,0))
    print('C',ks,r,flush=True)
