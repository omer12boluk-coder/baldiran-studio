# Kötülük kapağı 2. tur (24 Ara, Ömer: "çekici ama amatör duruyor"). Fikir aynı: KÖTÜ, iblisin başı Ö'nün halkasında.
# Değişenler: temiz iblis (temiz.py), bulut yerine sinematik zemin (ışık + vinyet + ince gren), kesik kenar yerine gölge/ışık,
# fırça yazı yerine sıkı başlık fontu. Üç renk düzeni: S1 siyah yazı · S2 krem yazı koyu zemin · S3 fırça yazı (eski his, temiz uygulama).
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720; rng = np.random.default_rng(7)
ANTON = os.path.join(B, 'ArchivoBlack.ttf'); PM = os.path.join(B, 'pm.ttf')
def zemin(c_in, c_out, cx=600, cy=330):
    y, x = np.mgrid[0:H, 0:W]; r = np.clip(np.sqrt(((x - cx) / 760) ** 2 + ((y - cy) / 520) ** 2), 0, 1)
    t = (r ** 1.6)[..., None]; c = np.array(c_in, float) * (1 - t) + np.array(c_out, float) * t
    n = Image.fromarray((rng.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    c *= (1 + (np.asarray(n, float)[..., None] / 255 - .5) * .10); c += rng.normal(0, 4, (H, W, 1))
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert('RGBA')
def harf_maske(font, size, sw=0):
    f = ImageFont.truetype(font, size); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    return f, m, d
def iblis(bh=590, hc=610, crop=0.56):
    dem = Image.open(os.path.join(B, 'demon_temiz.png')); dem = dem.crop(dem.getbbox())
    bust = dem.crop((0, 0, dem.width, int(dem.height * crop))); s = bh / bust.height
    bust = bust.resize((int(bust.width * s), int(bust.height * s)), Image.LANCZOS)
    return bust, int(hc - bust.width * 0.30), H - bust.height
def kur(ad, zc_in, zc_out, ink, font, fsize, ring_t, kx, tx, ux, ty, rim, golge=True):
    im = zemin(zc_in, zc_out)
    # harfler + halka + noktalar tek maske
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); f = ImageFont.truetype(font, fsize)
    for ch, x in (('K', kx), ('T', tx), ('Ü', ux)): d.text((x, ty), ch, font=f, fill=255, anchor='mt')
    cx, cy, rx, ry = 582, 318, 200, 196
    r = Image.new('L', (W, H), 0); rd = ImageDraw.Draw(r); rd.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    rd.ellipse((cx - rx + ring_t, cy - ry + ring_t, cx + rx - ring_t, cy + ry - ring_t), fill=0); m = ImageChops.lighter(m, r); d = ImageDraw.Draw(m)
    for k in (-1, 1): d.ellipse((cx + k * 70 - 31, 22, cx + k * 70 + 31, 84), fill=255)
    if golge:
        sh = m.filter(ImageFilter.GaussianBlur(14)); im.paste((0, 0, 0), (10, 14), sh.point(lambda v: int(v * .7)))
    im.paste(ink, (0, 0), m)
    if ink[0] > 150:  # açık yazıya üstten hafif ışık
        hl = ImageChops.subtract(m, ImageChops.offset(m, 0, 4)).filter(ImageFilter.GaussianBlur(1)); im.paste((255, 250, 238), (0, 0), hl)
    # iblis: arkadan kırmızı parıltı + gölge
    bust, bx, by = iblis(); al = bust.split()[3]
    glow = Image.new('L', (W, H), 0); glow.paste(al, (bx, by)); glow = glow.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(26))
    im.paste(rim, (0, 0), glow.point(lambda v: int(v * .30)))
    sh = Image.new('L', (W, H), 0); sh.paste(al, (bx + 14, by + 10)); im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .6)))
    im.alpha_composite(bust, (bx, by))
    # ince kenar ışığı (sol üstten)
    e = Image.new('L', (W, H), 0); e.paste(al, (bx, by)); edge = ImageChops.subtract(e, ImageChops.offset(e, 3, 3)).filter(ImageFilter.GaussianBlur(1.2))
    pass
    out = im.convert('RGB'); out.save(os.path.join(B, ad), quality=93); return out
S1 = kur('S1.jpg', (176, 22, 24), (34, 4, 6), (18, 6, 6), ANTON, 300, 52, 175, 935, 1150, 150, (255, 90, 60))
S2 = kur('S2.jpg', (120, 14, 16), (14, 3, 4), (242, 228, 204), ANTON, 300, 52, 175, 935, 1150, 150, (255, 70, 40))
S3 = kur('S3.jpg', (170, 22, 22), (30, 4, 5), (22, 7, 7), PM, 400, 54, 170, 905, 1135, 60, (255, 90, 60))
c = Image.new('RGB', (1280, 1080), (0, 0, 0)); eski = Image.open(os.path.join(B, 'kapak-secilen.jpg'))
for i, im in enumerate([eski, S1, S2, S3]): c.paste(im.resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
lf = ImageFont.truetype(os.path.join(B, '..', '..', 'theseus', 'fonts', 'FiraSans-Bold.ttf'), 22); d = ImageDraw.Draw(c)
for i, n in enumerate(['ESKİ', 'S1', 'S2', 'S3']):
    x, y = (i % 2) * 640, (i // 2) * 360; d.rectangle((x, y + 326, x + 64, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 330), n, fill=(255, 210, 90), font=lf)
c.save('/tmp/claude-0/s/959654824241/scratchpad/kotuluk_S.jpg', quality=90); print('ok')
