# Kapak R (20 Ara, Ömer referansı: küçük harf, kalın klasik tırnaklı yazı). M1 kadrajı ve rengi aynen.
import os
from PIL import Image, ImageDraw, ImageFont
import kapak_m as M
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
src = Image.open(M.K).convert('RGB'); s = W / src.width
base = M.vign(M.sepia(src.resize((W, round(src.height * s)), Image.LANCZOS).crop((0, 0, W, H))))
def F(n, sz, style):
    f = ImageFont.truetype(os.path.join(B, 'fonts', n) if os.path.exists(os.path.join(B, 'fonts', n)) else os.path.join(B, '..', '..', 'theseus', 'fonts', n), sz)
    if style:
        for nm in style:
            try: f.set_variation_by_name(nm); break
            except Exception: pass
    return f
d0 = ImageDraw.Draw(base)
def wid(f, t): b = d0.textbbox((0, 0), t, font=f, anchor='ls'); return b[2] - b[0]
def fit(n, st, t, target):
    sz = 260
    while wid(F(n, sz, st), t) > target: sz -= 2
    return F(n, sz, st)
FONTS = [('Merriweather', 'Merriweather.ttf', ['Black', 'ExtraBold', 'Bold']), ('Libre Baskerville', 'LibreBaskerville.ttf', ['Bold']),
         ('Lora', 'Lora.ttf', ['Bold']), ('Vollkorn', 'Vollkorn.ttf', ['Black', 'ExtraBold', 'Bold']),
         ('EB Garamond', 'EBGaramond.ttf', ['ExtraBold', 'Bold']), ('Gelasio', 'Gelasio.ttf', ['Bold']),
         ('DM Serif', 'DMSerif.ttf', None), ('Playfair', 'PlayfairDisplay-VF.ttf', ['Black', 'ExtraBold', 'Bold'])]
for i, (name, fn, st) in enumerate(FONTS):
    f1 = fit(fn, st, 'ıssız adada', 560); f2 = fit(fn, st, '6 çocuk', 600)
    im = M.text(base.copy(), [((1150, 120), 'ıssız adada', f1, 'rs'), ((1235, 262), '6 çocuk', f2, 'rs')])
    im.save(os.path.join(B, f'R{i+1}.jpg'), quality=93)
c = Image.new('RGB', (1280, 1440)); d = ImageDraw.Draw(c)
for i, (name, _, _) in enumerate(FONTS):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'R{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 150, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'R{i+1} {name}', fill=(255, 90, 90))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_R_hepsi.jpg', quality=88); print('ok')
