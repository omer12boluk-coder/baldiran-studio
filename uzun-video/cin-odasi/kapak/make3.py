# Çin Odası kapak seçenekleri, 3. tur (13 Ara akşamı; B beğenilmedi). Üç farklı yön:
#   D kapı: Hammershøi'nin kapısı, altından Çince kâğıt sızıyor, "İÇERİDE KİM VAR?"
#   E telefon: gerçekçi sohbet ekranının içinde Rembrandt'ın karanlık odası, "ROL Mİ YAPIYOR?"
#   F damga: Friedrich'in gezgini, etrafında altın Çince işaretler, kırmızı "HİÇ ANLAMIYOR" damgası
# Çıkış: argv[1] klasörü. Görseller ../montaj/img, fontlar ../../theseus/fonts.
import sys, random
sys.path.insert(0, '../montaj')
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

from ortak import W, H, GOLD, CREAM, NAVY, F, cover, grad, shadow_text, tag
OUT = sys.argv[1].rstrip('/') + '/'; IMG = '../montaj/img/'
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
RED = (200, 40, 36)
def stamp(base, cx, cy, txt, size=120, rot=-7):
    f = F(size); d0 = ImageDraw.Draw(base); b = d0.textbbox((0, 0), txt, font=f)
    w, h = b[2] - b[0] + 70, b[3] - b[1] + 60
    s = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rectangle((6, 6, w - 6, h - 6), outline=RED + (255,), width=9)
    d.text((w // 2, h // 2), txt, font=f, fill=RED + (255,), anchor='mm')
    random.seed(3); m = Image.new('L', (w, h), 255); dm = ImageDraw.Draw(m)
    for _ in range(w * h // 160):
        x, y = random.randrange(w), random.randrange(h); r = random.choice((1, 1, 2, 3)); dm.ellipse((x, y, x + r, y + r), fill=random.randint(0, 120))
    a = s.split()[3]; s.putalpha(Image.composite(a, Image.new('L', (w, h), 0), m))
    s = s.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (cx - s.width // 2 + 6, cy - s.height // 2 + 8), s.split()[3])
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    base.alpha_composite(s, (cx - s.width // 2, cy - s.height // 2))

# D: kapı
im = cover(IMG + 'kapi.jpg', W, H, .62, .55, 1.0); im = ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.25)).enhance(.8).convert('RGBA')
dark = Image.new('RGBA', (W, H), (8, 10, 20, 255)); im = Image.composite(dark, im, grad(W, H, 235, 0).point(lambda v: 0 if v < 40 else min(255, int(v))))
# kapı aralığından sızan ışık
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow); dg.rectangle((660, 668, 1200, 690), fill=(255, 220, 150, 170))
im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
kal = Image.open(IMG + 'kal.jpg').convert('RGB'); k = kal.crop((int(kal.width * .55), 0, int(kal.width * .72), int(kal.height * .62)))
k = ImageOps.fit(k, (300, 210)); k = ImageEnhance.Brightness(k).enhance(1.15).convert('RGBA').rotate(9, expand=True, resample=Image.BICUBIC)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (800 + 10, 420 + 14), k.split()[3]); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
im.alpha_composite(k, (800, 420))
tag(im, (60, 92), 'YAPAY ZEKÂ')
shadow_text(im, (52, 165), 'İÇERİDE', F(170), CREAM)
shadow_text(im, (52, 345), 'KİM VAR?', F(170), GOLD)
im.convert('RGB').save(OUT + 'D.jpg', quality=90)

# E: telefonun içinde oda
bg = cover(IMG + 'remb.jpg', W, H, .4, .5, 1.05); bg = ImageEnhance.Brightness(bg).enhance(.45).filter(ImageFilter.GaussianBlur(6)).convert('RGBA')
im = bg
pw, ph = 380, 700; px, py = 830, 30
ph_im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(ph_im)
d.rounded_rectangle((0, 0, pw - 1, ph - 1), 58, fill=(18, 18, 22, 255)); d.rounded_rectangle((12, 12, pw - 13, ph - 13), 48, fill=(0, 0, 0, 255))
scr = cover(IMG + 'remb.jpg', pw - 24, ph - 24, .18, .45, 1.15); scr = ImageEnhance.Brightness(ImageEnhance.Contrast(scr).enhance(1.35)).enhance(1.6)
m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, scr.width - 1, scr.height - 1), 48, fill=255)
ph_im.paste(scr, (12, 12), m)
d.rounded_rectangle((pw // 2 - 60, 26, pw // 2 + 60, 58), 16, fill=(0, 0, 0, 255))
shp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shp.paste((255, 200, 120, 110), (px, py), ph_im.split()[3]); im.alpha_composite(shp.filter(ImageFilter.GaussianBlur(30)))
im.alpha_composite(ph_im, (px, py))
# sohbet balonu ekranın üstünde
fb = F(27, 'FiraSans-SemiBold.ttf'); dd = ImageDraw.Draw(im); t = 'Seni çok iyi anlıyorum.'; b = dd.textbbox((0, 0), t, font=fb)
bx, by = px + 26, 110; dd.rounded_rectangle((bx, by, bx + b[2] + 40, by + b[3] + 34), 26, fill=(58, 58, 64)); dd.text((bx + 20, by + 14), t, font=fb, fill=(245, 245, 247))
tag(im, (60, 92), 'YAPAY ZEKÂ')
shadow_text(im, (52, 165), 'ROL Mİ', F(185), CREAM)
shadow_text(im, (52, 360), 'YAPIYOR?', F(170), GOLD)
im.convert('RGB').save(OUT + 'E.jpg', quality=90)

# F: damga
im = cover(IMG + 'fried.jpg', W, H, .5, .38, 1.15); im = ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA')
im = Image.composite(Image.new('RGBA', (W, H), (8, 10, 20, 255)), im, grad(W, H, 0, 200, False).point(lambda v: 0 if v < 110 else min(255, int((v - 110) * 2.2))))
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); random.seed(7); yer = []
for ch in '经议世重士双首李中三了上连样谁倒民转书':
    s = random.randint(60, 120); x = random.randint(0, W - s); y = random.randint(0, H - 220)
    if 330 < x < 960 or any(abs(x - a) < 140 and abs(y - b) < 140 for a, b in yer): continue
    yer.append((x, y))
    dl.text((x, y), ch, font=ImageFont.truetype(CJK, s), fill=GOLD + (random.randint(110, 190),))
im.alpha_composite(lay)
stamp(im, W // 2, 300, 'HİÇ ANLAMIYOR', 130, -6)
tag(im, (W // 2 - 110, 640), 'YAPAY ZEKÂ', 34)
im.convert('RGB').save(OUT + 'F.jpg', quality=90)

sheet = Image.new('RGB', (640, 3 * 360 + 2 * 16), (20, 20, 20)); ds = ImageDraw.Draw(sheet)
for i, n in enumerate('DEF'):
    t = Image.open(OUT + n + '.jpg').resize((640, 360), Image.LANCZOS); sheet.paste(t, (0, i * 376))
    ds.rectangle((586, i * 376, 640, i * 376 + 54), fill=(20, 20, 20)); ds.text((613, i * 376 + 27), n, font=F(40), fill=GOLD, anchor='mm')
sheet.save(OUT + 'sheet3.jpg', quality=85)
