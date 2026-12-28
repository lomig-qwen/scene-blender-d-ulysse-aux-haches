"""blender -b ulysse_pieds.blend -P cuisses.py -- [--preview|--rendu]   (--rendu : repart de ulysse_cuisses.blend)"""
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
        F=cap(P,T(0,0,0),T(1,0,0),0.0935,0.0590)
        def add(F,fr,p,q,r0,r1,k): return smin(F,cap(P,fr(*p),fr(*q),r0,r1),k)
        F=add(F,T,(.10,.030,.030),(.62,.008,.030),.060,.040,.014)      # adducteurs
        F=add(F,T,(.20,-.040,0),(.86,-.032,0),.054,.034,.014)         # ischio-jambiers
        F=add(F,T,(.15,.032,-.048),(.80,.030,-.040),.055,.030,.007)   # vaste externe
        F=add(F,T,(.15,.056,.004),(.76,.052,.001),.048,.022,.007)        # droit fémoral
        F=add(F,T,(.62,.034,.040),(.86,.032,.037),.032,.030,.007)     # vaste interne (goutte)
        F=add(F,T,(.72,.050,0),(.96,.052,0),.013,.013,.016)           # tendon
        for y in (.030,-.030): F=smin(F,ell(P,T(1.0,.016,y),(.036,.033,.040)),.020)
        F=smin(F,ell(P,T(1.0,.058,0),(.021,.021,.027)),.010)          # rotule
        F=add(F,B,(.05,.050,0),(.20,.046,0),.012,.012,.012)           # tendon rotulien
        for y in (.018,-.018): F=smin(F,ell(P,B(.09,.046,y),(.013,.012,.014)),.014)
        F=add(F,B,(0,0,0),(.55,.002,0),.0535,.0395,.022)
        F=add(F,B,(.18,-.024,.018),(.50,-.022,.018),.0375,.0275,.03); F=add(F,B,(.16,-.022,-.020),(.42,-.022,-.018),.0355,.0255,.03)
        F=add(F,B,(.12,.034,.006),(.6,.026,.006),.013,.012,.018)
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
    e=v**.75; rx=.137+.158*e; ry=.118+.052*e; amp=.004+.030*v
    r=1.0; off=amp*(fold-.35)
    key=np.array([[int(ch) for ch in l] for l in ('11111110','10000010','10111010','10100010','10111110','10000000','10000000')])
    hem=(1-v)*.345        # hauteur au-dessus de l'ourlet (m)
    cell=.0032; u=(a/(2*np.pi)*112*8).astype(int)%8; row=np.floor((hem-.013)/cell).astype(int)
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
    bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_cuisses.blend')
if '--rendu' not in sys.argv: build()
for o in list(bpy.data.objects):      # colonnes hors champ entre les jambes
    if o.type=='MESH' and len(o.data.vertices)==80 and max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices)>.4: o.hide_render=True
co=S.camera; cam=co.data; co.location=(0.80,-1.95,0.86); cam.lens=90
def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
look(co,(0.01,0,0.675)); cam.dof.focus_distance=(V((.20,-.09,.65))-co.location).length; cam.dof.aperture_fstop=8
so=bpy.data.objects['soleil']; so.location=(-4.6,-2.4,2.5); look(so,(0,0,0))
prev='--preview' in sys.argv
S.cycles.samples=16 if prev else 64; S.cycles.adaptive_threshold=.04
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
S.render.filepath=D+('preview.png' if prev else 'ulysse_cuisses.png')
bpy.ops.render.render(write_still=True)
if not prev: bpy.ops.wm.save_as_mainfile(filepath=D+'ulysse_cuisses.blend')
