# Nietzsche kod kartları. Milgram kartlarından soru/kitap/oran alınır, buradakiler yeni.
#   python3 kartlar.py deneme   -> out/kart_*.png
import os, sys, math
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'milgram', 'montaj'))
from r2 import W, H, F, ANT, CAR, CARI, FIR, FIRR, NAVY, GOLD, CREAM, RED, INK, ease, eout, cached, stamp_img
import importlib.util
_sp = importlib.util.spec_from_file_location('mkartlar', os.path.join(KOK, '..', '..', 'milgram', 'montaj', 'kartlar.py'))
mk = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(mk)
from PIL import Image, ImageDraw, ImageFilter
zemin, _kamera, kitap_m = mk.zemin, mk._kamera, mk.kitap
DIM = (120, 112, 98)


def kitap(t, dur, baslik, yazar='FRIEDRICH NIETZSCHE', yil='', alt=None, damga=None, t_damga=1.0):
    fr = kitap_m(t, dur, baslik, yazar, yil, alt)
    if damga and t >= t_damga:
        im = cached(('stp', damga), lambda: stamp_img(damga, 92)); a = eout((t - t_damga) / .25)
        im2 = im.rotate(-8, expand=True, resample=Image.BICUBIC)
        s = 1.6 - .6 * a; im3 = im2.resize((int(im2.width * s), int(im2.height * s)))
        fr.paste(im3, (int(W / 2 - im3.width / 2 + 40), int(H / 2 - im3.height / 2 + 120)), im3)
    return fr


# ---------- büyük söz (genişliğe sığdırır, gerekirse iki satır) ----------
def soru(t, dur, metin, alt=None, renk=CREAM):
    fr = Image.new('RGB', (W, H), (6, 7, 12)); d = ImageDraw.Draw(fr)
    a = eout(t / .5); size = 170
    satir = metin.split('\n')
    while size > 80 and max(F(ANT, size).getlength(x) for x in satir) > 1680: size -= 6
    if len(satir) == 1 and F(ANT, 170).getlength(metin) > 1680:
        ws = metin.split(); k = len(ws) // 2; satir = [' '.join(ws[:k]), ' '.join(ws[k:])]; size = 150
        while size > 80 and max(F(ANT, size).getlength(x) for x in satir) > 1680: size -= 6
    lh = int(size * 1.1); y0 = H / 2 - (40 if alt else 0) - lh * (len(satir) - 1) / 2
    for i, x in enumerate(satir):
        d.text((W / 2, y0 + i * lh), x, font=F(ANT, size), fill=tuple(int(c * a) for c in renk), anchor='mm')
    if alt: d.text((W / 2, y0 + lh * (len(satir) - 1) + 150), alt, font=F(CARI, 60), fill=tuple(int(c * a) for c in GOLD), anchor='mm')
    return _kamera(fr, t, dur, 1.0, 1.04)


# ---------- görsel bekleniyor ----------
def yer_tutucu(t, dur, ad):
    fr = zemin(20).convert('RGB'); d = ImageDraw.Draw(fr)
    d.text((W / 2, H / 2 - 30), ad.upper(), font=F(ANT, 120), fill=(90, 86, 80), anchor='mm')
    d.text((W / 2, H / 2 + 80), 'görsel bekleniyor', font=F(CARI, 50), fill=(90, 86, 80), anchor='mm')
    return fr


# ---------- tarih / yer kartı ----------
def tarih(t, dur, ust, alt=None):
    fr = zemin(11, cy=.42).convert('RGBA'); d = ImageDraw.Draw(fr)
    a = eout(t / .6)
    d.text((W / 2, H / 2 - 40 + (1 - a) * 30), ust, font=F(ANT, 190), fill=tuple(int(c * a) for c in CREAM), anchor='mm')
    if alt:
        b = eout((t - .4) / .6)
        d.line((W / 2 - 260 * b, H / 2 + 90, W / 2 + 260 * b, H / 2 + 90), fill=GOLD, width=4)
        d.text((W / 2, H / 2 + 160), alt, font=F(CARI, 70), fill=tuple(int(c * b) for c in GOLD), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.05)


