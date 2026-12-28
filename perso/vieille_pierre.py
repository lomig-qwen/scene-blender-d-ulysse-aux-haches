"""Blocs de pierre uses : aretes cassees, faces eclatees, gros eclats. A executer apres outils.py"""
_G3=np.random.default_rng(3).random((64,64,64)).astype(np.float32)
def b3(P,f):
    """bruit lisse 3D 0..1"""
    q=P*f; i=np.floor(q).astype(np.int32); u=(q-i).astype(np.float32); u=u*u*(3-2*u); i&=63; j=(i+1)&63; x0,y0,z0=i.T; x1,y1,z1=j.T; a,b,c=u.T; G=_G3
    return ((G[x0,y0,z0]*(1-a)+G[x1,y0,z0]*a)*(1-b)+(G[x0,y1,z0]*(1-a)+G[x1,y1,z0]*a)*b)*(1-c)+((G[x0,y0,z1]*(1-a)+G[x1,y0,z1]*a)*(1-b)+(G[x0,y1,z1]*(1-a)+G[x1,y1,z1]*a)*b)*c
def maille(nom,P,F,mat,lisse=True):
    """maillage de quads rapide"""
    me=bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),lisse)); me.update(calc_edges=True); me.validate(); me.materials.append(bpy.data.materials[mat]); o=bpy.data.objects.new(nom,me); S.collection.objects.link(o); return o
