"""Pieds sculptés par champs de distance (SDF) + sandales lacées + sol. Exécuté depuis ulysse_pieds.py"""
import numpy as np, openvdb
VX=0.0012
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*0.25
def smax(a,b,k): return -smin(-a,-b,k)
def cap(P,a,b,ra,rb):
    a=np.array(a,np.float32); b=np.array(b,np.float32); d=b-a; L=float(d@d)
    X,Y,Z=P[0]-a[0],P[1]-a[1],P[2]-a[2]
    t=np.clip((X*d[0]+Y*d[1]+Z*d[2])/L,0,1)
    return np.sqrt((X-t*d[0])**2+(Y-t*d[1])**2+(Z-t*d[2])**2)-(ra+(rb-ra)*t)
def ell(P,c,r):
    q=[(P[i]-c[i])/r[i] for i in range(3)]
    k0=np.sqrt(q[0]**2+q[1]**2+q[2]**2); k1=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)))+1e-6
    return k0*(k0-1)/k1
def mesh_from(F,org,name,xf):
    band=4*VX
    g=openvdb.FloatGrid(band); g.copyFromArray(np.clip(F,-band,band).astype(np.float32))
    pts,tris,quads=g.convertToPolygons(isovalue=0.0)
    pts=pts*VX+np.array(org); pts=xf(pts)
    o=obj(name,pts.tolist(),[tuple(int(i) for i in f) for f in list(tris)+list(quads)],smooth=True)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    m=o.modifiers.new('s','SMOOTH'); m.iterations=2; m.factor=0.4
    return o

def sole2d(x,y):
    P=(x,y,np.zeros_like(x)); s=cap(P,(-0.038,0,0),(0.05,-0.006,0),0.037,0.036)
    s=smin(s,cap(P,(0.05,-0.006,0),(0.128,-0.003,0),0.036,0.056),0.02)
    return smin(s,cap(P,(0.128,-0.003,0),(0.162,0.006,0),0.054,0.046),0.02)

