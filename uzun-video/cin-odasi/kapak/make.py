# Çin Odası kapak seçenekleri (Theseus kapağıyla aynı dil: gerçek tablo + kısa büyük soru).
# Görseller ../montaj/img (Commons, kamu malı/CC0), fontlar ../../theseus/fonts. Çıkış: argv[1] klasörü.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OUT = sys.argv[1].rstrip('/') + '/'; IMG = '../montaj/img/'; FON = '../../theseus/fonts/'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212); NAVY = (14, 18, 32)
F = lambda s, n='Anton-Regular.ttf': ImageFont.truetype(FON + n, s)
def cover(path, w, h, fx=.5, fy=.5, zoom=1.0):
    im = Image.open(path).convert('RGB'); s = max(w / im.width, h / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def grad(w, h, a0, a1, horiz=True):
    g = Image.new('L', (w, h))
    for i in range(w if horiz else h):
        v = int(a0 + (a1 - a0) * i / ((w if horiz else h) - 1))
        if horiz: g.paste(v, (i, 0, i + 1, h))
        else: g.paste(v, (0, i, w, i + 1))
    return g
def shadow_text(base, xy, txt, font, fill, anchor='la', sw=6):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((xy[0] + 4, xy[1] + 6), txt, font=font, fill=(0, 0, 0, 230), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(sw)); base.alpha_composite(sh)
    d = ImageDraw.Draw(base); d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=3, stroke_fill=(10, 10, 16))
def tag(base, xy, txt, size=34):
    d = ImageDraw.Draw(base); f = F(size, 'FiraSans-Bold.ttf'); b = d.textbbox(xy, txt, font=f)
    d.rectangle((b[0] - 14, b[1] - 8, b[2] + 14, b[3] + 10), fill=GOLD); d.text(xy, txt, font=f, fill=NAVY)
def bubble(base, x, y, txt, size=40):
    d = ImageDraw.Draw(base); f = F(size, 'FiraSans-SemiBold.ttf'); b = d.textbbox((x, y), txt, font=f)
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle((b[0] - 26, b[1] - 18 + 8, b[2] + 26, b[3] + 22 + 8), 30, fill=(0, 0, 0, 160))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle((b[0] - 26, b[1] - 18, b[2] + 26, b[3] + 22), 30, fill=(236, 236, 240))
    d.polygon([(b[0] - 4, b[3] + 14), (b[0] - 30, b[3] + 40), (b[0] + 26, b[3] + 20)], fill=(236, 236, 240))
    d.text((x, y), txt, font=f, fill=(20, 20, 24))

# A: Antonello, çalışma odasında tek başına okuyan adam (Çin Odası'ndaki adam) + soru
im = cover(IMG + 'anton.jpg', W, H, .62, .55, 1.25); im = ImageEnhance.Contrast(im).enhance(1.12).convert('RGBA')
dark = Image.new('RGBA', (W, H), (8, 10, 20, 255)); im = Image.composite(dark, im, grad(W, H, 225, 0).point(lambda v: min(255, int(v * 1.05))))
tag(im, (60, 95), 'YAPAY ZEKÂ')
shadow_text(im, (52, 170), 'SENİ', F(190), CREAM)
shadow_text(im, (52, 360), 'ANLIYOR MU?', F(150), GOLD)
im.convert('RGB').save(OUT + 'A.jpg', quality=90)

# B: Vermeer'in mektup okuyan kadını + "Seni çok iyi anlıyorum" balonu + soru
im = cover(IMG + 'vermeer.jpg', W, H, .5, .42, 1.15); im = ImageEnhance.Contrast(im).enhance(1.1).convert('RGBA')
bot = Image.new('RGBA', (W, H), (8, 10, 20, 255)); im = Image.composite(bot, im, grad(W, H, 0, 240, False).point(lambda v: 0 if v < 80 else min(255, int((v - 80) * 1.6))))
bubble(im, 470, 70, 'Seni çok iyi anlıyorum.', 46)
shadow_text(im, (W // 2, 545), 'GERÇEKTEN Mİ?', F(150), GOLD, 'mm')
tag(im, (40, 640), 'YAPAY ZEKÂ', 30)
im.convert('RGB').save(OUT + 'B.jpg', quality=90)

# C: gece telefon + balon + soru
im = cover(IMG + 'tel2.jpg', W, H, .5, .5, 1.0); im = ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.1)).enhance(.85).convert('RGBA')
dark = Image.new('RGBA', (W, H), (8, 10, 20, 255)); im = Image.composite(dark, im, grad(W, H, 220, 20).point(lambda v: min(255, v)))
bubble(im, 70, 90, 'Seni çok iyi anlıyorum.', 44)
shadow_text(im, (52, 250), 'GERÇEKTEN', F(150), CREAM)
shadow_text(im, (52, 420), 'ANLIYOR MU?', F(150), GOLD)
im.convert('RGB').save(OUT + 'C.jpg', quality=90)

sheet = Image.new('RGB', (W, H * 3 + 40), (255, 255, 255))
for i, n in enumerate('ABC'): sheet.paste(Image.open(OUT + n + '.jpg'), (0, i * (H + 20)))
sheet.resize((640, (H * 3 + 40) // 2)).save(OUT + 'sheet.jpg', quality=80)
