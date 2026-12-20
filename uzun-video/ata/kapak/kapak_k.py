# Kapak K (20 Ara, Ömer: "tarzı boş ver, sıfırdan düşün, izlenecek kapak"). Üç ayrı fikir:
# K1 bölünmüş: ROMANDA (film, boyalı vahşi) | GERÇEKTE (Tongalı çocuklar) · K2 dev yüz + BÖYLE OLMADI · K3 boyalı figür + VAHŞİLEŞTİLER Mİ?
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(B, '..', 'kurgu'); S = '/tmp/claude-0/s/959654824241/scratchpad/kk/'
W, H = 1280, 720; ANTON = os.path.join(B, '..', '..', 'theseus', 'fonts', 'Anton-Regular.ttf'); rng = np.random.default_rng(3)
def cover(im, w, h, fx=.5, fy=.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def tint(im, dark, light, con=1.25):
    g = ImageEnhance.Contrast(ImageOps.grayscale(im)).enhance(con); return ImageOps.colorize(g, dark, light)
def grain(im, a=7):
    x = np.asarray(im, np.float32) + rng.normal(0, a, (im.height, im.width, 1)); return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
def txt(im, xy, t, size, fill, anchor='la', sh=10, stroke=0):
    f = ImageFont.truetype(ANTON, size); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text(xy, t, font=f, fill=255, anchor=anchor, stroke_width=stroke)
    s = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(sh)); im.paste((0, 0, 0), (sh // 2, sh // 2), s.point(lambda v: int(v * .85)))
    ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0)); return f
def fitsize(t, wmax, start=300):
    s = start
    while ImageFont.truetype(ANTON, s).getlength(t) > wmax: s -= 2
    return s
RED, CREAM = (214, 40, 40), (250, 240, 220)
# ---- K1: bölünmüş ----
L = cover(Image.open(S + 'hs_1.0.png'), 660, H, .48, .25); L = tint(L, (10, 6, 8), (235, 215, 205), 1.35)
r = Image.open(os.path.join(K, 'gorsel', 'y_cocuk.jpg')).convert('RGB'); r = r.crop((0, 140, r.width, r.height))
R = cover(r, 660, H, .5, .2).filter(ImageFilter.UnsharpMask(2, 80, 2)); R = tint(R, (40, 24, 10), (255, 236, 196), 1.15)
im = Image.new('RGB', (W, H)); im.paste(R, (620, 0)); 
mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
pts = [(0, 0)] + [(640 + (14 if i % 2 else -14) + int(rng.integers(-6, 6)), int(i * H / 24)) for i in range(25)] + [(0, H)]
d.polygon(pts, fill=255); im.paste(Image.new('RGB', (W, H)).paste(L, (0, 0)) or L.resize((660, H)), (0, 0), mask.crop((0, 0, 660, H)))
edge = ImageDraw.Draw(im); edge.line(pts[1:-1], fill=(250, 246, 236), width=8)
im = grain(im)
s = fitsize('ROMANDA', 520, 150); txt(im, (40, 34), 'ROMANDA', s, RED)
s2 = fitsize('GERÇEKTE', 540, 150); txt(im, (1240, 34), 'GERÇEKTE', s2, CREAM, 'ra')
im.save(os.path.join(B, 'K1.jpg'), quality=93)
# ---- K2: dev yüz + BÖYLE OLMADI ----
F = cover(Image.open(S + 'hy_1.0.png'), 760, H, .5, .35); F = tint(F, (8, 6, 6), (240, 228, 214), 1.4)
im = Image.new('RGB', (W, H), (14, 10, 10)); im.paste(F, (0, 0))
g = Image.linear_gradient('L').rotate(90).resize((260, H)); fade = Image.new('L', (W, H), 0); fade.paste(g, (520, 0)); fade.paste(255, (780, 0, W, H))
im.paste((14, 10, 10), (0, 0), fade); im = grain(im)
txt(im, (1235, 128), 'GERÇEKTE', 92, CREAM, 'rs')
txt(im, (1235, 355), 'BÖYLE', fitsize('BÖYLE', 420, 230), CREAM, 'rs')
txt(im, (1235, 560), 'OLMADI', fitsize('OLMADI', 460, 230), RED, 'rs')
im.save(os.path.join(B, 'K2.jpg'), quality=93)
# ---- K3: boyalı figür + VAHŞİLEŞTİLER Mİ? ----
src = Image.open(S + 'hs_1.0.png').convert('RGB').resize((960, 720), Image.LANCZOS)
P = src.crop((900, 0, 960, 720)).resize((W, H)).filter(ImageFilter.GaussianBlur(30)); mk = Image.linear_gradient('L').rotate(90).resize((120, H)).transpose(Image.FLIP_LEFT_RIGHT)
P.paste(src.crop((120, 0, 960, 720)), (0, 0)); P.paste(P.crop((0, 0, 1, 1)).resize((1, 1)), (0, 0)); P = tint(P, (12, 8, 6), (232, 222, 206), 1.3); im = grain(P)
txt(im, (1240, 150), '6 ÇOCUK, 15 AY, ISSIZ ADA', 60, CREAM, 'rs', 8)
txt(im, (1240, 330), 'VAHŞİLEŞTİLER', fitsize('VAHŞİLEŞTİLER', 640, 200), RED, 'rs')
txt(im, (1240, 470), 'Mİ?', 150, RED, 'rs')
im.save(os.path.join(B, 'K3.jpg'), quality=93)
c = Image.new('RGB', (1280, 1080)); 
for i, n in enumerate(['K1', 'K2', 'K3']): c.paste(Image.open(os.path.join(B, n + '.jpg')).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_K_yeni.jpg', quality=90); print('ok')
