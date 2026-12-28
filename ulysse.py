import bpy, math, sys
from mathutils import Vector as V, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
AY,AZ=-0.10,1.59   # ligne de tir

def mat(name,col,rough=0.85):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    return m
CLAY=mat('argile',(0.50,0.34,0.25))
GROUND=mat('sol',(0.42,0.31,0.24),0.95)

def obj(name,verts,faces,m=CLAY,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    return o

def ball(c,r,sc=(1,1,1),n=20,rot=None):
    c=V(c); vs=[]; fs=[]; R=rot or Matrix.Identity(3); m=n//2
    for i in range(m+1):
        t=math.pi*i/m
        for j in range(n):
            p=2*math.pi*j/n
            v=V((r*sc[0]*math.sin(t)*math.cos(p), r*sc[1]*math.sin(t)*math.sin(p), r*sc[2]*math.cos(t)))
            vs.append(c+R@v)
    for i in range(m):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n
            fs.append((a,a+n,b+n,b))
    return obj('b',vs,fs,smooth=True)

def limb(a,b,r1,r2,n=16,caps=True):
    a,b=V(a),V(b); d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u)
    vs=[a+(u*math.cos(k*2*math.pi/n)+w*math.sin(k*2*math.pi/n))*r1 for k in range(n)]
    vs+=[b+(u*math.cos(k*2*math.pi/n)+w*math.sin(k*2*math.pi/n))*r2 for k in range(n)]
    fs=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    fs+=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    o=obj('l',vs,fs)
    if caps: return [o,ball(a,r1,n=n),ball(b,r2,n=n)]
    return [o]

def fuse(parts,name,voxel=0.007,smooth=3):
    flat=[]
    for p in parts: flat+= p if isinstance(p,list) else [p]
    bpy.ops.object.select_all(action='DESELECT')
    for o in flat: o.select_set(True)
    bpy.context.view_layer.objects.active=flat[0]
    bpy.ops.object.join(); o=flat[0]; o.name=name
    md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=voxel; md.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=0.6
    return o

def tube(pts,radii,name='c',res=4):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for p,co,r in zip(sp.bezier_points,pts,radii):
        p.co=co; p.radius=r; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); S.collection.objects.link(o); cu.materials.append(CLAY); return o

# ---------- Ulysse (profil au but, face à -Y) ----------
hipF,knF,anF=(0.10,0.0,0.95),(0.27,-0.02,0.53),(0.37,-0.02,0.10)
hipB,knB,anB=(-0.10,0.01,0.95),(-0.26,0.02,0.53),(-0.39,0.03,0.10)
shF,elF,haF=(0.20,0.0,1.47),(0.47,-0.055,1.515),(0.715,-0.09,1.555)
shB,elB,haB=(-0.20,0.01,1.49),(-0.44,0.055,1.62),(-0.10,-0.11,1.585)
body=[]
for h,k,a in ((hipF,knF,anF),(hipB,knB,anB)):
    body+=[limb(h,k,0.092,0.058),limb(k,a,0.056,0.034),ball(V(k).lerp(V(a),0.3),0.062,(1,1,1.5)),
           ball((a[0]+0.05,a[1]-0.04,0.045),0.052,(1.9,1.35,0.8))]
body+=[limb((0,0,0.98),(0,0,1.18),0.135,0.115), limb((0,0,1.18),(0,0,1.36),0.12,0.15),
       ball((0,0,1.38),0.155,(1.3,0.82,1.0)), ball((0.085,-0.085,1.40),0.075,(1.15,0.6,0.85)), ball((-0.085,-0.085,1.40),0.075,(1.15,0.6,0.85))]
for s,e,h in ((shF,elF,haF),(shB,elB,haB)):
    body+=[limb((0,0,1.45),s,0.085,0.075),ball(s,0.085),limb(s,e,0.066,0.045),ball(V(s).lerp(V(e),0.45),0.064,(1.25,1,1)),
           limb(e,h,0.049,0.029)]
body+=[limb((0.0,0,1.48),(0.01,-0.01,1.64),0.062,0.052)]
fuse(body,'corps')

# tête tournée vers la cible (+X)
H=V((0.015,-0.015,1.705))
head=[ball(H,0.092,(1.0,0.9,1.12)), ball(H+V((0.035,0,-0.048)),0.062,(1.05,0.95,0.9)),
      limb(H+V((0.082,0,0.022)),H+V((0.112,0,-0.022)),0.011,0.016),
      limb(H+V((0.076,-0.045,0.028)),H+V((0.09,0.0,0.034)),0.013,0.015), limb(H+V((0.076,0.045,0.028)),H+V((0.09,0,0.034)),0.013,0.015),
      ball(H+V((-0.005,-0.086,-0.008)),0.022,(0.8,0.45,1.15))]
