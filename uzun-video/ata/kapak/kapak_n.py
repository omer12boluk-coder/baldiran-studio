# Kapak N (20 Ara): M2 yerleşimi sabit, renk/font kombinasyonları.
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import kapak_m as M
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
src = Image.open(M.K).convert('RGB'); cw = 1000; ch = round(cw * 9 / 16); x0 = src.width - cw - 20; y0 = 140
base = M.vign(M.sepia(src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)), 0.45)
def F(name, size, w=None):
    p = name if os.path.isabs(name) else os.path.join(B, 'fonts', name)
    if not os.path.exists(p): p = os.path.join(B, '..', '..', 'theseus', 'fonts', name)
    f = ImageFont.truetype(p, size)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def make(out, f1, f2, c1, c2):
    im = base.copy()
    for (xy, s, f, c) in (((1235, 92), 'ISSIZ ADADA', f1, c1), ((1235, 255), '6 ÇOCUK', f2, c2)):
        t = Image.new('L', (W, H), 0); ImageDraw.Draw(t).text(xy, s, font=f, fill=255, anchor='rs')
        im.paste((0, 0, 0), (0, 0), t.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .65)))
        im.paste(c, (0, 0), t)
    im.save(os.path.join(B, out), quality=93)
WH, TER, ORN, PEA, RUST = (246, 240, 230), (226, 124, 80), (236, 150, 72), (244, 214, 186), (205, 98, 56)
make('N1.jpg', F('BebasNeue.ttf', 74), F('BebasNeue.ttf', 200), WH, ORN)
make('N2.jpg', F('ArchivoBlack.ttf', 52), F('ArchivoBlack.ttf', 140), WH, TER)
make('N3.jpg', F('DMSerif.ttf', 66), F('DMSerif.ttf', 160), PEA, PEA)
make('N4.jpg', F('Anton-Regular.ttf', 64), F('Anton-Regular.ttf', 170), WH, RUST)
make('N5.jpg', F('Abril.ttf', 58), F('Abril.ttf', 150), PEA, TER)
make('N6.jpg', F('BebasNeue.ttf', 74), F('BebasNeue.ttf', 200), PEA, PEA)
c = Image.new('RGB', (1280, 1080)); d = ImageDraw.Draw(c)
for i in range(6):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'N{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 330, x + 40, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'N{i+1}', fill=(255, 80, 80))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_N_hepsi.jpg', quality=88)
print('ok')
