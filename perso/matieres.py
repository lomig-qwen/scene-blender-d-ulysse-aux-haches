"""Matieres reelles (photos Poly Haven, CC0) posees sur la scene blanche. Lu par film.py ; ARGILE=1 dans l'environnement rend la version blanche.
Le relief sculpte de chaque materiau est garde : on ajoute la couleur, la brillance et un grain fin."""
TX='/home/user/scene-blender-d-ulysse-aux-haches/perso/textures/'; MA={}; IMG={}
def image(f,couleur=False):
    if f not in IMG: i=bpy.data.images.load(TX+f+'.jpg'); i.colorspace_settings.name='sRGB' if couleur else 'Non-Color'; IMG[f]=i
    return IMG[f]
class Fil:
    """petite aide pour brancher des noeuds"""
    def __init__(s,nt): s.t=nt; s.N=nt.nodes; s.L=nt.links
    def met(s,p,v):
        if v is None: return
        if hasattr(v,'links') or hasattr(v,'is_output'): s.L.new(v,p)
        elif hasattr(p.default_value,'__len__') and not hasattr(v,'__len__'): p.default_value=[v]*len(p.default_value)
        elif hasattr(p.default_value,'__len__'): p.default_value=(*v,1)[:len(p.default_value)]
        else: p.default_value=v
    def n(s,ty,*e,**k):
        q=s.N.new('ShaderNode'+ty)
        for a_,b_ in k.items(): setattr(q,a_,b_)
        for i,v in enumerate(e): s.met(q.inputs[i],v)
        return q
    def m(s,op,*e): return s.n('Math',*e,operation=op).outputs[0]
    def v(s,op,*e): return s.n('VectorMath',*e,operation=op).outputs[0]
    def fois(s,c_,k):
        if not hasattr(k,'links') and not hasattr(k,'__len__'): k=(k,)*3
        return s.v('MULTIPLY',c_,k)
    def mele(s,f,A,B): q=s.n('Mix',data_type='RGBA'); s.met(q.inputs[0],f); s.met(q.inputs[6],A); s.met(q.inputs[7],B); return q.outputs[2]
    def bruit(s,P,e,d=3): q=s.n('TexNoise'); s.met(q.inputs['Vector'],P); q.inputs['Scale'].default_value=e; q.inputs['Detail'].default_value=d; return q.outputs[0]
    def rampe(s,x,a_,b_,c_=0.,d_=1.): return s.n('MapRange',x,a_,b_,c_,d_).outputs[0]
def groupe(im):
    """projection sur trois axes a partir d'une position et d'une normale donnees : la matiere suit la piece quand elle bouge"""
    k='tri_'+im.name
    if k in bpy.data.node_groups: return bpy.data.node_groups[k]
    g=bpy.data.node_groups.new(k,'ShaderNodeTree'); g.interface.new_socket('P',in_out='INPUT',socket_type='NodeSocketVector'); g.interface.new_socket('N',in_out='INPUT',socket_type='NodeSocketVector'); g.interface.new_socket('C',in_out='OUTPUT',socket_type='NodeSocketColor')
    f=Fil(g); e=f.N.new('NodeGroupInput'); s=f.N.new('NodeGroupOutput'); p=f.n('SeparateXYZ',e.outputs[0]).outputs; w=f.n('SeparateXYZ',f.v('ABSOLUTE',e.outputs[1])).outputs; w=[f.m('POWER',x,5.) for x in w]; tot=f.m('ADD',f.m('ADD',f.m('ADD',w[0],w[1]),w[2]),1e-6); r=None
    for i,(a_,b_) in enumerate(((1,2),(0,2),(0,1))):
        t=f.n('TexImage',f.n('CombineXYZ',p[a_],p[b_]).outputs[0]); t.image=im; q=f.fois(t.outputs[0],1.); sc=f.n('VectorMath',q,operation='SCALE'); f.met(sc.inputs['Scale'],f.m('DIVIDE',w[i],tot)); r=sc.outputs[0] if r is None else f.v('ADD',r,sc.outputs[0])
    f.L.new(r,s.inputs[0]); return g
