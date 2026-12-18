import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
exec(open('thumb.py').read().split('# --- A')[0])
def redbg():
    bg=Image.new('RGBA',(W,H),(120,14,16,255))
    bg=glow(bg,640,330,420,(200,40,30),150)
    tex=Image.effect_noise((W,H),40).convert('L').point(lambda v:v//6)
    return Image.composite(bg,Image.new('RGBA',(W,H),(60,5,8,255)),Image.eval(tex,lambda v:255-v*2))
bg=redbg(); dr=ImageDraw.Draw(bg)
import os, math
MODE=os.environ.get('MODE','arc'); AMP=float(os.environ.get('AMP','45'))
tl=Image.new('RGBA',(W,H+200),(0,0,0,0)); TR=int(os.environ.get('TR','0')); ff=font(int(os.environ.get('FS','400'))); dd=ImageDraw.Draw(tl)
ws=[dd.textlength(c,font=ff) for c in 'KÖTÜ']; GM=int(os.environ.get('GM','0')); tot=sum(ws)+TR*3+GM; cx=W/2-tot/2
x0=int(cx)
for c,w_ in zip('KÖTÜ',ws):
    dd.text((cx,130),c,font=ff,fill=(14,6,6),anchor='la'); cx+=w_+TR+(GM if c=='Ö' else 0)
    if c=='Ö': GAPC=cx-TR//2-GM//2
x1=int(cx-TR)
SQ=float(os.environ.get('SQ','1')); tl2=Image.new('RGBA',tl.size,(0,0,0,0)); tl2.paste(tl.resize((W,int(tl.height*SQ)),Image.LANCZOS),(0,int(130*(1-SQ)))); tl=tl2
ta=np.array(tl); out=np.zeros_like(ta); 
for xx in range(W):
    t=(xx-x0)/(x1-x0)
    if MODE=='arc': dy=-AMP*math.sin(math.pi*min(max(t,0),1))+AMP*0.5+float(os.environ.get("OFF","30"))
    else: dy=AMP*math.sin(2*math.pi*t)+30
    out[:,xx]=np.roll(ta[:,xx],int(round(dy)),axis=0)
tl=Image.fromarray(out).crop((0,100,W,H+100)); bg=Image.alpha_composite(bg,tl)
bb=dr.textbbox((W//2,30),'KÖTÜ',font=font(400),anchor='mt'); print('yazi',bb)
d=dem.resize((int(dem.width*500/dem.height),int(os.environ.get("DH","500"))),Image.LANCZOS)
a=np.array(d); fade=np.ones(d.width); a[...,3]=(a[...,3]*fade[None,:]).astype(np.uint8); d=Image.fromarray(a)
x=int(GAPC-d.width*float(os.environ.get('HX','0.32'))); y=H-d.height-12
P=80; dp=Image.new('RGBA',(d.width+2*P,d.height+2*P),(0,0,0,0)); dp.paste(d,(P,P))
sh=shadow(dp,blur=25,a=230); tmp=Image.new('RGBA',(W,H),(0,0,0,0)); tmp.paste(sh,(x+14-P,y+10-P),sh); bg=Image.alpha_composite(bg,tmp); bg.paste(d,(x,y),d)
bg=vignette(bg,0.9); bg.convert('RGB').save(os.environ.get('OUT','B7.jpg'),quality=92)