# ---------- satır satır liste ----------
def liste(t, dur, baslik, satirlar, zamanlar=None, kirmizi=None, alt=None):
    fr = zemin(12, cx=.42).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.text((220, 170), baslik, font=F(FIR, 44), fill=GOLD, anchor='lm')
    if zamanlar is None: zamanlar = [0.3 + 0.9 * i for i in range(len(satirlar))]
    y = 320; fs = 84 if len(satirlar) <= 4 else 70
    for i, (s, tz) in enumerate(zip(satirlar, zamanlar)):
        if t < tz: break
        a = eout((t - tz) / .45)
        c = RED if kirmizi is not None and i == kirmizi else CREAM
        d.text((220 + (1 - a) * 40, y), s, font=F(CAR, fs), fill=tuple(int(v * a) for v in c), anchor='lm')
        y += int(fs * 1.55)
    if alt: d.text((220, H - 140), alt, font=F(CARI, 44), fill=DIM, anchor='lm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.04, .4, .5)


# ---------- kopya ızgarası: 40 kitap, birkaçı dağıtıldı ----------
def kopya(t, dur, toplam=40, dagitilan=7, t_dolu=1.2, ust='BÖYLE BUYURDU ZERDÜŞT · DÖRDÜNCÜ KISIM · 1885', buyuk='40 KOPYA'):
    fr = zemin(13).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.text((W / 2, 140), ust, font=F(FIR, 40), fill=GOLD, anchor='mm')
    d.text((W / 2, 300), buyuk, font=F(ANT, 180), fill=CREAM, anchor='mm')
    cols = 20; sx = 76; x0 = W / 2 - (cols - 1) * sx / 2; y0 = 560
    n = int(dagitilan * ease((t - t_dolu) / 1.6)) if t > t_dolu else 0
    for i in range(toplam):
        x = x0 + (i % cols) * sx; y = y0 + (i // cols) * 170
        lit = i < n
        c = GOLD if lit else (70, 68, 64)
        d.rectangle((x - 24, y - 60, x + 24, y + 60), fill=c); d.rectangle((x - 24, y - 60, x - 16, y + 60), fill=tuple(int(v * .7) for v in c))
    if t > t_dolu + 1.8:
        b = eout((t - t_dolu - 1.8) / .5)
        d.text((W / 2, 960), 'Dağıtılan: bir avuç', font=F(CARI, 60), fill=tuple(int(v * b) for v in CREAM), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.05)


# ---------- delilik mektubu ----------
def mektup(t, dur, imza='Çarmıha Gerilmiş', satirlar=('Torino, 4 Ocak 1889', '', 'Bana yeni bir şarkı söyle:', 'dünya aydınlandı', 've bütün gökler seviniyor.'), t_imza=1.2):
    fr = zemin(14, cy=.35).convert('RGBA')
    def kag():
        w, h = 900, 1000
        im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rectangle((36, 44, w + 36, h + 44), fill=(0, 0, 0, 150))
        dd.rectangle((14, 14, w + 14, h + 14), fill=(232, 222, 198, 255))
        for k in range(14): dd.line((70, 170 + k * 56, w - 40, 170 + k * 56), fill=(205, 192, 165), width=2)
        y = 110
        for s in satirlar:
            dd.text((80, y), s, font=F(CARI, 52), fill=(40, 34, 30)); y += 74
        return im
    k = cached(('mektup', tuple(satirlar)), kag).copy()
    if t >= t_imza:
        a = min(1, (t - t_imza) / 1.0); dd = ImageDraw.Draw(k)
        txt = imza[:max(1, int(len(imza) * a))]
        dd.text((150, 820), txt, font=F(CARI, 96), fill=(120, 20, 20))
    k2 = k.rotate(3, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(k2, (int(W / 2 - k2.width / 2), int(H / 2 - k2.height / 2)))
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.08, .55, .6)


# ---------- yolculuk haritası (stilize Orta Avrupa) ----------
YER = {'Röcken': (12.12, 51.24), 'Leipzig': (12.37, 51.34), 'Basel': (7.59, 47.56), 'Sils-Maria': (9.77, 46.43),
       'Nice': (7.26, 43.70), 'Cenova': (8.93, 44.41), 'Torino': (7.68, 45.07), 'Jena': (11.59, 50.93), 'Weimar': (11.33, 50.98),
       'Venedik': (12.33, 45.44)}
def _xy(n):
    lon, lat = YER[n]; return (360 + (lon - 6) * 190, 90 + (52 - lat) * 112)
def harita(t, dur, rota=('Basel', 'Sils-Maria', 'Cenova', 'Nice', 'Torino'), baslik='ON YIL, ON ŞEHİR, HİÇ EV YOK', t_rota=0.4, sure=3.0, vurgu=None):
    fr = Image.new('RGB', (W, H), (14, 20, 34)); d = ImageDraw.Draw(fr)
    for lat in range(43, 53): d.line((0, 90 + (52 - lat) * 112, W, 90 + (52 - lat) * 112), fill=(22, 30, 50), width=1)
    for lon in range(5, 15): x = 360 + (lon - 6) * 190; d.line((x, 0, x, H), fill=(22, 30, 50), width=1)
    kiyi = [(4.5, 43.35), (5.37, 43.3), (5.93, 43.12), (7.0, 43.55), (7.26, 43.70), (7.78, 43.82), (8.48, 44.31), (8.93, 44.41), (9.82, 44.10), (10.31, 43.55), (10.6, 42.6), (4.5, 42.6)]
    d.polygon([(360 + (lo - 6) * 190, 90 + (52 - la) * 112) for lo, la in kiyi], fill=(10, 30, 52))
    for ad, lo, la in (('ALMANYA', 10.6, 50.0), ('İSVİÇRE', 8.2, 46.9), ('İTALYA', 10.6, 45.2), ('FRANSA', 5.6, 46.6), ('AKDENİZ', 8.4, 43.3)):
        d.text((360 + (lo - 6) * 190, 90 + (52 - la) * 112), ad, font=F(FIR, 34), fill=(52, 64, 92), anchor='mm')
    d.text((W - 120, 80), baslik, font=F(FIR, 38), fill=GOLD, anchor='rm')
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
        x, y = pts[i]; r = 18 if n == vurgu else 12
        d.ellipse((x - r, y - r, x + r, y + r), fill=RED if n == vurgu else GOLD)
        d.text((x + 28, y), n.upper(), font=F(ANT, 56 if n == vurgu else 46), fill=CREAM, anchor='lm')
    return _kamera(fr, t, dur, 1.0, 1.06)


# ---------- noir: Torino meydanı, at, arabacı, Nietzsche ----------
SIYAH = (4, 5, 8, 255)
def _at(d, x, y, s=1.0, bas=0.0):
    """Sola bakan at silüeti; (x, y) arka toynakların zemindeki ortası."""
    P = lambda px, py: (x + px * s, y + py * s)
    d.ellipse([P(-330, -300), P(-20, -150)], fill=SIYAH)                       # gövde
    d.polygon([P(-300, -280), P(-360, -400 + bas * 60), P(-410, -440 + bas * 80), P(-430, -420 + bas * 80), P(-350, -250), P(-300, -190)], fill=SIYAH)   # boyun
    d.polygon([P(-410, -460 + bas * 80), P(-500, -380 + bas * 90), P(-505, -350 + bas * 90), P(-470, -345 + bas * 90), P(-400, -400 + bas * 80)], fill=SIYAH)  # baş
    d.polygon([P(-405, -455 + bas * 80), P(-395, -495 + bas * 80), P(-385, -455 + bas * 80)], fill=SIYAH)    # kulak
    for bx, eg in ((-300, 0), (-260, 10), (-80, -8), (-45, 6)):                 # bacaklar
        d.polygon([P(bx - 16, -170), P(bx + 16, -170), P(bx + 10 + eg, -10), P(bx + 22 + eg, 0), P(bx - 12 + eg, 0), P(bx - 10 + eg, -170)], fill=SIYAH)
    d.polygon([P(-30, -270), P(20, -220), P(35, -120), P(10, -130), P(-10, -210)], fill=SIYAH)               # kuyruk

def _araba(d, x, y, s=1.0):
    P = lambda px, py: (x + px * s, y + py * s)
    d.rectangle([P(0, -330), P(300, -150)], fill=SIYAH); d.rectangle([P(40, -420), P(120, -330)], fill=SIYAH)
    for cx, r in ((60, 95), (250, 95)):
        d.ellipse([P(cx - r, -r - 10), P(cx + r, r - 10)], outline=SIYAH, width=int(14 * s))
    d.line([P(0, -230), P(-60, -250)], fill=SIYAH, width=int(14 * s))

def _adam(d, x, y, s=1.0, egil=0.0, kol=None, yatik=False):
    P = lambda px, py: (x + px * s, y + py * s)
    if yatik:
        d.ellipse([P(-160, -60), P(-100, -10)], fill=SIYAH); d.polygon([P(-110, -55), P(120, -50), P(140, 0), P(-100, 0)], fill=SIYAH); return
    hx = egil * 70
    d.ellipse([P(-28 + hx, -330), P(28 + hx, -270)], fill=SIYAH)                                 # baş
    d.polygon([P(-55 + hx * .7, -270), P(55 + hx * .7, -270), P(70, -90), P(-70, -90)], fill=SIYAH)  # palto
    d.polygon([P(-40, -95), P(-8, -95), P(-14, 0), P(-44, 0)], fill=SIYAH); d.polygon([P(8, -95), P(40, -95), P(44, 0), P(14, 0)], fill=SIYAH)
    if kol: d.line([P(hx * .6, -240), P(*kol)], fill=SIYAH, width=int(22 * s))

def at(t, dur, faz='kirbac', yazi=None):
    def taban():
        fr = zemin(30, cx=.42, cy=.3, r=.8).convert('RGBA'); d = ImageDraw.Draw(fr)
        d.rectangle((0, 860, W, H), fill=(22, 22, 26, 255))
        for k in range(9): d.line((0, 860 + k * 26, W, 860 + k * 30), fill=(30, 30, 34, 255), width=2)
        for bx, bw, bh in ((0, 260, 640), (240, 220, 520), (1540, 380, 700), (1380, 200, 480)):    # binalar
            d.rectangle((bx, 860 - bh, bx + bw, 860), fill=(12, 13, 18, 255))
            for wy in range(860 - bh + 50, 840, 110):
                for wx in range(bx + 30, bx + bw - 40, 70): d.rectangle((wx, wy, wx + 28, wy + 50), fill=(40, 34, 24, 255))
        return fr
    fr = cached(('at_taban',), taban).copy(); d = ImageDraw.Draw(fr)
    gx = 900
    _araba(d, gx + 60, 870, 1.0)
    if faz == 'kirbac':
        k = math.sin(t * 5.0)
        _adam(d, gx + 150, 540, .8, kol=(150 - 180 * (.5 + .5 * k), -480))                     # arabacı (arabanın üstünde)
        ux, uy = gx + 150 + (150 - 180 * (.5 + .5 * k)) * .8, 540 - 480 * .8
        d.line([(ux, uy), (ux - 260, uy - 60 + 160 * k), (gx - 300, 560 + 40 * k)], fill=SIYAH, width=5)   # kırbaç
        _at(d, gx, 870, 1.0, bas=.4 + .4 * max(0, k))
        _adam(d, 260 + 30 * t, 870, 1.0)                                                       # uzakta Nietzsche
    elif faz == 'sarilma':
        _adam(d, gx + 150, 540, .8, kol=(40, -300))
        _at(d, gx, 870, 1.0, bas=.2)
        a = eout(t / 1.2)
        _adam(d, gx - 640 + 160 * a, 870, 1.0, egil=.6 * a, kol=(150 + 10 * a, -330))
    else:
        _adam(d, gx + 150, 540, .8, kol=(40, -300))
        _at(d, gx, 870, 1.0, bas=.1)
        a = eout(t / .8)
        if a < 1: _adam(d, gx - 480, 870, 1.0, egil=.6 + .8 * a, kol=(120, -150 * (1 - a)))
        else: _adam(d, gx - 480, 870, 1.0, yatik=True)
    # sis
    sis = Image.new('RGBA', (W, H), (190, 180, 160, 0)); sd = ImageDraw.Draw(sis)
    for i in range(6): sd.ellipse((-300 + ((i * 420 + t * 40) % (W + 600)) - 300, 640 + 40 * (i % 3), ((i * 420 + t * 40) % (W + 600)) + 200, 860), fill=(190, 180, 160, 18))
    fr.alpha_composite(sis.filter(ImageFilter.GaussianBlur(40)))
    if yazi: ImageDraw.Draw(fr).text((W / 2, 120), yazi, font=F(CARI, 56), fill=GOLD, anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.08, .45, .6)


# ---------- noir: fenerli deli, güpegündüz pazar yeri ----------
def lamba(t, dur, soz=None):
    fr = zemin(31, cx=.5, cy=.5, r=.55).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.rectangle((0, 880, W, H), fill=(18, 18, 22, 255))
    for i, x in enumerate((180, 420, 1440, 1700)):                                             # kalabalık
        _adam(d, x, 880, .95 + .1 * (i % 2))
    sal = math.sin(t * 2.2) * 6
    _adam(d, W / 2, 880, 1.15, kol=(130, -420 + sal))                                          # deli, fener yukarıda
    fx, fy = W / 2 + 130 * 1.15, 880 - 420 * 1.15 + sal
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for r in range(220, 0, -20): gd.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 210, 140, int(10 + (220 - r) / 4)))
    fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(fr); d.rectangle((fx - 22, fy - 30, fx + 22, fy + 30), fill=(255, 226, 160, 255), outline=SIYAH, width=5)
    if soz:
        a = eout((t - .2) / .5)
        d.text((W / 2, 170), soz, font=F(CARI, 76), fill=tuple(int(c * a) for c in CREAM) + (255,), anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.07, .5, .55)