def foot(name,ankle,knee,ang,mirror):
    """repère local : +x orteils, +y côté gros orteil"""
    s=-1 if mirror else 1; ca,sa=math.cos(ang),math.sin(ang)
    w=np.array(knee)-np.array((ankle[0],ankle[1],0)); 
    K=np.array((w[0]*ca+w[1]*sa,(-w[0]*sa+w[1]*ca)*s,w[2]-0.011))
    lo=np.array((min(-0.095,K[0]-0.075),min(-0.075,K[1]-0.07),-0.02)); hi=np.array((max(0.225,K[0]+0.07),max(0.075,K[1]+0.07),K[2]+0.01))
    ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
    P=np.meshgrid(*ax,indexing='ij',sparse=True); P=[np.asarray(p) for p in P]
    A=np.array((0,0,0.088)); d=(K-A); L=np.linalg.norm(d); d/=L
    f=np.array((1.0,0,0)); f-=d*(f@d); f/=np.linalg.norm(f); m=np.cross(d,f)
    q=lambda t,x,y: A+d*t*L+f*x+m*y
    # jambe : tibia, mollet, tendon d'Achille
    F=cap(P,q(0,0,0),q(0.45,0.002,0),0.031,0.038)
    F=smin(F,cap(P,q(0.45,0.002,0),q(1.0,0,0),0.038,0.052),0.03)
    F=smin(F,cap(P,q(0.5,-0.022,0.018),q(0.82,-0.024,0.018),0.026,0.036),0.03)
    F=smin(F,cap(P,q(0.58,-0.022,-0.018),q(0.84,-0.022,-0.02),0.024,0.034),0.03)
    F=smin(F,cap(P,q(0.1,0.022,0.006),q(0.85,0.036,0.006),0.010,0.012),0.018)
    F=smin(F,cap(P,(-0.050,0,0.045),q(0.42,-0.030,0),0.0125,0.012),0.016)
    # talon, cou-de-pied, bord externe
    F=smin(F,ell(P,(-0.040,0,0.031),(0.033,0.030,0.033)),0.022)
    F=smin(F,cap(P,(-0.035,-0.004,0.045),(0.02,0,0.070),0.027,0.032),0.02)
    F=smin(F,cap(P,(0.012,0.002,0.078),(0.075,0.010,0.048),0.031,0.022),0.028)
    F=smin(F,cap(P,(-0.03,-0.014,0.018),(0.102,-0.036,0.015),0.018,0.014),0.022)
    F=smin(F,ell(P,(0.118,0.0,0.017),(0.034,0.046,0.017)),0.016)
    # métatarses
    heads=[(0.133,0.034,0.021,0.0185),(0.142,0.012,0.021,0.0135),(0.136,-0.008,0.0195,0.013),(0.124,-0.026,0.018,0.0125),(0.107,-0.041,0.016,0.0125)]
    for i,(x,y,z,r) in enumerate(heads):
        F=smin(F,cap(P,(0.055,0.018-0.009*i,0.050-0.004*i),(x,y,z),0.015,r),0.013)
    # malléoles
    F=smin(F,ell(P,(0.004,0.030,0.094),(0.014,0.0105,0.017)),0.014)
    F=smin(F,ell(P,(-0.008,-0.030,0.080),(0.013,0.0105,0.018)),0.014)
    # tendons et veines
    for i,(x,y,z,r) in enumerate(heads[:4]):
        F=smin(F,cap(P,(0.045,0.010-0.004*i,0.079-0.004*i),(x-0.012,y,z+r-0.0015),0.003,0.0028),0.008)
    for a,b,c in (((0.02,0.024,0.098),(0.055,0.030,0.065),(0.10,0.026,0.045)),((0.03,-0.022,0.080),(0.065,-0.018,0.060),(0.10,-0.020,0.037))):
        F=smin(F,cap(P,a,b,0.0022,0.0022),0.006); F=smin(F,cap(P,b,c,0.0022,0.0016),0.006)
    # orteils (articulés) + ongles
    toes=[((0.133,0.034,0.020),(0.163,0.036,0.0185),(0.186,0.034,0.0145),0.0135,0.0125,0.0145),
          ((0.142,0.012,0.021),(0.170,0.0115,0.0225),(0.189,0.0105,0.0105),0.0095,0.0090,0.0095),
          ((0.136,-0.008,0.020),(0.161,-0.0095,0.0215),(0.178,-0.0105,0.0100),0.0092,0.0086,0.0090),
          ((0.124,-0.026,0.018),(0.147,-0.0285,0.0195),(0.162,-0.0300,0.0096),0.0088,0.0082,0.0086),
          ((0.107,-0.041,0.016),(0.127,-0.0455,0.0170),(0.141,-0.0480,0.0092),0.0086,0.0080,0.0084)]
    for a,b,c,r0,r1,r2 in toes:
        T=smin(cap(P,a,b,r0,r1),cap(P,b,c,r1,r2),0.004)
        T=smin(T,ell(P,(b[0],b[1],b[2]+0.001),(r1*0.95,r1*1.06,r1*1.02)),0.003)
        F=smin(F,T,0.0045)
    for a,b,c,r0,r1,r2 in toes:   # ongle : sillon puis plaque
        n=(c[0]+r2*0.30,c[1],c[2]+r2*0.74)
        F=smax(F,-ell(P,n,(r2*0.72,r2*0.70,r2*0.30)),0.0012)
        F=smin(F,ell(P,(n[0]+r2*0.04,n[1],n[2]-r2*0.02),(r2*0.62,r2*0.59,r2*0.27)),0.0006)
    F=smax(F,0.0-P[2],0.006)      # dessous plat
    # --- lanières : coque épousant le pied, coupée par des plans
    X,Y,Z=P; t=0.0032
    def band(plane,w): return smax(F-t,np.abs(plane)-w/2,0.002)
    up=0.004-Z
    S=smax(band((X-0.112-0.30*Y),0.019),up,0.001)
    S=np.minimum(S,smax(band((X-0.074-0.10*Y)*0.75-(Z-0.072)*0.65,0.012),up,0.001))
    S=np.minimum(S,band((Z-0.098)*0.80-X*0.60,0.011))
    S=np.minimum(S,smax(smax(band(Y-0.0225+(0.165-X)*0.16,0.0095),np.maximum(X-0.166,0.074-X),0.002),0.022-Z+np.maximum(X-0.145,0)*0.9,0.002))
    S=np.minimum(S,smax(band((X+0.018)*0.9+(Z-0.04)*0.35,0.012),np.maximum(up,Z-0.082),0.001))
    # laçage croisé autour de la jambe
    R=[P[i]-A[i] for i in range(3)]
    h=R[0]*d[0]+R[1]*d[1]+R[2]*d[2]; lf=R[0]*f[0]+R[1]*f[1]+R[2]*f[2]; lm=R[0]*m[0]+R[1]*m[1]+R[2]*m[2]
    ph=np.arctan2(lm,lf+0.006)/(2*np.pi); pitch=0.105
    for sg in (1,-1):
        v=(h-0.085-sg*ph*pitch)/pitch; v=(v-np.round(v))*pitch*0.93
        S=np.minimum(S,smax(band(v,0.0092),np.maximum(0.60*X-(Z-0.098)*0.80,h-0.292),0.0015))
    S=np.minimum(S,band(h-0.292,0.016))
    kn=A+d*0.292+f*0.052+np.array((0.0,0,0))
    # noeud et bouts pendants (posés sur la surface avant)
    for off in (0.010,-0.012):
        a=A+d*0.292+m*off*0.3; 
        v=(lm-off*(1+np.maximum(0.292-h,0)*14))
        S=np.minimum(S,smax(smax(F-t*1.9,np.abs(v)-0.0042,0.0015),np.maximum(np.maximum(0.222-h+off*0.6,h-0.292),-lf),0.0015))
    S=np.minimum(S,smax(smax(F-0.0085,np.abs(h-0.292)-0.011,0.005),np.maximum(np.abs(lm)-0.0085,-lf),0.005))
    # --- semelle deux couches
    D=sole2d(X[:,:,0],Y[:,:,0]) if X.ndim==3 and X.shape[1]>1 else sole2d(*np.broadcast_arrays(X[:,:,0],Y[:,:,0]))
    D=D[:,:,None]
    B=smax(D,np.abs(Z+0.0082)-0.0032,0.003); B=np.minimum(B,smax(D+0.0018,np.abs(Z+0.0022)-0.0032,0.003))
    def xf(p):
        y=p[:,1]*s; return np.stack((p[:,0]*ca-y*sa+ankle[0],p[:,0]*sa+y*ca+ankle[1],p[:,2]+0.011),1)
    out=[]
    for G,n in ((F,'peau'),(S,'lanieres'),(B,'semelle')): out.append((np.broadcast_to(G,[len(a) for a in ax]),lo,name+'_'+n,xf))
    return out

