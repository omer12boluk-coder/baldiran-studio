# Çin Odası kapakları, 10. tur (13 Ara gece): Ömer N1-N3'ün yazı tipini beğenmedi; Shorts rozetindeki aralıklı Cardo "BALDIRAN" logosunu kullan, yazıları küçült.
# Tablolar aynı; tüm yazı Cardo, aralıklı büyük harf, küçük ve sakin. Altın kutulu etiket yok.
# (9. tur notu:) (13 Ara): Ömer M1/M2'nin tablolarını beğendi; yazıyı ve üstteki çizimleri (balon, telefon) beğenmedi.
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


def aralikli(base, xy, txt, size, fill, track, anchor='l', font='Cardo-Regular.ttf', golge=True):
    f = F(size, font); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else (w if anchor == 'r' else 0)); y = xy[1]
    if golge:
        sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); xx = x
        for c in txt: d.text((xx + 2, y + 3), c, font=f, fill=(0, 0, 0, 220), anchor='ls'); xx += f.getlength(c) + track
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(base)
    for c in txt: d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + track
    return w
def logo(base, x=48, y=74, size=34):  # Shorts rozetindeki BALDIRAN
    aralikli(base, (x, y), 'BALDIRAN', size, CREAM + (225,), 7)
def soru(base, txt, y=640, size=64):
    w = aralikli(base, (W // 2, y), txt, size, CREAM + (255,), 5, 'm')
    ImageDraw.Draw(base).line((W // 2 - 60, y - size - 22, W // 2 + 60, y - size - 22), fill=GOLD + (220,), width=2)

dou = Image.open(SRC + '/dou.jpg').convert('RGB')
mag = ImageEnhance.Brightness(Image.open(SRC + '/magdalen.jpg').convert('RGB')).enhance(1.25)
_r, _g, _b = mag.split()
mag = Image.merge('RGB', (_r.point(lambda v: min(255, int(v * 1.06))), _g, _b.point(lambda v: int(v * .8))))

im = cover(dou.crop((0, 1750, 3049, 3300)), W, H, .42, .5, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.12).convert('RGBA'); im = alt_karart(im, 130, 1.4)
logo(im); soru(im, 'ARKASINDA KİM VAR?')
N1 = im.convert('RGB'); N1.save(OUT + '/O1.jpg', quality=92)

im = cover(mag.crop((40, 60, 1040, 900)), W, H, .5, .18, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.08).convert('RGBA'); im = alt_karart(im, 130, 1.4)
logo(im); soru(im, 'SENİ ANLIYOR MU?')
N2 = im.convert('RGB'); N2.save(OUT + '/O2.jpg', quality=92)

L = cover(mag.crop((60, 80, 760, 900)), W // 2, H, .55, .2, 1.0)
R = cover(dou.crop((600, 1800, 2300, 3300)), W // 2, H, .42, .35, 1.0)
im = Image.new('RGB', (W, H)); im.paste(L, (0, 0)); im.paste(R, (W // 2, 0))
im = ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA'); im = alt_karart(im, 125, 1.4)
ImageDraw.Draw(im).rectangle((W // 2 - 2, 0, W // 2 + 2, 540), fill=GOLD + (230,))  # yazının üstünde biter
logo(im); soru(im, 'SENİ ANLIYOR MU?')
aralikli(im, (W // 2 - 36, 74), 'SEN', 28, GOLD + (240,), 6, 'r'); aralikli(im, (W // 2 + 36, 74), 'YAPAY ZEKÂ', 28, GOLD + (240,), 6, 'l')
N3 = im.convert('RGB'); N3.save(OUT + '/O3.jpg', quality=92)

sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (x, ad) in enumerate([(N1, 'O1'), (N2, 'O2'), (N3, 'O3')]):
    y = i * (sh + 8); sheet.paste(x.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 50, 70, y + sh), fill=(0, 0, 0)); d.text((10, y + sh - 46), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet10.jpg', quality=90)