def matiere(nom,base,tex,ech,gain=1.,sat=1.,metal=0.,rug=(.6,1.),grain=.25,creux=.002,repos=True,var=.12,ilot=0.,tache=.25,te=3.,axe=None,usure=None,peau=False,rouille=0.,teinte=None,pente=None,melange=None,hasard=0.):
    """copie de base + couleur tex*gain ; rug = bornes de rugosite ; usure = couleur des aretes ; melange=(tex2,ech2,gain2,echelle du bruit,seuil) ; pente=(tex,ech,gain)"""
    m=bpy.data.materials[base].copy(); m.name='R_'+nom; f=Fil(m.node_tree); b=next(n for n in f.N if n.type=='BSDF_PRINCIPLED'); g=f.n('NewGeometry')
    if repos: P0=f.n('Attribute',attribute_name='repos').outputs['Vector']; Nn=f.n('Attribute',attribute_name='reposn').outputs['Vector']
    else: P0=g.outputs['Position']; Nn=g.outputs['Normal']
    if axe=='x': r=lambda q:(lambda o:f.n('CombineXYZ',o[1],o[2],o[0]).outputs[0])(f.n('SeparateXYZ',q).outputs); P1,N1=r(P0),r(Nn)
    else: P1,N1=P0,Nn
    if ilot: P1=f.v('ADD',P1,f.v('MULTIPLY',f.n('CombineXYZ',g.outputs['Random Per Island'],f.m('FRACT',f.m('MULTIPLY',g.outputs['Random Per Island'],37.)),f.m('FRACT',f.m('MULTIPLY',g.outputs['Random Per Island'],91.))).outputs[0],(9.,9.,9.)))
    def photo(t,e,ty,cc):
        q=f.n('Group'); q.node_tree=groupe(image(f'{t}_{ty}',cc)); f.met(q.inputs[0],f.fois(P1,e)); f.met(q.inputs[1],N1); return q.outputs[0]
    hs=lambda c_:f.n('HueSaturation',.5,sat,1.,1.,c_).outputs[0]
    d=None
    if tex:
        C=f.fois(hs(photo(tex,ech,'diff',True)),gain); d=photo(tex,ech,'disp',False) if os.path.exists(TX+tex+'_disp.jpg') else photo(tex,ech,'rough',False)
    else: C=f.n('Attribute',attribute_name='teinte').outputs['Color'] if teinte=='attr' else f.v('ADD',gain,(0,0,0))
    if melange:
        t2,e2,g2,eb,se=melange; k=f.rampe(f.bruit(P0,eb,5),se-.06,se+.06); C=f.mele(k,C,f.fois(photo(t2,e2,'diff',True),g2))
    if pente: k=f.rampe(f.n('SeparateXYZ',g.outputs['Normal']).outputs[2],.90,.76); C=f.mele(f.m('MULTIPLY',k,f.rampe(f.bruit(P0,pente[1]*3,4),.35,.55)),C,f.fois(photo(pente[0],pente[1],'diff',True),pente[2]))
    if tache: C=f.fois(C,f.rampe(f.bruit(P0,te,4),.3,.7,1-tache,1+tache))
    if ilot: C=f.fois(C,f.rampe(g.outputs['Random Per Island'],0.,1.,1-ilot,1+ilot))
    if hasard: C=f.fois(C,f.rampe(f.n('ObjectInfo').outputs['Random'],0.,1.,1-hasard,1+hasard))
    ro=f.rampe(f.bruit(P0,te*6,4),.3,.7,*rug); met_=metal
    if usure: k=f.rampe(g.outputs['Pointiness'],.515,.58); C=f.mele(k,C,usure); s_=f.rampe(g.outputs['Pointiness'],.49,.42); C=f.fois(C,f.rampe(s_,0.,1.,1.,.45))
    if rouille:
        k=f.rampe(f.m('ADD',f.bruit(P0,te*2.3,7),f.m('MULTIPLY',f.m('SUBTRACT',.5,g.outputs['Pointiness']),1.5)),.70-rouille*.35,.80-rouille*.35); C=f.mele(k,C,f.fois(photo('rust_coarse_01',3.,'diff',True),1.1)); met_=f.m('MULTIPLY',metal,f.m('SUBTRACT',1.,k)); ro=f.m('ADD',ro,f.m('MULTIPLY',k,.35))
    f.met(b.inputs['Base Color'],C); f.met(b.inputs['Roughness'],ro); f.met(b.inputs['Metallic'],met_)
    if d is not None and grain:
        li=[l.from_socket for l in f.L if l.to_node==b and l.to_socket.name=='Normal']; bu=f.n('Bump'); bu.inputs['Strength'].default_value=grain; bu.inputs['Distance'].default_value=creux; f.met(bu.inputs['Height'],d)
        if li: f.met(bu.inputs['Normal'],li[0])
        f.met(b.inputs['Normal'],bu.outputs[0])
    if peau:      # pores et brillance irreguliere
        vo=f.n('TexVoronoi',P0); vo.inputs['Scale'].default_value=620; bu=f.n('Bump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.0006; li=[l.from_socket for l in f.L if l.to_node==b and l.to_socket.name=='Normal']; f.met(bu.inputs['Height'],f.m('ADD',f.rampe(vo.outputs['Distance'],.0,.45),f.m('MULTIPLY',f.bruit(P0,170,5),1.2)))
        if li: f.met(bu.inputs['Normal'],li[0])
        f.met(b.inputs['Normal'],bu.outputs[0]); f.met(b.inputs['Roughness'],f.m('ADD',ro,f.rampe(f.bruit(P0,240,4),.35,.65,-.10,.12))); f.met(b.inputs['Base Color'],f.fois(C,f.rampe(f.bruit(P0,60,6),.3,.7,.86,1.14)))
    if peau: b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(1.,.35,.2); b.inputs['Subsurface Scale'].default_value=.006
    for n in f.N:
        if n.type=='EMISSION': n.inputs['Color'].default_value=(.52,.66,.86,1)      # brume d'air
    MA[nom]=m; return m
OR_=(.62,.40,.15)
def palette():
    M=matiere
    # Ulysse, d'apres ses planches
    M('laine','argile','hessian_230',10.,(.44,.075,.085),sat=.25,rug=(.88,1.),grain=.4,creux=.0008,tache=.35,te=7)
    M('lin','argile','hessian_230',11.,(2.05,2.30,3.1),sat=.6,rug=(.85,1.),grain=.4,creux=.0010,tache=.18,te=9)
    M('sac','argile','hessian_230',5.,(.42,.40,.45),rug=(.8,1.),grain=.5,creux=.001,te=9)
    M('cuir','argile','brown_leather',5.,(.95,1.6,4.2),rug=(.42,.72),grain=.5,creux=.0012,tache=.4,te=11,usure=(.20,.115,.06))
    M('cuir_clair','argile','brown_leather',5.,(1.7,2.9,7.),rug=(.45,.75),grain=.5,creux=.0012,tache=.35,te=11,usure=(.32,.20,.11))
    M('cuirasse','argile','rust_coarse_01',1.6,(1.45,1.02,.68),sat=.12,metal=.75,rug=(.34,.62),grain=.3,creux=.0008,tache=.4,te=9,usure=(.50,.38,.23))
    M('bronze','argile',None,1.,OR_,metal=1.,rug=(.26,.52),tache=.35,te=14,usure=(.85,.62,.30))
    M('peau','argile',None,1.,(.41,.215,.135),rug=(.42,.62),tache=.12,te=22,peau=True)
    M('visage','argile',None,1.,teinte='attr',rug=(.42,.62),tache=.12,te=26,peau=True)
    M('cheveux','argile',None,1.,(.024,.016,.011),rug=(.52,.70),tache=.4,te=40)
    M('arc','argile','wood_table_worn',2.5,(1.5,2.3,4.),rug=(.28,.50),grain=.15,creux=.0006,te=8)
    M('fut','argile','rough_wood',3.,(2.0,1.75,1.45),rug=(.5,.7),grain=.2,creux=.0004,te=10,axe='x')
    M('plume','argile',None,1.,(.62,.56,.46),rug=(.7,.9),tache=.3,te=30)
    M('corde','argile','hessian_230',8.,(1.5,1.5,1.5),rug=(.85,1.),grain=.4,creux=.0008,te=20)
    M('acier','argile','rust_coarse_01',2.,(3.3,3.1,2.85),sat=.0,metal=.95,rug=(.26,.52),grain=.25,creux=.0006,tache=.35,te=9,usure=(.72,.70,.66),rouille=.25)
    # haches : la geometrie ne bouge pas
    M('hache_fer','argile','rust_coarse_01',2.,(3.2,3.0,2.75),sat=.0,metal=.95,rug=(.26,.54),grain=.25,creux=.0006,repos=False,tache=.35,te=9,usure=(.72,.69,.64),rouille=.35)
    M('hache_bois','argile','rough_wood',1.6,(1.75,1.25,.85),rug=(.5,.8),grain=.35,creux=.0015,repos=False,te=5)
    M('hache_corde','argile','hessian_230',8.,(1.45,1.35,1.2),rug=(.85,1.),grain=.4,creux=.0008,repos=False,te=20)
    M('terre','sol','dry_ground_rocks',.9,(.75,.85,1.05),rug=(.9,1.),grain=.6,creux=.008,repos=False,te=1.5)
    M('caillou','sol','rock_08',2.,1.,rug=(.8,1.),repos=False,te=5)
    # temple : calcaire dore
    ca=dict(rug=(.62,.92),grain=.35,creux=.004,repos=False)
    M('pierre_int','T_pierre','rock_boulder_dry',.45,(.96,.93,.89),sat=.55,te=.8,tache=.18,ilot=.08,**ca)
    M('mur_int','T_pierre_mur','rock_boulder_dry',.40,(.88,.85,.81),sat=.55,te=.6,tache=.18,ilot=.13,**ca)
    M('pierre_ext','E_pierre','rock_boulder_dry',.40,(1.42,1.36,1.22),sat=.75,te=.5,tache=.18,ilot=.08,**ca)
    M('sculpt_ext','E_sculpt','rock_boulder_dry',.7,(1.5,1.46,1.34),sat=.6,te=.8,tache=.15,**ca)
    M('tuile','E_tuile','sandstone_cracks',.8,(.62,.50,.50),rug=(.8,1.),grain=.4,creux=.004,repos=False,ilot=.28,te=1.2)
    M('porte','T_use','rough_wood',.9,(1.25,.82,.50),rug=(.5,.8),grain=.5,creux=.003,te=2.5)
    M('ferrure','T_use',None,1.,(.23,.17,.11),metal=.9,rug=(.35,.65),tache=.4,te=9,usure=(.55,.42,.27))
    M('bouclier','T_use',None,1.,(.50,.31,.13),metal=.95,rug=(.30,.55),repos=False,tache=.4,te=4,usure=(.78,.56,.30))
    M('fer_noir','argile',None,1.,(.09,.08,.075),metal=.85,rug=(.45,.75),repos=False,te=9,usure=(.32,.29,.26))
    M('torche','argile','rough_wood',2.,(1.0,.7,.45),rug=(.7,.95),grain=.4,creux=.002,repos=False,te=6)
    # paysage
    M('herbe','EP_sol','sparse_grass',.45,(1.9,2.9,5.),sat=.8,rug=(.9,1.),grain=.6,creux=.05,repos=False,te=.10,tache=.3,melange=('grass_path_2',.35,(.85,.82,.75),.16,.50),pente=('marble_cliff_05',.12,(1.05,1.,.92)))
    M('lointain','EP_loin','rocky_terrain_02',.010,(1.7,1.75,3.6),sat=.75,rug=(.95,1.),grain=.4,creux=1.,repos=False,te=.004,tache=.3,melange=('grass_path_2',.012,(.75,.72,.62),.006,.52),pente=('marble_cliff_05',.006,(.95,.92,.86)))
    M('mer','EP_mer',None,1.,(.012,.055,.085),rug=(.12,.22),grain=0,repos=False,te=.002,tache=.25)
    M('roche','EP_roche','marble_cliff_05',.7,(1.15,1.08,.98),rug=(.85,1.),grain=.5,creux=.01,repos=False,hasard=.2,te=1.5)
    M('ecorce','EP_ecorce','bark_brown_02',.8,(1.4,1.35,1.5),sat=.5,rug=(.9,1.),grain=.6,creux=.02,repos=False)
    for n,c_ in dict(olivier=(.150,.185,.090),cypres=(.028,.050,.018),buisson=(.085,.105,.038),touffe=(.205,.215,.070)).items(): M('f_'+n,'EP_plante',None,1.,c_,rug=(.6,.9),repos=False,hasard=.32,tache=.3,te=3.)
    M('eclat','argile','rough_wood',4.,(2.9,2.1,1.35),rug=(.7,.95),grain=.3,creux=.001,te=12)
    f=Fil(bpy.data.materials['T_flamme'].node_tree); em=next(n for n in f.N if n.type=='EMISSION'); hz=f.n('SeparateXYZ',f.n('TexCoord').outputs['Generated']).outputs[2]; bo=f.n('LayerWeight',.35).outputs['Facing']      # coeur jaune en bas, pointe et bords rouge orange
    k=f.rampe(f.m('ADD',f.m('MULTIPLY',hz,.8),f.m('MULTIPLY',bo,.55)),.15,1.05); f.met(em.inputs['Color'],f.mele(k,(1.,.50,.045,1),(1.,.17,.004,1))); f.met(em.inputs['Strength'],f.rampe(k,0.,1.,2.1,.75))
    for o in S.objects:
        if o.type=='LIGHT' and o.name.startswith('T_lum'):      # une flamme n'est pas un point : on adoucit la lumiere tout pres d'elle, sinon la colonne derriere brule
            o.data.color=(1.,.74,.48); f=Fil(o.data.node_tree); e=next(n for n in f.N if n.type=='EMISSION'); q=f.n('LightFalloff'); q.inputs['Strength'].default_value=e.inputs['Strength'].default_value; q.inputs['Smooth'].default_value=.9; f.met(e.inputs['Strength'],q.outputs['Quadratic'])
OBJ=dict(arc_bois='arc',bague='bronze',tige='bronze',laurier='bronze',ligature='corde',corde_toron='corde',poignee_cuir='cuir',lacet='cuir',pointe='acier',penne_fl='plume',l='fut',tete='visage',gravures='bronze',dos='cuir',cape='laine',drape_epaule='laine',bras_g='cuir',bras_d='cuir',bourrelets_brassards='cuir',peau_g='peau',peau_d='peau',poignet_g='peau',poignet_d='peau',main_arc='peau',main_corde='peau',main_tir='peau',main_poignet='peau',torse_dessous='lin',bord_carquois='bronze',fleches_carquois='fut',semelle_g='cuir',semelle_d='cuir',pied_g='peau',pied_d='peau',sandale_g='cuir',sandale_d='cuir',brides_cheville='cuir',haut_jambe_g='peau',haut_jambe_d='peau',tunique='lin',lanieres_avant='cuir',dos_lin='lin',baudrier_dos='cuir_clair',bordures_cuirasse='bronze',manche_d='lin',manche_g='lin',gousset_d='lin',attache_d='cuir',attache_g='cuir',empiecement='lin',carquois='cuir',gravures_carquois='bronze',cheveux='cheveux',chevelure_fond='cheveux',crane='peau',bandeau='cuir_clair',gorge='peau',lisere_ceinture='bronze',encolure='lin',conque='peau',sous_menton='cheveux',
    terre='terre',sol='terre',b='caillou',T_terre='terre',T_dalles='pierre_int',T_autel='pierre_int',T_murs='mur_int',T_murs_blocs='mur_int',T_plafond='mur_int',T_porte='mur_int',T_vantaux='porte',T_porte_clous='ferrure',T_boucliers='bouclier',T_brasero='bouclier',T_flambeau_fer='fer_noir',T_flambeau_bois='torche',E_toit='tuile',E_acroteres='sculpt_ext',E_fig='sculpt_ext',E_bouclier='sculpt_ext',EP_terrain_pres='herbe',EP_terrain_loin='lointain',EP_montagnes='lointain',EP_mer='mer',EP_rocher='roche',EP_caillou='roche')
FIXE=('T_','E_','EP_','croix','sol','terre')
def cle_(n): return re.sub(r'(_m)?$','',re.sub(r'[_.]?\d*(\.\d+)?$','',re.sub(r'_m$','',n)))
def dedans(P,poly):
    x,y=P[:,0],P[:,1]; r=np.zeros(len(P),bool); q=np.asarray(poly,float)
    for (x0,y0),(x1,y1) in zip(q,np.roll(q,-1,0)): r^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0+1e-12)+x0)
    return r
