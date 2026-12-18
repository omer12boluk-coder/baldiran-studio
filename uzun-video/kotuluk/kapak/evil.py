import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H=1280,720; E=lambda k,v: float(os.environ.get(k,v))
rng=np.random.default_rng(3)
# boyalı kırmızı zemin
def blot(sc,amp):
    n=rng.random((H//sc+2,W//sc+2)); im=Image.fromarray((n*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
    return (np.array(im)/255.0-0.5)*amp
base=np.zeros((H,W,3)); col=np.array([150,24,22.])
v=blot(90,0.35)+blot(25,0.18)+blot(6,0.10)+rng.normal(0,0.03,(H,W))
y,x=np.mgrid[0:H,0:W]; r=np.sqrt(((x-W/2)/(W*0.62))**2+((y-H*0.45)/(H*0.7))**2)
shade=np.clip(1.15-0.55*r,0.45,1.15)
bg=np.clip(col[None,None,:]*(1+v)[...,None]*shade[...,None],0,255).astype(np.uint8)
bg=Image.fromarray(bg).convert('RGBA')
# fırça harfler
f=ImageFont.truetype('pm.ttf',int(E('FS',430)))
tl=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(tl)
INK=(26,8,8,245)
def put(ch,cx,top,rot=0,ff=None):
    ff=ff or f
    l=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(l).text((cx,top),ch,font=ff,fill=INK,anchor='mt',stroke_width=int(E('SW',10)),stroke_fill=INK)
    if rot: l=l.rotate(rot,center=(cx,top+200),resample=Image.BICUBIC)
    tl.alpha_composite(l)
put('K',E('KX',175),E('KY',20),2)
f2=ImageFont.truetype('pm.ttf',int(E('FS2',430)))
put('T',E('TX',800),E('TY',30),-2,f2)
put('Ü',E('UX',1075),E('UY',25),1,f2)
if E('OHEAD',0)==0: put('Ö',E('OX',470),E('OY',25),0,ImageFont.truetype('pm.ttf',int(E('FS3',430))))
elif E('OHEAD',0)==2:
    m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m); cx,cy,rx,ry,t=E('RCX',560),E('RCY',290),E('RX',195),E('RY',200),E('RT',58)
    rm=Image.new('L',(W,H),0); rd=ImageDraw.Draw(rm); rd.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=255); rd.ellipse((cx-rx+t,cy-ry+t,cx+rx-t,cy+ry-t),fill=0)
    rm=rm.rotate(E('ROT',0),center=(cx,cy),resample=Image.BICUBIC); m.paste(255,(0,0),rm)
    R,g,dy,dcx=E('DR',33),E('DG',62),E('DY',45),E('DCX',cx)
    for k in (-1,1): md.ellipse((dcx+k*g-R,dy-R,dcx+k*g+R,dy+R),fill=255)
    mb=np.array(m.filter(ImageFilter.GaussianBlur(7))).astype(float)
    nz=np.array(Image.fromarray((rng.random((H//8,W//8))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(float)
    m=Image.fromarray(((mb+ (nz-128)*0.28)>128).astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(1.2)); tl.paste(Image.new('RGBA',(W,H),INK),(0,0),m)
else:
    dd=ImageDraw.Draw(tl); cx,cy,R,g=E('DX',590),E('DY',85),E('DR',34),E('DG',60)
    for k in (-1,1): dd.ellipse((cx+k*g-R,cy-R*1.05,cx+k*g+R,cy+R*0.95),fill=INK)
# fırça dokusu: harf alfa'sını kırık yap
a=np.array(tl); al=a[...,3].astype(float)
streak=np.array(Image.fromarray((rng.random((H,W//3))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur((0,1))))/255
al=al*np.clip(0.75+0.5*streak,0,1); a[...,3]=al.astype(np.uint8)
bg=Image.alpha_composite(bg,Image.fromarray(a))
# büst
dem=Image.open('demon_r.png'); dem=dem.crop(dem.getbbox())
bust=dem.crop((0,0,dem.width,int(dem.height*E('CROP',0.66))))
sc=E('BH',800)/bust.height; bust=bust.resize((int(bust.width*sc),int(bust.height*sc)),Image.LANCZOS)
bust=ImageEnhance.Sharpness(bust).enhance(1.6)
bx=int(E('HC',520)-bust.width*0.30); by=int(H-bust.height+E('BY',0))
P=80; dp=Image.new('RGBA',(bust.width+2*P,bust.height+2*P),(0,0,0,0)); dp.paste(bust,(P,P))
al=dp.split()[3]; sh=Image.new('RGBA',dp.size,(0,0,0,0)); sh.putalpha(al.point(lambda v:v*200//255)); sh=sh.filter(ImageFilter.GaussianBlur(28))
tmp=Image.new('RGBA',(W,H),(0,0,0,0)); tmp.paste(sh,(bx+12-P,by+8-P),sh); bg=Image.alpha_composite(bg,tmp)
bg.paste(bust,(bx,by),bust)
# boya grenli üst doku
g=Image.fromarray(np.clip(128+rng.normal(0,10,(H,W)),0,255).astype(np.uint8)).convert('RGB')
out=Image.blend(bg.convert('RGB'),g,0.06)
out.save(os.environ.get('OUT','E1.jpg'),quality=92)
