"""Pose des deux mains : cinématique directe + moindres carrés (contacts, non-pénétration), peau en quaternions duaux"""
import sys,math,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
d=np.load('main_rig.npz'); names=list(d['names']); V0,F,W=d['V'],d['F'],d['W']; W=W/W.sum(1,keepdims=True); S=1.05; V0=V0*S
def poser(cote,verbose=0):
    mir=np.array((-1,1,1.)) if cote=='corde' else np.ones(3)
    V=V0*mir; J={k:d['J_'+k]*S*mir for k in 'IMRLTW'}; r={k:d['T_'+k]*S/2 for k in 'IMRLT'}
    unit=lambda v:v/np.linalg.norm(v); ndors=np.array((0,0,-1.))
    AX={}
    for k in 'IMRL':
        for i in range(3):
            b=unit(J[k][i+1]-J[k][i]); a=unit(np.cross(b,ndors)); 
            if np.cross(a,b)@ndors>0: a=-a                 # rotation + => vers la paume
            AX[k,i]=a
    # pouce : fléchit dans le plan de son ongle
    palm=J['M'][0]-J['W'][1]; 
    for i in range(3):
        b=unit(J['T'][i+1]-J['T'][i]); a=unit(np.cross(b,ndors+.9*unit(J['T'][0]-J['I'][0])*0)); 
        if np.cross(a,b)@ndors>0: a=-a
        AX['T',i]=a
    # p : 6 racine, 4x4 doigts (flex,abd,pip,dip), pouce 3 rot + 2 flex
    piv=J['W'][1]
    def fk(p):
        T={}; r0=R.from_rotvec(p[:3]).as_matrix(); t0=p[3:6]
        root=(r0,t0-r0@piv+0*piv)
        for n in names:
            if n=='W' or n[0]=='m': T[n]=root
        def rot(par,c,Rm): Rp,tp=par; Rn=Rp@Rm; return Rn,Rp@c+tp-Rn@c
        for j,k in enumerate('IMRL'):
            f,a,pi,di=p[6+4*j:10+4*j]
            T[k+'0']=rot(root,J[k][0],(R.from_rotvec(ndors*a)*R.from_rotvec(AX[k,0]*f)).as_matrix())
            T[k+'1']=rot(T[k+'0'],J[k][1],R.from_rotvec(AX[k,1]*pi).as_matrix()); T[k+'2']=rot(T[k+'1'],J[k][2],R.from_rotvec(AX[k,2]*di).as_matrix())
        T['T0']=rot(root,J['T'][0],R.from_rotvec(p[22:25]).as_matrix()); T['T1']=rot(T['T0'],J['T'][1],R.from_rotvec(AX['T',1]*p[25]).as_matrix()); T['T2']=rot(T['T1'],J['T'][2],R.from_rotvec(AX['T',2]*p[26]).as_matrix())
        return T
    def pts(T,k): return np.array([T[k+str(min(i,2))][0]@J[k][i]+T[k+str(min(i,2))][1] for i in range(4)])
    rng=np.random.default_rng(0); sub=rng.choice(len(V),1600,False)
    def lbs(T,idx):
        X=V[idx]; Y=np.zeros_like(X)
        for i,n in enumerate(names): Y+=W[idx,i,None]*(X@T[n][0].T+T[n][1])
        return Y
    sep=[]                                                     # écarts min entre doigts voisins
    if cote=='arc':
        rg=.0195; C=lambda z:np.stack((.735+.13*(1.59-z),np.full_like(z,-.131)),-1); zt=dict(I=1.5600,M=1.5415,R=1.5235,L=1.5070); wt=np.array((.670,-.103,1.521)); vis=np.array((1.,-.05,.02))
        angs={'I':(100,35,-28,-80),'M':(103,35,-30,-85),'R':(105,33,-34,-90),'L':(108,28,-40,-95)}
        def cible(k):
            z=np.full(4,zt[k]); a=np.radians(angs[k]); c=C(z); rr=rg+r[k]*np.array((1.1,1.1,1.0,1.0)); return np.stack((c[:,0]+rr*np.cos(a),c[:,1]+rr*np.sin(a),z),1)
        cib={k:cible(k) for k in 'IMRL'}; z=np.array((1.548,1.566,1.576,1.574)); a=np.radians((205,215,268,318)); c=C(z); rr=rg+r['T']*np.array((.9,1.,1.,1.)); cib['T']=np.stack((c[:,0]+rr*np.cos(a),c[:,1]+rr*np.sin(a),z),1)
        poids={k:np.array((.5,.8,.8,.8)) for k in 'IMRL'}; poids['T']=np.array((0,.4,.9,.8))
        def pen(Y):
            c=C(Y[:,2]); D=np.hypot(Y[:,0]-c[:,0],Y[:,1]-c[:,1]); q=np.maximum(rg-D,0); 
            fl=np.maximum(.0050-np.hypot(Y[:,1]+.10,Y[:,2]-1.59),0); return np.concatenate((q,fl))
    else:
        zt=dict(I=1.6030,M=1.5765,R=1.5590,L=1.541); wt=np.array((-.212,-.100,1.588)); vis=np.array((1.,-.12,0)); corde=np.array((-.055,-.100))
        cib={}
        for k in 'IMR':
            z=zt[k]; rr=.0021+r[k]; cx,cy=corde
            cib[k]=np.array(((-.128,-.133,z+(1.578-z)*-.12),(-.0845,-.1265,z),(cx+rr[2]*.75,cy-rr[2]*.72,z),(cx-.001,cy+rr[3]*1.02,z)))
        cib['L']=np.array(((-.12,-.128,1.546),(-.088,-.120,1.536),(-.082,-.100,1.533),(-.098,-.092,1.536))); cib['T']=np.array(((-.18,-.09,1.60),(-.150,-.090,1.606),(-.120,-.086,1.592),(-.100,-.088,1.578)))
        poids={k:np.array((.25,.7,1.2,1.)) for k in 'IMR'}; poids['L']=np.array((.1,.5,.5,.5)); poids['T']=np.array((0,.3,.5,.4))
        def pen(Y):
            D=np.hypot(Y[:,0]+.055,Y[:,1]+.1); q=np.maximum(.0021-D,0); fl=np.maximum(.0045-np.hypot(Y[:,1]+.1,Y[:,2]-1.59),0)*(Y[:,0]>-.055)
            nk=np.maximum(-.070-0-(-Y[:,1]*-1)*-1,0)*0+np.maximum(Y[:,1]+.068,0)*(Y[:,0]>-.12)      # cou / joue
            return np.concatenate((q,fl,nk))
    def res(p):
        T=fk(p); o=[]; P={k:pts(T,k) for k in 'IMRLT'}
        for k in 'IMRLT': o.append(((P[k]-cib[k])*poids[k][:,None]).ravel()*100)
        o.append((p[3:6]-wt)*60)
        v=T['W'][0]@unit(J['M'][0]-piv); o.append((v-unit(vis))*.4)
        cou=np.array((.450,-.045,1.500) if cote=='arc' else (-.445,.050,1.612)); o.append((T['W'][0]@unit(J['W'][0]-J['W'][1])-unit(cou-p[3:6]))*2.6)
        ks='IMRL'
        for a,b in zip(ks,ks[1:]):
            for i in (1,2,3):
                for q in (P[b][i],(P[b][i]+P[b][i-1])/2):
                    s=P[a][i-1:i+1]; u=s[1]-s[0]; t=np.clip((q-s[0])@u/(u@u),0,1); o.append([max((r[a][i]+r[b][i])*.97-np.linalg.norm(q-s[0]-t*u),0)*250])
        for k in 'IM':
            for i in (2,3):
                s=P['T'][2:4]; u=s[1]-s[0]; t=np.clip((P[k][i]-s[0])@u/(u@u),0,1); o.append([max((r['T'][3]+r[k][i])*1.0-np.linalg.norm(P[k][i]-s[0]-t*u),0)*250])
        for j in range(4): o.append([(p[9+4*j]-.62*p[8+4*j])*.25,p[7+4*j]*.25])
        o.append(p[22:25]*.12); o.append(pen(lbs(T,sub))*120)
        return np.concatenate(o)
    lo=np.full(27,-np.inf); hi=np.full(27,np.inf)
    for j in range(4): lo[6+4*j:10+4*j]=(-.35,-.32,0,0); hi[6+4*j:10+4*j]=(1.6,.32,1.95,1.35)
    lo[22:25]=-1.1; hi[22:25]=1.1; lo[25:27]=(-.1,-.15); hi[25:27]=(.95,1.3)
    best=None
    A=np.array([piv,J['I'][0],J['M'][0],J['R'][0],J['L'][0]]); B=np.array([wt]+[cib[k][0] for k in 'IMRL'])
    ro,_=R.align_vectors(B-B.mean(0),A-A.mean(0))
    for k in range(5):
        x0=np.zeros(27); x0[:3]=(R.from_rotvec(rng.normal(0,.22*(k>0),3))*ro).as_rotvec(); x0[3:6]=wt
        for j in range(4): x0[6+4*j:10+4*j]=(.7,0,1.1,.7) if cote=='arc' else (.15,0,.6,.9)
        x0[25:27]=.3
        s=least_squares(res,x0,bounds=(lo,hi),max_nfev=60)
        print(cote,'essai',k,'coût %.3f'%s.cost)
        if best is None or s.cost<best.cost: best=s
    T=fk(best.x); P={k:pts(T,k) for k in 'IMRLT'}
    print(' angles',{k:np.degrees(best.x[6+4*j:10+4*j]).round().tolist() for j,k in enumerate('IMRL')},'pouce',np.degrees(best.x[22:]).round().tolist())
    print(' écart mm',{k:(np.linalg.norm(P[k]-cib[k],axis=1)*1000).round(1).tolist() for k in P},'poignet',((best.x[3:6]-wt)*1000).round(1))
    # quaternions duaux
    Q=[];Dq=[]
    for n in names:
        q=R.from_matrix(T[n][0]).as_quat(); t=T[n][1]; q=q if not Q or q@Q[0]>=0 else -q
        x,y,z,w=q; Q.append(q); Dq.append(.5*np.array((t[0]*w+t[1]*z-t[2]*y,-t[0]*z+t[1]*w+t[2]*x,t[0]*y-t[1]*x+t[2]*w,-t[0]*x-t[1]*y-t[2]*z)))
    Q,Dq=np.array(Q),np.array(Dq); piv_i=np.argmax(W,1); 
    sg=np.sign(Q@Q.T); sg[sg==0]=1; ww=W*sg[piv_i]
    q=ww@Q; e=ww@Dq; nn=np.linalg.norm(q,axis=1,keepdims=True); q/=nn; e/=nn
    v,w=q[:,:3],q[:,3:]; ve,we=e[:,:3],e[:,3:]
    Y=V+2*np.cross(v,np.cross(v,V)+w*V)+2*(w*ve-we*v+np.cross(v,ve))
    pp=pen(Y); print(' pénétration max mm %.2f'%(pp.max()*1000))
    np.savez(f'main_{cote}.npz',V=Y,F=F if mir[0]>0 else F[:,::-1],poignet=P and best.x[3:6],axe=T['W'][0]@unit(J['W'][0]-J['W'][1]),coupe=T['W'][0]@J['W'][0]+T['W'][1],dors=T['W'][0]@ndors)
    print(' axe avant-bras',np.load(f'main_{cote}.npz')['axe'].round(2),'dos',np.load(f'main_{cote}.npz')['dors'].round(2))
poser(sys.argv[1])