def centres(o):
    P=monde(o); n=len(o.data.polygons); L=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',L); s=np.empty(n,int); t=s.copy(); o.data.polygons.foreach_get('loop_start',s); o.data.polygons.foreach_get('loop_total',t); return np.add.reduceat(P[L],s,axis=0)/t[:,None]
def zones(o,noms,z): 
    o.data.materials.clear()
    for n in noms: o.data.materials.append(MA[n])
    o.data.polygons.foreach_set('material_index',np.asarray(z,np.int32)); o.data.update()
def decoupe():
    """tenue et jambes : chaque maillage reunit plusieurs matieres"""
    o=O['tenue']; C=centres(o); x,y,z=C.T; A=C[:,[0,2]]; N=['cuirasse','laine','bronze','cuir','sac','cuir_clair']; k=np.zeros(len(C),int); av=y<.02; rond=lambda cx,cz,a_,b_:((x-cx)/a_)**2+((z-cz)/b_)**2<1
    k[z<1.075]=3; k[(z>1.118)&(z<1.207)]=3; k[av&dedans(A,((.085,1.47),(.005,1.47),(-.20,1.31),(-.17,1.245),(.05,1.42)))]=5
    k[av&(((x>-.105)&(x<.095)&(z>1.206)&(z<1.246))|((x>-.092)&(x<.104)&(z>1.069)&(z<1.10))|rond(.005,1.155,.045,.047))]=2
    k[dedans(A,((-.150,1.212),(-.215,1.215),(-.30,1.09),(-.30,.80),(-.19,.80),(-.185,.985),(-.148,1.01),(-.138,1.13)))]=4
    k[(y<.18)&dedans(A,((.160,1.09),(.232,1.11),(.36,.68),(.26,.68)))]=3; k[av&dedans(A,((.150,1.24),(.188,1.24),(.215,1.15),(.165,1.14)))]=5; k[(y<.03)&(rond(.162,1.263,.034,.036)|dedans(A,((.153,1.085),(.153,1.142),(.215,1.163),(.238,1.142),(.20,1.078))))]=2
    k[dedans(A,((-.30,1.60),(-.17,1.532),(-.05,1.468),(.06,1.463),(.105,1.455),(.15,1.460),(.19,1.415),(.36,1.40),(.36,1.70),(-.30,1.70)))|(z>1.45)&(y>.06)]=1; k[av&rond(.105,1.506,.056,.049)]=2; zones(o,N,k)
    for n,s_ in(('jambe_g',1),('jambe_d',-1)):
        o=O[n]; x,y,z=centres(o).T; u=np.clip((x*s_-.155-(.69-z)*.345)/.075,-1,1); k=np.zeros(len(x),int); ha=np.interp(y,(.0,.07,.10,.14),(.530,.526,.510,.470)); k[(y<.10+.04*u)&(z<ha)]=1; k[(k==0)&(((z>.425)&(z<.458))|((z>.228)&(z<.266)))]=2; zones(o,['peau','bronze_jambe','cuir'],k)
