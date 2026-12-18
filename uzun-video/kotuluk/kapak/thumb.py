from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
W,H=1280,720
dem=Image.open('demon_r.png').convert('RGBA')
dem=dem.crop(dem.getbbox())
AN='Anton-400-latin-ext.ttf'; AL='Anton-400-latin.ttf'
def font(sz,f=AL): return ImageFont.truetype(f,sz)
def glow(bg,cx,cy,r,col,a):
    g=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(g)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col+(a,)); g=g.filter(ImageFilter.GaussianBlur(r/2.2))
    return Image.alpha_composite(bg,g)
def vignette(bg,s=0.75):
    y,x=np.mgrid[0:H,0:W]; r=np.sqrt(((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2)
    m=np.clip(1-(r-0.6)*s,0.35,1)[...,None]; a=np.array(bg).astype(float); a[...,:3]*=m
    return Image.fromarray(a.astype(np.uint8))
def shadow(im,off=(0,0),blur=18,a=200):
    al=im.split()[3]; sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(al.point(lambda v:v*a//255))
    return sh.filter(ImageFilter.GaussianBlur(blur))
def place(bg,im,x,y,sh=True):
    if sh: bg.alpha_composite(shadow(im),(x+10,y+10)) if x>=0 and y>=0 else None
    bg.paste(im,(x,y),im); return bg
def text(d,xy,s,f,fill,stroke=0,sc=(0,0,0),anchor='la'):
    d.text(xy,s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sc,anchor=anchor)

# --- A: koyu, "KÖTÜ MÜ?"
bg=Image.new('RGBA',(W,H),(14,18,32,255))
bg=glow(bg,930,330,330,(150,20,30),170)
d=dem.resize((int(dem.width*900/dem.height),900),Image.LANCZOS)
bg.alpha_composite(shadow(d),(560,-40)); bg.paste(d,(540,-60),d)
bg=vignette(bg)
dr=ImageDraw.Draw(bg)
text(dr,(60,95),'KÖTÜ',font(250),(239,230,212),6,(0,0,0))
text(dr,(64,385),'MÜ?',font(250),(222,178,92),6,(0,0,0))
bg.convert('RGB').save('A.jpg',quality=92)

# --- B: kırmızı, "KÖTÜ" arkada, iblis önde
bg=Image.new('RGBA',(W,H),(120,14,16,255))
bg=glow(bg,640,330,420,(200,40,30),150)
tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
bg=Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
dr=ImageDraw.Draw(bg)
text(dr,(W//2,40),'KÖTÜ',font(560),(18,8,8),0,anchor='mt')
d=dem.resize((int(dem.width*760/dem.height),760),Image.LANCZOS)
bg.alpha_composite(shadow(d,blur=25,a=230),(W//2-d.width//2+12,H-d.height+60)); bg.paste(d,(W//2-d.width//2,H-d.height+50),d)
bg=vignette(bg,0.9)
bg.convert('RGB').save('B.jpg',quality=92)

# --- C: koyu, sadece "KÖTÜ" + yüz yakın
bg=Image.new('RGBA',(W,H),(10,10,14,255))
bg=glow(bg,880,300,300,(222,178,92),90)
d=dem.resize((int(dem.width*1250/dem.height),1250),Image.LANCZOS)
bg.alpha_composite(shadow(d),(480,-40)); bg.paste(d,(470,-50),d)
bg=vignette(bg)
dr=ImageDraw.Draw(bg)
text(dr,(55,180),'KÖTÜ',font(330),(222,178,92),7,(0,0,0))
text(dr,(62,555),'DOĞULMAZ MI?',font(92,AN),(239,230,212),4,(0,0,0))
bg.convert('RGB').save('C.jpg',quality=92)
# small preview (mobile size)
for n in 'ABC':
    Image.open(n+'.jpg').resize((320,180),Image.LANCZOS).save(n+'_kucuk.jpg')
