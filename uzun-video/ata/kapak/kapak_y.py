# Kapak Y (20 Ara, Ömer: "X6 ama daha stilistik, daha gölgeli"). Bebas Neue, açık yüz.
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import kapak_p as P
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720; rng = np.random.default_rng(11)
base = P.base; FN = os.path.join(B, 'fonts', 'BebasNeue.ttf'); d0 = ImageDraw.Draw(base)
def tw(f, t, tr): return sum(f.getlength(c) for c in t) + tr * (len(t) - 1)
def fitf(t, tr, target, th=None):
    sz = 320
    while sz > 20:
        f = ImageFont.truetype(FN, sz); b = d0.textbbox((0, 0), t, font=f, anchor='ls')
        if tw(f, t, tr * sz / 100) <= target and (th is None or -b[1] <= th): return f, tr * sz / 100
        sz -= 2
def mk_mask(tr1=0, tr2=0, scale=1.0):
    f1, t1 = fitf('ISSIZ ADADA', tr1, P.W1 * scale); f2, t2 = fitf('6 ÇOCUK', tr2, P.W2 * scale, P.H2 * 1.08 * scale)
    def mask(dx=0, dy=0):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for (t, f, tr, y) in (('ISSIZ ADADA', f1, t1, 92), ('6 ÇOCUK', f2, t2, 270)):
            x = 1230 - tw(f, t, tr)
            for c in t: d.text((x + dx, y + dy), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + tr
        return m
    return mask
def grad_face(top, bot, grain=10):
    a = np.linspace(0, 1, H)[:, None, None]; c = np.array(top, np.float32) * (1 - a) + np.array(bot, np.float32) * a
    c = np.broadcast_to(c, (H, W, 3)).copy(); n = Image.fromarray(np.clip(128 + rng.normal(0, 60, (H, W)), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    c += (np.asarray(n, np.float32)[..., None] - 128) / 60 * grain; return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
def drop(im, M0, off=(10, 14), blur=14, k=.6, grow=5):
    sh = M0.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
    im.paste((0, 0, 0), (0, 0), ImageChops.offset(sh, *off).point(lambda v: int(v * k)))
def extrude(im, mask, n, c0, c1):
    for j in range(n, 0, -1):
        t = j / n; c = tuple(int(c0[i] * (1 - t) + c1[i] * t) for i in range(3)); im.paste(c, (0, 0), mask(j, j))
CR_T, CR_B = (250, 240, 218), (226, 204, 166)
P_ = '/tmp/claude-0/s/959654824241/scratchpad/paket/'
# Y1: derin 3B (14 kat, kahveden siyaha) + geniş gölge + degrade yüz
m = mk_mask(); M0 = m(); im = base.copy(); drop(im, M0, (18, 22), 18, .65, 9)
extrude(im, m, 14, (70, 44, 26), (12, 7, 4)); im.paste(grad_face(CR_T, CR_B), (0, 0), M0); im.save(os.path.join(B, 'Y1.jpg'), quality=93)
# Y2: uzun gölge (köşegen, 40 px, solarak) + harf aralığı açık
m = mk_mask(4, 3); M0 = m(); im = base.copy()
for j in range(40, 0, -1): im.paste((0, 0, 0), (0, 0), m(j, j).point(lambda v, j=j: int(v * .5 * (1 - j / 46))))
im.paste(grad_face(CR_T, CR_B), (0, 0), M0); im.save(os.path.join(B, 'Y2.jpg'), quality=93)
# Y3: koyu kontur + 3B + iç ışık çizgisi (üst kenar) + gölge
m = mk_mask(2, 2); M0 = m(); im = base.copy(); drop(im, M0, (12, 16), 14, .6, 11)
OUT = M0.filter(ImageFilter.MaxFilter(7)); outm = lambda dx, dy: ImageChops.offset(OUT, dx, dy)
extrude(im, outm, 10, (40, 24, 14), (10, 6, 3)); im.paste((22, 13, 7), (0, 0), OUT)
im.paste(grad_face(CR_T, CR_B), (0, 0), M0)
hl = ImageChops.subtract(M0, ImageChops.offset(M0, 0, 3)).filter(ImageFilter.GaussianBlur(.8)); im.paste((255, 252, 240), (0, 0), hl)
im.save(os.path.join(B, 'Y3.jpg'), quality=93)
# Y4: geniş harf aralığı + pas kırmızısı ikinci katman (retro kayık) + gölge
m = mk_mask(8, 5, 1.0); M0 = m(); im = base.copy(); drop(im, M0, (14, 18), 16, .55, 7)
extrude(im, m, 6, (22, 13, 7), (10, 6, 3)); im.paste((176, 64, 36), (0, 0), m(-5, -5).point(lambda v: v) if False else m(5, 5))
im.paste(grad_face(CR_T, CR_B), (0, 0), M0); im.save(os.path.join(B, 'Y4.jpg'), quality=93)
# Y5: kabartma (bevel) yüz + derin 3B + gölge
m = mk_mask(2, 2); M0 = m(); im = base.copy(); drop(im, M0, (16, 20), 16, .6, 7)
extrude(im, m, 12, (60, 38, 22), (14, 8, 4)); im.paste(grad_face(CR_T, CR_B, 6), (0, 0), M0)
inner = M0.filter(ImageFilter.MinFilter(5)); edge = ImageChops.subtract(M0, inner)
lit = ImageChops.multiply(edge, ImageChops.subtract(M0, ImageChops.offset(M0, 3, 3)).filter(ImageFilter.MaxFilter(5)))
drk = ImageChops.multiply(edge, ImageChops.subtract(M0, ImageChops.offset(M0, -3, -3)).filter(ImageFilter.MaxFilter(5)))
im.paste((255, 252, 240), (0, 0), lit.point(lambda v: int(v * .9))); im.paste((150, 112, 70), (0, 0), drk.point(lambda v: int(v * .8)))
im.save(os.path.join(B, 'Y5.jpg'), quality=93)
# Y6: koyu cam bant arkada (yazının arkası hafif koyulaşır) + 3B + gölge
m = mk_mask(3, 2); M0 = m(); im = base.copy()
band = M0.filter(ImageFilter.MaxFilter(61)).filter(ImageFilter.GaussianBlur(40)); im.paste((10, 8, 6), (0, 0), band.point(lambda v: int(v * .45)))
drop(im, M0, (12, 16), 12, .6, 5); extrude(im, m, 9, (60, 38, 22), (14, 8, 4)); im.paste(grad_face(CR_T, CR_B), (0, 0), M0)
im.save(os.path.join(B, 'Y6.jpg'), quality=93)
lf = ImageFont.truetype(os.path.join(B, '..', '..', 'theseus', 'fonts', 'FiraSans-Bold.ttf'), 20)
c = Image.new('RGB', (1280, 1080)); d = ImageDraw.Draw(c)
for i in range(6):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, f'Y{i+1}.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 50, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 332), f'Y{i+1}', fill=(255, 110, 90), font=lf)
c.save(P_ + 'kapak_Y_hepsi.jpg', quality=90); Image.open(os.path.join(B, 'Y1.jpg')).crop((560, 0, 1280, 330)).save('/tmp/claude-0/s/959654824241/scratchpad/y_zoom.jpg'); print('ok')