def visage():
    o=O['tete']; P=monde(o); x,y,z=P.T; z=z-1; rng=np.random.default_rng(3); n=len(P); C=np.tile((.41,.215,.135),(n,1)); poil=np.array((.020,.013,.009))
    rouge=np.exp(-(((x-.150)/.03)**2+((y-.018)/.028)**2+((z-.703)/.016)**2))+.6*np.exp(-(((x-.115)/.04)**2+((abs(y-.018)-.042)/.018)**2+((z-.700)/.016)**2)); C=C*(1-rouge[:,None]*np.array((.02,.22,.22)))
    B=np.array(((.026,.750),(.050,.750),(.058,.700),(.085,.676),(.112,.676),(.124,.6985),(.20,.6985),(.20,.58),(-.05,.58),(.018,.655),(.030,.690))); s=np.zeros(n)
    for dx in(-.004,0,.004):
        for dz in(-.004,0,.004): s+=dedans(np.c_[x+dx,z+dz],B)/9
    s=np.clip(s*1.35-.35*rng.random(n)*(s<.95),0,1); lev=np.clip(1.4-(((y-.018)/.026)**2+((z-.6745)/.0052)**2),0,1)*(x>.130); s*=1-lev; C=C+(poil-C)*s[:,None]*.94; C=C+(np.array((.30,.115,.085))-C)*(lev*.8)[:,None]
    for yb,zb,sg in((-.017,.7435,-1),(.045,.7445,1)): q=np.clip(1.5-(((y-yb)/.021)**2+((z-zb-.10*abs(y-yb))/.0042)**2),0,1)*(x>.09); C=C+(poil-C)*(q*.85)[:,None]
    for ye,ze in((-.0145,.7290),(.0385,.7325)):
        d=np.hypot(y-ye,z-ze); w=((y-ye)/.0135)**2+((z-ze)/.0040)**2<1; w&=x>.09; C[w]=(.62,.57,.52); q=w&(d<.0050); C[q]=(.10,.052,.022); q=w&(d<.0020); C[q]=(.004,.004,.004)
    a_=o.data.color_attributes.new('teinte','FLOAT_COLOR','POINT'); a_.data.foreach_set('color',np.c_[C,np.ones(n)].astype(np.float32).ravel())
