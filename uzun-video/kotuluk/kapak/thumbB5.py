from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
def redbg():
    bg=Image.new('RGBA',(W,H),(120,14,16,255))
    bg=glow(bg,640,330,440,(205,45,32),160)
    tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
    return Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
bg=redbg(); dr=ImageDraw.Draw(bg); f=font(450); top=95
GAP_L,GAP_R=505,845
dr.text((GAP_L,top),'KÖ',font=f,fill=(16,6,6),anchor='ra')
dr.text((GAP_R,top),'TÜ',font=f,fill=(16,6,6),anchor='la')
d=dem.resize((int(dem.width*690/dem.height),650),Image.LANCZOS)
a=np.array(d); fade=np.clip(np.arange(d.width)/90,0,1); a[...,3]=(a[...,3]*fade[None,:]).astype(np.uint8); d=Image.fromarray(a)
x=(GAP_L+GAP_R)//2-int(d.width*0.36); y=H-d.height+20
bg.alpha_composite(shadow(d,blur=25,a=240),(x+14,y+10)); bg.paste(d,(x,y),d)
bg=vignette(bg,0.85); bg.convert('RGB').save('B5.jpg',quality=92)
