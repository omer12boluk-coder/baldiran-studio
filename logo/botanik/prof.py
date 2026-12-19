from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import numpy as np
S=800; NAVY=(14,18,32); GOLD=(222,178,92); CREAM=(239,230,212)
k=Image.open('c5.jpg').convert('RGB')
def extract(im, paper=None, k1=30, k2=70, fill=None):
    a=np.asarray(im).astype(float)
    if paper is None: paper=np.median(a.reshape(-1,3),axis=0)
    d=np.sqrt(((a-paper)**2).sum(-1)); al=np.clip((d-k1)/(k2-k1),0,1)*255
    A=Image.fromarray(al.astype('uint8')).filter(ImageFilter.MedianFilter(3))
    o=im.convert('RGBA')
    if fill:  # çiçek içlerini doldur: kapanış (genişlet+daralt), boşlukları krem boya
        C=A.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
        ImageDraw.Draw(C).rectangle([0,int(im.size[1]*.47),im.size[0],im.size[1]],fill=0)  # yalnız çiçek bölgesi
        base=Image.new('RGBA',im.size,fill+(0,)); base.putalpha(C); o.putalpha(A); base.alpha_composite(o); o=base
    else: o.putalpha(A)
    # sağ alttaki komşu salkım parçalarını sil
    w,h=o.size; ImageDraw.Draw(o).rectangle([int(w*.72),int(h*.82),w,h],fill=(0,0,0,0))
    return o
def radial(ci,co,cy=.38):
    m=Image.new('L',(S,S),0); ImageDraw.Draw(m).ellipse([S*.5-S*.7,S*cy-S*.7,S*.5+S*.7,S*cy+S*.7],fill=255); m=m.filter(ImageFilter.GaussianBlur(170))
    return Image.composite(Image.new('RGB',(S,S),ci),Image.new('RGB',(S,S),co),m).convert('RGBA')
def ring(img,col,a=255,w=12,diamond=False):
    l=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(l); d.ellipse([w//2+4,w//2+4,S-w//2-4,S-w//2-4],outline=col+(a,),width=w)
    if diamond: d.polygon([(400,30),(414,44),(400,58),(386,44)],fill=GOLD+(255,))
    img.alpha_composite(l); return img
def fade_bottom(lay,y0,y1):
    a=np.asarray(lay.getchannel('A')).astype(float); h=a.shape[0]
    f=np.clip((y1-np.arange(h))/(y1-y0),0,1)[:,None]; lay.putalpha(Image.fromarray((a*f).astype('uint8'))); return lay
# tek şemsiye (Köhler, en üst orta salkım)
um=k.crop((770,20,1110,300))
# F1 kâğıt: orijinal kâğıt zemin, büyük şemsiye
paper=tuple(int(v) for v in np.median(np.asarray(k.crop((1300,700,1500,900))).reshape(-1,3),axis=0)); print('paper',paper)
f1=Image.new('RGBA',(S,S),paper+(255,)); u=extract(um,np.array(paper)); u=u.resize((int(u.width*1.9),int(u.height*1.9)),Image.LANCZOS); u=fade_bottom(u,int(u.height*.78),u.height)
f1.alpha_composite(u,((S-u.width)//2,150)); vig=radial((0,0,0),(90,70,40)); 
f1=ImageChops.multiply(f1.convert('RGB'),Image.blend(Image.new('RGB',(S,S),(255,255,255)),radial((255,255,255),(200,185,160)).convert('RGB'),1)).convert('RGBA'); f1=ring(f1,GOLD)
# F2 lacivert: bitki kâğıttan ayrılır, beyaz çiçek lacivertte parlar
f2=radial((44,58,92),NAVY); g=Image.new('RGBA',(S,S)); ImageDraw.Draw(g).ellipse([220,140,580,500],fill=GOLD+(70,)); f2.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
u2=extract(um,np.array(paper),fill=(246,240,226)); u2=ImageEnhance.Brightness(u2).enhance(1.15); u2=u2.resize((int(u2.width*1.9),int(u2.height*1.9)),Image.LANCZOS); u2=fade_bottom(u2,int(u2.height*.7),u2.height)
f2.alpha_composite(u2,((S-u2.width)//2,150)); f2=ring(f2,CREAM,90,3,True)
# F3 kırmızı tohum salkımı, lacivert
rs=k.crop((500,840,930,1230)); f3=radial((44,58,92),NAVY); u3=extract(rs,np.array(paper)); u3=u3.resize((int(u3.width*1.25),int(u3.height*1.25)),Image.LANCZOS); u3=fade_bottom(u3,int(u3.height*.72),u3.height)
f3.alpha_composite(u3,((S-u3.width)//2,170)); f3=ring(f3,GOLD,255,12)
for n,im in (('F1-kagit',f1),('F2-lacivert',f2),('F3-tohum',f3)): im.convert('RGB').save(n+'.png')
def circ(im,s):
    im=im.resize((s,s),Image.LANCZOS); m=Image.new('L',(s*4,s*4),0); ImageDraw.Draw(m).ellipse([0,0,s*4-1,s*4-1],fill=255); return im,m.resize((s,s),Image.LANCZOS)
sh=Image.new('RGB',(3*440+40,640),(27,29,34))
for i,n in enumerate(['F1-kagit','F2-lacivert','F3-tohum']):
    im=Image.open(n+'.png'); x=20+i*440; a,m=circ(im,420); sh.paste(a,(x,20),m)
    d=ImageDraw.Draw(sh); d.rounded_rectangle([x,460,x+205,620],10,fill=(15,15,15)); d.rounded_rectangle([x+215,460,x+420,620],10,fill=(255,255,255))
    for bx in (x,x+215):
        a,m=circ(im,98); sh.paste(a,(bx+20,491),m); a,m=circ(im,36); sh.paste(a,(bx+148,522),m)
sh.save('sheet.jpg',quality=88)
