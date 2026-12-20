# Kapak X (20 Ara, Ömer: "en baştaki fontlar, büyük ya da büyüklü küçüklü; koyu ve açık; hepsi gölgeli").
# M1 kadrajı/yeri; 3B gölge (koyu derinlik) + yumuşak düşen gölge.
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import kapak_m as M, kapak_p as P
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720; rng = np.random.default_rng(7)
base = P.base
def grain_fill(col, amt=18, grad=0.15):
    a = np.zeros((H, W, 3), np.float32) + np.array(col, np.float32); a *= np.linspace(1 + grad, 1 - grad, H)[:, None, None]
    n = Image.fromarray(np.clip(128 + rng.normal(0, 60, (H, W)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    a += (np.asarray(n, np.float32)[..., None] - 128) / 60 * amt * 0.45; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def F(n, sz, st):
    p = os.path.join(B, 'fonts', n)
    if not os.path.exists(p): p = os.path.join(B, '..', '..', 'theseus', 'fonts', n)
    f = ImageFont.truetype(p, sz)
    if st:
        for nm in st:
            try: f.set_variation_by_name(nm); break
            except Exception: pass
    return f
d0 = ImageDraw.Draw(base)
def wh(f, t): b = d0.textbbox((0, 0), t, font=f, anchor='ls'); return b[2] - b[0], -b[1]
def fit(n, st, t, tw, th=None):
    sz = 300
    while sz > 20:
        f = F(n, sz, st); w, h = wh(f, t)
        if w <= tw and (th is None or h <= th): return f
        sz -= 2
def make(out, fn, st, t1, t2, face, light):
    f1 = fit(fn, st, t1, P.W1); f2 = fit(fn, st, t2, P.W2, P.H2 * 1.08)
    def mask(dx=0, dy=0):
        t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
        d.text((1230 + dx, 92 + dy), t1, font=f1, fill=255, anchor='rs'); d.text((1230 + dx, 270 + dy), t2, font=f2, fill=255, anchor='rs'); return t
    M0 = mask(); im = base.copy()
    sh = M0.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(12))
    im.paste((0, 0, 0), (0, 0), Image.fromarray(np.roll(np.asarray(sh), (14, 10), (0, 1))).point(lambda v: int(v * (.55 if light else .35))))
    if not light: im.paste((244, 232, 208), (0, 0), M0.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(min(255, v * 1.1) * .4)))
    depth = (34, 22, 14) if light else (16, 9, 5)
    for j in range(8, 0, -1): im.paste(depth, (0, 0), mask(j, j))
    im.paste(grain_fill(face), (0, 0), M0); im.save(os.path.join(B, out), quality=93)
DARK, LIGHT = (74, 48, 30), (242, 228, 200)
CAPS = ('ISSIZ ADADA', '6 ÇOCUK'); TITLE = ('Issız Adada', '6 Çocuk')
SETS = [('Oswald', 'Oswald.ttf', ['Bold', 'SemiBold'], CAPS), ('Anton', 'Anton-Regular.ttf', None, CAPS),
        ('Bebas Neue', 'BebasNeue.ttf', None, CAPS), ('Archivo Black', 'ArchivoBlack.ttf', None, CAPS),
        ('Oswald Bb/kk', 'Oswald.ttf', ['Bold', 'SemiBold'], TITLE), ('Merriweather Bb/kk', 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold'], TITLE)]
labels = []
for i, (nm, fn, st, tx) in enumerate(SETS):
    make(f'X{2*i+1}.jpg', fn, st, *tx, DARK, False); labels.append(f'X{2*i+1} {nm} koyu')
    make(f'X{2*i+2}.jpg', fn, st, *tx, LIGHT, True); labels.append(f'X{2*i+2} {nm} açık')
c = Image.new('RGB', (1280, 360 * 6)); d = ImageDraw.Draw(c); lf = ImageFont.truetype(os.path.join(B, '..', '..', 'theseus', 'fonts', 'FiraSans-Bold.ttf'), 18)
for i, lb in enumerate(labels):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'X{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 260, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 333), lb, fill=(255, 110, 90), font=lf)
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_X_hepsi.jpg', quality=88); print('ok')