fuse(head,'tete',0.004,2)
import random; random.seed(4)
hair=[ball(H+V((-0.02,0,0.035)),0.095,(1.0,0.95,0.95))]
beard=[ball(H+V((0.055,0,-0.082)),0.043,(0.95,1.05,1.1))]
for i in range(260):   # boucles
    t=random.random()*math.pi*0.62; p=random.random()*2*math.pi
    d=V((math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)))
    d=Matrix.Rotation(math.radians(-38),3,'Y')@d
    if d.x>0.62 and d.z<0.72: continue
    hair.append(ball(H+V((d.x*0.1,d.y*0.093,d.z*0.108)),random.uniform(0.016,0.027),n=10))
for i in range(90):
    y=random.uniform(-0.07,0.07); z=random.uniform(-0.135,-0.055)
    x=0.092-abs(y)*0.6-max(0,-0.085-z)*0.4
    beard.append(ball(H+V((x,y,z)),random.uniform(0.011,0.018),n=10))
beard.append(limb(H+V((0.098,-0.033,-0.047)),H+V((0.098,0.033,-0.047)),0.009,0.009))
fuse(hair,'cheveux',0.005,1); fuse(beard,'barbe',0.0045,1)

# mains
def hand(c,fingers):
    return fuse([ball(c,0.036,(1.0,0.85,1.15))]+fingers,'main',0.0035,2)
h=V(haF); hand(haF,[limb((0.742,-0.065,1.548-i*0.022),(0.775,-0.118,1.548-i*0.022),0.012,0.011) for i in range(3)]+[limb(haF,(0.765,AY,1.59),0.015,0.012)])
hand(haB,[limb((-0.095,-0.10,1.585+d),(-0.055,AY-0.018,1.59+d),0.012,0.009) for d in (-0.026,0.008,0.03)]+[limb(haB,(-0.075,-0.075,1.56),0.015,0.011)])

# tunique à plis, ceinture, baudrier
def skirt():
    n=96; vs=[]; fs=[]; rows=14
    for i in range(rows+1):
        f=i/rows; z=1.09-0.45*f
        rx=0.135+0.19*f**1.1; ry=0.115+0.085*f
        for k in range(n):
            a=2*math.pi*k/n; w=1+0.085*f*math.sin(a*17+math.sin(a*3))
            vs.append((rx*w*math.cos(a),ry*w*math.sin(a),z+0.018*f*math.sin(a*5)))
    for i in range(rows):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n; fs.append((a,b,b+n,a+n))
    o=obj('tunique',vs,fs,smooth=True); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=0.008
skirt()
def ring(z,rx,ry,r,name):
    pts=[(rx*math.cos(a*math.pi/8),ry*math.sin(a*math.pi/8),z) for a in range(17)]
    tube(pts,[r]*17,name)
ring(1.085,0.143,0.122,0.022,'ceinture'); ring(0.655,0.328,0.203,0.007,'ourlet')
tube([(-0.17,-0.075,1.50),(-0.08,-0.15,1.40),(0.04,-0.145,1.25),(0.135,-0.09,1.10)],[0.017]*4,'baudrier')
tube([(-0.17,0.08,1.50),(-0.05,0.15,1.38),(0.135,0.09,1.10)],[0.017]*3,'baudrier_dos')
# cnémides
for k,a in ((knF,anF),(knB,anB)):
    for f in (0.55,0.70,0.85):
        c=V(k).lerp(V(a),f); d=(V(a)-V(k)).normalized(); u=d.orthogonal().normalized(); w=d.cross(u)
        r=0.056+(0.034-0.056)*f+0.006
        tube([c+(u*math.cos(i*math.pi/4)+w*math.sin(i*math.pi/4))*r for i in range(9)],[0.007]*9,'laniere')
# carquois au dos
q0,q1=V((-0.19,0.13,0.99)),V((-0.06,0.15,1.47))
limb(q0,q1,0.05,0.065,caps=False)
for dx,dy in ((-0.025,0),(0.02,0.02),(0.015,-0.025),(-0.005,0.025)):
    d=(q1-q0).normalized(); s=q1+V((dx,dy,0)); e=s+d*0.17
    tube([s-d*0.1,e],[0.006,0.006],'fleche_c')
    for off in (V((0.014,0,0)),V((-0.014,0,0))): tube([e-d*0.07,e-d*0.045+off,e],[0.002,0.007,0.002],'penne')

