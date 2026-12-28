"""Ouverture de la main droite au depart de la fleche (charge par film.py). Main du scan, dont le squelette donne la pose ; meme pose que main_corde a l'instant du tir."""
OUV={'I':(.30,.30,.22),'M':(.25,.26,.20),'R':(.28,.32,.25),'L':(.45,.45,.40),'T':(.55,.45,.40)}      # part de flexion qui reste, par phalange, main detendue
EXT={'I':.10,'M':.05,'R':.02,'L':-.05}      # extension de la base des doigts (radians)
def kabsch(X,Y):
    a_,b_=X.mean(0),Y.mean(0); U,s_,Vt=np.linalg.svd((X-a_).T@(Y-b_)); R=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; return R,b_-R@a_
def debut_doigts():
    global MT,PT,PP,DV,DW,DN,DT,DJ,DR,DL,DK
    d='/home/user/scene-blender-d-ulysse-aux-haches/mains_scan/'; r=np.load(d+'main_rig.npz'); q=np.load(d+'main_corde.npz'); mir=np.array((-1,1,1.)); DV=r['V']*1.05*mir; V1=q['V']; DW=r['W']/r['W'].sum(1,keepdims=True); DN=[str(n) for n in r['names']]; DJ={k:r['J_'+k]*1.05*mir for k in 'IMRLT'}; DT={}
    pa=[i for i,n in enumerate(DN) if n=='W' or n[0]=='m']; m=DW[:,pa].sum(1)>.98; root=kabsch(DV[m],V1[m])
    for i,n in enumerate(DN): 
        if i in pa: DT[n]=root
        else: m=DW[:,i]>.95; DT[n]=kabsch(DV[m],V1[m])
    DL={}
    for k in 'IMRLT':
        for i in range(3): p=DT[k+str(i-1)] if i else root; ax=Matrix(p[0].T@DT[k+str(i)][0]).to_quaternion().to_axis_angle(); DL[k+str(i)]=np.array(ax[0])*ax[1]
    DR=V1-peau(DT)      # ecart entre pose recalculee et pose d'origine (dixiemes de mm)
    H=monde(O['main_corde']); me=bpy.data.meshes.new('main_tir'); me.from_pydata(V1.tolist(),[],q['F'].tolist()); me.update(); MT=bpy.data.objects.new('main_tir',me); S.collection.objects.link(MT); me.materials.append(clay); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); s_=MT.modifiers.new('lisse','SMOOTH'); s_.factor=.4; s_.iterations=2
    B=arbre('main_corde'); DK=np.zeros_like(V1)      # poignet et paume : la surface de la main d'origine
    for i in np.where(DW[:,pa].sum(1)>.5)[0]:
        h=B.find_nearest(V(V1[i]),.025)
        if h[0] is not None: DK[i]=np.array(h[0])-V1[i]
    ed=aretes(MT); DK=lap(DK*ss((DW[:,pa].sum(1)-.5)/.4)[:,None],ed,np.ones(len(DK)),12); MT.hide_render=True
    PT=O['main_corde'].copy(); PT.data=PT.data.copy(); PT.name='main_poignet'; S.collection.objects.link(PT); supprime(PT,H[:,0]>-.192); PP=monde(PT); PT.hide_render=True      # raccord sous le bracelet
def peau(T):
    """melange par quaternions duaux, comme la pose d'origine"""
    Q=[];E=[]
    for n in DN:
        w,x,y,z=Matrix(T[n][0]).to_quaternion(); g=1 if not Q or np.dot((x,y,z,w),Q[0])>=0 else -1; x,y,z,w=x*g,y*g,z*g,w*g; t=T[n][1]; Q.append((x,y,z,w)); E.append(.5*np.array((t[0]*w+t[1]*z-t[2]*y,-t[0]*z+t[1]*w+t[2]*x,t[0]*y-t[1]*x+t[2]*w,-t[0]*x-t[1]*y-t[2]*z)))
    Q,E=np.array(Q),np.array(E); sg=np.sign(Q@Q.T); sg[sg==0]=1; ww=DW*sg[DW.argmax(1)]; q=ww@Q; e=ww@E; n=np.linalg.norm(q,axis=1,keepdims=True); q/=n; e/=n; v,w=q[:,:3],q[:,3:]; a_,b_=e[:,:3],e[:,3:]
    return DV+2*np.cross(v,np.cross(v,DV)+w*DV)+2*(w*a_-b_*v+np.cross(v,a_))
def ouvre(tp):
    """pose de la main tp secondes (temps physique) apres la decoche"""
    T=dict(DT)
    for k in 'IMRLT':
        u=float(.80*ss(tp/VIT[k])+.20*ss(tp/.014)); 
        for i in range(3):
            n=k+str(i); p=T[k+str(i-1)] if i else T['W']; rv=DL[n]; f=1+(OUV[k][i]-1)*u; R=p[0]@rotv(rv*f)
            if i==0 and k in EXT: ax=norm(DL[k+'1']); R=p[0]@rotv(-ax*EXT[k]*u)@rotv(rv*f)
            c_=DJ[k][i]; T[n]=(R,p[0]@c_+p[1]-R@c_)
    return peau(T)+DR+DK
VIT=dict(I=.0040,M=.0036,R=.0038,L=.0060,T=.0070)
def rotv(r):
    a_=np.linalg.norm(r); return np.array(Quaternion(V(r/a_),a_).to_matrix()) if a_>1e-9 else np.eye(3)
def main_ouverte(tp,dep):
    """dep : recul de la main ; avant le tir, la main d'origine reste en place"""
    lib=tp>=0; O['main_corde'].hide_render=lib; MT.hide_render=PT.hide_render=not lib
    if lib: ecrire(MT,ouvre(tp)+dep); pose_(PT,PP+dep)
