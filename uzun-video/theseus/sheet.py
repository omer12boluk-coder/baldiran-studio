import os,sys
from PIL import Image,ImageDraw,ImageFont
keys=sorted(k[:-4] for k in os.listdir('img') if k.endswith('.jpg'))
f=ImageFont.truetype('fonts/FiraSans-Bold.ttf',22); fs=ImageFont.truetype('fonts/FiraSans-Regular.ttf',13)
TW,TH=600,460
for part in range(2):
    ks=keys[part*14:(part+1)*14]
    sh=Image.new('RGB',(TW*4,TH*4),(30,30,30))
    for i,k in enumerate(ks):
        im=Image.open(f'img/{k}.jpg').convert('RGB'); W0,H0=im.size
        s=min(TW/W0,(TH-30)/H0); im=im.resize((int(W0*s),int(H0*s)))
        d=ImageDraw.Draw(im)
        for j in range(1,10):
            x=im.width*j/10; y=im.height*j/10
            d.line((x,0,x,im.height),fill=(255,255,0),width=1); d.line((0,y,im.width,y),fill=(255,255,0),width=1)
            d.text((x+2,2),str(j),font=fs,fill=(255,255,0)); d.text((2,y+1),str(j),font=fs,fill=(0,255,255))
        x0=(i%4)*TW; y0=(i//4)*TH
        sh.paste(im,(x0,y0+30)); ImageDraw.Draw(sh).text((x0+4,y0+3),f'{k} {W0}x{H0}',font=f,fill=(255,255,255))
    sh.save(f'sheet{part}.jpg',quality=80)
