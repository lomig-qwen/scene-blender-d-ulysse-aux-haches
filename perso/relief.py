"""Relief d'Ithaque : soulevement + erosion fluviale (stream power implicite). -> relief.npz (H[i,j], x0, pas). python pur + numpy"""
import numpy as np,time
t0=time.time(); N=420; R=1300.; pas=2*R/(N-1); ax=np.linspace(-R,R,N); X,Y=np.meshgrid(ax,ax,indexing='ij'); g=np.random.default_rng(41)
def vn(x,y,f,s):
    G=np.random.default_rng(s).random((256,256)); u,v=x*f+99,y*f+99; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*a*(a*(a*6-15)+10),b*b*b*(b*(b*6-15)+10); i&=255; j&=255; k,l=(i+1)&255,(j+1)&255; return (G[i,j]*(1-a)+G[k,j]*a)*(1-b)+(G[i,l]*(1-a)+G[k,l]*a)*b
fb=lambda f,s,o=5:sum(vn(X,Y,f*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
az=np.radians(238); u=(X-6)*np.cos(az)+Y*np.sin(az); u=u+260*(fb(1/420,1)-.5)+330*(fb(1/210,9)-.5)*np.clip(np.hypot(X-6,Y)/260,.12,1)+60*(fb(1/50,19)-.5)      # u>200 : la mer
mer=u>205; ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
U=np.where(mer,0,.10+.9*ss(-u,-160,420)*(.25+1.1*ss(fb(1/500,30,3),.36,.66))); H=np.where(mer,0,30*fb(1/90,50)*np.clip(U*2,.2,1))
K=.0150; m=.45; D=.16; idx=np.arange(N*N).reshape(N,N); ni=[]; 
P=np.pad(idx,1,constant_values=-1); DX=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]; Nb=np.stack([P[1+a:N+1+a,1+b:N+1+b].ravel() for a,b in DX]); Ds=np.array([pas*np.hypot(a,b) for a,b in DX]); bord=mer.ravel()|(np.minimum.reduce([X-X.min(),X.max()-X,Y-Y.min(),Y.max()-Y]).ravel()<1)&(u.ravel()>-100)
h=H.ravel().copy(); Uf=U.ravel(); nz=fb(1/70,77).ravel()*1.6-.3
for it in range(110):
    h=h+np.where(bord,0,Uf*1.5*(.75+.5*nz)); hh=np.append(h,1e9)[Nb]; sl=(h[None]-hh)/Ds[:,None]; b=sl.argmax(0); ok=(sl.max(0)>0)&~bord; r=np.where(ok,Nb[b,np.arange(N*N)],np.arange(N*N)); d=Ds[b]
    h=np.where(~ok&~bord,np.maximum(h,hh.min(0)+.05),h)
    o=np.argsort(-h,kind='stable').tolist(); A=[pas*pas]*(N*N); rl=r.tolist()
    for i in o:
        j=rl[i]
        if j!=i: A[j]+=A[i]
    F=(K*np.array(A)**m/d*1.0*6).tolist(); hl=h.tolist()
    for i in reversed(o):
        j=rl[i]
        if j!=i: f=F[i]; hl[i]=(hl[i]+f*hl[j])/(1+f)
    h=np.array(hl); G=h.reshape(N,N); Q=np.pad(G,1,mode='edge'); L=Q[2:,1:-1]+Q[:-2,1:-1]+Q[1:-1,2:]+Q[1:-1,:-2]-4*G; h=np.where(bord,h,(G+D*.25*L).ravel())
H=h.reshape(N,N); print('brut',H.max(),np.percentile(H[~mer],[10,50,90])); q=H*(235/H.max()); q=np.where(mer,-14*ss(u,205,300)-1,q); np.savez('relief.npz',H=q,x0=-R,pas=pas,u=u); print('RELIEF',round(time.time()-t0,1),'s  temple',q[abs(ax-6).argmin(),abs(ax).argmin()])
gx,gy=np.gradient(q,pas); n=1/np.sqrt(1+gx**2+gy**2); sh=np.clip((-gx*.7-gy*-.3+.6)*n,0,1); im=np.where(mer,.25,sh)
from PIL import Image
Image.fromarray((im.T[::-1]*255).astype(np.uint8)).resize((840,840)).save('/tmp/relief.png')
