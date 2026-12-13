# make.py'nin ortak araçları (görsel kırpma, gölgeli yazı, etiket); make3.py kullanır.
# Çin Odası kapak seçenekleri (Theseus kapağıyla aynı dil: gerçek tablo + kısa büyük soru).
# Görseller ../montaj/img (Commons, kamu malı/CC0), fontlar ../../theseus/fonts. Çıkış: argv[1] klasörü.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OUT='';IMG = '../montaj/img/'; FON = '../../theseus/fonts/'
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