def haches():
    """fer, bois, corde, terre : reconnus par morceau (calcule une fois, garde dans textures/haches.npz)"""
    F=TX+'haches.npz'; ms=sorted({o.data for o in S.objects if o.name.split('.')[0]=='croix'},key=lambda m:m.name); Z=dict(np.load(F)) if os.path.exists(F) else {}
    for m in ms:
        if m.name not in Z:
            n=len(m.vertices); P=np.empty(n*3,np.float32); m.vertices.foreach_get('co',P); zz=P.reshape(-1,3)[:,2]; e=np.empty(len(m.edges)*2,np.int32); m.edges.foreach_get('vertices',e); e=e.reshape(-1,2); l=np.arange(n)
            while 1:
                q=l.copy(); w=np.minimum(l[e[:,0]],l[e[:,1]]); np.minimum.at(q,e[:,0],w); np.minimum.at(q,e[:,1],w); q=q[q]
                if (q==l).all(): break
                l=q
            _,l=np.unique(l,return_inverse=True); nb=np.bincount(l); bas=np.full(len(nb),9.); np.minimum.at(bas,l,zz); hau=np.full(len(nb),-9.); np.maximum.at(hau,l,zz); c_=np.where(nb==345000,1,np.where(hau>.16,0,np.where(bas>-.25,2,np.where(nb==4500,3,np.where(nb==660,4,0))))); s=np.empty(len(m.polygons),int); m.polygons.foreach_get('loop_start',s); L=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',L); Z[m.name]=c_[l[L[s]]].astype(np.int8); np.savez_compressed(F,**Z)
        m.materials.clear()
        for k in('hache_fer','hache_bois','hache_corde','terre','caillou'): m.materials.append(MA[k])
        m.polygons.foreach_set('material_index',Z[m.name].astype(np.int32)); m.update()
