import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
bg=Image.new('RGBA',(W,H),(120,14,16,255))
bg=glow(bg,640,330,420,(200,40,30),150)
tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
bg=Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
DH=int(os.environ.get('DH','760'))
d=dem.resize((int(dem.width*DH/dem.height),DH),Image.LANCZOS)
x=W//2-d.width//2+int(os.environ.get('DX','0')); y=H-d.height+int(os.environ.get('DY','30'))
P=80; dp=Image.new('RGBA',(d.width+2*P,d.height+2*P),(0,0,0,0)); dp.paste(d,(P,P))
sh=shadow(dp,blur=25,a=230); tmp=Image.new('RGBA',(W,H),(0,0,0,0)); tmp.paste(sh,(x+14-P,y+10-P),sh); bg=Image.alpha_composite(bg,tmp)
bg.paste(d,(x,y),d)
bg=vignette(bg,0.9)
# yazı önde, siyah; arkasına yumuşak gölge
f=font(int(os.environ.get('FS','420'))); TY=int(os.environ.get('TY','700'))
tl=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(tl).text((W//2,TY),'KÖTÜ',font=f,fill=(0,0,0,200),anchor='md')
bg=Image.alpha_composite(bg,tl.filter(ImageFilter.GaussianBlur(18)))
dr=ImageDraw.Draw(bg); dr.text((W//2,TY),'KÖTÜ',font=f,fill=(16,6,6),anchor='md')
print(dr.textbbox((W//2,TY),'KÖTÜ',font=f,anchor='md'))
bg.convert('RGB').save(os.environ.get('OUT','B12.jpg'),quality=92)
