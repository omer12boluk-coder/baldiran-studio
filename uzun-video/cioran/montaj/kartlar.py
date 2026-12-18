# Cioran kod kartları. Nietzsche/Milgram kartları (soru, kitap, tarih, liste...) + yeni noir sahneler:
#   gece  : karanlık oda, pencere, yatakta açık gözlü bir adam, saat 03:00
#   sokak : gece boş sokak, fenerler, yürüyen silüet
#   kapi  : karanlık oda, aralık bir kapıdan sızan ışık
#   harita: Avrupa, Rășinari → Sibiu → Berlin → Paris
#   python3 kartlar.py deneme -> out/kart_*.png
import os, sys, math, importlib.util
import numpy as np
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
from r2 import W, H, F, ANT, CAR, CARI, FIR, NAVY, GOLD, CREAM, RED, ease, eout, cached
_sp = importlib.util.spec_from_file_location('nkartlar', os.path.join(KOK, '..', '..', 'nietzsche', 'montaj', 'kartlar.py'))
nk = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(nk)
from PIL import Image, ImageDraw, ImageFilter
zemin, _kamera, SIYAH, _adam = nk.zemin, nk._kamera, nk.SIYAH, nk._adam

def kitap(t, dur, baslik, yazar='EMIL CIORAN', yil='', alt=None, damga=None, t_damga=1.0):
    return nk.kitap(t, dur, baslik, yazar, yil, alt, damga, t_damga)

