from PIL import Image,ImageDraw,ImageFont,ImageOps
import glob
f=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Serif' in p and 'Bold' not in p and 'Italic' not in p]; F=ImageFont.truetype(f[0],26) if f else ImageFont.load_default(26); F2=ImageFont.truetype(f[0],20) if f else ImageFont.load_default(20)
S=Image.new('RGB',(2400,1960),(30,30,33)); D=ImageDraw.Draw(S)
def pose(n,x,y,w,h,t,F_): S.paste(ImageOps.fit(Image.open(f'ext_{n}.png').convert('RGB'),(w,h),Image.LANCZOS),(x,y)); D.text((x+w/2,y+h+18),t,font=F_,fill=(235,228,218),anchor='mm')
for n,x,y,h,t in(('face',10,10,670,'Face (façade principale)'),('dos',1205,10,670,'Dos (façade arrière)'),('gauche',10,730,458,'Côté gauche'),('droit',1205,730,458,'Côté droit')): pose(n,x,y,1185,h,t,F)
x=10
for n,w,t in(('dessus',960,'Toiture (vue de dessus)'),('colonne',460,'Colonne et frise'),('acro',460,'Acrotère'),('porte',478,'Entrée')): pose(n,x,1245,w,540,t,F2); x+=w+7
S.crop((0,0,2400,1825)).save('inspection/J_temple.png')
