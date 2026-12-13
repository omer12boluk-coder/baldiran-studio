# Çin Odası kapakları, 13. tur (13 Ara gece): Ömer Q2'yi (gece 02:00 sohbeti) seçti, iki düzeltme istedi:
# telefonun üstünde kişi adı "Yapay Zekâ" yazsın; başlık "ANLIYOR MU, ROL MÜ YAPIYOR?"; "felsefe kanalıyla biraz uydur".
# R1 sıcak koyu kahve/altın tonlar, R2 Sokrates büstü telefona bakar, R3 büst telefon ışığında, tek cevap.
# Büst: Louvre Sokrates büstü fotoğrafı (Commons "Socrates Louvre.jpg", kamu malı); kesik hâli maskot/kaynak/bust_rgb.png + bust_mask.png.
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OUT, BUST = sys.argv[1], sys.argv[2]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212)
F = lambda s, n='Cardo-Regular.ttf': ImageFont.truetype(FD + n, s)

def aralikli(d, xy, txt, size, fill, track, anchor='l', font='Cardo-Regular.ttf'):
    f = F(size, font); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else (w if anchor == 'r' else 0))
    for c in txt: d.text((x, xy[1]), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + track
    return w
def vinyet(im, guc=170):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((-W * .25, -H * .35, W * 1.25, H * 1.35), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(im, Image.alpha_composite(im, Image.new('RGBA', (W, H), (0, 0, 0, guc))), m)
def doku(renk1, renk2):  # sıcak, hafif lekeli zemin
    import random; random.seed(3)
    im = Image.new('RGBA', (W, H), renk1 + (255,)); d = ImageDraw.Draw(im)
    for _ in range(40):
        x, y, r = random.randint(-100, W), random.randint(-100, H), random.randint(80, 300)
        d.ellipse((x, y, x + r, y + r), fill=renk2 + (random.randint(10, 30),))
    return im.filter(ImageFilter.GaussianBlur(60))

def telefon(px, py, s, mesajlar, tema):
    pw, ph = int(380 * s), int(780 * s)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t = ImageDraw.Draw(lay)
    t.rounded_rectangle((px, py, px + pw, py + ph), radius=int(54 * s), fill=tema['kasa'], outline=tema['cerceve'], width=3)
    t.rounded_rectangle((px + 12 * s, py + 12 * s, px + pw - 12 * s, py + ph), radius=int(44 * s), fill=tema['ekran'])
    fs = F(int(22 * s), 'FiraSans-SemiBold.ttf'); fb = F(int(29 * s), 'FiraSans-Regular.ttf'); fn = F(int(24 * s), 'FiraSans-SemiBold.ttf')
    t.text((px + 46 * s, py + 52 * s), '02:00', font=fs, fill=tema['yazi'], anchor='ls')
    t.rounded_rectangle((px + pw / 2 - 50 * s, py + 26 * s, px + pw / 2 + 50 * s, py + 54 * s), radius=int(14 * s), fill=(0, 0, 0))
    # sohbet başlığı: Yapay Zekâ
    cy = py + 108 * s
    t.ellipse((px + pw / 2 - 24 * s, cy - 24 * s, px + pw / 2 + 24 * s, cy + 24 * s), fill=tema['avatar'])
    ft = F(int(26 * s), 'Cardo-Bold.ttf'); t.text((px + pw / 2, cy + 2 * s), 'YZ', font=ft, fill=tema['ekran'], anchor='mm')
    t.text((px + pw / 2, cy + 50 * s), 'Yapay Zekâ', font=fn, fill=tema['yazi'], anchor='mm')
    t.line((px + 24 * s, cy + 78 * s, px + pw - 24 * s, cy + 78 * s), fill=tema['cizgi'], width=1)
    y = cy + 104 * s
    for txt, sag in mesajlar:
        if txt is None: y += 22 * s; continue
        lines = txt.split('\n'); lw = max(fb.getlength(l) for l in lines); bw, bh = lw + 40 * s, 38 * s * len(lines) + 24 * s
        x0 = px + pw - 28 * s - bw if sag else px + 28 * s
        t.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=int(22 * s), fill=tema['giden'] if sag else tema['gelen'])
        for i, l in enumerate(lines): t.text((x0 + 20 * s, y + 13 * s + 38 * s * i), l, font=fb, fill=tema['giden_yazi'] if sag else tema['gelen_yazi'])
        y += bh + 14 * s
    return lay

SICAK = dict(kasa=(30, 24, 18, 255), cerceve=(110, 88, 56, 255), ekran=(20, 16, 12, 255), yazi=(236, 226, 206), avatar=GOLD + (255,),
             cizgi=(60, 50, 38), giden=(168, 132, 70, 255), giden_yazi=(255, 250, 238), gelen=(52, 44, 34, 255), gelen_yazi=(246, 238, 220))
MAVI = dict(kasa=(22, 22, 26, 255), cerceve=(70, 70, 78, 255), ekran=(14, 14, 17, 255), yazi=(235, 235, 240), avatar=(200, 200, 210, 255),
            cizgi=(40, 40, 46), giden=(10, 132, 255, 255), giden_yazi=(255, 255, 255), gelen=(44, 44, 50, 255), gelen_yazi=(255, 255, 255))
SOHBET = [('Uyuyamıyorum.', True), ('Kimse beni\nanlamıyor.', True), (None, None), ('Seni çok iyi\nanlıyorum.', False)]

def baslik(d, x, y0, satirlar, size=84, ust_y=None, sag=W - 56):
    while max(sum(F(size).getlength(c) for c in s) + 6 * (len(s) - 1) for s in satirlar) > sag - x: size -= 2  # sağdan taşmasın
    aralikli(d, (x, ust_y if ust_y else y0 - size - 40), 'YAPAY ZEKÂ', 30, GOLD + (240,), 7)
    for i, s in enumerate(satirlar): aralikli(d, (x, y0 + i * (size + 22)), s, size, CREAM + (255,), 6)
    d.line((x + 2, y0 + (len(satirlar) - 1) * (size + 22) + 40, x + 122, y0 + (len(satirlar) - 1) * (size + 22) + 40), fill=GOLD + (220,), width=2)

def bust(yuks, isik=None):
    a = Image.open(BUST + '/bust_rgb.png').convert('RGB'); m = Image.open(BUST + '/bust_mask.png').convert('L').resize(a.size)
    a = ImageEnhance.Brightness(a).enhance(.82)
    if isik:  # renk ışığı (telefon)
        r, g, b = a.split(); a = Image.merge('RGB', (r.point(lambda v: int(v * isik[0])), g.point(lambda v: int(v * isik[1])), b.point(lambda v: min(255, int(v * isik[2])))))
    a = a.convert('RGBA'); a.putalpha(m); s = yuks / a.height
    return a.resize((int(a.width * s), yuks), Image.LANCZOS)

out = []
# R1: sıcak tonlar, felsefe kanalı havası
im = doku((22, 17, 12), (90, 64, 30))
im.alpha_composite(telefon(110, 40, 1.0, SOHBET, SICAK)); im = vinyet(im, 140); d = ImageDraw.Draw(im)
baslik(d, 570, 340, ['ANLIYOR MU,', 'ROL MÜ', 'YAPIYOR?'], 76)
out.append(('R1', im))

# R2: Sokrates büstü telefona bakıyor
im = doku((18, 15, 12), (70, 52, 30))
b = bust(700); ImageDraw.Draw(im)
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((-120, 80, 520, 760), fill=(255, 220, 160, 45)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
im.alpha_composite(b, (-40, H - b.height + 20))
im.alpha_composite(telefon(450, 120, .78, SOHBET, SICAK)); im = vinyet(im, 120); d = ImageDraw.Draw(im)
baslik(d, 770, 330, ['ANLIYOR MU,', 'ROL MÜ', 'YAPIYOR?'], 64)
out.append(('R2', im))

# R3: büst telefon ışığında, tek cevap
im = Image.new('RGBA', (W, H), (6, 7, 12, 255))
b = bust(720, (.78, .86, 1.12))
im.alpha_composite(b, (40, H - b.height + 30))
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((380, 200, 760, 640), fill=(80, 130, 255, 60)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(80)))
im.alpha_composite(telefon(470, 170, .72, [('Seni çok iyi\nanlıyorum.', False)], MAVI)); im = vinyet(im, 150); d = ImageDraw.Draw(im)
baslik(d, 790, 330, ['ANLIYOR MU,', 'ROL MÜ', 'YAPIYOR?'], 62)
out.append(('R3', im))

for ad, x in out: x.convert('RGB').save(f'{OUT}/{ad}.jpg', quality=93)
sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (ad, x) in enumerate(out):
    yy = i * (sh + 8); sheet.paste(x.convert('RGB').resize((sw, sh), Image.LANCZOS), (0, yy))
    dd = ImageDraw.Draw(sheet); dd.rectangle((0, yy + sh - 50, 70, yy + sh), fill=(0, 0, 0)); dd.text((10, yy + sh - 46), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet13.jpg', quality=90)
