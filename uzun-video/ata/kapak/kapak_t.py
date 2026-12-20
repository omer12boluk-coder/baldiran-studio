# Kapak T (20 Ara, Ömer: "rengi daha belirgin, daha koyu"): R kadrajı, koyu renkler; açık gökyüzünde hafif açık hale.
import os
from PIL import Image, ImageDraw, ImageFilter
import kapak_r as R
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
def make(out, fn, st, col):
    f1 = R.fit(fn, st, 'ıssız adada', 560); f2 = R.fit(fn, st, '6 çocuk', 600); im = R.base.copy()
    t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
    d.text((1150, 120), 'ıssız adada', font=f1, fill=255, anchor='rs'); d.text((1235, 262), '6 çocuk', font=f2, fill=255, anchor='rs')
    im.paste((246, 236, 216), (0, 0), t.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(min(255, v * 1.1) * .55)))
    im.paste(col, (0, 0), t); im.save(os.path.join(B, out), quality=93)
COLS = [('koyu kahve', (46, 30, 20)), ('lacivert', (16, 22, 44)), ('pas kırmızısı', (150, 46, 26)), ('bordo', (108, 22, 30))]
FON = [('Vollkorn', 'Vollkorn.ttf', ['Black', 'ExtraBold', 'Bold']), ('Merriweather', 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold'])]
labels = []; n = 0
for fname, fn, st in FON:
    for cname, col in COLS:
        n += 1; make(f'T{n}.jpg', fn, st, col); labels.append(f'T{n} {fname} {cname}')
c = Image.new('RGB', (1280, 1440)); d = ImageDraw.Draw(c)
for i, lb in enumerate(labels):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'T{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 200, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), lb, fill=(255, 90, 90))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_T_hepsi.jpg', quality=88); print('ok')
