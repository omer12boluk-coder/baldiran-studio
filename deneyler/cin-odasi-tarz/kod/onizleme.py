import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
F='/home/claude/baldiran-studio/uzun-video/theseus/fonts/'
A=ImageFont.truetype(F+'Anton-Regular.ttf',58); B=ImageFont.truetype(F+'FiraSans-SemiBold.ttf',34); R=ImageFont.truetype(F+'FiraSans-Regular.ttf',30)
T=[('noir','1. Noir silüet','Karanlık oda, tek lamba, siyah silüetler. Gizem havası; en kolay animasyon.'),
   ('kagit','2. Kâğıt kesik','Yırtık kâğıttan katmanlar, hafif gölge. El yapımı, sıcak.'),
   ('hamur','3. Oyun hamuru','Kil dokusu, parmak izi, kabarık şekiller. Stop-motion gibi.'),
   ('duz','4. Düz vektör','Sade renk blokları, uzun gölgeler. Modern anlatım videosu.'),
   ('suluboya','5. Mürekkep + suluboya','Kâğıda titrek mürekkep çizgisi, saydam boya. Kitap resmi.'),
   ('tebesir','6. Tebeşir tahtası','Kara tahtaya tebeşir çizimi. Ders anlatır gibi.')]
Wd=1080; navy=(14,18,32); gold=(222,178,92); cream=(239,230,212)
blocks=[]
hd=Image.new('RGB',(Wd,230),navy); d=ImageDraw.Draw(hd)
d.text((Wd//2,90),'ÇİN ODASI · 6 TARZ',font=ImageFont.truetype(F+'Anton-Regular.ttf',76),fill=gold,anchor='mm')
d.text((Wd//2,170),'Aynı sahne: kural kitabına bakan adam, kapı altından gelen kâğıt',font=R,fill=cream,anchor='mm')
blocks.append(hd)
for k,name,desc in T:
    im=Image.open(f'out_{k}.png').convert('RGB').resize((Wd,608),Image.LANCZOS)
    lab=Image.new('RGB',(Wd,170),navy); d=ImageDraw.Draw(lab)
    d.text((40,28),name.upper(),font=A,fill=gold)
    d.text((40,112),desc,font=R,fill=cream)
    blocks.append(im); blocks.append(lab)
    blocks.append(Image.new('RGB',(Wd,24),(8,10,18)))
Hh=sum(b.height for b in blocks); out=Image.new('RGB',(Wd,Hh)); y=0
for b in blocks: out.paste(b,(0,y)); y+=b.height
out.save('/mnt/project-files/baldiran/cin-odasi-tarz/tarz-secenekleri.jpg',quality=88)
print(out.size)
