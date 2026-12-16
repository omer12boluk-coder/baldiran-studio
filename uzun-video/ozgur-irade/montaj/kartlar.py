# Özgür irade: kodla çizilen bilgi kartları. Her kart: f(t, sure, ev) -> PIL RGB 1920x1080.
# Bilardo sahnesiyle aynı dünya: karanlık sıcak oda, tepeden tek lamba, havada toz; çizgi ve yazılar pirinç/altın, hafif parıltılı.
# İkinci renk: telefon ışığı gibi soğuk camgöbeği (kontrast).
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT, CAR, CARI, FIR, FIRR, GOLD, CREAM, ease, eout
W, H = 1920, 1080
KAGIT = (26, 18, 12)      # zemin (lamba havuzunun dışı)
GOLD = (214, 160, 82)     # vurgu: pirinç/altın
CREAM = (226, 212, 186)   # yazı: sıcak krem
SOG = (104, 156, 166)     # ikinci renk: soğuk camgöbeği
KOYU = KAGIT
SOLUK = (112, 92, 70)     # silik pirinç
DOLGU = (46, 34, 24)      # koyu dolgu (duvar, düğme içi)
KART = {}
def kart(f): KART[f.__name__] = lambda t, sure, ev: _parilti(f(t, sure, ev)); return f

_ZEM = None
def _zemin(isik=(0.5, 0.42), guc=1.0):
    """Karanlık oda + tepeden lamba havuzu + ışıkta asılı toz. (Tek kez hesaplanır.)"""
    global _ZEM
    if _ZEM is None:
        rng = np.random.default_rng(5)
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((X - W * .5) / (W * .48)) ** 2 + ((Y - H * .46) / (H * .62)) ** 2)
        havuz = np.clip(1 - r, 0, 1) ** 1.8
        koni = np.clip(1 - np.abs(X - W * .5) / (W * (.12 + .3 * Y / H)), 0, 1) ** 2 * (0.35 + 0.65 * (1 - Y / H))
        img = np.array(KAGIT, np.float32)[None, None] / 255 + havuz[..., None] * np.array([0.36, 0.24, 0.13]) + koni[..., None] * np.array([0.06, 0.045, 0.028])
        toz = np.zeros((H, W), np.float32)
        for _ in range(260):
            x, y = rng.uniform(0, W), rng.uniform(0, H * .9)
            k = koni[int(y), int(x)] + 0.3 * havuz[int(y), int(x)]
            if k > 0.08: cv2.circle(toz, (int(x), int(y)), int(rng.integers(1, 3)), float(k * rng.uniform(.4, 1)), -1, cv2.LINE_AA)
        img += cv2.GaussianBlur(toz, (0, 0), 1.2)[..., None] * np.array([0.5, 0.4, 0.28])
        _ZEM = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return _ZEM.copy()

def _parilti(im):
    """Parlak çizgi ve yazılara yumuşak hale (pirinç ışığı)."""
    a = np.asarray(im, np.float32) / 255; l = a.max(axis=2)
    m = np.clip((l - 0.6) / 0.4, 0, 1)[..., None] * a
    g = cv2.GaussianBlur(m, (0, 0), 8) * 0.22 + cv2.GaussianBlur(m, (0, 0), 30) * 0.16
    return Image.fromarray((np.clip(a + g, 0, 1) * 255).astype(np.uint8))

def _a(t, t0, d=0.4): return max(0.0, min(1.0, (t - t0) / d))
def _yazi(d, xy, s, f, renk, a=1.0, anchor='mm'):
    if a <= 0: return
    d.text(xy, s, font=f, fill=tuple(int(c * a + k * (1 - a)) for c, k in zip(renk, KOYU)), anchor=anchor)

