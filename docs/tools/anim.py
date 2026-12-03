import math,sys,os,random
from PIL import Image,ImageDraw,ImageFilter,ImageFont
sys.path.insert(0,os.path.dirname(__file__))
import logo as L
FD='H:/A55/hdeath-recovery/logo/'
def orb(sz,w=800):
    f=ImageFont.truetype(FD+'Orbitron.ttf',sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def raj(sz): return ImageFont.truetype(FD+'Rajdhani-SemiBold.ttf',sz)
ACC=(138,75,255); WHITE=(244,244,248)
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def frame(t,pulse,W=500,H=500,seed=0):
    """t: build progress 0..1, pulse: 0..1 glow phase"""
    S=3; N=360; w=N*S; im=Image.new('RGBA',(w,w),(0,0,0,0)); cx=cy=w/2; R=w*0.46
    # ring with angular sweep
    p=ease(t/0.45)
    ring=Image.new('L',(w,w),0); d=ImageDraw.Draw(ring)
    d.polygon(L.hexpts(cx,cy,R),fill=255); d.polygon(L.hexpts(cx,cy,R*0.86),fill=0)
    sweep=Image.new('L',(w,w),0); ds=ImageDraw.Draw(sweep)
    ang=-90+360*p
    if p>=1: ds.rectangle([0,0,w,w],fill=255)
    elif p>0: ds.pieslice([-w,-w,2*w,2*w],-90,ang,fill=255)
    ring=Image.composite(ring,Image.new('L',(w,w),0),sweep)
    fill=Image.new('L',(w,w),0); ImageDraw.Draw(fill).polygon(L.hexpts(cx,cy,R*0.86),fill=int(255*0.92*ease((t-0.2)/0.3)))
    im.paste(Image.new('RGBA',(w,w),(18,18,24,255)),mask=fill)
    gl=ring.filter(ImageFilter.GaussianBlur(w*0.014)).point(lambda v:int(v*(0.45+0.5*pulse)))
    im.paste(Image.new('RGBA',(w,w),(150,90,255,255)),mask=gl)
    g=L.grad((w,w),(168,112,255),(106,43,224)); im.paste(g,mask=ring)
    # H glyph reveal with glitch
    hp=(t-0.42)/0.25
    if hp>0:
        m=Image.new('L',(w,w),0); dm=ImageDraw.Draw(m)
        pw=w*0.105; hh=w*0.30; gap=w*0.16
        for sx in(-1,1):
            x=cx+sx*gap; dm.polygon([(x-pw/2,cy-hh),(x+pw/2,cy-hh),(x+pw/2,cy+hh),(x-pw/2,cy+hh)],fill=255)
        dm.polygon([(cx-gap-pw*0.1,cy+hh*0.30),(cx-gap+pw*0.1,cy+hh*0.02),(cx+gap+pw*0.5,cy-hh*0.34),(cx+gap+pw*0.1,cy-hh*0.04)],fill=255)
        dm.polygon([(cx-gap-pw/2,cy-hh),(cx-gap+pw/2,cy-hh),(cx-gap-pw/2,cy-hh+pw*0.9)],fill=0)
        dm.polygon([(cx+gap+pw/2,cy+hh),(cx+gap-pw/2,cy+hh),(cx+gap+pw/2,cy+hh-pw*0.9)],fill=0)
        a=ease(hp)
        # scan-wipe from top
        wipe=Image.new('L',(w,w),0); ImageDraw.Draw(wipe).rectangle([0,0,w,int(cy-hh+2*hh*a)],fill=255)
        m=Image.composite(m,Image.new('L',(w,w),0),wipe)
        if 0<hp<1 and int(hp*10)%2==0:  # glitch RGB split
            for dx,c in((-6*S,(255,60,120)),(6*S,(60,220,255))):
                sh=Image.new('L',(w,w),0); sh.paste(m,(dx,0)); im.paste(Image.new('RGBA',(w,w),c+(255,)),mask=sh.point(lambda v:int(v*0.55)))
        im.paste(Image.new('RGBA',(w,w),WHITE+(255,)),mask=m)
    # ember
    ex,ey=L.hexpts(cx,cy,R)[0]; r=w*0.018*(0.8+0.5*pulse)
    if p>0.02:
        d=ImageDraw.Draw(im); d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=(220,200,255,255))
    mark=im.resize((N,N),Image.LANCZOS)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(mark,((W-N)//2,10))
    d=ImageDraw.Draw(out)
    # title typewriter with scramble
    s='H-DEATH'; tp=(t-0.62)/0.3; f=orb(46,800); sp=7
    tw=sum(d.textlength(c,font=f)+sp for c in s)-sp; x=(W-tw)/2; rnd=random.Random(int(t*100)+seed)
    n=int(len(s)*min(1,max(0,tp))*1.0001)
    for i,c in enumerate(s):
        if i<n: ch=c; col=WHITE
        elif i==n and 0<tp<1: ch=rnd.choice('#@%&$0123456789ABXZ'); col=ACC
        else: ch=None
        if ch: d.text((x,392),ch,font=f,fill=col+(255,))
        x+=d.textlength(c,font=f)+sp
    rp=ease((t-0.8)/0.2)
    if rp>0:
        s2='R E C O V E R Y'; f2=raj(30); w2=d.textlength(s2,font=f2)
        d.text(((W-w2)/2,456),s2,font=f2,fill=ACC+(int(255*rp),))
    return out
def seq(build=24,loop=24):
    fr=[]
    for i in range(build): fr.append(frame(i/(build-1),0.3))
    for i in range(loop): fr.append(frame(1,0.5+0.5*math.sin(2*math.pi*i/loop)))
    return fr
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True)
    fr=seq()
    for i,f in enumerate(fr,1): f.save(f'{o}/hdsplash{i:03d}.png')
    print(len(fr),'frames')
    # README GIF on dark bg (gif has 1-bit alpha: bake bg)
    bg=(10,12,17,255); g=[]
    for f in fr:
        b=Image.new('RGBA',(500,500),bg); b.alpha_composite(f); g.append(b.convert('P',palette=Image.ADAPTIVE,colors=128))
    g[0].save(o+'/hdeath-splash.gif',save_all=True,append_images=g[1:],duration=[60]*24+[60]*24,loop=0,disposal=1)
