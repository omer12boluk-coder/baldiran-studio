# Kapak F (20 Ara, Ömer: çocuklar kalsın, yazı küçük, "15 AY · 6 ÇOCUK", yazı çocukların önüne geçmesin)
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
K = '/tmp/claude-0/s/959654824241/scratchpad/kare'; W, H = 1280, 720
A = lambda s: ImageFont.truetype(os.path.join(FD, 'Anton-Regular.ttf'), s)
CREAM, WARM = (239, 230, 212), (255, 196, 120)
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def grad(im, x0, x1):
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for x in range(im.width):
        t = 0 if x <= x0 else 1 if x >= x1 else (x - x0) / (x1 - x0); d.line((x, 0, x, im.height), fill=int(255 * (1 - t)))
    im.paste((10, 10, 12), (0, 0), m)
def make(src, out, pw, fx, fy, x0, x1):
    im = Image.new('RGB', (W, H)); p = ImageOps.grayscale(Image.open(src)).convert('RGB')
    p = ImageEnhance.Contrast(cover(p, pw, H, fx, fy)).enhance(1.12); im.paste(p, (W - pw, 0)); grad(im, x0, x1)
    d = ImageDraw.Draw(im); cx = 40 + (x0 - 40) // 2
    d.text((cx, 290), '15 AY', font=A(120), fill=CREAM, anchor='ms')
    d.line((cx - 90, 325, cx + 90, 325), fill=WARM, width=3)
    d.text((cx, 455), '6 ÇOCUK', font=A(96), fill=WARM, anchor='ms')
    im.save(os.path.join(B, out), quality=93); print(out)
make(f'{K}/big_grup.png', 'F1.jpg', 900, 0.5, 0.35, 380, 470)
make(f'{K}/big_ralph.png', 'F2.jpg', 860, 0.5, 0.3, 420, 560)