KARTLAR = dict(at=at, lamba=lamba, yer_tutucu=yer_tutucu, soru=soru, kitap=kitap, tarih=tarih, liste=liste, kopya=kopya, mektup=mektup, harita=harita, oran=mk.oran)

if __name__ == '__main__' and sys.argv[1:2] == ['deneme']:
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    ornek = [('tarih', 2, 4, dict(ust='3 OCAK 1889', alt='Torino, İtalya')),
             ('liste', 4, 5, dict(baslik='ECCE HOMO · 1888 · BÖLÜM ADLARI', satirlar=['Neden bu kadar bilgeyim', 'Neden bu kadar akıllıyım', 'Neden bu kadar iyi kitaplar yazıyorum'])),
             ('kopya', 4, 5, {}), ('mektup', 3, 4, {}), ('harita', 4, 5, dict(vurgu='Torino')),
             ('kitap', 2, 4, dict(baslik='GÜÇ\nİSTENCİ', yil=1901, alt='Nietzsche’nin\nhiç yazmadığı kitap', damga='ELISABETH')),
             ('soru', 1, 3, dict(metin='TANRI ÖLDÜ', alt='Şen Bilim · 1882'))]
    for ad, t, dur, kw in ornek:
        KARTLAR[ad](t, dur, **kw).save(os.path.join(KOK, 'out', f'kart_{ad}.png')); print('ok', ad)