@kart
def bin_kere(t, sure, ev):
    """1000 küçük ekran (40x25). 'yak': sırayla yanar. 'ayni': hepsi aynı altın oynat. 'farkli': bazıları soğuk maviye döner."""
    im = _zemin((0.5, 0.5), 0.6); d = ImageDraw.Draw(im)
    cols, rows = 40, 25; cw, ch = 38, 30; x0 = (W - cols * cw) / 2; y0 = (H - rows * ch) / 2 + 10
    t_yak = ev.get('yak', 0.2); t_ay = ev.get('ayni', 1e9); t_fa = ev.get('farkli', 1e9)
    rnd = random.Random(7); fark = {rnd.randrange(1000) for _ in range(120)}
    for i in range(1000):
        r, c = divmod(i, cols); x = x0 + c * cw; y = y0 + r * ch
        yk = _a(t, t_yak + i * 0.0016, 0.25)
        if yk <= 0: continue
        renk = GOLD if t >= t_ay or t < t_fa else GOLD
        if t >= t_fa and i in fark: renk = tuple(int(g + (s - g) * _a(t, t_fa + (i % 37) * 0.02, 0.3)) for g, s in zip(GOLD, SOG))
        b = 0.35 + 0.65 * (_a(t, t_ay, 0.6) if t >= t_ay else 0.0) if t < t_fa else 0.8
        col = tuple(int(KOYU[j] + (renk[j] - KOYU[j]) * yk * b) for j in range(3))
        d.rounded_rectangle((x + 4, y + 3, x + cw - 4, y + ch - 3), 4, outline=col, width=2)
        d.polygon([(x + cw / 2 - 5, y + ch / 2 - 6), (x + cw / 2 - 5, y + ch / 2 + 6), (x + cw / 2 + 6, y + ch / 2)], fill=col)
    return im

