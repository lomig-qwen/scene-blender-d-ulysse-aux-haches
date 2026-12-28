"""blender -b ulysse_pieds.blend -P cuisses.py -- [--preview|--rendu]   (--rendu : repart de ulysse_cuisses_v2.blend)"""
import bpy,sys,math
from mathutils import Vector as V
S=bpy.context.scene; D='/home/user/scene-blender-d-ulysse-aux-haches/'; CLAY=bpy.data.materials['argile']
def obj(name,verts,faces,m=CLAY,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return o
def build():
    src=open(D+'pieds_modele.py').read(); g=globals(); exec(src[:src.index('def sole2d')].replace('VX=0.0012','VX=0.0015'),g)
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('tunique','ourlet'): bpy.data.objects.remove(o)
    import bmesh
    def cut(o,test):
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if test(v.co)],context='VERTS'); bm.to_mesh(o.data); bm.free()
    cut(bpy.data.objects['corps'],lambda c:c.z<.80)              # anciennes cuisses cylindriques
    for n_ in ('pied_avant_peau','pied_arriere_peau'): cut(bpy.data.objects[n_],lambda c:c.z>.40)
    def leg(a):
        name,hip,knee,ank,ang,s=a          # s : signe du côté interne
        H,K,A=(np.array(p,float) for p in (hip,knee,ank)); f0=np.array((math.cos(ang),math.sin(ang),0))
        def frame(p,q):
            d=(q-p)/np.linalg.norm(q-p); f=f0-d*(f0@d); f/=np.linalg.norm(f); m=np.cross(d,f)
            if m[0]*s<0: m=-m
            return lambda t,x,y:p+(q-p)*t+f*x+m*y
        T=frame(H,K); B=frame(K,A)
        lo=np.minimum(H,K)-0.15; hi=np.maximum(H,K)+0.15; lo[2]=0.36; hi[2]=1.0
        ax=[np.arange(lo[i],hi[i],VX,dtype=np.float32) for i in range(3)]
        P=[np.asarray(p) for p in np.meshgrid(*ax,indexing='ij',sparse=True)]
        def el(fr,p,q,c,r):      # ellipsoide orienté ; c=(le long, avant, interne) en mètres
            L=np.linalg.norm(q-p); o=fr(c[0]/L,c[1],c[2]); O=fr(0,0,0)
            ax_=((q-p)/L,fr(0,1,0)-O,fr(0,0,1)-O); R=[P[i]-o[i] for i in range(3)]
            return ell([sum(R[i]*float(e[i]) for i in range(3)) for e in ax_],(0,0,0),r)
        th=lambda c,r:el(T,H,K,c,r); sh=lambda c,r:el(B,K,A,c,r); Lt=np.linalg.norm(K-H)
        F=cap(P,T(0,0,0),T(.5,0,0),.076,.060)
        F=smin(F,cap(P,T(.5,0,0),T(.86,0,0),.060,.040),.02); F=smin(F,cap(P,T(.86,0,0),T(1,0,0),.040,.039),.02)
        F=smin(F,th((.12,-.004,.028),(.19,.052,.042)),.035)     # adducteurs
        F=smin(F,th((.22,-.026,0),(.20,.040,.044)),.035)        # ischio-jambiers
        F=smin(F,th((.23,.010,-.028),(.18,.048,.037)),.013)     # vaste externe
        F=smin(F,th((.20,.028,-.002),(.19,.044,.032)),.012)     # droit fémoral
        F=smin(F,th((.340,.018,.026),(.072,.031,.024)),.011)    # vaste interne
        F=smin(F,cap(P,T(.74,.034,0),T(.97,.034,0),.010,.009),.018)
        for y in (.020,-.020): F=smin(F,th((Lt-.004,.006,y),(.038,.030,.025)),.022)
        F=smin(F,th((Lt,.034,0),(.025,.013,.020)),.009)         # rotule
        F=smin(F,cap(P,B(.05,.038,0),B(.17,.034,0),.009,.010),.020)
        F=smin(F,cap(P,B(0,0,0),B(.55,.002,0),.039,.033),.025)
        for y in (.018,-.019): F=smin(F,sh((.13,-.020,y),(.12,.032,.027)),.03)
        F=smin(F,cap(P,B(.16,.024,.006),B(.6,.020,.006),.012,.012),.022)
        return F,lo,name,lambda p:p
    from concurrent.futures import ThreadPoolExecutor
    L=[('cuisse_avant',(.10,0,.95),(.27,-.02,.53),(.37,-.02,.10),math.radians(-60),-1),('cuisse_arriere',(-.10,.01,.95),(-.26,.02,.53),(-.39,.03,.10),math.radians(-98),1)]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(leg,L): mesh_from(*r)
    # tunique : plis profonds, liseré méandre en relief
    n,rows=2400,420; a=np.linspace(0,2*np.pi,n,endpoint=False)[None,:]; v=np.linspace(0,1,rows)[:,None]
    rng=np.random.default_rng(3); c=np.sort((np.arange(23)+rng.uniform(-.3,.3,23))*2*np.pi/23); fold=np.zeros((rows,n))
    for ci in c:
        w=rng.uniform(.055,.10); drift=rng.normal(0,.10); st=rng.uniform(0,.35)
        dd=(a-ci-drift*v+np.pi)%(2*np.pi)-np.pi
        fold+=rng.uniform(.6,1.15)*np.clip((v-st)/(1-st)+.12,0,1)**.8*np.exp(-np.abs(dd/w)**1.7)
    e=v**.75; rx=.137+.128*e; ry=.118+.030*e; amp=.004+.024*v
    r=1.0; off=amp*(fold-.35)
    key=np.array([[int(ch) for ch in l] for l in ('11111110','10000010','10111010','10100010','10111110','10000000','10000000')])
    hem=(1-v)*.345        # hauteur au-dessus de l'ourlet (m)
    cell=.0032; bx=rx*np.cos(a)+off*np.cos(a); by=ry*np.sin(a)+off*np.sin(a); bx,by=bx[-40],by[-40]
    sl=np.cumsum(np.hypot(bx-np.roll(bx,1),by-np.roll(by,1))); nk=round(sl[-1]/(cell*8)); u=((sl/sl[-1]*nk*8*.99999).astype(int)%8)[None,:]; row=np.floor((hem-.013)/cell).astype(int)
    rr,uu=np.broadcast_arrays(row,u); k=np.where((rr>=0)&(rr<7),key[6-np.clip(rr,0,6),uu],0)
    k=np.maximum(k,((np.abs(hem-.0065)<.0022)|(np.abs(hem-.0400)<.0018))*1.0)
    for _ in range(2): k=(k+np.roll(k,1,1)+np.roll(k,-1,1)+np.roll(k,1,0)+np.roll(k,-1,0))/5
    off=off+.0016*k
    nx,ny=np.cos(a)/rx,np.sin(a)/ry; ln=np.sqrt(nx**2+ny**2)
    X=rx*np.cos(a)+off*nx/ln; Y=ry*np.sin(a)+off*ny/ln
    Z=1.09-.345*v+v**2*(.010*np.sin(a*2+.6)+.006*np.sin(a*5)+.010*(fold-.4))+0*a
    idx=np.arange(n*rows).reshape(rows,n); nxt=np.roll(idx,-1,1)
    fc=np.stack((idx[:-1],idx[1:],nxt[1:],nxt[:-1]),-1).reshape(-1,4)
    t=obj('tunique_fine',np.stack((X,Y,Z),-1).reshape(-1,3).tolist(),fc.tolist(),smooth=True)
    m=t.modifiers.new('e','SOLIDIFY'); m.thickness=.0045; m.offset=-1
    bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_cuisses_v2.blend')
if '--rendu' not in sys.argv: build()
for o in list(bpy.data.objects):      # colonnes hors champ entre les jambes
    if o.type=='MESH' and len(o.data.vertices)==80 and max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices)>.4: o.hide_render=True
co=S.camera; cam=co.data; co.location=(0.80,-1.95,0.86); cam.lens=86
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
look(co,(0.01,0,0.692)); cam.dof.focus_distance=(V((.20,-.09,.65))-co.location).length; cam.dof.aperture_fstop=8
so=bpy.data.objects['soleil']; so.location=(-4.7,-2.5,2.7); look(so,(0,0,0))
so.data.angle=math.radians(3); S.world.node_tree.nodes['Background'].inputs[0].default_value=(.60,.54,.50,1); S.world.node_tree.nodes['Background'].inputs[1].default_value=.32
prev='--preview' in sys.argv
S.cycles.samples=16 if prev else 64; S.cycles.adaptive_threshold=.04
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
S.render.filepath=D+('preview.png' if prev else 'ulysse_cuisses_v2.png')
bpy.ops.render.render(write_still=True)
if not prev: bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_cuisses_v2.blend')
