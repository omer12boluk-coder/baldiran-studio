# Kapak B (Portal tarzı): tek görsel ekranı doldurur, üstte tek satır altın başlık, başka yazı yok.
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H = 1280, 720
def make(src, out, title, fy=0.5, fx=0.5, size=118, track=10, color=(250, 196, 70), maxw=1120, font='Anton-Regular.ttf', wght=None):
    im = Image.open(src).convert('L')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy); im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Contrast(im).enhance(1.3).filter(ImageFilter.UnsharpMask(2, 80, 2))
    # sıcak, eski fotoğraf tonu
    im = ImageOps.colorize(im, (14, 12, 10), (245, 236, 220), mid=(128, 116, 100)).convert('RGBA')
    rnd = random.Random(3); g = Image.effect_noise((W, H), 18).convert('RGBA'); g.putalpha(22); im.alpha_composite(g)
    top = Image.linear_gradient('L').rotate(180).resize((W, 260)); sh = Image.new('RGBA', (W, 260), (0, 0, 0, 255)); sh.putalpha(top.point(lambda p: int(p * 0.8)))
    im.alpha_composite(sh, (0, 0))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([-250, -200, W + 250, H + 220], fill=255)
    v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); v.putalpha(m.filter(ImageFilter.GaussianBlur(160)).point(lambda p: int((255 - p) * 0.7))); im.alpha_composite(v)
    while True:
        f = ImageFont.truetype(os.path.join(FD, font), size)
        if wght:
            try: f.set_variation_by_axes([wght])
            except Exception: pass
        tw = sum(f.getlength(c) + track for c in title) - track
        if tw <= maxw: break
        size -= 2
    x = (W - tw) / 2; y0 = 40 + size
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); sd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sd)
    for c in title:
        ds.text((x + 4, y0 + 6), c, font=f, fill=(0, 0, 0, 220), anchor='ls')
        d.text((x, y0), c, font=f, fill=color, anchor='ls'); x += f.getlength(c) + track
    im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(lay)
    im.convert('RGB').save(out, quality=93); print(out)
if __name__ == '__main__':
    a = sys.argv; make(a[1], a[2], a[3], float(a[4]) if len(a) > 4 else 0.5, float(a[5]) if len(a) > 5 else 0.5)
