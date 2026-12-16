"""Özgür irade kapakları v2 (16 Ara): videodaki görsellerden. Çalıştırma: montaj klasöründen python3 ../kapak/v2/kapak.py <çıkış klasörü>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, '.')
FON = '../../theseus/fonts/'
W, H = 1280, 720; KREM = (239, 230, 212); ALTIN = (222, 178, 92)
OUT = sys.argv[1]

def golge_yazi(im, satirlar, x, y, boy, sag=False, aralik=1.0):
    f = ImageFont.truetype(FON + 'Anton-Regular.ttf', boy)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd, td = ImageDraw.Draw(sh), ImageDraw.Draw(tx)
    yy = y
    for metin, renk in satirlar:
        w = td.textlength(metin, font=f); xx = x - w if sag else x
        sd.text((xx + 5, yy + 6), metin, font=f, fill=(0, 0, 0, 230)); td.text((xx, yy), metin, font=f, fill=renk + (255,))
        yy += int(boy * aralik)
    im = im.convert('RGBA'); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(tx)
    return im.convert('RGB')

def karart(im, taraf, guc=200, bas=0.0, son=0.6):
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    for x in range(W):
        u = x / W if taraf == 'sol' else 1 - x / W
        t = max(0.0, min(1.0, (son - u) / (son - bas)))
        d.line([(x, 0), (x, H)], fill=int(guc * t ** 1.4))
    return Image.composite(Image.new('RGB', (W, H), (6, 5, 4)), im, g)

# 1) bilardo: geleceği bilinen rota
b = Image.open('k3d/bilardo_a/0085.png').convert('RGB')
b = b.crop((40, 0, 960, 518)).resize((W, H), Image.LANCZOS)
b = ImageEnhance.Contrast(b).enhance(1.12)
b = golge_yazi(b, [('SEÇEN', KREM), ('KİM?', ALTIN)], W - 50, 10, 165, sag=True, aralik=0.98)
b.save(os.path.join(OUT, 'kapak-1-bilardo.jpg'), quality=92)

# 2) Wright of Derby, gezegen modeli: ışıktaki yüz
o = Image.open('img/orrery.jpg').convert('RGB'); ow, oh = o.size
kx = lambda v: int(v * ow / 6527); ky = lambda v: int(v * oh / 4581)
o = o.crop((kx(2500), ky(1950), kx(4200), ky(2906))).resize((W, H), Image.LANCZOS)
o = ImageEnhance.Contrast(o).enhance(1.08)
o = karart(o, 'sag', 215, 0.0, 0.62)
o = golge_yazi(o, [('SEÇEN', KREM), ('KİM?', ALTIN)], W - 60, 60, 170, sag=True, aralik=0.98)
o.save(os.path.join(OUT, 'kapak-2-tablo.jpg'), quality=92)

# 3) noir: telefon ışığındaki adam
from noir_sahne import SAHNE
import numpy as np
n = Image.fromarray(SAHNE['telefon'](2.5, 40.0, {'dokun': 2.2})).resize((W, H), Image.LANCZOS)
n = n.crop((0, 40, 1200, 40 + 675)).resize((W, H), Image.LANCZOS)
n = ImageEnhance.Brightness(n).enhance(1.25)
n = golge_yazi(n, [('SEN Mİ', KREM), ('SEÇTİN?', ALTIN)], W - 50, 20, 150, sag=True, aralik=0.98)
n.save(os.path.join(OUT, 'kapak-3-noir.jpg'), quality=92)
print('tamam')
