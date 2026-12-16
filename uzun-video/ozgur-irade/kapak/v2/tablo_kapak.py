"""Özgür irade kapakları v3 (16 Ara): Ömer 'kapak gerçekten konuyla ilgili bir tablo olsun' dedi.
Tablo: Joseph Wright of Derby, Gezegen Modeli Üzerine Ders Veren Filozof (1766), kamu malı. Laplace'ın saat gibi işleyen evreni.
Çalıştırma: montaj klasöründen python3 ../kapak/v2/tablo_kapak.py <çıkış klasörü> [tablo.jpg]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FON = '../../theseus/fonts/'; W, H = 1280, 720
KREM = (242, 233, 214); ALTIN = (232, 186, 96)
OUT = sys.argv[1]; SRC = sys.argv[2] if len(sys.argv) > 2 else 'img/orrery.jpg'
src = Image.open(SRC).convert('RGB'); sw, sh = src.size; k = sw / 1280

def kirp(x0, y0, x1, y1):
    return src.crop(tuple(int(v * k) for v in (x0, y0, x1, y1))).resize((W, H), Image.LANCZOS)

def bant(im, ust, guc=235, oran=0.42):
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    for y in range(H):
        u = y / H if ust else 1 - y / H
        t = max(0.0, 1 - u / oran); d.line([(0, y), (W, y)], fill=int(guc * t ** 1.5))
    return Image.composite(Image.new('RGB', (W, H), (8, 6, 4)), im, g)

def yazi(im, parcalar, y, boy, aralik=6):
    """parcalar: [(metin, renk)], tek satır, ortalı, harf aralıklı."""
    f = ImageFont.truetype(FON + 'Cardo-Bold.ttf', boy)
    d0 = ImageDraw.Draw(im)
    gen = sum(sum(d0.textlength(c, font=f) + aralik for c in m) for m, _ in parcalar) - aralik
    x = (W - gen) / 2
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd, td = ImageDraw.Draw(gl), ImageDraw.Draw(tx)
    for m, renk in parcalar:
        for c in m:
            gd.text((x + 4, y + 5), c, font=f, fill=(0, 0, 0, 235)); td.text((x, y), c, font=f, fill=renk + (255,))
            x += d0.textlength(c, font=f) + aralik
    im = im.convert('RGBA'); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(tx)
    return im.convert('RGB')

def hazirla(im):
    im = ImageEnhance.Contrast(im).enhance(1.1); return ImageEnhance.Color(im).enhance(1.05)

# A: çocukların ışıktaki yüzleri ve halkalar; altta "SEÇEN KİM?"
a = hazirla(kirp(250, 250, 1090, 723)); a = bant(a, ust=False, oran=0.40)
a = yazi(a, [('SEÇEN ', KREM), ('KİM?', ALTIN)], 548, 132, 8)
a.save(os.path.join(OUT, 'kapak-A-secen-kim.jpg'), quality=93)

# C: bütün tablo, sağ alt karanlıkta "HER ŞEY BELLİ Mİ?"
c = hazirla(kirp(0, 40, 1280, 760)); c = bant(c, ust=False, oran=0.34)
c = yazi(c, [('HER ŞEY ', KREM), ('BELLİ Mİ?', ALTIN)], 572, 112, 5)
c.save(os.path.join(OUT, 'kapak-C-her-sey.jpg'), quality=93)
print('tamam')