def pose_repos(o):
    if o.type!='MESH' or 'repos' in o.data.attributes or o.data.users>1: return
    P=monde(o); N=normales(o)@np.linalg.inv(np.array(o.matrix_world)[:3,:3])
    for n,A in(('repos',P),('reposn',N/(np.linalg.norm(N,axis=1)[:,None]+1e-9))): a_=o.data.attributes.new(n,'FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',A.astype(np.float32).ravel())
def habille():
    """a appeler quand toutes les pieces existent, avant la premiere pose"""
    palette(); q=matiere('bronze_jambe','argile','rust_coarse_01',1.8,(2.3,1.6,.85),sat=.12,metal=.85,rug=(.32,.58),grain=.3,creux=.0008,tache=.4,te=9,usure=(.72,.54,.30)); vu=set()
    for o in S.objects:
        if o.type not in('MESH','CURVE'): continue
        n=o.name; k=cle_(n)
        if n.startswith('eclat') or n=='bois_leve': r='eclat'
        elif n=='fut_film': r='fut'
        elif k.startswith('EP_sem'): r=next((f for f in('olivier','cypres','buisson','touffe') if f in k),None); r='f_'+r if r else 'roche'
        elif k.startswith('EP_') and len(o.data.materials)==2: r=('ecorce','f_olivier' if 'olivier' in k else 'f_cypres')
        elif k in('EP_buisson','EP_touffe'): r='f_'+k[3:]
        elif k=='T_flamme' or k=='T_feu_autel' or k in('croix','tenue','jambe') or k.startswith('jambe'): r=None
        elif k in OBJ: r=OBJ[k]
        elif n in OBJ: r=OBJ[n]
        elif k.startswith('E_') or k in('EP_blocs','EP_tambours'): r='pierre_ext'
        elif k.startswith('T_col'): r='pierre_int'
        else: vu.add(n); continue
        if r is None: continue
        if not n.startswith(FIXE) or k in('T_vantaux','T_porte_clous'): pose_repos(o)
        for i,s_ in enumerate(r if isinstance(r,tuple) else [r]*len(o.data.materials)):
            j=i if not isinstance(r,tuple) or o.data.materials[0].name=='EP_ecorce' or o.data.materials[0].name=='R_ecorce' else 1-i; o.data.materials[j]=MA[s_]
    for n in('tenue','jambe_g','jambe_d'): pose_repos(O[n])
    decoupe(); visage(); haches(); print('FILM habille, sans matiere :',sorted(vu),flush=True)
