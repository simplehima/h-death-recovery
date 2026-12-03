# README banner: wordmark left, three recovery screens bleeding off the bottom right.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1600,560
BG=(10,11,16)
im=Image.new('RGB',(W,H),BG)
# soft purple glow
g=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(g)
d.ellipse((900,-200,1700,500),fill=(54,28,110)); g=g.filter(ImageFilter.GaussianBlur(160))
im=Image.blend(im,g,.9)
d=ImageDraw.Draw(im)
L='H:/A55/hdeath-recovery/logo/'
icon=Image.open(L+'hdeath-icon-512.png').convert('RGBA').resize((150,150),Image.LANCZOS)
im.paste(icon,(90,150),icon)
od=ImageFont.truetype(L+'Orbitron.ttf',92)
try: od.set_variation_by_axes([800])
except Exception: pass
rj=ImageFont.truetype(L+'Rajdhani-SemiBold.ttf',34)
rm=ImageFont.truetype(L+'Rajdhani-Medium.ttf',28)
d.text((270,140),'H-DEATH',font=od,fill=(244,244,248))
d.text((274,262),'R E C O V E R Y   ·   G A L A X Y   A 5 5',font=rj,fill=(138,75,255))
d.text((92,345),'TWRP 12.1 base  ·  TEEGRIS PIN decrypt',font=rm,fill=(150,152,170))
d.text((92,385),'Partition map UI  ·  In-recovery OTA',font=rm,fill=(150,152,170))
d.rounded_rectangle((92,445,92+250,445+54),radius=14,outline=(138,75,255),width=2)
d.text((92+125,472),'SM-A556E',font=rj,fill=(200,170,255),anchor='mm')
# phones
P='H:/A55/hdeath-recovery/ui/previews/'
def phone(f,x,y,w):
    s=Image.open(P+f).convert('RGB'); h=int(s.height*w/s.width)
    s=s.resize((w,h),Image.LANCZOS)
    m=Image.new('L',s.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),radius=int(w*.09),fill=255)
    fr=Image.new('RGB',(w+8,h+8),(48,46,64)); fm=Image.new('L',fr.size,0)
    ImageDraw.Draw(fm).rounded_rectangle((0,0,w+8,h+8),radius=int(w*.09)+4,fill=255)
    sh=Image.new('RGBA',(w+120,h+120),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((60,70,60+w,70+h),radius=30,fill=(0,0,0,150))
    sh=sh.filter(ImageFilter.GaussianBlur(24)); im.paste(sh,(x-60,y-60),sh)
    im.paste(fr,(x-4,y-4),fm); im.paste(s,(x,y),m)
phone('map_home_3.png',1110,110,200)
phone('map_home_0.png',1350,50,220)
phone('map_home_1.png',880,170,190)
im.save('H:/A55/hdeath-recovery/logo/banner.png',optimize=True)
print('ok')
