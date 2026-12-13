# Çin Odası kapakları, 11. tur (13 Ara gece): Ömer: "Baldıran yazma, yapay zekâ yaz, aynı fontta, tabloyu değiştir."
# Sol üstte aralıklı Cardo "YAPAY ZEKÂ", altta küçük Cardo soru. Yeni tablolar: Rembrandt 1659, Antonello Aziz Jerome (odadaki adam), Dürer 1500.
# (10. tur notu:) Çin Odası kapakları, 10. tur (13 Ara gece): Ömer N1-N3'ün yazı tipini beğenmedi; Shorts rozetindeki aralıklı Cardo "BALDIRAN" logosunu kullan, yazıları küçült.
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


def ust(base, txt='YAPAY ZEKÂ'):
    aralikli(base, (48, 74), txt, 34, CREAM + (235,), 7)
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "montaj", "img")
out = []

# P1 Rembrandt 1659: bize bakan yüz
rem = Image.open(SRC + '/rembrandt1659.jpg').convert('RGB')
im = cover(rem.crop((0, 150, 1920, 1500)), W, H, .5, .35, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA'); im = alt_karart(im, 140, 1.3)
ust(im); soru(im, 'SENİ ANLIYOR MU?'); out.append(('P1', im.convert('RGB')))

# P2 Antonello: odadaki adam, kitap
ant = Image.open(IMG + '/anton.jpg').convert('RGB')
im = cover(ant.crop((640, 1360, 2240, 2260)), W, H, .5, .4, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.08).convert('RGBA'); im = alt_karart(im, 140, 1.3)
ust(im); soru(im, 'ODADAKİ ADAM ANLIYOR MU?', size=52); out.append(('P2', im.convert('RGB')))

# P3 Dürer 1500: dümdüz bakan yüz
dur = Image.open(SRC + '/durer.jpg').convert('RGB')
im = cover(dur.crop((0, 200, 1920, 1500)), W, H, .5, .3, 1.0)
im = ImageEnhance.Contrast(im).enhance(1.08).convert('RGBA'); im = alt_karart(im, 140, 1.3)
ust(im); soru(im, 'SENİ ANLIYOR MU?'); out.append(('P3', im.convert('RGB')))

for ad, x in out: x.save(OUT + '/' + ad + '.jpg', quality=92)
sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (ad, x) in enumerate(out):
    y = i * (sh + 8); sheet.paste(x.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 50, 70, y + sh), fill=(0, 0, 0)); d.text((10, y + sh - 46), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet11.jpg', quality=90)
