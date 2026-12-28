"""Ciel : cumulus calcules en volume + voile de cirrus, eclaires par le soleil des vues. -> ciel.npy (lineaire, gris). args: largeur azimut_soleil sortie"""
import numpy as np,math,sys,time
from numba import njit,prange
W=int(sys.argv[1]); H=int(W*62/360); AZ,EL=math.radians(float(sys.argv[2])),math.radians(13.5); SUN=np.array([math.cos(EL)*math.cos(AZ),math.cos(EL)*math.sin(AZ),math.sin(EL)]); G=np.random.default_rng(8).random((64,64,64)).astype(np.float32); BAS,HAUT=1000.,2300.
@njit(fastmath=True,inline='always')
def n3(G,x,y,z):
    i=math.floor(x); j=math.floor(y); k=math.floor(z); a=x-i; b=y-j; c=z-k; a=a*a*(3-2*a); b=b*b*(3-2*b); c=c*c*(3-2*c); i&=63; j&=63; k&=63; l=(i+1)&63; m=(j+1)&63; n=(k+1)&63
    return ((G[i,j,k]*(1-a)+G[l,j,k]*a)*(1-b)+(G[i,m,k]*(1-a)+G[l,m,k]*a)*b)*(1-c)+((G[i,j,n]*(1-a)+G[l,j,n]*a)*(1-b)+(G[i,m,n]*(1-a)+G[l,m,n]*a)*b)*c
@njit(fastmath=True)
def dens(G,x,y,z,fin):
    h=(z-BAS)/(HAUT-BAS)
    if h<=0 or h>=1: return 0.
    c=.62*n3(G,x/2500+41.3,y/2500+37.7,.5)+.38*n3(G,x/1000+31.2,y/1000+44.6,3.5); c=(c-.53)/.22      # couverture : gros amas separes par du ciel
    if c<=0: return 0.
    if c>1: c=1.
    prof=min(1.,h/.06)*(1-(h/(.12+.88*c))**2)                  # base plate, sommet bombe, plus haut au coeur
    if prof<=0: return 0.
    s=0.; a=.5; f=1/430.
    for o in range(6 if fin else 3): v=n3(G,x*f+140.37+7*o,y*f+151.61+3*o,z*f*1.1+o); s+=a*(1-abs(2*v-1)); a*=.52; f*=2.13     # billots
    s=s/.98 if fin else s/.90; d=prof*(.35+.65*c)-(1-s)*.98
    return max(0.,min(1.,d*4.2))
@njit(parallel=True,fastmath=True)
def rendu(G,W,H,S):
    R=np.zeros((H,W),np.float32)
    for r in prange(H):
        el=math.radians((r+.5)/H*62-2)
        for q in range(W):
            az=(q+.5)/W*2*math.pi; dx=math.cos(el)*math.cos(az); dy=math.cos(el)*math.sin(az); dz=math.sin(el); cs=dx*S[0]+dy*S[1]+dz*S[2]; t=max(0.,dz)
            ciel=.50-.27*(1-math.exp(-t*4.2))-.09*t+.10*max(0.,cs)**6
            if dz>.012:
                e=5200/(dz+.03); x=dx*e; y=dy*e; u=x*.8+y*.6; v=-x*.6+y*.8; wa=n3(G,u/9000,v/9000,9.5)*3; ci=0.; a=.5; f=1.
                for o in range(5): ci+=a*n3(G,u/9500*f+wa,v/1700*f+wa*.6,20.5+o); a*=.55; f*=2.05
                ci=max(0.,(ci-.50)/.40)*min(1.,dz/.10); ciel+=ci*.20
                p0=BAS/dz; p1=min(HAUT/dz,52000.)
                if p0<p1:
                    T=1.; L=0.; D=0.; w=0.; n=150; st=(p1-p0)/n; st=min(st,110.) if dz>.05 else st; p=p0+st*((q*7+r*13)%17)/17.
                    ph=.75*(1-.45**2)/(1+.45**2-2*.45*cs)**1.5+.5*(1-.2**2)/(1+.2**2+2*.2*cs)**1.5
                    while p<p1 and T>.02:
                        x=dx*p; y=dy*p; z=dz*p; d=dens(G,x,y,z,True)
                        if d>0:
                            o=0.; l=50.; s_=0.
                            for k in range(6): s_+=l; o+=dens(G,x+S[0]*s_,y+S[1]*s_,z+S[2]*s_,k<2)*l; l*=1.65
                            o*=.0085; li=(.72*math.exp(-o)+.28*math.exp(-o*.22))*ph*.80; h=(z-BAS)/(HAUT-BAS); am=.24+.20*h; k_=d*.0105*st; A=1-math.exp(-k_); L+=T*A*(li*(1-.45*math.exp(-d*5))+am); D+=T*A*p; w+=T*A; T*=1-A; p+=st
                        else: p+=st*1.4
                    if w>0: hz=1-math.exp(-(D/w)/26000); L=L*(1-hz)+w*hz*.52; ciel=ciel*T+L
            R[r,q]=ciel
    return R
t=time.time(); R=rendu(G,W,H,SUN); np.save(sys.argv[3],R); print('CIEL',R.shape,round(time.time()-t,1),'s',R.min(),R.max())
from PIL import Image
I=(np.clip(R*1.0,0,1)**(1/2.2)*255).astype(np.uint8)[::-1]; Image.fromarray(I[:,int(W*85/360):int(W*265/360)]).save('/tmp/ciel.png')
