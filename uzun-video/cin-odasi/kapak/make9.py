# Çin Odası kapakları, 9. tur (13 Ara): Ömer M1/M2'nin tablolarını beğendi; yazıyı ve üstteki çizimleri (balon, telefon) beğenmedi.
# Ölçü: Theseus kapağı (tablo kendi renginde, altta koyu geçiş, krem Anton yazı + koyu kontur ve gölge, altın etiket, altın ayırıcı).
# N1 Dou'nun mum ışığındaki adamı "ARKASINDA KİM VAR?", N2 La Tour'un Magdalena'sı "SENİ ANLIYOR MU?",
# N3 Theseus B gibi ikiye bölünmüş: solda soran (Magdalena), sağda cevaplayan (odadaki adam).
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
SRC, OUT = sys.argv[1], sys.argv[2]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212); NAVY = (14, 18, 32)
F = lambda s, n='Anton-Regular.ttf': ImageFont.truetype(FD + n, s)
def cover(im, w, h, fx=.5, fy=.5, zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def grad(w, h, a0, a1, horiz=True):
    g = Image.new('L', (w, h)); n = w if horiz else h
    for i in range(n):
        v = int(a0 + (a1 - a0) * i / (n - 1))
        g.paste(v, (i, 0, i + 1, h) if horiz else (0, i, w, i + 1))
    return g
def shadow_text(base, xy, txt, font, fill, anchor='la', sw=6):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((xy[0] + 4, xy[1] + 6), txt, font=font, fill=(0, 0, 0, 230), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sw)))
    ImageDraw.Draw(base).text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=3, stroke_fill=(10, 10, 16))
def tag(base, xy, txt, size=32):
    d = ImageDraw.Draw(base); f = F(size, 'FiraSans-Bold.ttf'); b = d.textbbox(xy, txt, font=f)
    d.rectangle((b[0] - 14, b[1] - 8, b[2] + 14, b[3] + 10), fill=GOLD); d.text(xy, txt, font=f, fill=NAVY)
def alt_karart(im, bas=90, k=1.5):
    bot = Image.new('RGBA', (W, H), (8, 10, 20, 255))
    return Image.composite(bot, im, grad(W, H, 0, 235, False).point(lambda v: 0 if v < bas else min(255, int((v - bas) * k))))
def sigdir(txt, boy, maxw=1180):
    f = F(boy)
    while f.getlength(txt) > maxw: boy -= 4; f = F(boy)
    return f

dou = Image.open(SRC + '/dou.jpg').convert('RGB')
mag = ImageEnhance.Brightness(Image.open(SRC + '/magdalen.jpg').convert('RGB')).enhance(1.25)
_r, _g, _b = mag.split()  # taramadaki mor kaymayı ılıt
mag = Image.merge('RGB', (_r.point(lambda v: min(255, int(v * 1.06))), _g, _b.point(lambda v: int(v * .8))))

# N1
im = cover(dou.crop((0, 1750, 3049, 3300)), W, H, .42, .5, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.12).convert('RGBA'); im = alt_karart(im, 100, 1.6)
tag(im, (44, 40), 'YAPAY ZEKÂ')
shadow_text(im, (W // 2, 590), 'ARKASINDA KİM VAR?', sigdir('ARKASINDA KİM VAR?', 132), CREAM, 'mm')
N1 = im.convert('RGB'); N1.save(OUT + '/N1.jpg', quality=92)

# N2
im = cover(mag.crop((40, 60, 1040, 900)), W, H, .5, .18, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.08).convert('RGBA'); im = alt_karart(im, 95, 1.6)
tag(im, (44, 40), 'YAPAY ZEKÂ')
shadow_text(im, (W // 2, 590), 'SENİ ANLIYOR MU?', sigdir('SENİ ANLIYOR MU?', 132), CREAM, 'mm')
N2 = im.convert('RGB'); N2.save(OUT + '/N2.jpg', quality=92)

# N3: ikiye bölünmüş
L = cover(mag.crop((60, 80, 760, 900)), W // 2, H, .55, .2, 1.0)
R = cover(dou.crop((600, 1800, 2300, 3300)), W // 2, H, .42, .35, 1.0)
im = Image.new('RGB', (W, H)); im.paste(L, (0, 0)); im.paste(R, (W // 2, 0))
im = ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA'); im = alt_karart(im, 90, 1.5)
ImageDraw.Draw(im).rectangle((W // 2 - 4, 0, W // 2 + 4, H), fill=GOLD)
shadow_text(im, (W // 2, 590), 'SENİ ANLIYOR MU?', sigdir('SENİ ANLIYOR MU?', 132), CREAM, 'mm')
tag(im, (40, 40), 'SEN', 30); f = F(30, 'FiraSans-Bold.ttf'); tw = f.getlength('YAPAY ZEKÂ'); tag(im, (W - 40 - tw, 40), 'YAPAY ZEKÂ', 30)
N3 = im.convert('RGB'); N3.save(OUT + '/N3.jpg', quality=92)

sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (x, ad) in enumerate([(N1, 'N1'), (N2, 'N2'), (N3, 'N3')]):
    y = i * (sh + 8); sheet.paste(x.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 50, 70, y + sh), fill=(0, 0, 0)); d.text((10, y + sh - 46), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet9.jpg', quality=90)
