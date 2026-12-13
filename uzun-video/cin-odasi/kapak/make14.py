# Çin Odası kapakları, 14. tur (13 Ara gece). Ömer R1-R3 için "mantık iyi ama renkler ve Sokrates büstü olmamış" dedi,
# Theseus kapağı (B: iki yarım, ortada ince altın çizgi, altta soru) düzenini denememizi onayladı ("Dene bakalım").
# Sol yarı: kamu malı yağlı boya bir yüz, kendi renkleriyle (renk filtresi yok). Sağ yarı: gece 02:00, "Yapay Zekâ" sohbeti.
# Altta aralıklı Cardo "ANLIYOR MU, ROL MÜ YAPIYOR?", üstünde küçük altın "YAPAY ZEKÂ".
# S1 Vermeer, Mektup Okuyan Mavili Kadın (~1663); S2 Vermeer, Dantel Ören Kız (~1670); S3 Georges de La Tour, Kandilli Magdalena (~1640).
# Tablolar kapak/kaynak/ içinde (Commons'ta "Public domain"); repoya konmaz.
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1]; K = OUT + '/kaynak/'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212); BG = (8, 10, 18)
F = lambda s, n='Cardo-Regular.ttf': ImageFont.truetype(FD + n, s)

def aralikli(d, xy, txt, size, fill, track, anchor='l'):
    f = F(size); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else 0)
    for c in txt: d.text((x, xy[1]), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + track
def golgeli(im, xy, txt, size, fill, track):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); aralikli(ImageDraw.Draw(sh), (xy[0] + 3, xy[1] + 5), txt, size, (0, 0, 0, 230), track, 'm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); aralikli(ImageDraw.Draw(im), xy, txt, size, fill, track, 'm')
def kes(path, cx, cy, gen, w=W // 2, h=H):  # kaynakta merkez (oran) ve genişlik (oran) ile kırp
    im = Image.open(path).convert('RGB'); sw = im.width * gen; sh = sw * h / w
    x0 = im.width * cx - sw / 2; y0 = im.height * cy - sh / 2
    return im.crop((int(x0), int(y0), int(x0 + sw), int(y0 + sh))).resize((w, h), Image.LANCZOS)
def dikey(a0, a1, bas, son):
    g = Image.new('L', (W, H), a0); d = ImageDraw.Draw(g)
    for y in range(bas, H): d.line((0, y, W, y), fill=int(a0 + (a1 - a0) * min(1, (y - bas) / (son - bas))))
    return g

def telefon(lay, px, py, s):
    t = ImageDraw.Draw(lay); pw, ph = int(380 * s), int(780 * s)
    t.rounded_rectangle((px, py, px + pw, py + ph), radius=int(54 * s), fill=(24, 24, 28, 255), outline=(70, 70, 78, 255), width=3)
    t.rounded_rectangle((px + 12 * s, py + 12 * s, px + pw - 12 * s, py + ph), radius=int(44 * s), fill=(12, 12, 15, 255))
    fs = F(int(22 * s), 'FiraSans-SemiBold.ttf'); fb = F(int(29 * s), 'FiraSans-Regular.ttf'); fn = F(int(24 * s), 'FiraSans-SemiBold.ttf')
    t.text((px + 46 * s, py + 52 * s), '02:00', font=fs, fill=(235, 235, 240), anchor='ls')
    t.rounded_rectangle((px + pw / 2 - 50 * s, py + 26 * s, px + pw / 2 + 50 * s, py + 54 * s), radius=int(14 * s), fill=(0, 0, 0))
    cy = py + 108 * s
    t.ellipse((px + pw / 2 - 24 * s, cy - 24 * s, px + pw / 2 + 24 * s, cy + 24 * s), fill=(150, 150, 160))
    t.text((px + pw / 2, cy + 50 * s), 'Yapay Zekâ', font=fn, fill=(235, 235, 240), anchor='mm')
    t.line((px + 24 * s, cy + 78 * s, px + pw - 24 * s, cy + 78 * s), fill=(40, 40, 46), width=1)
    y = cy + 104 * s
    for txt, sag in [('Uyuyamıyorum.', True), ('Kimse beni\nanlamıyor.', True), (None, None), ('Seni çok iyi\nanlıyorum.', False)]:
        if txt is None: y += 22 * s; continue
        lines = txt.split('\n'); lw = max(fb.getlength(l) for l in lines); bw, bh = lw + 40 * s, 38 * s * len(lines) + 24 * s
        x0 = px + pw - 28 * s - bw if sag else px + 28 * s
        t.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=int(22 * s), fill=(10, 132, 255) if sag else (48, 48, 54))
        for i, l in enumerate(lines): t.text((x0 + 20 * s, y + 13 * s + 38 * s * i), l, font=fb, fill=(255, 255, 255))
        y += bh + 14 * s

def kapak(sol):
    im = Image.new('RGBA', (W, H), BG + (255,))
    im.paste(ImageEnhance.Contrast(sol).enhance(1.06), (0, 0))
    # sağ yarı: telefonun ışığı
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((760, 20, 1160, 560), fill=(60, 110, 230, 55))
    sag = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sag.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
    telefon(sag, int(960 - 380 * .8 / 2), 30, .8)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((W // 2, 0, W, H), fill=255); im.paste(sag, (0, 0), Image.composite(sag.getchannel('A'), m, m).point(lambda v: v))
    # alt karartma (Theseus B gibi)
    im = Image.composite(Image.new('RGBA', (W, H), BG + (255,)), im, dikey(0, 245, 400, 610))
    d = ImageDraw.Draw(im); d.rectangle((W // 2 - 2, 0, W // 2 + 2, 470), fill=GOLD + (255,))
    for y in range(470, 550): d.line((W // 2 - 2, y, W // 2 + 2, y), fill=GOLD + (int(255 * (550 - y) / 80),))
    aralikli(d, (W // 2, 594), 'YAPAY ZEKÂ', 28, GOLD + (255,), 9, 'm')
    golgeli(im, (W // 2, 672), 'ANLIYOR MU, ROL MÜ YAPIYOR?', 60, CREAM + (255,), 5)
    return im

out = [('S1', kes(K + 'vermeer_mavi.jpg', .49, .34, .46)),
       ('S2', kes(K + 'vermeer_dantel.jpg', .52, .40, .62)),
       ('S3', kes(K + 'latour.jpg', .52, .36, .62))]
out = [(a, kapak(s)) for a, s in out]
for ad, x in out: x.convert('RGB').save(f'{OUT}/{ad}.jpg', quality=93)
sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (ad, x) in enumerate(out):
    yy = i * (sh + 8); sheet.paste(x.convert('RGB').resize((sw, sh), Image.LANCZOS), (0, yy))
    dd = ImageDraw.Draw(sheet); dd.rectangle((0, yy, 70, yy + 50), fill=(0, 0, 0)); dd.text((10, yy + 4), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet14.jpg', quality=90)