# ---------- arc composite recourbé + corde + flèche ----------
pts=[];rad=[]
prof=[(0.555,0.67,0.007),(0.475,0.615,0.011),(0.485,0.50,0.015),(0.62,0.33,0.020),(0.755,0.14,0.022),(0.735,0.0,0.026)]
full=prof+[(x,-z,r) for x,z,r in reversed(prof[:-1])]
tube([(x,AY,AZ+z) for x,z,r in full],[r for *_,r in full],'arc')
nock=V((-0.055,AY,AZ))
for z in (0.67,-0.67):
    c=bpy.data.curves.new('corde','CURVE'); c.dimensions='3D'; c.bevel_depth=0.0028; c.materials.append(CLAY)
    sp=c.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co=(0.555,AY,AZ+z,1); sp.points[1].co=(*nock,1)
    S.collection.objects.link(bpy.data.objects.new('corde',c))
limb(nock,(0.87,AY,AZ),0.0065,0.0065,caps=False)
limb((0.87,AY,AZ),(0.955,AY,AZ),0.018,0.0005,n=6,caps=False)
for ang in (90,210,330):
    a=math.radians(ang); o=V((0,math.cos(a),math.sin(a)))
    b=V((nock.x+0.02,AY,AZ))
    fin=obj('penne',[b,b+V((0.025,0,0))+o*0.03,b+V((0.095,0,0))+o*0.026,b+V((0.13,0,0))],[(0,1,2,3)])
    fin.modifiers.new('e','SOLIDIFY').thickness=0.003

# ---------- 12 haches alignées ----------
def plate(name,poly,x,t):
    n=len(poly)
    vs=[(x-t/2,y,z) for y,z in poly]+[(x+t/2,y,z) for y,z in poly]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    o=obj(name,vs,fs); b=o.modifiers.new('bev','BEVEL'); b.width=0.006; b.segments=2
    return o
for i in range(12):
    x=1.55+i*0.46
    limb((x,AY,0.0),(x,AY,AZ-0.085),0.026,0.022,caps=False)
    limb((x,AY,AZ-0.135),(x,AY,AZ-0.075),0.038,0.034,caps=False)
    # œil de la hache : anneau dont le centre est sur la ligne de tir
    tube([(x,AY+0.064*math.cos(k*math.pi/8),AZ+0.064*math.sin(k*math.pi/8)) for k in range(17)],[0.017]*17,'oeil')
    for s in (1,-1):
        poly=[(0.068,0.032),(0.115,0.050),(0.185,0.170),(0.240,0.095),(0.258,0.0),(0.240,-0.095),(0.185,-0.170),(0.115,-0.050),(0.068,-0.032)]
        plate('lame',[(AY+s*y,AZ+z) for y,z in poly],x,0.04)
    for k in range(9):   # terre tassée au pied
        a=k*0.7+i
        ball((x+0.07*math.cos(a),AY+0.07*math.sin(a),0.005),random.uniform(0.035,0.06),(1,1,0.55),n=10)

# ---------- décor ----------
obj('sol',[(-30,-30,0),(40,-30,0),(40,30,0),(-30,30,0)],[(0,1,2,3)],GROUND)
for x in (-1.4,1.3,4.0,6.7,9.4):
    y=3.6
    limb((x,y,0.16),(x,y,3.6),0.23,0.30,n=40,caps=False)
    limb((x,y,0),(x,y,0.16),0.36,0.36,n=40,caps=False)

def look(o,t): o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('soleil','SUN'); sun.energy=5.0; sun.angle=math.radians(1.2); sun.color=(1,0.93,0.84)
so=bpy.data.objects.new('soleil',sun); S.collection.objects.link(so); so.location=(-4.0,-2.6,4.2); look(so,(1,0,0.8))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.55,0.62,0.75,1); bg.inputs[1].default_value=0.28
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); S.collection.objects.link(co); S.camera=co
co.location=(-3.5,-5.3,2.15); cam.lens=48; look(co,(1.95,0,1.05))
cam.dof.use_dof=True; cam.dof.focus_distance=(V((0.1,-0.1,1.6))-co.location).length; cam.dof.aperture_fstop=4.0
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.use_denoising=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
prev='--preview' in sys.argv
S.cycles.samples=24 if prev else 192
S.render.resolution_x,S.render.resolution_y=(960,540) if prev else (1920,1080)
S.render.filepath='/home/user/scene-blender-d-ulysse-aux-haches/'+('preview.png' if prev else 'ulysse_clay.png')
if not prev: bpy.ops.wm.save_as_mainfile(filepath='/home/user/scene-blender-d-ulysse-aux-haches/ulysse.blend')
bpy.ops.render.render(write_still=True)
