from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1280,720
GOLD=(222,178,92); CREAM=(239,230,212); NAVY=(14,18,32)
F=lambda s,n='Anton-Regular.ttf': ImageFont.truetype('fonts/'+n,s)
def cover(path,w,h,fx=.5,fy=.5,zoom=1.0):
    im=Image.open(path).convert('RGB'); s=max(w/im.width,h/im.height)*zoom
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    x=int((im.width-w)*fx); y=int((im.height-h)*fy); return im.crop((x,y,x+w,y+h))
def grad(w,h,a0,a1,horiz=True):
    g=Image.new('L',(w,h))
    for i in range(w if horiz else h):
        v=int(a0+(a1-a0)*i/((w if horiz else h)-1))
        if horiz: g.paste(v,(i,0,i+1,h))
        else: g.paste(v,(0,i,w,i+1))
    return g
def shadow_text(base,xy,txt,font,fill,anchor='la',sw=6):
    sh=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.text((xy[0]+4,xy[1]+6),txt,font=font,fill=(0,0,0,230),anchor=anchor)
    sh=sh.filter(ImageFilter.GaussianBlur(sw)); base.alpha_composite(sh)
    d=ImageDraw.Draw(base); d.text(xy,txt,font=font,fill=fill,anchor=anchor,stroke_width=3,stroke_fill=(10,10,16))
def tag(base,xy,txt,size=34):
    d=ImageDraw.Draw(base); f=F(size,'FiraSans-Bold.ttf'); b=d.textbbox(xy,txt,font=f)
    d.rectangle((b[0]-14,b[1]-8,b[2]+14,b[3]+10),fill=GOLD); d.text(xy,txt,font=f,fill=NAVY)

# A: gemi
im=cover('img/vandevelde.jpg',W,H,.35,.6,1.05); im=ImageEnhance.Contrast(im).enhance(1.15).convert('RGBA')
dark=Image.new('RGBA',(W,H),(8,10,20,255)); im=Image.composite(dark,im,grad(W,H,200,0).point(lambda v:min(255,v)))
tag(im,(60,90),"THESEUS'UN GEMİSİ")
shadow_text(im,(52,170),'AYNI',F(190),CREAM)
shadow_text(im,(52,355),'GEMİ Mİ?',F(190),GOLD)
im.convert('RGB').save('thumb/A.jpg',quality=92)

# B: genç / yaşlı Rembrandt
L=cover('img/remb_young.jpg',W//2,H,.5,.25,1.0); R=cover('img/remb_old.jpg',W//2,H,.5,.22,1.15)
im=Image.new('RGB',(W,H)); im.paste(L,(0,0)); im.paste(R,(W//2,0))
im=ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA')
bot=Image.new('RGBA',(W,H),(8,10,20,255)); im=Image.composite(bot,im,grad(W,H,0,235,False).point(lambda v:0 if v<90 else int((v-90)*1.5)))
d=ImageDraw.Draw(im); d.rectangle((W//2-4,0,W//2+4,H),fill=GOLD)
shadow_text(im,(W//2,560),'HÂLÂ SEN MİSİN?',F(132),CREAM,'mm')
tag(im,(40,40),'22 YAŞ',30); tag(im,(W-190,40),'63 YAŞ',30)
im.convert('RGB').save('thumb/B.jpg',quality=92)

# C: yaşlı yüz + gemi
face=cover('img/remb_old.jpg',W,H,.5,.2,1.6)
ship=cover('img/temeraire.jpg',W,H,.15,.45,1.2)
im=Image.composite(ship,face,grad(W,H,0,255).point(lambda v:0 if v<100 else min(255,int((v-100)*2.2))))
im=ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA')
dark=Image.new('RGBA',(W,H),(8,10,20,255)); im=Image.composite(dark,im,grad(W,H,0,215,False).point(lambda v:0 if v<110 else int((v-110)*2.0)))
shadow_text(im,(W//2,470),'SEN DE',F(120),CREAM,'mm')
shadow_text(im,(W//2,600),'BİR GEMİSİN',F(150),GOLD,'mm')
im.convert('RGB').save('thumb/C.jpg',quality=92)
sheet=Image.new('RGB',(W,H*3+40),(255,255,255))
for i,n in enumerate('ABC'): sheet.paste(Image.open('thumb/%s.jpg'%n),(0,i*(H+20)))
sheet.resize((640,(H*3+40)//2)).save('thumb/sheet.jpg',quality=85)