def _isik(fr, x, y, r, renk, guc=1.0):
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for k in range(r, 0, -max(4, r // 14)): gd.ellipse((x - k, y - k, x + k, y + k), fill=renk + (int(guc * 6 + (r - k) / r * 40 * guc),))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 6 + 2)))

# ---------- gece: oda, pencere, yatak, saat ----------
def gece(t, dur, saat='03:00', yazi=None, goz=True):
    def taban():
        fr = Image.new('RGBA', (W, H), (8, 10, 18, 255)); d = ImageDraw.Draw(fr)
        px, py, pw, ph = 1180, 150, 420, 520                                         # pencere
        d.rectangle((px, py, px + pw, py + ph), fill=(26, 34, 58, 255))
        for k in range(40): d.point((px + (k * 97) % pw, py + (k * 53) % (ph // 2)), fill=(150, 160, 190, 255))
        d.ellipse((px + 260, py + 70, px + 340, py + 150), fill=(210, 214, 230, 255))   # ay
        d.rectangle((px - 10, py - 10, px + pw + 10, py + ph + 10), outline=(4, 5, 8, 255), width=22)
        d.line((px + pw / 2, py, px + pw / 2, py + ph), fill=(4, 5, 8, 255), width=16); d.line((px, py + ph / 2, px + pw, py + ph / 2), fill=(4, 5, 8, 255), width=16)
        isik = Image.new('RGBA', (W, H), (0, 0, 0, 0)); idr = ImageDraw.Draw(isik)          # pencereden düşen ışık
        idr.polygon([(px, py + ph), (px + pw, py + ph), (px + pw - 200, H), (px - 520, H)], fill=(120, 140, 190, 26))
        fr.alpha_composite(isik.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(fr)
        d.rectangle((0, 900, W, H), fill=(6, 7, 12, 255))
        d.rectangle((180, 700, 1280, 860), fill=SIYAH); d.rectangle((150, 560, 210, 900), fill=SIYAH)   # yatak + başlık
        d.rectangle((210, 640, 470, 715), fill=(20, 22, 32, 255))                     # yastık
        d.polygon([(420, 720), (1280, 700), (1280, 760), (420, 770)], fill=(16, 18, 28, 255))   # yorgan
        d.ellipse((290, 600, 400, 700), fill=SIYAH)                                   # baş, tavana bakıyor
        d.rectangle((1360, 760, 1540, 900), fill=SIYAH)                               # komodin
        return fr
    fr = cached(('gece_taban',), taban).copy(); d = ImageDraw.Draw(fr)
    if goz:                                                                            # açık göz: küçük bir parıltı, ara ara kırpılır
        kirp = (t % 4.0) < 0.12
        if not kirp: d.ellipse((352, 628, 362, 636), fill=(200, 205, 220, 255))
    _isik(fr, 1450, 715, 120, (255, 80, 60), .6)                                       # saat ışığı
    d = ImageDraw.Draw(fr)
    yan = (int(t * 2) % 2 == 0) or True
    d.text((1450, 715), saat if yan else saat.replace(':', ' '), font=F(ANT, 64), fill=(255, 96, 70, 255), anchor='mm')
    if yazi:
        a = eout((t - .3) / .6); d.text((W / 2, 110), yazi, font=F(CARI, 62), fill=tuple(int(c * a) for c in CREAM) + (255,), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.09, .42, .6)

# ---------- sokak: gece boş sokak, fenerler, yürüyen adam ----------
def sokak(t, dur, yazi=None):
    def taban():
        fr = Image.new('RGBA', (W, H), (7, 9, 16, 255)); d = ImageDraw.Draw(fr)
        for bx, bw, bh in ((0, 300, 700), (280, 240, 560), (520, 200, 640), (1300, 260, 600), (1540, 380, 720)):
            d.rectangle((bx, 880 - bh, bx + bw, 880), fill=(12, 14, 22, 255))
            for wy in range(880 - bh + 60, 860, 120):
                for wx in range(bx + 30, bx + bw - 40, 80): d.rectangle((wx, wy, wx + 26, wy + 46), fill=(16, 18, 26, 255))
        d.rectangle((0, 880, W, H), fill=(14, 14, 18, 255))
        for k in range(8): d.line((0, 880 + k * 26, W, 880 + k * 28), fill=(22, 22, 26, 255), width=2)
        for x in (420, 960, 1500):
            d.rectangle((x - 8, 480, x + 8, 880), fill=SIYAH); d.rectangle((x - 30, 450, x + 30, 490), fill=SIYAH)
            _isik(fr, x, 470, 170, (255, 200, 120), .9); d = ImageDraw.Draw(fr)
            d.rectangle((x - 18, 458, x + 18, 482), fill=(255, 222, 160, 255))
            d.ellipse((x - 160, 860, x + 160, 900), fill=(60, 50, 36, 255))
        return fr
    fr = cached(('sokak_taban',), taban).copy(); d = ImageDraw.Draw(fr)
    x = 200 + (t / max(dur, .1)) * 1300; adim = math.sin(t * 5) * 12
    _adam(d, x, 880, 1.0, egil=.15 + adim / 200)
    if yazi:
        a = eout((t - .3) / .6); d.text((W / 2, 120), yazi, font=F(CARI, 60), fill=tuple(int(c * a) for c in CREAM) + (255,), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.06, .5, .6)

# ---------- kapı: karanlık oda, aralık kapı, sızan ışık ----------
def kapi(t, dur, yazi=None, aralik=1.0):
    fr = Image.new('RGBA', (W, H), (6, 7, 11, 255)); d = ImageDraw.Draw(fr)
    kx, ky, kw, kh = 860, 190, 300, 690
    a = eout(t / 1.5) * aralik; ac = int(20 + 110 * a)
    isik = Image.new('RGBA', (W, H), (0, 0, 0, 0)); idr = ImageDraw.Draw(isik)
    idr.polygon([(kx + kw - ac, ky + kh), (kx + kw, ky + kh), (kx + kw + 520 * a + 80, H), (kx + kw - ac - 200 * a, H)], fill=(255, 214, 150, 60))
    fr.alpha_composite(isik.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(fr)
    d.rectangle((kx + kw - ac, ky, kx + kw, ky + kh), fill=(255, 226, 170, 255))      # aralıktan ışık
    d.rectangle((kx, ky, kx + kw - ac, ky + kh), fill=(14, 15, 22, 255))               # kapı kanadı
    d.rectangle((kx - 16, ky - 16, kx + kw + 16, ky + kh), outline=SIYAH, width=18)
    d.ellipse((kx + kw - ac - 40, ky + kh / 2 - 10, kx + kw - ac - 20, ky + kh / 2 + 10), fill=(60, 56, 50, 255))
    d.rectangle((0, ky + kh, W, H), fill=(10, 10, 14, 255))
    _adam(d, 430, ky + kh + 120, 1.15)                                                 # odada oturan/duran adam, kapıya bakıyor
    if yazi:
        b = eout((t - .4) / .6); d.text((W / 2, 110), yazi, font=F(CARI, 60), fill=tuple(int(c * b) for c in CREAM) + (255,), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.07, .55, .55)

# ---------- harita: Avrupa ----------
YER = {'Rășinari': (23.98, 45.71), 'Sibiu': (24.15, 45.79), 'Bükreş': (26.10, 44.43), 'Berlin': (13.40, 52.52), 'Paris': (2.35, 48.86)}
def _xy(n): lo, la = YER[n]; return (150 + (lo + 1) * 60, 110 + (55 - la) * 78)
def harita(t, dur, rota=('Rășinari', 'Sibiu'), baslik='', t_rota=0.4, sure=2.5, vurgu=None):
    fr = Image.new('RGB', (W, H), (14, 20, 34)); d = ImageDraw.Draw(fr)
    for la in range(42, 56): y = 110 + (55 - la) * 78; d.line((0, y, W, y), fill=(22, 30, 50), width=1)
    for lo in range(-1, 30, 2): x = 150 + (lo + 1) * 60; d.line((x, 0, x, H), fill=(22, 30, 50), width=1)
    for ad, lo, la in (('FRANSA', 2.5, 46.8), ('ALMANYA', 10.3, 51.0), ('ROMANYA', 25.0, 46.6), ('MACARİSTAN', 19.2, 47.2), ('AVUSTURYA', 14.2, 47.6), ('POLONYA', 19.5, 52.0)):
        x, y = 150 + (lo + 1) * 60, 110 + (55 - la) * 78; d.text((x, y), ad, font=F(FIR, 34), fill=(52, 64, 92), anchor='mm')
    if baslik: d.text((W - 120, 80), baslik, font=F(FIR, 38), fill=GOLD, anchor='rm')
    pts = [_xy(n) for n in rota]
    a = ease((t - t_rota) / sure); tot = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) or 1; hedef = tot * a; acc = 0
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]; L_ = math.dist(p, q)
        for k in range(0, int(L_), 30):
            if acc + k > hedef: break
            u0, u1 = k / L_, min(1, (k + 18) / L_)
            d.line((p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0, p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1), fill=RED, width=7)
        acc += L_
    acc = 0
    for i, n in enumerate(rota):
        if i: acc += math.dist(pts[i - 1], pts[i])
        if acc > hedef + 1 and i: continue
        x, y = pts[i]; r = 18 if n == vurgu else 12; ust = n == 'Sibiu'
        d.ellipse((x - r, y - r, x + r, y + r), fill=RED if n == vurgu else GOLD)
        d.text((x + 28, y - (40 if ust else 0)), n.upper(), font=F(ANT, 56 if n == vurgu else 46), fill=CREAM, anchor='lm')
    return _kamera(fr, t, dur, 1.0, 1.06)


# ---------- söz: koyu kırmızı zemin, büyük serif söz; kelimeler Ömer söyledikçe yazılır ----------
def _soz_duzen(metin, boyut):
    import re as _re
    f = F(CARI, boyut); en = 1500; satirlar = []
    for cum in [c for c in _re.split(r'(?<=[.?!])\s+', metin) if c]:
        satirlar.append([]); gen = 0
        for w in cum.split():
            g = f.getlength(w + ' ')
            if gen + g > en and satirlar[-1]: satirlar.append([]); gen = 0
            satirlar[-1].append(w); gen += g
    return f, satirlar

def soz(t, dur, metin='', kim='Emil Cioran', zamanlar=None):
    def taban():
        fr = Image.new('RGB', (W, H), (98, 16, 22)); a = np.zeros((H, W), np.float32)
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .62))
        k = np.clip(1.08 - r * .8, .3, 1.0)[..., None]
        arr = np.asarray(fr, np.float32) * k + np.random.default_rng(3).normal(0, 4, (H, W, 1))
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    fr = cached(('soz_taban',), taban).copy(); d = ImageDraw.Draw(fr)
    boyut = 84 if len(metin) < 70 else 72 if len(metin) < 120 else 62
    f, satirlar = cached(('soz_d', metin, boyut), lambda: _soz_duzen(metin, boyut))
    lh = int(boyut * 1.32); y0 = H / 2 - lh * len(satirlar) / 2 - 30
    ws = [w for sat in satirlar for w in sat]
    if not zamanlar or len(zamanlar) != len(ws): zamanlar = [0.3 + i * (max(1, dur - 1.6) / max(1, len(ws))) for i in range(len(ws))]
    x_ilk = W / 2 - max(f.getlength(' '.join(sat)) for sat in satirlar) / 2
    d.text((x_ilk - 30, y0 - 40), '“', font=F(CAR, 190), fill=GOLD, anchor='rm')
    i = 0
    for j, sat in enumerate(satirlar):
        x = W / 2 - f.getlength(' '.join(sat)) / 2; y = y0 + j * lh
        for w in sat:
            a = max(0.0, min(1.0, (t - zamanlar[i] + .04) / .18))
            if a > 0: d.text((x, y + (1 - a) * 8), w, font=f, fill=tuple(int(28 + (c - 28) * a) for c in CREAM))
            x += f.getlength(w + ' '); i += 1
    if kim:
        a = max(0.0, min(1.0, (t - zamanlar[-1] - .35) / .4))
        if a > 0:
            d.text((W / 2, y0 + len(satirlar) * lh + 50), '— ' + kim, font=F(FIR, 40),
                   fill=tuple(int(40 + (c - 40) * a) for c in GOLD), anchor='mm')
    return _kamera(fr, t, dur, 1.0, 1.04, .5, .5)

KARTLAR = dict(nk.KARTLAR)
KARTLAR.update(soz=soz, kitap=kitap, gece=gece, sokak=sokak, kapi=kapi, harita=harita)

if __name__ == '__main__':
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    for ad, f in (('gece', lambda: gece(2.0, 6, yazi=None)), ('sokak', lambda: sokak(2.0, 5)), ('kapi', lambda: kapi(2.0, 5)),
                  ('harita', lambda: harita(4, 5, rota=('Rășinari', 'Sibiu', 'Berlin', 'Paris'), vurgu='Paris')),
                  ('kitap', lambda: kitap(2, 4, 'DOĞMUŞ OLMANIN\nSAKINCASI', yil=1973)), ('soru', lambda: KARTLAR['soru'](2, 4, 'SAAT ÜÇ'))):
        f().save(os.path.join(KOK, 'out', f'kart_{ad}.png'))
    print('ok')
