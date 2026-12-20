# Kapak G (20 Ara, Ömer): karartma yok, yazı orijinal resmin üstünde ama çocukların ARKASINDA.
# Çocuklar rembg ile ayrılır (maske), sıra: resim -> yazı -> çocuklar.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter, ImageChops
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
K = '/tmp/claude-0/s/959654824241/scratchpad/kare'; W, H = 1280, 720
A = lambda s: ImageFont.truetype(os.path.join(FD, 'Anton-Regular.ttf'), s)
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def make(out, lines, fy=0.35, col=(239, 230, 212)):
    src = Image.open(f'{K}/big_grup.png').convert('RGB')
    m = ImageChops.lighter(Image.open(f'{K}/mask_isnet-general-use.png').convert('L'), Image.open(f'{K}/mask_u2net_human_seg.png').convert('L'))
    im = ImageEnhance.Contrast(ImageOps.grayscale(cover(src, W, H, 0.5, fy)).convert('RGB')).enhance(1.1)
    m = cover(m.convert('RGB'), W, H, 0.5, fy).convert('L').point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.2))
    txt = Image.new('L', (W, H), 0); d = ImageDraw.Draw(txt)
    for (t, size, y) in lines: d.text((W // 2, y), t, font=A(size), fill=255, anchor='ms')
    sh = txt.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .6))
    base = im.copy(); base.paste((0, 0, 0), (0, 0), sh); base.paste(col, (0, 0), txt)
    base.paste(im, (0, 0), m)                     # çocuklar yazının önünde
    base.save(os.path.join(B, out), quality=93); print(out)
make('G1.jpg', [('15 AY · 6 ÇOCUK', 140, 175)], fy=0.0)
make('G2.jpg', [('15 AY · 6 ÇOCUK', 120, 150)], fy=0.0, col=(255, 214, 150))
