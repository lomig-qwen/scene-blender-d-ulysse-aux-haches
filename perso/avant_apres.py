from PIL import Image,ImageDraw,ImageFont
D='/home/user/scene-blender-d-ulysse-aux-haches/perso/inspection/'; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); G=[(150,60,60),(40,110,60)]
P={'A_jambes':['piedg_90','piedd_0','jambg_0'],'B_tunique':['cuisses_0','jupe_90','jupe_-90'],'C_buste':['torse_60','torse_180','cou_0'],'D_bras':['brasd_180','brasd_-90','mains_0'],'E_tete':['tete_90','tete_45','tete_180'],'F_ensemble':['entier_0','entier_180','hache_-60']}
for n,L in P.items():
    S=Image.new('RGB',(1610,2430),'white'); d=ImageDraw.Draw(S)
    for i,f in enumerate(L):
        for j,q in enumerate(('vues','apres')):
            S.paste(Image.open(D+f'{q}/{f}.png').convert('RGB').resize((800,800),3),(j*810,i*815)); t=('AVANT','APRÈS')[j]; w=d.textlength(t,font=F); d.rectangle((j*810,i*815,j*810+w+32,i*815+54),fill=G[j]); d.text((j*810+16,i*815+8),t,font=F,fill='white')
    S.save(D+n+'.png')
