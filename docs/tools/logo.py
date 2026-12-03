import math,sys,os
from PIL import Image,ImageDraw,ImageFilter,ImageFont
S=4
def hexpts(cx,cy,r,rot=-90):
    return [(cx+r*math.cos(math.radians(rot+60*i)),cy+r*math.sin(math.radians(rot+60*i))) for i in range(6)]
def grad(size,c1,c2):
    w,h=size; g=Image.new('RGBA',size)
    px=g.load()
    for y in range(h):
        for x in range(w):
            t=(x/w*0.35+y/h*0.65); px[x,y]=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))+(255,)
    return g
def mark(N=1024,bg=False):
    W=N*S; im=Image.new('RGBA',(W,W),(0,0,0,0)); cx=cy=W/2; R=W*0.46
    if bg:
        d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,W,W],radius=W*0.22,fill=(12,12,16,255))
    # hex ring mask
    ring=Image.new('L',(W,W),0); d=ImageDraw.Draw(ring)
    d.polygon(hexpts(cx,cy,R),fill=255); d.polygon(hexpts(cx,cy,R*0.86),fill=0)
    # inner hex dark fill
    fill=Image.new('L',(W,W),0); ImageDraw.Draw(fill).polygon(hexpts(cx,cy,R*0.86),fill=255)
    base=Image.new('RGBA',(W,W),(0,0,0,0)); base.paste(Image.new('RGBA',(W,W),(18,18,24,235)),mask=fill)
    # H glyph: two pillars + slash crossbar
    m=Image.new('L',(W,W),0); d=ImageDraw.Draw(m)
    pw=W*0.105; hh=W*0.30; gap=W*0.16
    for sx in(-1,1):
        x=cx+sx*gap
        d.polygon([(x-pw/2,cy-hh),(x+pw/2,cy-hh),(x+pw/2,cy+hh),(x-pw/2,cy+hh)],fill=255)
    # slash crossbar (diagonal blade) overlapping pillars, tapered
    d.polygon([(cx-gap-pw*0.1,cy+hh*0.30),(cx-gap+pw*0.1,cy+hh*0.02),(cx+gap+pw*0.5,cy-hh*0.34),(cx+gap+pw*0.1,cy-hh*0.04)],fill=255)
    # notch cut at pillar tops (blade feel)
    d.polygon([(cx-gap-pw/2,cy-hh),(cx-gap+pw/2,cy-hh),(cx-gap-pw/2,cy-hh+pw*0.9)],fill=0)
    d.polygon([(cx+gap+pw/2,cy+hh),(cx+gap-pw/2,cy+hh),(cx+gap+pw/2,cy+hh-pw*0.9)],fill=0)
    g=grad((W,W),(168,112,255),(106,43,224))
    out=Image.alpha_composite(im,base)
    # glow
    glow=Image.new('RGBA',(W,W),(229,72,77,0)); glow.putalpha(ring.filter(ImageFilter.GaussianBlur(W*0.012)).point(lambda v:int(v*0.7)))
    glow=Image.composite(Image.new('RGBA',(W,W),(150,90,255,255)),Image.new('RGBA',(W,W),(0,0,0,0)),glow.split()[3])
    out=Image.alpha_composite(out,glow)
    rg=Image.new('RGBA',(W,W),(0,0,0,0)); rg.paste(g,mask=ring); out=Image.alpha_composite(out,rg)
    hg=Image.new('RGBA',(W,W),(0,0,0,0)); hg.paste(Image.new('RGBA',(W,W),(244,244,248,255)),mask=m); out=Image.alpha_composite(out,hg)
    # ember dot top of ring
    d=ImageDraw.Draw(out); ex,ey=hexpts(cx,cy,R)[0]; r=W*0.018
    d.ellipse([ex-r,ey-r,ex+r,ey+r],fill=(220,200,255,255))
    return out.resize((N,N),Image.LANCZOS)
def font(sz):
    for f in ('C:/Windows/Fonts/segoeuib.ttf','C:/Windows/Fonts/arialbd.ttf'):
        try: return ImageFont.truetype(f,sz)
        except Exception: pass
    return ImageFont.load_default()
def txt(d,xy,s,f,fill,sp=0):
    x,y=xy
    for ch in s:
        d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)+sp
def splash(): # 500x500 for twres/images/splashlogo.png
    im=Image.new('RGBA',(500,500),(0,0,0,0)); m=mark(380); im.alpha_composite(m,(60,0))
    d=ImageDraw.Draw(im); f=font(44); s='H-DEATH'; w=sum(d.textlength(c,font=f)+8 for c in s)-8
    txt(d,((500-w)/2,392),s,f,(244,244,248,255),8)
    f2=font(26); s2='R E C O V E R Y'; w2=d.textlength(s2,font=f2); d.text(((500-w2)/2,452),s2,font=f2,fill=(138,75,255,255))
    return im
def header(): # 184x256
    im=Image.new('RGBA',(184,256),(0,0,0,0)); im.alpha_composite(mark(168),(8,44)); return im
def wordmark(w=1600,h=520):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); im.alpha_composite(mark(440),(40,40))
    d=ImageDraw.Draw(im); txt(d,(540,110),'H-DEATH',font(190),(244,244,248,255),10)
    txt(d,(548,330),'R E C O V E R Y   •   GALAXY A55',font(54),(138,75,255,255)); return im
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True)
    mark(1024).save(o+'/hdeath-logo.png'); mark(512,bg=True).save(o+'/hdeath-icon-512.png')
    splash().save(o+'/splashlogo.png'); header().save(o+'/logo.png')
    wm=wordmark(); wm.save(o+'/hdeath-wordmark.png')
    bg=Image.new('RGBA',(1280,640),(12,12,16,255)); bg.alpha_composite(wm.resize((1000,325)),(140,157)); bg.convert('RGB').save(o+'/social-preview.png')
