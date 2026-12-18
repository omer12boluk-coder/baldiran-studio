from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
def redbg():
    bg=Image.new('RGBA',(W,H),(120,14,16,255))
    bg=glow(bg,640,330,420,(200,40,30),150)
    tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
    return Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
bg=redbg(); dr=ImageDraw.Draw(bg)
dr.text((W//2,22),'KÖTÜ',font=font(445),fill=(14,6,6),anchor='mt')
bb=dr.textbbox((W//2,22),'KÖTÜ',font=font(445),anchor='mt'); print('yazi',bb)
d=dem.resize((int(dem.width*500/dem.height),545),Image.LANCZOS)
a=np.array(d); fade=np.ones(d.width); a[...,3]=(a[...,3]*fade[None,:]).astype(np.uint8); d=Image.fromarray(a)
x=W//2-int(d.width*0.45); y=H-d.height-12
P=80; dp=Image.new('RGBA',(d.width+2*P,d.height+2*P),(0,0,0,0)); dp.paste(d,(P,P))
sh=shadow(dp,blur=25,a=230); tmp=Image.new('RGBA',(W,H),(0,0,0,0)); tmp.paste(sh,(x+14-P,y+10-P),sh); bg=Image.alpha_composite(bg,tmp); bg.paste(d,(x,y),d)
bg=vignette(bg,0.9); bg.convert('RGB').save('B10.jpg',quality=92)
