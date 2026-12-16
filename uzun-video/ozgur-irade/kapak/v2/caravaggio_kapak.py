"""Özgür irade kapakları v4 (16 Ara): Caravaggio, Aziz Matta'nın Çağrılışı (1599-1600), kamu malı.
Işık huzmesi ve uzanan el; Matta kendini gösteriyor: "Ben mi?" Seçen mi, seçilen mi: videonun sorusu.
Çalıştırma: python3 caravaggio_kapak.py <çıkış klasörü> <tablo.jpg (Commons 1920px)>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FON = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../theseus/fonts/'); W, H = 1280, 720
KREM = (242, 233, 214); ALTIN = (232, 186, 96)
OUT = sys.argv[1]; src = Image.open(sys.argv[2]).convert('RGB'); k = src.size[0] / 960

def kirp(x0, y0, x1, y1):
    return src.crop(tuple(int(v * k) for v in (x0, y0, x1, y1))).resize((W, H), Image.LANCZOS)

def bant(im, ust, guc=230, oran=0.40):
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    for y in range(H):
        u = y / H if ust else 1 - y / H
        t = max(0.0, 1 - u / oran); d.line([(0, y), (W, y)], fill=int(guc * t ** 1.5))
    return Image.composite(Image.new('RGB', (W, H), (8, 6, 4)), im, g)

def yazi(im, parcalar, y, boy, aralik=6, font='Cardo-Bold.ttf', x=None):
    f = ImageFont.truetype(FON + font, boy); d0 = ImageDraw.Draw(im)
    gen = sum(sum(d0.textlength(c, font=f) + aralik for c in m) for m, _ in parcalar) - aralik
    x = (W - gen) / 2 if x is None else x
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd, td = ImageDraw.Draw(gl), ImageDraw.Draw(tx)
    for m, renk in parcalar:
        for c in m:
            gd.text((x + 4, y + 5), c, font=f, fill=(0, 0, 0, 240)); td.text((x, y), c, font=f, fill=renk + (255,))
            x += d0.textlength(c, font=f) + aralik
    im = im.convert('RGBA'); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(tx)
    return im.convert('RGB')

def hazirla(im, isik=1.0):
    im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Brightness(im).enhance(isik)
    return ImageEnhance.Color(im).enhance(1.05)

# M1: Matta kendini gösteriyor, uzanan el sağda; altta "BEN Mİ?"
m1 = hazirla(kirp(190, 330, 790, 667), 1.12); m1 = bant(m1, ust=False, oran=0.36)
m1 = yazi(m1, [('BEN ', KREM), ('Mİ?', ALTIN)], 556, 140, 10)
m1.save(os.path.join(OUT, 'kapak-M1-ben-mi.jpg'), quality=93)

# M2: aynı kadraj, Anton ile (telefonda okunurluk karşılaştırması)
m2 = hazirla(kirp(190, 330, 790, 667), 1.12); m2 = bant(m2, ust=False, oran=0.42)
m2 = yazi(m2, [('BEN ', KREM), ('Mİ?', ALTIN)], 492, 170, 6, 'Anton-Regular.ttf')
m2.save(os.path.join(OUT, 'kapak-M2-ben-mi-anton.jpg'), quality=93)

# M3: geniş: pencere ışığı ve huzme de görünür; altta "SEÇEN KİM?"
m3 = hazirla(kirp(130, 190, 960, 657), 1.08); m3 = bant(m3, ust=False, oran=0.34)
m3 = yazi(m3, [('SEÇEN ', KREM), ('KİM?', ALTIN)], 562, 128, 8)
m3.save(os.path.join(OUT, 'kapak-M3-secen-kim.jpg'), quality=93)
print('tamam')
