# Kapak V/W (20 Ara): V = U2 tarzı (3B kabartma, koyu kahve) farklı fontlarla; W = açık renk yazı + koyu 3B gölge.
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import kapak_r as R
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720; rng = np.random.default_rng(7)
def grain_fill(col, amt=22, grad=0.3):
    a = np.zeros((H, W, 3), np.float32) + np.array(col, np.float32); a *= np.linspace(1 + grad, 1 - grad, H)[:, None, None]
    n = Image.fromarray(np.clip(128 + rng.normal(0, 60, (H, W)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    a += (np.asarray(n, np.float32)[..., None] - 128) / 60 * amt * 0.45; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def make(out, fn, st, face, depth=(22, 13, 8), halo=(244, 232, 208), halo_k=.45, k=9, grad=.3, soft=False):
    f1 = R.fit(fn, st, 'ıssız adada', 560); f2 = R.fit(fn, st, '6 çocuk', 600)
    def mask(dx=0, dy=0):
        t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
        d.text((1150 + dx, 120 + dy), 'ıssız adada', font=f1, fill=255, anchor='rs'); d.text((1235 + dx, 262 + dy), '6 çocuk', font=f2, fill=255, anchor='rs'); return t
    M0 = mask(); im = R.base.copy()
    if halo_k: im.paste(halo, (0, 0), M0.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(min(255, v * 1.1) * halo_k)))
    if soft:   # yumuşak düşen gölge (açık yazı için)
        sh = M0.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(12))
        im.paste((0, 0, 0), (0, 0), Image.fromarray(np.roll(np.asarray(sh), (14, 10), (0, 1))).point(lambda v: int(v * .55)))
    for j in range(k, 0, -1): im.paste(depth, (0, 0), mask(j, j))
    im.paste(grain_fill(face, 18 if sum(face) > 400 else 22, grad), (0, 0), M0); im.save(os.path.join(B, out), quality=93)
FONTS = [('Vollkorn', 'Vollkorn.ttf', ['Black', 'ExtraBold', 'Bold']), ('Lora', 'Lora.ttf', ['Bold']), ('Libre Baskerville', 'LibreBaskerville.ttf', ['Bold']),
         ('DM Serif', 'DMSerif.ttf', None), ('Playfair', 'PlayfairDisplay-VF.ttf', ['Black', 'ExtraBold', 'Bold']), ('Abril Fatface', 'Abril.ttf', None)]
def sheet(prefix, labels, out):
    c = Image.new('RGB', (1280, 360 * ((len(labels) + 1) // 2))); d = ImageDraw.Draw(c)
    for i, lb in enumerate(labels):
        x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'{prefix}{i+1}.jpg')).resize((640, 360)), (x, y))
        d.rectangle((x, y + 328, x + 170, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'{prefix}{i+1} {lb}', fill=(255, 90, 90))
    c.save(out, quality=90)
P = '/tmp/claude-0/s/959654824241/scratchpad/paket/'
for i, (nm, fn, st) in enumerate(FONTS): make(f'V{i+1}.jpg', fn, st, (70, 46, 30))
sheet('V', [f[0] for f in FONTS], P + 'kapak_V_hepsi.jpg')
# W: açık yüz + koyu derinlik + yumuşak gölge, halo yok
WL = [('Merriweather krem', 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold'], (240, 226, 196)),
      ('Merriweather parsomen', 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold'], (226, 196, 150)),
      ('Vollkorn krem', 'Vollkorn.ttf', ['Black', 'ExtraBold', 'Bold'], (240, 226, 196)),
      ('Vollkorn parsomen', 'Vollkorn.ttf', ['Black', 'ExtraBold', 'Bold'], (226, 196, 150)),
      ('DM Serif krem', 'DMSerif.ttf', None, (240, 226, 196)), ('Abril parsomen', 'Abril.ttf', None, (226, 196, 150))]
for i, (nm, fn, st, col) in enumerate(WL): make(f'W{i+1}.jpg', fn, st, col, depth=(40, 26, 16), halo_k=0, k=8, grad=.12, soft=True)
sheet('W', [w[0] for w in WL], P + 'kapak_W_hepsi.jpg'); print('ok')
