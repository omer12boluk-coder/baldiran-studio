# Özgür irade kapağı (14 Aralık 2026). Çalıştırma: python3 make.py (aynı klasörde orrery2.jpg ve Cardo-Bold.ttf olmalı)
# Tablo: Joseph Wright of Derby, A Philosopher Lecturing on the Orrery (1766), Derby Museum. Commons: "File:Wright of Derby, The Orrery.jpg" (6527x4581, kamu malı)
# A: ışıkta izleyiciye bakan çocuk, yazı sağda. B: başını eline dayamış düşünen genç, yazı solda.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
src=Image.open('orrery2.jpg').convert('RGB')
W,H=1280,720
CREAM=(239,230,212)
def spaced(d,xy,txt,font,fill,sp,anchor_right=False):
    widths=[d.textlength(c,font=font) for c in txt]
    total=sum(widths)+sp*(len(txt)-1)
    x,y=xy
    if anchor_right: x-=total
    for c,w in zip(txt,widths):
        d.text((x,y),c,font=font,fill=fill); x+=w+sp
def make(box,out,text_side):
    im=src.crop(box).resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.08)
    g=Image.new('L',(W,H),0); gd=ImageDraw.Draw(g)
    for x in range(W):
        t=(1-x/(W*0.62)) if text_side=='left' else ((x-W*0.38)/(W*0.62))
        t=max(0,min(1,t)); gd.line([(x,0),(x,H)],fill=int(210*t**1.3))
    im=Image.composite(Image.new('RGB',(W,H),(8,8,12)),im,g)
    f=ImageFont.truetype('Cardo-Bold.ttf',150)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    txt=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(txt)
    X,ar=(70,False) if text_side=='left' else (W-70,True)
    for d,col,off in ((sd,(0,0,0,220),6),(td,CREAM+(255,),0)):
        spaced(d,(X+off,215+off),'SEÇEN',f,col,10,ar)
        spaced(d,(X+off,375+off),'KİM?',f,col,10,ar)
    sh=sh.filter(ImageFilter.GaussianBlur(8))
    im=im.convert('RGBA'); im.alpha_composite(sh); im.alpha_composite(txt)
    im.convert('RGB').save(out,quality=92)
make((2500,1950,4200,2906),'A.jpg','right')
make((3650,1700,5800,2909),'B.jpg','left')