def ciel_reel():
    """vrai ciel photographie ; son soleil est efface (la lampe le remplace) et place du meme cote"""
    global BG; im=bpy.data.images.load(TX+'ciel.hdr'); w,h=im.size; R=np.empty(w*h*4,np.float32); im.pixels.foreach_get(R); lu=R.reshape(h,w,4)[...,:3].mean(-1); j,i=np.unravel_index(lu.argmax(),lu.shape); az=math.pi-2*math.pi*(i+.5)/w; print('FILM ciel : soleil a',round(math.degrees(math.pi*((j+.5)/h-.5))),'deg de haut, clarte mediane',round(float(np.median(lu[h//2:h*3//4])),3),flush=True)
    nt=S.world.node_tree; nt.nodes.clear(); f=Fil(nt); tc=f.n('TexCoord').outputs['Generated']; mp=f.n('Mapping',vector_type='POINT'); f.met(mp.inputs[0],tc); mp.inputs['Rotation'].default_value=(0,0,az-math.radians(25)); e=f.n('TexEnvironment',mp.outputs[0]); e.image=im; c_=f.v('MINIMUM',e.outputs[0],(4.,4.,4.)); BG=f.n('Background',c_,1.); b2=f.n('Background',c_,CIEL_VU); mx=f.n('MixShader',f.n('LightPath').outputs['Is Camera Ray'],BG.outputs[0],b2.outputs[0]); f.n('OutputWorld',mx.outputs[0]); b2.name='ciel_vu'
def ciel_vu(ph): S.world.node_tree.nodes['ciel_vu'].inputs[1].default_value=0 if ph==2 else CIEL_VU      # portes fermees : pas de jour entre les vantaux
CIEL_VU=1.; CIEL_ECL=.55
