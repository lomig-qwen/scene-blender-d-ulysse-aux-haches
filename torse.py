"""blender -b ulysse_cuisses_v2.blend -P torse.py -- [--preview]   |   -b ulysse_torse.blend -P torse.py -- --rendu"""
import bpy,sys,math
from mathutils import Vector as V
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; CLAY=bpy.data.materials['argile']
def obj(name,verts,faces,m=CLAY,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return o
def build():
    src=open(D+'pieds_modele.py').read(); exec(src[:src.index('def sole2d')].replace('VX=0.0012','VX=0.0017'),globals())
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('corps','baudrier','baudrier_dos','ceinture'): bpy.data.objects.remove(o)
    for v in bpy.data.objects['tunique_fine'].data.vertices: v.co.z=.745+(v.co.z-.745)*(.285/.345)
    def el(P,p,q,c,r,front=(0,-1,0)):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); d=(q-p)/L; f=np.array(front,float); f-=d*(f@d); f/=np.linalg.norm(f); m=np.cross(d,f)
        o=p+d*c[0]*L+f*c[1]+m*c[2]; R=[P[i]-o[i] for i in range(3)]
        return ell([sum(R[i]*float(e[i]) for i in range(3)) for e in (d,f,m)],(0,0,0),r)
    def base(P):
        F=ell(P,(0,.012,1.30),(.147,.106,.205))
        F=smin(F,ell(P,(0,.016,1.405),(.168,.090,.085)),.05)
        F=smin(F,ell(P,(0,.010,1.10),(.127,.088,.17)),.06)
        F=smin(F,ell(P,(0,.006,.97),(.148,.106,.115)),.05)
        for s in (1,-1): F=smin(F,ell(P,(s*.118,.035,1.315),(.045,.055,.125)),.04)
        return F
    ys=np.linspace(-.2,.05,2501)
    def surf(x,z):
        F=base([np.full_like(ys,x),ys,np.full_like(ys,z)]); return float(ys[np.argmax(F<0)])
    ARMS=[(1,(.195,0,1.468),(.47,-.055,1.515),(.715,-.09,1.555)),(-1,(-.195,.012,1.485),(-.44,.055,1.62),(-.10,-.11,1.585))]
    pecs=[((s*.074,surf(s*.074,1.385)+.0190,1.382)) for s in (1,-1)]
    abd=[]                                        # grand droit : 3 étages + partie basse
    for s in (1,-1):
        for z,rz,x in ((1.258,.030,.033),(1.200,.031,.034),(1.143,.030,.033),(1.055,.066,.031)):
            abd.append(((s*x,surf(s*x,z)+.0125,z),(.0335,.019,rz)))
    ser=[((s*x,surf(s*x,z)+.0085,z),s) for s in (1,-1) for x,z in ((.127,1.292),(.124,1.258),(.119,1.224),(.113,1.192))]
    def field(P):
        F=base(P)
        for (x,y,z),s in zip(pecs,(1,-1)):
            G=smin(ell(P,(x,y,z),(.080,.039,.054)),cap(P,(s*.105,y+.004,1.398),(s*.205,-.026,1.452),.037,.034),.03)
            G=smin(G,cap(P,(s*.060,-.034,1.428),(s*.185,-.018,1.468),.034,.036),.03)
            F=smin(F,G,.009)
        for c,r in abd: F=smin(F,ell(P,c,r),.010)
        for s in (1,-1):                          # arc costal, obliques
            F=smin(F,cap(P,(s*.030,surf(s*.03,1.292)+.006,1.292),(s*.098,surf(s*.098,1.185)+.005,1.185),.009,.008),.022)
            F=smin(F,ell(P,(s*.098,-.006,1.085),(.036,.066,.080)),.022)
        for c,s in ser: F=smin(F,el(P,(c[0]-s*.02,c[1]-.008,c[2]-.010),(c[0]+s*.02,c[1]+.014,c[2]+.010),(.5,0,0),(.027,.0125,.0125)),.012)
        F=smin(F,cap(P,(0,.012,1.43),(.008,-.004,1.64),.057,.052),.035)     # cou, trapèzes
        for s in (1,-1):
            F=smin(F,cap(P,(s*.03,.028,1.555),(s*.165,.022,1.492),.030,.030),.035)
            F=smin(F,cap(P,(s*.016,-.050,1.452),(s*.052,.002,1.60),.010,.012),.014)
            F=smin(F,cap(P,(s*.020,-.062,1.452),(s*.095,-.060,1.466),.0085,.0080),.022)   # clavicules
            F=smin(F,cap(P,(s*.095,-.060,1.466),(s*.178,-.018,1.497),.0080,.0085),.026)
        for s,a,b,h in ARMS:
            F=smin(F,cap(P,a,b,.047,.036),.03)
            F=smin(F,cap(P,(s*.125,.040,1.36),V(a).lerp(V(b),.35),.034,.026),.03)          # grand dorsal → bras
            F=smin(F,el(P,a,b,(.10,.004,0),(.088,.055,.056)),.016)                         # deltoïde
            F=smin(F,el(P,a,b,(.60,.016,0),(.085,.031,.031)),.014)                         # biceps
            F=smin(F,el(P,a,b,(.55,-.016,0),(.105,.030,.035)),.018)                        # triceps
            F=smin(F,cap(P,b,h,.036,.026),.012); F=smin(F,el(P,b,h,(.28,.004,0),(.085,.040,.040)),.02)
        yn=surf(0,1.103)                          # nombril, tétons
        F=smax(F,-ell(P,(0,yn-.004,1.103),(.0052,.009,.0085)),.010)
        for s in (1,-1):
            t=np.linspace(-.2,0,1001); x,z=s*.098,1.366; g=np.minimum(ell([np.full_like(t,x),t,np.full_like(t,z)],pecs[0 if s>0 else 1],(.080,.039,.054)),1)
            y=float(t[np.argmax(g<0)]); F=smin(F,ell(P,(x,y,z),(.0085,.0022,.0085)),.003); F=smin(F,ell(P,(x,y-.001,z),(.0032,.0036,.0032)),.002)
        X,Y,Z=P
        p=(X+.125)*.87+(Z-1.49)*.49
        B=smax(F-(.0062+.0018*np.clip((np.abs(p)-.0095)/.002,0,1)),np.abs(p)-.0150,.0025)
        B=smax(B,np.maximum(1.00-Z,np.abs(X)-.21),.002)
        q=Z-1.022-.03*X
        C=smax(F-(.0185+.002*np.clip((np.abs(q)-.0135)/.002,0,1)),np.abs(q)-.0205,.004)
        return F,B,C
    lo=np.array((-.53,-.19,.93)); hi=np.array((.76,.16,1.70))
    ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
    from concurrent.futures import ThreadPoolExecutor
    def part(xs):
        r=field([np.asarray(p) for p in np.meshgrid(xs,ax[1],ax[2],indexing='ij',sparse=True)])
        return [np.broadcast_to(a,(len(xs),len(ax[1]),len(ax[2]))).astype(np.float32) for a in r]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(part,np.array_split(ax[0],16)))
    for i,n in enumerate(('buste','baudrier_cuir','ceinture_cuir')): mesh_from(np.concatenate([r[i] for r in R]),lo,n,lambda p:p)
    bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_torse.blend')
if '--rendu' not in sys.argv: build()
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
co=S.camera; cam=co.data; co.location=(.50,-2.05,1.36); cam.lens=80; look(co,(.0,0,1.262))
cam.dof.focus_distance=(V((.03,-.11,1.30))-co.location).length; cam.dof.aperture_fstop=8
so=bpy.data.objects['soleil']; so.location=(-3.9,-1.75,3.3); look(so,(0,0,0)); so.data.angle=math.radians(2.5)
S.view_settings.exposure=.15; S.world.node_tree.nodes['Background'].inputs[1].default_value=.24
prev='--preview' in sys.argv
S.cycles.samples=16 if prev else 64; S.cycles.adaptive_threshold=.04
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
S.render.filepath=D+('preview.png' if prev else 'ulysse_torse.png')
bpy.ops.render.render(write_still=True)
if not prev: bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_torse.blend')
