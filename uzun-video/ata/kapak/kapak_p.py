# Kapak P (20 Ara, Ömer: "M1, sadece fontu değiştir"): M1 aynen, renk aynı; yalnız font değişir.
# Satır genişlikleri M1'deki Oswald'la aynı tutulur (yazı çocuklara taşmasın).
import os
from PIL import Image, ImageDraw, ImageFont
import kapak_m as M
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
src = Image.open(M.K).convert('RGB'); s = W / src.width
base = M.vign(M.sepia(src.resize((W, round(src.height * s)), Image.LANCZOS).crop((0, 0, W, H))))
def F(n, sz, w=None):
    p = os.path.join(B, 'fonts', n)
    if not os.path.exists(p): p = os.path.join(B, '..', '..', 'theseus', 'fonts', n)
    f = ImageFont.truetype(p, sz)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
d0 = ImageDraw.Draw(base)
def wid(f, t): b = d0.textbbox((0, 0), t, font=f, anchor='ls'); return b[2] - b[0], -b[1]
W1, _ = wid(M.osw(70), 'ISSIZ ADADA'); W2, H2 = wid(M.osw(178, 700), '6 ÇOCUK')
def fit(n, w, t, target, maxh=None):
    sz = 300
    while sz > 20:
        f = F(n, sz, w); ww, hh = wid(f, t)
        if ww <= target and (maxh is None or hh <= maxh): return f
        sz -= 2
FONTS = [('Anton', 'Anton-Regular.ttf', None), ('Bebas Neue', 'BebasNeue.ttf', None), ('Archivo Black', 'ArchivoBlack.ttf', None),
         ('DM Serif', 'DMSerif.ttf', None), ('Staatliches', 'Staatliches.ttf', None), ('Abril Fatface', 'Abril.ttf', None),
         ('Teko', 'Teko.ttf', 600), ('Cinzel', 'Cinzel.ttf', 800)]
for i, (name, fn, w) in enumerate(FONTS):
    f1 = fit(fn, w, 'ISSIZ ADADA', W1); f2 = fit(fn, w, '6 ÇOCUK', W2, H2 * 1.08)
    im = M.text(base.copy(), [((1230, 92), 'ISSIZ ADADA', f1, 'rs'), ((1230, 270), '6 ÇOCUK', f2, 'rs')])
    im.save(os.path.join(B, f'P{i+1}.jpg'), quality=93)
c = Image.new('RGB', (1280, 1440)); d = ImageDraw.Draw(c)
for i, (name, _, _) in enumerate(FONTS):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'P{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 150, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'P{i+1} {name}', fill=(255, 90, 90))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_P_hepsi.jpg', quality=88); print('ok')
