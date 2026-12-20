# Kapak U (20 Ara): T5 (Merriweather, koyu kahve) + derinlik efektleri (Ömer: "çok flat").
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import kapak_r as R
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
FN, ST = 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold']
f1 = R.fit(FN, ST, 'ıssız adada', 560); f2 = R.fit(FN, ST, '6 çocuk', 600)
def mask(dx=0, dy=0):
    t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
    d.text((1150 + dx, 120 + dy), 'ıssız adada', font=f1, fill=255, anchor='rs'); d.text((1235 + dx, 262 + dy), '6 çocuk', font=f2, fill=255, anchor='rs'); return t
M0 = mask(); rng = np.random.default_rng(7)
def grain_fill(col, amt=26, grad=0.25):
    a = np.zeros((H, W, 3), np.float32) + np.array(col, np.float32)
    yy = np.linspace(1 + grad, 1 - grad, H)[:, None, None]; a *= yy                       # üstten alta hafif koyulaşma
    n = Image.fromarray(np.clip(128 + rng.normal(0, 60, (H, W)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    a += (np.asarray(n, np.float32)[..., None] - 128) / 60 * amt * 0.45; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def dist(m, p=0.07):   # hafif aşınma (eski baskı)
    a = np.asarray(m).astype(np.float32); n = rng.random(a.shape) < p
    a[n] *= 0.35; return Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
BR, BR2, CR = (52, 34, 22), (30, 18, 10), (244, 232, 208)
def halo(im, k=.5): im.paste(CR, (0, 0), M0.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(min(255, v * 1.1) * k)))

# U1: sert krem gölge (ofset) + dokulu kahve
im = R.base.copy(); halo(im, .35)
im.paste(CR, (0, 0), mask(6, 6)); im.paste(grain_fill(BR), (0, 0), M0); im.save(os.path.join(B, 'U1.jpg'), quality=93)
# U2: 3B kabartma (katman katman koyu derinlik) + üstte dokulu yüz
im = R.base.copy(); halo(im, .45)
for k in range(9, 0, -1): im.paste((22, 13, 8), (0, 0), mask(k, k))
im.paste(grain_fill((70, 46, 30), 22, .3), (0, 0), M0); im.save(os.path.join(B, 'U2.jpg'), quality=93)
# U3: kabartma baskı (üst-sol ışık, alt-sağ gölge) + aşınmış mürekkep
im = R.base.copy(); halo(im, .4)
hi = ImageChops.subtract(M0, mask(2, 2)).filter(ImageFilter.GaussianBlur(1)); lo = ImageChops.subtract(M0, mask(-3, -3)).filter(ImageFilter.GaussianBlur(1))
im.paste(grain_fill(BR, 30), (0, 0), dist(M0)); im.paste(CR, (0, 0), hi.point(lambda v: int(v * .55))); im.paste((0, 0, 0), (0, 0), lo.point(lambda v: int(v * .7)))
im.save(os.path.join(B, 'U3.jpg'), quality=93)
# U4: ince krem kontur + koyu yumuşak gölge + doku
im = R.base.copy()
sh = M0.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10)); im.paste((0, 0, 0), (0, 0), ImageChops.offset(sh, 5, 7).point(lambda v: int(v * .55)))
im.paste(CR, (0, 0), M0.filter(ImageFilter.MaxFilter(7))); im.paste(grain_fill(BR2, 24, .2), (0, 0), M0); im.save(os.path.join(B, 'U4.jpg'), quality=93)
# U5: U2 + aşınma + kontur (en yoğun)
im = R.base.copy()
im.paste(CR, (0, 0), M0.filter(ImageFilter.MaxFilter(7)))
for k in range(8, 0, -1): im.paste((22, 13, 8), (0, 0), mask(k, k))
im.paste(grain_fill((66, 44, 28), 26, .3), (0, 0), dist(M0, .05)); im.save(os.path.join(B, 'U5.jpg'), quality=93)
# U6: harflerin içinde görselin kendisi (koyulaştırılmış), krem kontur + gölge
im = R.base.copy(); inner = Image.eval(R.base, lambda v: int(v * .32))
sh = M0.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8)); im.paste((0, 0, 0), (0, 0), ImageChops.offset(sh, 4, 6).point(lambda v: int(v * .5)))
im.paste(CR, (0, 0), M0.filter(ImageFilter.MaxFilter(7))); im.paste(inner, (0, 0), M0); im.save(os.path.join(B, 'U6.jpg'), quality=93)

c = Image.new('RGB', (1280, 1080)); d = ImageDraw.Draw(c)
for i in range(6):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'U{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 330, x + 40, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'U{i+1}', fill=(255, 90, 90))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_U_hepsi.jpg', quality=90)
c2 = Image.open(os.path.join(B, 'U2.jpg')).crop((560, 0, 1280, 330)); c2.save('/tmp/claude-0/s/959654824241/scratchpad/u_zoom.jpg')
print('ok')