_TP={}
def _gabarit(n,dos):
    if (n,dos) in _TP: return _TP[(n,dos)]
    Q=[]
    for ax in range(3):
        u,v=[k for k in range(3) if k!=ax]
        for s in(0,1):
            if dos==(ax,s): continue
            I,J=np.meshgrid(np.arange(n[u]),np.arange(n[v]),indexing='ij'); q=np.zeros((n[u],n[v],3),int); q[...,u]=I; q[...,v]=J; q[...,ax]=s*(n[ax]-1); k=(q@np.array((1,1000,1000000))); f=np.stack((k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]),-1).reshape(-1,4); Q.append(f if (s==1)==(ax!=1) else f[:,::-1])
    K,inv=np.unique(np.concatenate(Q),return_inverse=True); _TP[(n,dos)]=(np.stack((K%1000,K//1000%1000,K//1000000),-1),inv.reshape(-1,4)); return _TP[(n,dos)]
class Vieux:
    def __init__(s,graine=1): s.P,s.H,s.O,s.C,s.A,s.F,s.M,s.X,s.n=[],[],[],[],[],[],[],[],0; s.g=np.random.default_rng(graine)
    def bloc(s,a,b,pas=.024,M=None,dos=None,force=1.):
        a,b=np.minimum(a,b).astype(float),np.maximum(a,b).astype(float); h=(b-a)/2; T_=[]
        for k in range(3):
            e=[x for x in(.006,.016,.032) if x<h[k]*.5]; m=max(2,int(round((2*h[k]-2*(e[-1] if e else 0))/pas))+1); c=np.linspace(-h[k]+(e[-1] if e else 0),h[k]-(e[-1] if e else 0),m); T_.append(np.r_[-h[k],[-h[k]+x for x in e[:-1]],c,[h[k]-x for x in e[:-1][::-1]],h[k]] if e else c)
        I,F=_gabarit(tuple(len(t) for t in T_),dos); P=np.stack([T_[k][I[:,k]] for k in range(3)],-1); n=len(P); s.P.append(P); s.H.append(np.broadcast_to(h,(n,3))); s.O.append(np.broadcast_to(s.g.uniform(0,60,3),(n,3))); s.C.append(np.broadcast_to((a+b)/2,(n,3))); s.A.append(np.full(n,force*s.g.choice((.55,.8,1.,1.35),p=(.2,.3,.3,.2)))); s.F.append(F+s.n); w=np.ones(3); w[:]=(.28,.28,.28) if dos else 1
        if dos: w[dos[0]]=1
        s.X.append(np.broadcast_to(w,(n,3))); s.M.append((s.n,s.n+n,M)); s.n+=n
    def fin(s,nom,mat):
        P,H,O,C=[np.concatenate(x) for x in(s.P,s.H,s.O,s.C)]; A=np.concatenate(s.A); W=np.concatenate(s.X); q=P+O
        ec=np.clip((b3(q,3.1)-.60)/.22,0,1); r=.005+.013*b3(q,1.7)**2*A+.075*A*ec*b3(q+7,1.1)+.012*A*b3(q+3,9.)**2; r=np.minimum(r,H.min(1)*.62)[:,None]; Q=np.clip(P,-(H-r),H-r); v=P-Q; N=v/(np.linalg.norm(v,axis=1)[:,None]+1e-9); X=Q+r*N
        fa=np.floor(b3(q+11,2.6)*5+b3(q,8.)*1.2)/5       # facettes d'eclatement
        d=A*(.022*(1-b3(q+20,1.5))+.022*(1-abs(2*b3(q+30,4.5)-1))+.020*fa+.014*b3(q+40,11.)+.008*b3(q+50,22.)-.020+.050*np.clip((b3(q+13,2.3)-.74)/.12,0,1)); m=np.minimum(1,H.min(1)/.08); X=X-N*W*(d*m)[:,None]+N*(1-W)*.007+C        # joints serres : les cotes des blocs se touchent
        for a,b,M in s.M:
            if M is not None: X[a:b]=M(X[a:b])
        print('PIERRE',nom,len(X)); return maille(nom,X,np.concatenate(s.F),mat)
def user(o,mat,voxel=0,sub=0,amp=1.,eclat=.030,bois=False,it=6,plus=None):
    """use un objet deja modele : aretes rabotees et ebrechees, creux, coups"""
    if voxel: md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=voxel
    if sub: md=o.modifiers.new('s','SUBSURF'); md.subdivision_type='SIMPLE'; md.levels=md.render_levels=sub
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; P=lire(o); N=normales(o); E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); a,b=E.reshape(-1,2).T; n=len(P); dg=np.maximum(np.bincount(a,minlength=n)+np.bincount(b,minlength=n),1); lg=np.linalg.norm(P[a]-P[b],axis=1).mean(); Q=P.copy()
    for _ in range(it): Q=Q*.4+.6*np.stack([(np.bincount(a,Q[b,k],n)+np.bincount(b,Q[a,k],n))/dg for k in range(3)],-1)
    ar=np.clip(((P-Q)*N).sum(1)/(.35*lg),0,1); q=P+31.; ec=np.clip((b3(q,4.3)-.55)/.2,0,1); d=amp*(.006*(1-b3(q+3,2.))+.006*(1-abs(2*b3(q+5,6.)-1))+.004*b3(q+8,17.)+.020*np.clip((b3(q+12,3.1)-.68)/.12,0,1))+ar*ec*eclat*(.4+b3(q+2,13.))
    if bois: g=b3(q*np.array((1,16.,.9)),1.7); d=d+.013*g+.007*b3(q*np.array((1,40.,2.)),1.3)+.032*np.clip((b3(q*np.array((.3,9.,.5))+9,1.3)-.68)/.07,0,1)+.05*np.clip((.75-P[:,2])/.45,0,1)*np.clip((b3(q*np.array((1,3.,1))+4,3.)-.55)/.2,0,1)
    P=P+(Q-P)*(ar*(.55+.45*ec))[:,None]-N*d[:,None]
    if plus: P=plus(P,N)
    ecrire(o,P); me.materials.clear(); me.materials.append(bpy.data.materials[mat]); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.update(); print('USE',o.name,n); return o
def pierre(nom,val=1.,sat=1.,k=1.):
    """argile patinee : grain, coups d'outil, trous, fissures"""
    m=bpy.data.materials.get(nom)
    if m: bpy.data.materials.remove(m)
    m=bpy.data.materials['argile'].copy(); m.name=nom; nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); pos=N.new('ShaderNodeNewGeometry').outputs['Position']
    def noise(f,det=6,ro=.62,vec=pos): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=f; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; L.new(vec,n.inputs['Vector']); return n.outputs[0]
    def ma(op,x,y=None,z=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((x,y,z)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def pente(x,a,c): n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L.new(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=c; return n.outputs[0]
    def voro(f,feat='F1',vec=pos): n=N.new('ShaderNodeTexVoronoi'); n.feature=feat; n.inputs['Scale'].default_value=f; L.new(vec,n.inputs['Vector']); return n.outputs['Distance']
    mp=N.new('ShaderNodeMapping'); L.new(pos,mp.inputs[0]); mp.inputs['Rotation'].default_value=(.5,.6,.4); mp.inputs['Scale'].default_value=(1,1,4.5); outil=noise(9,4,.6,mp.outputs[0])
    nv=N.new('ShaderNodeTexNoise'); nv.inputs['Scale'].default_value=2.2; nv.inputs['Detail'].default_value=5; L.new(pos,nv.inputs['Vector']); mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY_ADD'; L.new(nv.outputs[1],mx.inputs[0]); mx.inputs[1].default_value=(.5,.5,.5); L.new(pos,mx.inputs[2])
    fis=ma('MULTIPLY',ma('SUBTRACT',1,pente(voro(.75,'DISTANCE_TO_EDGE',mx.outputs[0]),0,.011)),pente(noise(.9,2),.50,.60))
    trou=ma('MULTIPLY',ma('SUBTRACT',1,pente(voro(4.2),.055,.095)),pente(noise(1.3,2),.52,.60)); petit=ma('MULTIPLY',ma('SUBTRACT',1,pente(voro(19),.10,.30)),pente(noise(3.,3),.46,.62))
    ht=ma('MULTIPLY',noise(7,9,.66),.030)
    for x,g in((outil,.020),(noise(48,5,.7),.009),(trou,-.040),(petit,-.010),(fis,-.018)): ht=ma('ADD',ht,ma('MULTIPLY',x,g*1.))
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=min(1,1.*k); bu.inputs['Distance'].default_value=1.; L.new(ht,bu.inputs['Height'])
    old=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    if old: L.new(old,bu.inputs['Normal'])
    L.new(bu.outputs[0],b.inputs['Normal'])
    # patine : coulures et creux plus sombres, meme teinte d'argile
    mc=N.new('ShaderNodeMapping'); L.new(pos,mc.inputs[0]); mc.inputs['Scale'].default_value=(1,1,.22); coul=pente(noise(2.6,5,.6,mc.outputs[0]),.44,.68); tache=pente(noise(1.1,7,.7),.40,.66); so=ma('ADD',ma('MULTIPLY',coul,.20),ma('MULTIPLY',tache,.16)); so=ma('ADD',so,ma('MULTIPLY',noise(30,4,.7),.16)); so=ma('ADD',so,ma('MULTIPLY',ma('MAXIMUM',ma('MAXIMUM',trou,fis),ma('MULTIPLY',petit,.45)),.55)); vv=ma('MULTIPLY',ma('SUBTRACT',1.10,ma('MULTIPLY',so,k)),val)
    i=b.inputs['Base Color']; h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat
    if i.links: L.new(i.links[0].from_socket,h.inputs['Color'])
    else: h.inputs['Color'].default_value=i.default_value
    L.new(vv,h.inputs['Value']); L.new(h.outputs[0],i); return m
