# Kapak A: solda roman (1963 filmi, siyah-beyaz), sağda gerçek (renkli Tonga), ortada 15 AY.
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H = 1280, 720
def F(n, s, v=None):
    f = ImageFont.truetype(os.path.join(FD, n), s)
    if v: f.set_variation_by_name(v)
    return f
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def make(left, right, out, big='15 AY', l_fx=0.5, l_fy=0.4, r_fx=0.5, r_fy=0.5):
    im = Image.new('RGB', (W, H))
    L = cover(ImageOps.grayscale(Image.open(left)).convert('RGB'), 660, H, l_fx, l_fy)
    L = ImageEnhance.Contrast(L).enhance(1.25); L = ImageEnhance.Brightness(L).enhance(0.92)
    R = cover(Image.open(right).convert('RGB'), 660, H, r_fx, r_fy); R = ImageEnhance.Color(R).enhance(1.25)
    im.paste(L, (0, 0)); im.paste(R, (620, 0))
    # ortadaki geçiş: ince yumuşak kenar
    m = Image.linear_gradient('L').rotate(90, expand=True).resize((80, H))
    im.paste(R.crop((0, 0, 80, H)), (620, 0), ImageOps.invert(m))
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 0, W, 120], fill=(0, 0, 0, 0))
    g = Image.linear_gradient('L').resize((W, 260)); sh = Image.new('RGBA', (W, 260), (0, 0, 0, 255)); sh.putalpha(g.point(lambda p: int(p * 0.75)))
    im.paste(sh, (0, H - 260), sh)
    fl = F('Jost-VF.ttf', 46, 'Medium')
    for x, s, col in [(40, 'ROMAN', (235, 235, 235)), (W - 40, 'GERÇEK', (255, 214, 120))]:
        a = 'ls' if x < W / 2 else 'rs'
        d.text((x + 3, 80 + 3), s, font=fl, fill=(0, 0, 0, 200), anchor=a); d.text((x, 80), s, font=fl, fill=col, anchor=a)
    fb = F('Anton-Regular.ttf', 190)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2 + 6, H - 60 + 8), big, font=fb, fill=(0, 0, 0, 230), anchor='ms')
    im.paste(sh.filter(ImageFilter.GaussianBlur(10)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im); d.text((W / 2, H - 60), big, font=fb, fill=(255, 205, 90), anchor='ms', stroke_width=3, stroke_fill=(20, 14, 8))
    im.save(out, quality=92); print(out)
if __name__ == '__main__':
    make(*sys.argv[1:4])
