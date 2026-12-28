import sys
from PIL import Image,ImageDraw,ImageFont
D='/home/user/scene-blender-d-ulysse-aux-haches/perso/inspection/'; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
P={'1_pieds_jambes':[('piedg_90',[(1,305,430),(2,440,320),(3,200,484)]),('piedd_0',[(1,205,420),(2,310,330)]),('jambg_0',[(4,190,225),(5,108,130),(6,310,375)]),('cuisses_0',[(7,115,310),(7,470,320),(8,70,235)])],
'2_tenue':[('jupe_90',[(7,330,540),(8,290,415),(9,425,480)]),('jupe_-90',[(10,255,65),(11,330,320),(9,110,300)]),('torse_60',[(12,433,470),(13,460,350)]),('torse_180',[(14,215,105),(15,450,505),(9,308,320)])],
'3_bras_cou':[('brasd_180',[(16,195,340),(17,530,265)]),('brasd_-90',[(18,75,410),(16,262,440)]),('mains_0',[(19,142,345)]),('cou_0',[(20,190,262),(20,385,280),(21,445,235)])],
'4_tete_hache':[('tete_45',[(22,190,200),(23,380,382)]),('tete_90',[(24,285,425),(20,215,515)]),('tete_180',[(22,390,350),(20,360,510),(27,122,318)]),('hache_-60',[(25,450,130),(26,310,330)])]}
for n,L in P.items():
    S=Image.new('RGB',(2000,2000))
    for i,(f,M) in enumerate(L):
        x=Image.open(D+f'vues/{f}.png').convert('RGB'); d=ImageDraw.Draw(x)
        for k,u,v in M:
            u,v=u/.62,v/.62; d.ellipse((u-46,v-46,u+46,v+46),outline=(220,30,30),width=5); q=u+62 if u<880 else u-62; w=max(26,v-52); d.ellipse((q-26,w-26,q+26,w+26),fill=(220,30,30)); d.text((q,w),str(k),font=F,fill='white',anchor='mm')
        S.paste(x,(1000*(i%2),1000*(i//2)))
    d=ImageDraw.Draw(S); d.line((1000,0,1000,2000),fill='white',width=6); d.line((0,1000,2000,1000),fill='white',width=6); S.save(D+n+'.png')
S=Image.new('RGB',(2000,1000)); [S.paste(Image.open(D+f'vues/entier_{k}.png').convert('RGB'),(1000*i,0)) for i,k in enumerate((0,180))]; S.save(D+'0_ensemble.png')
