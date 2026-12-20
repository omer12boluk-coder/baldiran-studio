# Kapak S (20 Ara): M1 kadrajı (tüm kare), farklı TARZLAR: etiket kutusu, damga, gazete kupürü, el yazısı, duoton, kontur.
import os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import kapak_m as M
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
src = Image.open(M.K).convert('RGB'); s = W / src.width
raw = src.resize((W, round(src.height * s)), Image.LANCZOS).crop((0, 0, W, H))
SEP = M.vign(M.sepia(raw))
def F(n, sz, w=None):
    p = os.path.join(B, 'fonts', n)
    if not os.path.exists(p): p = os.path.join(B, '..', '..', 'theseus', 'fonts', n)
    f = ImageFont.truetype(p, sz)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
def shadow(im, t, k=.6, r=10): im.paste((0, 0, 0), (0, 0), t.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * k)))
def layer(): t = Image.new('L', (W, H), 0); return t, ImageDraw.Draw(t)
WH, RUST, INK, PAPER = (248, 244, 236), (196, 74, 44), (24, 20, 18), (236, 226, 204)

# S1 etiket: "ISSIZ ADADA" beyaz, "6 ÇOCUK" pas kırmızısı kutuda beyaz
im = SEP.copy(); f1, f2 = F('Anton-Regular.ttf', 60), F('Anton-Regular.ttf', 150)
t, d = layer(); d.text((1225, 90), 'ISSIZ ADADA', font=f1, fill=255, anchor='rs'); shadow(im, t); im.paste(WH, (0, 0), t)
bb = ImageDraw.Draw(im).textbbox((1225, 262), '6 ÇOCUK', font=f2, anchor='rs'); pad = 18
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad), fill=255); shadow(im, sh, .5, 14)
ImageDraw.Draw(im).rectangle((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad), fill=RUST)
ImageDraw.Draw(im).text((1225, 262), '6 ÇOCUK', font=f2, fill=WH, anchor='rs'); im.save(os.path.join(B, 'S1.jpg'), quality=93)

# S2 damga: eğik, çerçeveli kırmızı mürekkep damga "6 ÇOCUK / 15 AY" (pürüzlü)
im = SEP.copy(); st = Image.new('L', (620, 300), 0); d = ImageDraw.Draw(st)
d.rounded_rectangle((8, 8, 612, 292), 18, outline=255, width=12)
d.text((310, 140), '6 ÇOCUK', font=F('Staatliches.ttf', 150), fill=255, anchor='mm')
d.text((310, 245), 'ISSIZ ADADA', font=F('Staatliches.ttf', 56), fill=255, anchor='mm')
rng = np.random.default_rng(3); a = np.asarray(st).astype(np.float32)
a *= (rng.random(a.shape) > 0.12) * np.clip(0.75 + 0.4 * rng.random(a.shape), 0, 1)
st = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).rotate(-8, expand=True, resample=Image.BICUBIC)
ink = Image.new('RGB', st.size, (178, 40, 32)); im.paste(ink, (1260 - st.width, 10), st.point(lambda v: int(v * .92)))
im.save(os.path.join(B, 'S2.jpg'), quality=93)

# S3 gazete kupürü: krem kağıt şeridi, siyah daktilo yazısı, hafif eğik
im = SEP.copy(); cl = Image.new('RGBA', (640, 230), PAPER + (255,)); d = ImageDraw.Draw(cl)
d.text((320, 70), 'ISSIZ ADADA', font=F('SpecialElite.ttf', 62), fill=INK, anchor='mm')
d.text((320, 168), '6 ÇOCUK', font=F('Anton-Regular.ttf', 120), fill=INK, anchor='mm')
m = Image.new('L', cl.size, 255); md = ImageDraw.Draw(m); rng = random.Random(5)
for x in range(0, 640, 6):
    md.rectangle((x, 0, x + 6, rng.randint(0, 7)), fill=0); md.rectangle((x, 230 - rng.randint(0, 7), x + 6, 230), fill=0)
cl.putalpha(m); cl = cl.rotate(3, expand=True, resample=Image.BICUBIC)
sh = Image.new('L', (W, H), 0); sh.paste(cl.split()[3], (W - cl.width - 30, 28)); shadow(im, sh, .55, 12)
im.paste(cl, (W - cl.width - 30, 28), cl); im.save(os.path.join(B, 'S3.jpg'), quality=93)

# S4 el yazısı: beyaz keçeli kalem, eğik, altı çizili
im = SEP.copy(); t, d = layer()
d.text((1220, 120), 'ıssız adada', font=F('PermanentMarker.ttf', 70), fill=255, anchor='rs')
d.text((1220, 268), '6 çocuk', font=F('PermanentMarker.ttf', 160), fill=255, anchor='rs')
d.line((760, 292, 1220, 280), fill=255, width=10)
t = t.rotate(4, resample=Image.BICUBIC, center=(1000, 200)); shadow(im, t, .7, 8); im.paste(WH, (0, 0), t)
im.save(os.path.join(B, 'S4.jpg'), quality=93)

# S5 duoton: lacivert gölgeler + sıcak ışık, beyaz kalın yazı, "6" turuncu
g = ImageOps.autocontrast(ImageOps.grayscale(raw), cutoff=1)
im = M.vign(ImageOps.colorize(g, (14, 18, 32), (246, 232, 210), mid=(96, 104, 120)), .55)
t, d = layer(); fa = F('ArchivoBlack.ttf', 52); fb = F('ArchivoBlack.ttf', 118)
d.text((1225, 86), 'ISSIZ ADADA', font=fa, fill=255, anchor='rs'); shadow(im, t); im.paste(WH, (0, 0), t)
t, d = layer(); d.text((1225, 255), '6 ÇOCUK', font=fb, fill=255, anchor='rs'); shadow(im, t); im.paste((232, 138, 72), (0, 0), t)
im.save(os.path.join(B, 'S5.jpg'), quality=93)

# S6 kontur: büyük "6" içi boş çizgi + yanında "ÇOCUK / ISSIZ ADADA"
im = SEP.copy(); d = ImageDraw.Draw(im)
f6 = F('Anton-Regular.ttf', 330)
t, dd = layer(); dd.text((870, 320), '6', font=f6, fill=255, anchor='rs', stroke_width=7, stroke_fill=255)
inner, di = layer(); di.text((870, 320), '6', font=f6, fill=255, anchor='rs')
ring = Image.fromarray(np.clip(np.asarray(t).astype(int) - np.asarray(inner.filter(ImageFilter.MinFilter(3))).astype(int), 0, 255).astype(np.uint8))
shadow(im, ring, .6, 6); im.paste(WH, (0, 0), ring)
t, dd = layer(); dd.text((900, 205), 'ÇOCUK', font=F('Anton-Regular.ttf', 130), fill=255, anchor='ls')
dd.text((905, 285), 'ISSIZ ADADA', font=F('Anton-Regular.ttf', 62), fill=255, anchor='ls'); shadow(im, t); im.paste(WH, (0, 0), t)
im.save(os.path.join(B, 'S6.jpg'), quality=93)

c = Image.new('RGB', (1280, 1080)); d = ImageDraw.Draw(c)
for i in range(6):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'S{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 330, x + 40, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 336), f'S{i+1}', fill=(255, 80, 80))
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_S_hepsi.jpg', quality=88); print('ok')