FEET=[('pied_avant',anF,knF,math.radians(-48),True),('pied_arriere',anB,knB,math.radians(-100),False)]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex:   # numpy libère le GIL
    for res in ex.map(lambda a:foot(*a),FEET):
        for r in res: mesh_from(*r)

# ---------- sol : terre battue, empreintes, cailloux ----------
rng=np.random.default_rng(7)
def noise(x,y,scale):
    g=rng.standard_normal((512,512)); u,v=x/scale+200,y/scale+200
    i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    G=lambda p,q:g[p%512,q%512]
    return (G(i,j)*(1-a)+G(i+1,j)*a)*(1-b)+(G(i,j+1)*(1-a)+G(i+1,j+1)*a)*b
def height(gx,gy):
    z=sum(noise(gx,gy,s)*a for s,a in HN)
    for _,an,kn,ang,mir in FEET:
        dx,dy=gx-an[0],gy-an[1]; lx=dx*math.cos(ang)+dy*math.sin(ang); ly=(-dx*math.sin(ang)+dy*math.cos(ang))*(-1 if mir else 1)
        D=sole2d(lx,ly); k=np.clip(D/0.03,0,1); z=z*k+0.0045*np.exp(-((D-0.013)/0.010)**2)*(D>0)-0.001*(1-k)
    return z
HN=[(0.35,0.0035),(0.09,0.0020),(0.03,0.0011),(0.011,0.0006)]
nx,ny=900,700; gx,gy=np.meshgrid(np.linspace(-1.1,1.5,nx),np.linspace(-1.05,1.0,ny),indexing='ij')
gz=height(gx,gy); edge=np.minimum.reduce([gx+1.1,1.5-gx,gy+1.05,1.0-gy]); gz=gz*np.clip(edge/0.2,0,1)+0.0015
idx=np.arange(nx*ny).reshape(nx,ny)
obj('terre',np.stack((gx.ravel(),gy.ravel(),gz.ravel()),1).tolist(),np.stack((idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]),-1).reshape(-1,4).tolist(),GROUND,True)
def clear(x,y):
    for _,an,kn,ang,mir in FEET:
        dx,dy=x-an[0],y-an[1]; lx=dx*math.cos(ang)+dy*math.sin(ang); ly=(-dx*math.sin(ang)+dy*math.cos(ang))*(-1 if mir else 1)
        if float(sole2d(np.array([lx]),np.array([ly]))[0])<0.02: return False
    return True
for _ in range(420):
    x,y=rng.uniform(-1.0,1.4),rng.uniform(-0.95,0.95)
    if not clear(x,y): continue
    r=float(0.0022+0.0022*rng.exponential()); r=min(r,0.013)
    i=int((x+1.1)/2.6*(nx-1)); j=int((y+1.05)/2.05*(ny-1))
    o=ball((x,y,gz[i,j]+r*0.25),r,tuple(rng.uniform(0.7,1.3,2))+(0.65,),n=12,rot=Matrix.Rotation(rng.uniform(0,6.28),3,'Z'))
    for v in o.data.vertices: v.co+=(v.co-V((x,y,gz[i,j])))*float(rng.normal(0,0.05))
    o.data.materials[0]=GROUND

# ---------- argile : grain, creux assombris ----------
def clayfy(m,bump):
    nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; col=tuple(b.inputs['Base Color'].default_value)
    tc=N.new('ShaderNodeNewGeometry')
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=90; n1.inputs['Detail'].default_value=6
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=700; n2.inputs['Detail'].default_value=3
    for n in (n1,n2): L.new(tc.outputs['Position'],n.inputs['Vector'])
    b1=N.new('ShaderNodeBump'); b1.inputs['Distance'].default_value=0.0016; b1.inputs['Strength'].default_value=bump
    b2=N.new('ShaderNodeBump'); b2.inputs['Distance'].default_value=0.0004; b2.inputs['Strength'].default_value=bump
    L.new(n1.outputs[0],b1.inputs['Height']); L.new(n2.outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal'])
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.02; ao.samples=8
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=0.25; r.color_ramp.elements[1].position=0.9
    r.color_ramp.elements[0].color=(col[0]*0.45,col[1]*0.40,col[2]*0.36,1); r.color_ramp.elements[1].color=col
    L.new(ao.outputs['AO'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
clayfy(CLAY,0.35); clayfy(GROUND,0.6)
