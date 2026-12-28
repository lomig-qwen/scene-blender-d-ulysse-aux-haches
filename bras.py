"""blender -b ulysse_cuisses_v2.blend -P torse.py -- [--preview]   |   -b ulysse_bras.blend -P torse.py -- --rendu"""
import bpy,sys,math
from mathutils import Vector as V
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; CLAY=bpy.data.materials['argile']
def obj(name,verts,faces,m=CLAY,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return o
def build():
    global VX
    src=open(D+'pieds_modele.py').read(); exec(src[:src.index('def sole2d')].replace('VX=0.0012','VX=0.0017'),globals())
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('corps','baudrier','baudrier_dos','ceinture'): bpy.data.objects.remove(o)
    for v in bpy.data.objects['tunique_fine'].data.vertices: v.co.z=.745+(v.co.z-.745)*(.285/.345)
    for v in bpy.data.objects['tunique_fine'].data.vertices:
        k=1-.13*min(max((v.co.z-.978)/.024,0),1); v.co.x*=k; v.co.y*=k
    for o in list(bpy.data.objects):
        n=o.name.split('.')[0]
        if n=='l' and len(o.data.vertices)==32 and (sum((v.co for v in o.data.vertices),V())/32-V((-.125,.14,1.23))).length<.02: bpy.data.objects.remove(o); print('ancien carquois retiré')
        elif n=='fleche_c' or (n=='penne' and o.type=='CURVE'): o.location+=V((-.01,.045,0))
    def el(P,p,q,c,r,front=(0,-1,0)):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); d=(q-p)/L; f=np.array(front,float); f-=d*(f@d); f/=np.linalg.norm(f); m=np.cross(d,f)
        o=p+d*c[0]*L+f*c[1]+m*c[2]; R=[P[i]-o[i] for i in range(3)]
        return ell([sum(R[i]*float(e[i]) for i in range(3)) for e in (d,f,m)],(0,0,0),r)
    def base(P):
        F=ell(P,(0,.012,1.30),(.156,.104,.205))
        F=smin(F,ell(P,(0,.016,1.405),(.168,.090,.085)),.05)
        F=smin(F,ell(P,(0,.010,1.10),(.143,.092,.18)),.06)
        F=smin(F,ell(P,(0,.006,.97),(.155,.106,.115)),.05)
        for s in (1,-1): F=smin(F,ell(P,(s*.118,.035,1.315),(.045,.055,.125)),.04)
        return F
    ys=np.linspace(-.2,.05,2501)
    def surf(x,z):
        F=base([np.full_like(ys,x),ys,np.full_like(ys,z)]); return float(ys[np.argmax(F<0)])
    ARMS=[(1,(.195,0,1.468),(.450,-.045,1.500),(.672,-.103,1.521)),(-1,(-.195,.012,1.485),(-.445,.050,1.612),(-.207,-.098,1.590))]
    def pec(P,i,B=None):      # plaque : cage thoracique épaissie, limitée par un contour (x,z)
        s=(1,-1)[i]; B=base(P) if B is None else B
        Q=(s*P[0],np.zeros_like(P[0]),P[2]); c=lambda a,b,r0,r1:cap(Q,(a[0],0,a[1]),(b[0],0,b[1]),r0,r1)
        O=smin(c((.052,1.357),(.106,1.342),.037,.038),c((.052,1.357),(.041,1.415),.037,.034),.02)
        O=smin(O,c((.075,1.385),(.115,1.385),.045,.045),.012); O=smin(O,c((.106,1.341),(.155,1.400),.038,.038),.02); O=smin(O,c((.110,1.390),(.185,1.450),.042,.034),.02)
        O=smin(O,c((.070,1.366),(.110,1.366),.060,.058),.02); O=smin(O,c((.072,1.400),(.115,1.405),.064,.060),.03)
        w=.030+.014*np.clip((P[2]-1.335)/.07,0,1); u=np.clip(-O/w,0,1); u=u*u*(3-2*u) # bord arrondi
        th=(.0095+.0065*np.clip((1.425-P[2])/.09,0,1))*u*np.clip(-P[1]/.03,0,1)
        G=B-th
        return smin(G,cap(P,(s*.095,-.040,1.410),(s*.205,-.022,1.455),.034,.034),.035)
    abd=[]                                        # grand droit : 3 étages + partie basse
    for s in (1,-1):
        for z,rz,x in ((1.236,.036,.036),(1.166,.036,.037),(1.060,.072,.035)):
            abd.append(((s*x,surf(s*x,z)+.0148,z),(.037,.019,rz)))
    ser=[((s*x,surf(s*x,z)+.0110,z),s) for s in (1,-1) for x,z in ((.138,1.270),(.134,1.238),(.128,1.206))]
    def oell(P,c,axes,r):
        R=[P[i]-c[i] for i in range(3)]; return ell([sum(R[i]*float(e[i]) for i in range(3)) for e in axes],(0,0,0),r)
    def avantbras(P,F,s,b,h):
        b,h=np.array(b),np.array(h); L=np.linalg.norm(h-b); d=(h-b)/L; u=np.array((0,0,1.)); u-=d*(u@d); u/=np.linalg.norm(u); w=np.cross(d,u)
        if w[1]>0: w=-w                          # w : vers l'avant (-Y)
        A=smin(cap(P,b+u*.006,h+u*.0110,.0215,.0170),cap(P,b-u*.006,h-u*.0110,.0215,.0165),.014)
        o=b-d*.012; A=smin(A,cap(P,o-d*.017+u*.004,o+d*.06,.0085,.013),.022)                          # olécrane
        for su,l in ((1,.25),(-1,.30)): A=smin(A,oell(P,b+d*L*l+u*.012*su+w*.004,(d,u,w),(.095,.0260,.0310)),.022)
        A=smin(A,oell(P,b+d*L*.96-u*.011-w*s*.011,(d,u,w),(.011,.009,.009)),.010)       # tête du cubitus
        A=smin(A,cap(P,b+d*L*.45+w*.017,h+w*.0165,.005,.0035),.012)                        # tendon
        return smin(F,A,.014)
    def doigt(P,pts,rad,out):
        p=[np.array(q,float) for q in pts]; G=None
        for i in range(3):
            c=cap(P,p[i],p[i+1],rad[i],rad[i+1]*(.93 if i<2 else 1)); G=c if G is None else smin(G,c,.0025)
        for i in (1,2): G=smin(G,np.sqrt(sum((P[k]-p[i][k])**2 for k in range(3)))-rad[i]*.985,.004)
        al=(p[3]-p[2])/np.linalg.norm(p[3]-p[2]); o=np.array(out,float); o-=al*(o@al); o/=np.linalg.norm(o); x=np.cross(al,o); r=rad[3]
        n=p[3]-al*r*.12+o*r*.74
        G=smax(G,-oell(P,n,(al,x,o),(r*1.12,r*.80,r*.30)),.0010)
        return smin(G,oell(P,n-o*r*.05,(al,x,o),(r*1.05,r*.74,r*.275)),.0005)
    def main_arc(P,F):
        Z0=1.59; bx=lambda z:.735+.13*(Z0-z); by=-.131
        wr=np.array((.672,-.103,1.521)); M=None; D_=None
        for z,r in ((1.567,.0092),(1.5455,.0096),(1.5245,.0091),(1.5045,.0080)):
            pt=lambda th,R,dz:(bx(z)+R*math.cos(math.radians(th)),by+R*math.sin(math.radians(th)),z+dz)
            q=[pt(112,.0205+r*1.75,.004),pt(38,.0205+r*1.25,.001),pt(-30,.0205+r*1.00,-.002),pt(-92,.0205+r*.88,-.003)]
            c=cap(P,wr+np.array((.018,.002,(z-1.535)*.45)),q[0],.0125,r*1.18); M=c if M is None else smin(M,c,.012)
            g=doigt(P,q,(r*1.08,r*1.02,r*.97,r*.86),(-.05,-1,0)); D_=g if D_ is None else smin(D_,g,.0018)
        M=smin(M,ell(P,(.697,-.111,1.525),(.028,.0165,.029)),.014)
        M=smin(M,cap(P,(.688,-.114,1.534),(.707,-.153,1.561),.0175,.0125),.014)           # éminence thénar
        T=doigt(P,[(.690,-.120,1.542),(.707,-.1565,1.566),(.738,-.1640,1.5755),(.764,-.1520,1.5750)],(.0135,.0112,.0104,.0095),(.35,-1,.15))
        H=smin(smin(M,D_,.007),T,.006)
        return smin(F,H,.022)
    def main_corde(P,F):
        wr=np.array((-.207,-.098,1.590)); M=None; D_=None
        for z,zs,x,y,r in ((1.613,1.6070,-.126,-.133,.0090),(1.5915,1.5730,-.129,-.138,.0094),(1.5715,1.5566,-.125,-.135,.0089)):
            q=[(x,y,z),(-.083,-.1290,(z+zs)/2),(-.0445,-.1085,zs),(-.0625,-.0850,zs)]
            c=cap(P,wr+np.array((.020,-.002,(z-1.588)*.45)),q[0],.0125,r*1.14); M=c if M is None else smin(M,c,.012)
            M=smin(M,cap(P,wr+np.array((.018,-.012,(z-1.588)*.35)),(x-.006,y-r*.95,z),.0030,.0026),.006)   # tendons extenseurs
            g=doigt(P,q,(r*1.10,r*1.03,r*.95,r*.90),(1,-.2,0)); D_=g if D_ is None else smin(D_,g,.0018)
        q=[(-.117,-.128,1.5510),(-.082,-.124,1.5360),(-.077,-.100,1.5325),(-.097,-.090,1.5360)]; r=.0078
        M=smin(M,cap(P,wr+np.array((.020,0,-.014)),q[0],.0120,r*1.25),.012); D_=smin(D_,doigt(P,q,(r*1.1,r*1.03,r*.95,r*.9),(1,0,-.2)),.0018)
        M=smin(M,ell(P,(-.162,-.104,1.583),(.044,.017,.033)),.012)
        T=doigt(P,[(-.188,-.090,1.604),(-.147,-.092,1.610),(-.113,-.092,1.597),(-.088,-.096,1.588)],(.0140,.0115,.0104,.0092),(0,1,0))
        H=smin(smin(M,D_,.007),T,.007)
        return smin(F,H,.012)
    def field(P):
        F=base(P)
        B0=F; 
        for i in (0,1): F=smin(F,pec(P,i,B0),.005)
        for c,r in abd: F=smin(F,ell(P,c,r),.015)
        for s in (1,-1):                          # arc costal, obliques
            F=smin(F,cap(P,(s*.030,surf(s*.03,1.292)+.006,1.292),(s*.098,surf(s*.098,1.185)+.005,1.185),.009,.008),.022)
            F=smin(F,ell(P,(s*.112,-.006,1.080),(.040,.070,.085)),.018)
        for c,s in ser: F=smin(F,el(P,(c[0]-s*.02,c[1]-.008,c[2]-.010),(c[0]+s*.02,c[1]+.014,c[2]+.010),(.5,0,0),(.030,.0125,.0120)),.016)
        F=smin(F,cap(P,(0,.012,1.43),(.008,-.004,1.64),.057,.052),.035)     # cou, trapèzes
        for s in (1,-1):
            F=smin(F,cap(P,(s*.03,.028,1.555),(s*.165,.022,1.492),.030,.030),.035)
            F=smin(F,cap(P,(s*.016,-.050,1.452),(s*.052,.002,1.60),.010,.012),.014)
            F=smin(F,cap(P,(s*.055,-.044,1.436),(s*.165,-.024,1.462),.022,.026),.035)
            F=smin(F,cap(P,(s*.020,-.062,1.452),(s*.095,-.060,1.466),.0085,.0080),.022)   # clavicules
            F=smin(F,cap(P,(s*.095,-.060,1.466),(s*.178,-.018,1.497),.0080,.0085),.026)
        for s,a,b,h in ARMS:
            F=smin(F,cap(P,a,b,.047,.0265),.03)
            F=smin(F,cap(P,(s*.125,.040,1.36),V(a).lerp(V(b),.35),.034,.026),.03)          # grand dorsal → bras
            F=smin(F,el(P,a,b,(.10,.004,0),(.088,.053,.054)),.030)                         # deltoïde
            F=smin(F,el(P,a,b,(.60,.016,0),(.085,.031,.031)),.014)                         # biceps
            F=smin(F,el(P,a,b,(.55,-.016,0),(.105,.030,.035)),.018)                        # triceps
            F=avantbras(P,F,s,b,h)
        if P[0].max()>.55: F=main_arc(P,F)
        if P[0].min()<-.02 and P[0].max()>-.30: F=main_corde(P,F)
        yn=surf(0,1.103)                          # nombril, tétons
        F=smax(F,-ell(P,(0,yn-.004,1.103),(.0095,.0085,.0030)),.007)
        F=smin(F,cap(P,(-.008,yn+.0035,1.1095),(.008,yn+.0035,1.1095),.005,.005),.010)
        for s in (1,-1):
            t=np.linspace(-.2,0,1001); x,z=s*.106,1.336
            y=float(t[np.argmax(pec([np.full_like(t,x),t,np.full_like(t,z)],0 if s>0 else 1)<0)])
            F=smin(F,ell(P,(x,y+.0010,z),(.0115,.0016,.0100)),.006); F=smin(F,ell(P,(x,y-.0008,z),(.0030,.0028,.0030)),.003)
        X,Y,Z=P
        p=(X+.125)*.87+(Z-1.49)*.49
        B=smax(F-(.0062+.0018*np.clip((np.abs(p)-.0095)/.002,0,1)),np.abs(p)-.0150,.0025)
        B=smax(B,np.maximum(1.00-Z,np.abs(X)-.21),.002)
        q=Z-1.022-.03*X
        C=smax(F-(.0185+.002*np.clip((np.abs(q)-.0135)/.002,0,1)),np.abs(q)-.0205,.004)
        return F,B,C
    from concurrent.futures import ThreadPoolExecutor
    def grille(noms,lo,hi,vx,garde=(0,1,2)):
        globals()['VX']=vx; ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
        def part(xs):
            r=field([np.asarray(p) for p in np.meshgrid(xs,ax[1],ax[2],indexing='ij',sparse=True)])
            return [np.broadcast_to(r[k],(len(xs),len(ax[1]),len(ax[2]))).astype(np.float32) for k in garde]
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(part,np.array_split(ax[0],16)))
        for i,n in enumerate(noms): mesh_from(np.concatenate([r[i] for r in R]),lo,n,lambda p:p)
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('main','corde'): bpy.data.objects.remove(o)
    grille(('buste','baudrier_cuir','ceinture_cuir'),(-.262,-.19,.93),(.262,.16,1.66),.0017)
    grille(('bras_arc',),(.245,-.195,1.40),(.80,.075,1.62),.00115,(0,))
    grille(('bras_corde',),(-.52,-.175,1.46),(-.245,.125,1.70),.00115,(0,))
    grille(('main_corde',),(-.262,-.175,1.50),(-.028,-.055,1.66),.00080,(0,))
    for o in list(bpy.data.objects):          # hampe plus fine
        if o.name.split('.')[0]=='l' and len(o.data.vertices)==32:
            c=sum((v.co for v in o.data.vertices),V())/32
            if abs(c.y+.10)<.003 and abs(c.z-1.59)<.003 and .3<c.x<.6:
                for v in o.data.vertices: v.co.y=-.10+(v.co.y+.10)*.68; v.co.z=1.59+(v.co.z-1.59)*.68
    # arc décalé à côté de la flèche, corde tenue par les doigts, poignée de cuir
    arc=bpy.data.objects['arc'].data.splines[0].bezier_points
    for p in arc: p.co.y=-.131
    n=len(arc)//2; arc[n].radius=.0165; arc[n-1].radius=.0180; arc[n+1].radius=.0180
    for dz in (1,-1):
        cu=bpy.data.curves.new('corde','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0021; cu.materials.append(CLAY); sp=cu.splines.new('POLY'); sp.points.add(2)
        for p,c in zip(sp.points,((.555,-.131,1.59+dz*.67),(-.055,-.100,1.59+dz*(.029 if dz>0 else .048)),(-.055,-.100,1.59))): p.co=(*c,1)
        S.collection.objects.link(bpy.data.objects.new('corde',cu))
    VX=.0009; lo=np.array((.70,-.165,1.455)); hi=np.array((.79,-.095,1.60)); ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
    P=[np.asarray(p) for p in np.meshgrid(*ax,indexing='ij',sparse=True)]
    gx=P[0]-(.735+.13*(1.59-P[2])); gy=P[1]+.131; ph=np.arctan2(gy,gx)/(2*np.pi); sp=np.abs((P[2]/.0052+ph)-np.round(P[2]/.0052+ph))
    mesh_from(smax(np.sqrt(gx**2+gy**2)-.0205+.0022*sp**2*4,np.abs(P[2]-1.527)-.060,.004),lo,'poignee',lambda p:p)
    VX=.0011; q0,q1=np.array((-.20,.185,.98)),np.array((-.07,.195,1.47)); L=np.linalg.norm(q1-q0); d=(q1-q0)/L
    f=np.array((0,-1.,0)); f-=d*(f@d); f/=np.linalg.norm(f); m=np.cross(d,f)
    lo=np.minimum(q0,q1)-.085; hi=np.maximum(q0,q1)+.085; ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
    P=[np.asarray(p) for p in np.meshgrid(*ax,indexing='ij',sparse=True)]; R=[P[i]-q0[i] for i in range(3)]
    dot=lambda e:sum(R[i]*float(e[i]) for i in range(3))
    t,a,b=dot(d),dot(f),dot(m); rho=np.sqrt(a*a+b*b); ph=np.arctan2(b,a)/(2*np.pi); r=.046+.015*t/L
    tri=lambda v:np.abs(v-np.round(v))
    g=np.minimum(tri(ph*10+t/.075),tri(ph*10-t/.075))*.030            # losanges repoussés dans le cuir
    zone=np.clip(np.minimum(t-.085,.375-t)/.004,0,1)
    G=smax(rho-r+.0016*zone*np.clip(1-g/.0024,0,1),np.abs(t-L/2)-L/2,.016)
    for c,w,h in ((.030,.011,.0045),(.070,.006,.0030),(.390,.006,.0030),(L-.016,.014,.0055),(L-.062,.005,.0028)):
        G=smin(G,smax(rho-r-h,np.abs(t-c)-w/2,.003),.0015)
    s_=np.sqrt((rho-r-.001)**2+((tri(ph*28)/28)*2*np.pi*r)**2+(t-.050)**2)-.0034; G=smin(G,s_,.001)   # clous
    s_=np.sqrt((rho-r-.001)**2+((tri(ph*28)/28)*2*np.pi*r)**2+(t-L+.040)**2)-.0034; G=smin(G,s_,.001)
    G=smax(G,-smax(rho-r+.006,L-.12-t,.002),.002)
    for z0,tc in ((1.022,.070),(1.022,.110)):                        # attaches vers la ceinture
        e=q0+d*tc; G=smin(G,cap(P,(-.128,.075,z0),(e[0]+.012,e[1]-.045,e[2]),.0065,.0065),.003)
    mesh_from(G,lo,'carquois_cuir',lambda p:p)
    bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_bras.blend')
if '--rendu' not in sys.argv: build()
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
VUES={'arc':((.90,-1.10,1.64),(.590,-.09,1.510),76,(.735,-.16,1.55)),'corde':((-.10,-1.22,1.70),(-.232,-.08,1.553),86,(-.10,-.14,1.58))}
co=S.camera; cam=co.data; cam.dof.aperture_fstop=9
so=bpy.data.objects['soleil']; so.location=(-3.3,-2.0,3.9); look(so,(0,0,0)); so.data.angle=math.radians(5)
S.view_settings.exposure=.15; S.world.node_tree.nodes['Background'].inputs[1].default_value=.24
bpy.data.objects['baudrier_cuir'].hide_render=True   # libère la vue sur le sternum
prev='--preview' in sys.argv
S.cycles.samples=16 if prev else 64; S.cycles.adaptive_threshold=.04
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
for k,(p,t,l,f) in VUES.items():
    if '--rendu' in sys.argv and k not in sys.argv: continue
    co.location=p; cam.lens=l; look(co,t); cam.dof.focus_distance=(V(f)-co.location).length
    S.render.filepath=D+(f'preview_{k}.png' if prev else f'ulysse_main_{k}.png')
    bpy.ops.render.render(write_still=True)