@kart
def iki_duvar(t, sure, ev):
    """İki duvar ortadaki küçük figürü sıkıştırır. sol/sag: yazılar belirir. sikis: duvarlar yaklaşır."""
    im = _zemin((0.5, 0.35), 0.9); d = ImageDraw.Draw(im)
    s = ease(_a(t, ev.get('sikis', 1e9), 2.2)); g = 560 - 300 * s
    for side in (-1, 1):
        x_in = W / 2 + side * g; x_out = W / 2 + side * 1100
        d.rectangle((min(x_in, x_out), 120, max(x_in, x_out), 940), fill=DOLGU, outline=CREAM, width=3)
        for yy in range(150, 940, 52):
            off = 0 if (yy // 52) % 2 else 60
            for xx in range(int(min(x_in, x_out)) - 120 + off, int(max(x_in, x_out)), 120):
                d.line((max(xx, min(x_in, x_out)), yy, min(xx + 114, max(x_in, x_out)), yy), fill=SOLUK, width=2)
        d.line((x_in, 120, x_in, 940), fill=GOLD, width=5)
    fa = 1.0
    cx = W / 2; d.ellipse((cx - 26, 560, cx + 26, 612), fill=CREAM); d.rounded_rectangle((cx - 34, 620, cx + 34, 780), 20, fill=CREAM)
    d.line((cx - 20, 780, cx - 28, 900), fill=CREAM, width=22); d.line((cx + 20, 780, cx + 28, 900), fill=CREAM, width=22)
    _yazi(d, (cx, 470), 'SEN', F(ANT, 64), GOLD, fa)
    f1 = F(ANT, 52); f2 = F(CARI, 40); xs = max(330, W / 2 - g - 330); xg = min(W - 330, W / 2 + g + 330)
    a = _a(t, ev.get('sol', 0.3)); _yazi(d, (xs, 430), 'HER ŞEY SEBEPLİ', f1, GOLD, a); _yazi(d, (xs, 505), 'seçim senin değil', f2, CREAM, a)
    a = _a(t, ev.get('sag', 1e9)); _yazi(d, (xg, 430), 'HİÇBİR ŞEY SEBEPLİ DEĞİL', f1, SOG, a); _yazi(d, (xg, 505), 'yine senin değil', f2, CREAM, a)
    return im

@kart
def libet_cizgi(t, sure, ev):
    """Libet zaman çizgisi: beyin dalgası 'hazir'da yükselmeye başlar, 'karar'da kişi 'şimdi' der, 'hareket'te bilek oynar. 'fark': aradaki üçte bir saniye vurgusu."""
    im = _zemin((0.5, 0.45), 0.8); d = ImageDraw.Draw(im)
    X0, X1, Y = 240, 1680, 760
    def xm(ms): return X0 + (ms + 1000) / 1100 * (X1 - X0)
    d.line((X0, Y, X1, Y), fill=SOLUK, width=3)
    for ms in range(-1000, 101, 100):
        d.line((xm(ms), Y - 10, xm(ms), Y + 10), fill=SOLUK, width=3)
    _yazi(d, (X0, Y + 46), '1 SANİYE ÖNCE', F(FIR, 28), SOLUK, anchor='lm'); _yazi(d, (xm(0), Y + 46), 'HAREKET', F(FIR, 28), SOLUK)
    pr = ease(_a(t, ev.get('ciz', 0.2), 3.0)); pts = []
    for ms in range(-1000, 101, 5):
        if xm(ms) > X0 + pr * (X1 - X0): break
        rp = 0 if ms < -550 else ((ms + 550) / 550) ** 2 * 300
        pts.append((xm(ms), Y - 120 - rp + 10 * math.sin(ms * 0.05) * math.sin(ms * 0.013)))
    if len(pts) > 1: d.line(pts, fill=SOG, width=5, joint='curve')
    fm = F(ANT, 46); fs = F(CARI, 36)
    for key, ms, ust, alt, renk in (('hazir', -550, 'BEYİN HAZIRLANIYOR', 'yaklaşık 0,55 sn önce', SOG), ('karar', -200, '“ŞİMDİ KARAR VERDİM”', 'yaklaşık 0,2 sn önce', GOLD), ('hareket', 0, 'BİLEK OYNAR', '', CREAM)):
        a = _a(t, ev.get(key, 1e9))
        if a <= 0: continue
        c = tuple(int(KOYU[j] + (renk[j] - KOYU[j]) * a) for j in range(3))
        yy = {'hazir': 150, 'karar': 260, 'hareket': 370}[key]
        d.line((xm(ms), yy + 50, xm(ms), Y), fill=c, width=4)
        _yazi(d, (xm(ms), yy - 30), ust, fm, renk, a); _yazi(d, (xm(ms), yy + 18), alt, fs, CREAM, a)
    a = _a(t, ev.get('fark', 1e9), 0.6)
    if a > 0:
        d.line((xm(-550), Y + 90, xm(-200), Y + 90), fill=GOLD, width=6)
        for x in (xm(-550), xm(-200)): d.line((x, Y + 74, x, Y + 106), fill=GOLD, width=6)
        _yazi(d, ((xm(-550) + xm(-200)) / 2, Y + 150), 'ÜÇTE BİR SANİYE', F(ANT, 64), GOLD, a)
    return im

@kart
def dugme(t, sure, ev):
    """Sol / sağ düğme, üstte geri sayan 'on saniye önce'. tahmin: tahmin edilen düğme parlar. yuzde: altta %60 ile yazı tura (%50) çubuğu."""
    im = _zemin((0.5, 0.4), 0.9); d = ImageDraw.Draw(im)
    tah = _a(t, ev.get('tahmin', 1e9), 0.5)
    for i, (lab, x) in enumerate((('SOL', 700), ('SAĞ', 1220))):
        on = tah if i == 0 else 0
        rim = tuple(int(SOLUK[j] + (GOLD[j] - SOLUK[j]) * on) for j in range(3))
        d.ellipse((x - 150, 300, x + 150, 600), fill=DOLGU, outline=rim, width=8)
        d.ellipse((x - 105, 345, x + 105, 555), fill=tuple(int(d0 + (c - d0) * on * 0.85) for c, d0 in zip(GOLD, DOLGU)))
        _yazi(d, (x, 650), lab, F(ANT, 64), CREAM if not on else GOLD)
    a = _a(t, ev.get('sayac', 0.2))
    if a > 0:
        _yazi(d, (W / 2, 170), '10 SANİYEYE KADAR ÖNCE', F(ANT, 70), SOG, a)
    if tah > 0: _yazi(d, (700, 240), 'TAHMİN', F(FIR, 32), GOLD, tah)
    y = _a(t, ev.get('yuzde', 1e9), 0.5)
    if y > 0:
        X0, X1, Y0 = 460, 1460, 820
        d.rectangle((X0, Y0, X1, Y0 + 44), outline=SOLUK, width=3)
        fill = ease(_a(t, ev.get('yuzde', 0), 1.4)) * 0.6
        d.rectangle((X0 + 3, Y0 + 3, X0 + (X1 - X0) * fill, Y0 + 41), fill=GOLD)
        xm = X0 + (X1 - X0) * 0.5; d.line((xm, Y0 - 24, xm, Y0 + 68), fill=CREAM, width=4)
        _yazi(d, (xm, Y0 + 104), 'YAZI TURA: %50', F(FIR, 30), CREAM, y)
        _yazi(d, (X0 + (X1 - X0) * 0.6, Y0 - 50), f'%{int(round(fill * 100))}', F(ANT, 64), GOLD, y)
    return im

@kart
def uc_yol(t, sure, ev):
    """Üç kapı: 1 yok, 2 var ama sandığımız gibi değil, 3 gerçek seçim. bir/iki/uc: sırayla yanar."""
    im = _zemin((0.5, 0.3), 1.0); d = ImageDraw.Draw(im)
    labs = (('1', 'ÖZGÜR İRADE YOK', 'Spinoza'), ('2', 'VAR, AMA SANDIĞIMIZ GİBİ DEĞİL', 'Hume'), ('3', 'GERÇEK BİR SEÇİM VAR', 'Descartes'))
    for i, (n, lab, who) in enumerate(labs):
        x = 420 + i * 540; a = _a(t, ev.get(('bir', 'iki', 'uc')[i], 0.3 + i * 0.4), 0.5)
        if a <= 0: continue
        dy = (1 - eout(a)) * 40
        d.rectangle((x - 170, 260 + dy, x + 170, 760 + dy), outline=tuple(int(KOYU[j] + (GOLD[j] - KOYU[j]) * a) for j in range(3)), width=5)
        d.rectangle((x - 158, 272 + dy, x + 158, 748 + dy), fill=tuple(int(k + (c - k) * a) for c, k in zip(DOLGU, KAGIT)))
        d.rectangle((x - 170, 260 + dy, x + 170, 760 + dy), outline=tuple(int(k + (c - k) * a) for c, k in zip(GOLD, KAGIT)), width=5)
        _yazi(d, (x, 450 + dy), n, F(ANT, 200), GOLD, a)
        fw = F(ANT, 40); words = lab.split(); lines = []; cur = ''
        for w_ in words:
            tt = (cur + ' ' + w_).strip()
            if fw.getlength(tt) > 400 and cur: lines.append(cur); cur = w_
            else: cur = tt
        lines.append(cur)
        for k, ln in enumerate(lines): _yazi(d, (x, 830 + k * 50 + dy), ln, fw, CREAM, a)
        _yazi(d, (x, 830 + len(lines) * 50 + 20 + dy), who, F(CARI, 40), GOLD, a)
    return im

@kart
def anket(t, sure, ev):
    """2020 PhilPapers anketi (özgür irade sorusu, yaklaşık oranlar). ciz: çubuklar dolar."""
    im = _zemin((0.35, 0.4), 0.8); d = ImageDraw.Draw(im)
    _yazi(d, (W / 2, 140), 'FELSEFECİLERE SORULDU · 2020', F(ANT, 60), CREAM, _a(t, 0.1))
    rows = (('VAR, AMA SANDIĞIMIZ GİBİ DEĞİL (HUME’UN YOLU)', 59, GOLD), ('GERÇEK BİR SEÇİM VAR', 19, SOG), ('ÖZGÜR İRADE YOK', 11, SOLUK))
    for i, (lab, p, c) in enumerate(rows):
        y = 300 + i * 200; a = _a(t, ev.get('ciz', 0.4) + i * 0.35, 0.4)
        _yazi(d, (260, y), lab, F(ANT, 44), c, a, anchor='lm')
        fill = ease(_a(t, ev.get('ciz', 0.4) + i * 0.35, 1.2)) * p / 100
        d.rectangle((260, y + 40, 260 + 1400 * fill, y + 110), fill=c)
        if a > 0: _yazi(d, (260 + 1400 * fill + 24, y + 75), f'%{int(round(fill * 100))}', F(ANT, 60), c, a, anchor='lm')
    _yazi(d, (W / 2, 980), 'PhilPapers anketi, 2020 · yaklaşık oranlar', F(CARI, 32), SOLUK, _a(t, 0.5))
    return im
