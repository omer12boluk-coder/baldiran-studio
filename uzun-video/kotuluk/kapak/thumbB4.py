from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
exec(open('thumbB.py').read().split('# B2')[0].split("exec(")[0]) if False else None
def redbg():
    bg=Image.new('RGBA',(W,H),(120,14,16,255))
    bg=glow(bg,640,300,420,(200,40,30),150)
    tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
    return Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
bg=redbg()
d=dem.resize((int(dem.width*800/dem.height),740),Image.LANCZOS)
a=np.array(d); fade=np.clip(np.arange(d.width)/90,0,1); a[...,3]=(a[...,3]*fade[None,:]).astype(np.uint8); d=Image.fromarray(a)
x=W//2-d.width//2+30; y=-15
bg.alpha_composite(shadow(d,blur=25,a=240),(x+14,y+10)); bg.paste(d,(x,y),d)
bg=vignette(bg,0.9); dr=ImageDraw.Draw(bg)
dr.text((W//2,H+22),'KÖTÜ',font=font(370),fill=(239,230,212),stroke_width=12,stroke_fill=(10,4,4),anchor='md')
bg.convert('RGB').save('B4.jpg',quality=92)
bg.convert('RGB').resize((320,180),Image.LANCZOS).save('B4_kucuk.jpg')
