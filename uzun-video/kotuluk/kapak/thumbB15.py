import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
bg=Image.new('RGBA',(W,H),(120,14,16,255))
bg=glow(bg,640,330,420,(200,40,30),150)
tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
bg=Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
dr=ImageDraw.Draw(bg); f=font(int(os.environ.get('FS','330')))
TXX=int(os.environ.get('TXX','640')); dr.text((TXX,int(os.environ.get('TT','8'))),'KÖTÜ',font=f,fill=(18,8,8),anchor='mt')
print(dr.textbbox((TXX,int(os.environ.get('TT','8'))),'KÖTÜ',font=f,anchor='mt'))
gc=int(os.environ.get('GC','661'))
DH=int(os.environ.get('DH','760'))
d=dem.resize((int(dem.width*DH/dem.height),DH),Image.LANCZOS)
x=int(gc-d.width*float(os.environ.get('HX','0.42'))); y=H-d.height+int(os.environ.get('DY','50'))
P=80; dp=Image.new('RGBA',(d.width+2*P,d.height+2*P),(0,0,0,0)); dp.paste(d,(P,P))
sh=shadow(dp,blur=25,a=230); tmp=Image.new('RGBA',(W,H),(0,0,0,0)); tmp.paste(sh,(x+14-P,y+10-P),sh); bg=Image.alpha_composite(bg,tmp)
bg.paste(d,(x,y),d)
bg=vignette(bg,0.9); bg.convert('RGB').save(os.environ.get('OUT','B11.jpg'),quality=92)

