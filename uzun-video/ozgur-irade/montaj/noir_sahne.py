# Özgür irade: noir sahneleri (ortak/noir motoru). Her sahne: f(t, sure, ev) -> uint8 RGB (1920x1080).
import sys, os, math
import numpy as np, cv2
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'ortak', 'noir'))
import noir
from noir import bos, poly, elips, dik, cizgi, yazi, kamera, aralik, ease, ALTIN, SOGUK, KREM, W, H, tasi
from figur import adam_oturan, adam_ayakta, masa, lamba
from PIL import Image, ImageDraw, ImageFont
ANTON = os.path.join(KOK, '..', '..', 'theseus', 'fonts', 'Anton-Regular.ttf')
CARDO = os.path.join(KOK, '..', '..', 'theseus', 'fonts', 'Cardo-Regular.ttf')
CARDOI = os.path.join(KOK, '..', '..', 'theseus', 'fonts', 'Cardo-Italic.ttf')

SAHNE = {}
# Sıcak palet: zemin lacivert-siyah yerine koyu kahve/kehribar, silüetler sıcak siyah; telefonun soğuk ışığı kontrast olarak kalır.
SICAK_ZEMIN = np.array([0.085, 0.052, 0.03], np.float32)
SICAK_SILU = np.array([0.03, 0.019, 0.012], np.float32)
class Kare(noir.Kare):
    def __init__(self, t=0.0, zemin=SICAK_ZEMIN, **kw): super().__init__(t, zemin=zemin, **kw)
    def silu(self, m, renk=SICAK_SILU): super().silu(m, renk)
def _sicak(img):
    f = img.astype(np.float32) / 255; lum = f.mean(axis=2, keepdims=True); w = (1 - lum) ** 2
    f = f * (1 - 0.35 * w) + 0.35 * w * f * np.array([1.4, 1.0, 0.62], np.float32)
    f = f * np.array([1.05, 1.0, 0.9], np.float32) + np.array([0.012, 0.006, 0.0], np.float32)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)
def sahne(f):
    SAHNE[f.__name__] = lambda t, sure, ev: _sicak(f(t, sure, ev)); return f

def _rot(m, cx, cy, aci):
    return cv2.warpAffine(m, cv2.getRotationMatrix2D((cx, cy), aci, 1.0), (W, H))

# ------------------------------------------------------------------ telefon
PX, PY = 1068, 452
def _telefon_kare(t, parlak=1.0, dokunus=0.0, ekran_acik=1.0, kenar_altin=0.0):
    k = Kare(t, zemin_cizgi=800)
    koni = poly([(PX, PY - 40), (PX, PY + 40), (860, 300), (900, 520)])
    g = parlak * ekran_acik
    k.isik(koni, SOGUK, 0.9 * g, 40, False)
    k.havuz(PX - 60, PY + 20, 260, 200, SOGUK, 0.25 * g)
    k.isik(poly([(300, 90), (340, 90), (520, 800), (60, 800)]), ALTIN, 0.18, 60)
    k.lamba(320, 96, ALTIN, 0.35)
    if g > 0.02: k.lamba(PX - 10, PY, SOGUK, 1.3 * g, ampul=False)
    adam, sandalye = adam_oturan(760, 760, 1.12, bakis=0.25, el=(PX - 18, PY + 52))
    k.silu(sandalye); k.silu(adam)
    gov = _rot(dik(PX - 34, PY - 62, PX + 34, PY + 62), PX, PY, -14); ekr = _rot(dik(PX - 28, PY - 54, PX + 28, PY + 54), PX, PY, -14)
    k.silu(gov)
    if ekran_acik > 0:
        k.parla(ekr, SOGUK, 0.55 * g, 14)
        oyn = _rot(poly([(PX - 12, PY - 18), (PX - 12, PY + 18), (PX + 18, PY)]), PX, PY, -14)
        if kenar_altin > 0: k.parla(oyn, ALTIN, 0.8 * kenar_altin, 8)
        else: k.boya(oyn, (0.08, 0.1, 0.16), 0.9 * (1 - dokunus) * ekran_acik)
    if dokunus > 0:
        hal = np.zeros((H, W), np.uint8); cv2.circle(hal, (PX, PY), int(10 + 70 * dokunus), 255, 4, cv2.LINE_AA)
        k.parla(hal, SOGUK, 0.9 * (1 - dokunus), 6)
    return k

def _geri_sar(img, guc, t):
    if guc <= 0: return img
    out = img.copy(); rng = np.random.default_rng(int(t * 48))
    for _ in range(int(6 + 10 * guc)):
        y0 = int(rng.integers(0, H - 40)); h = int(rng.integers(6, 40)); dx = int(rng.integers(-60, 60) * guc)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], dx, axis=1)
    out[::3] = (out[::3] * (1 - 0.35 * guc)).astype(np.uint8)
    g = out.mean(axis=2, keepdims=True)
    return (out * (1 - 0.5 * guc) + g * 0.5 * guc).astype(np.uint8)

@sahne
def telefon(t, sure, ev):
    """dokun: ekrana dokunur. sar0/sar1: an geri sarılır. say0/say1: aynı dokunuş hızlanarak tekrarlanır, sayaç bine çıkar.
    yan: ekran kapalıdır, kendiliğinden yanar (altın oynat simgesi). Kamera yavaşça yaklaşır."""
    yak = ev.get('yak', 0.10)
    if 'kapan' in ev:
        a = 1 - aralik(t, ev['kapan'], ev['kapan'] + 1.2)
        img = _telefon_kare(t, 1.0, 0.0, a).bitir()
        return kamera(img, 1.0 + yak * ease(t / sure), 980, 470)
    if 'yan' in ev:
        a = aralik(t, ev['yan'], ev['yan'] + 0.6)
        img = _telefon_kare(t, 1.0, 0.0, a, kenar_altin=a).bitir()
        return kamera(img, 1.0 + yak * ease(t / sure), 980, 470)
    if 'say0' in ev and t >= ev['say0']:
        s0, s1 = ev['say0'], ev['say1']; s = min(1.0, (t - s0) / (s1 - s0))
        hiz = 1.6 + 26 * s ** 2; faz = ((t - s0) * hiz) % 1.0; d = aralik(faz, 0.15, 0.6)
        img = _telefon_kare(t, 1.0 + 0.4 * d * (1 - d), d).bitir().astype(np.float32)
        for dx, dy, a in ((-26, -8, .16), (24, 6, .12), (-52, 10, .08)):
            M = np.float32([[1, 0, dx * (0.3 + s)], [0, 1, dy * (0.3 + s)]])
            img = img * (1 - a * min(1, 0.4 + s)) + cv2.warpAffine(img, M, (W, H)) * a * min(1, 0.4 + s)
        img = kamera(np.clip(img, 0, 255).astype(np.uint8), (1.0 + yak * ease(t / sure)) * (1 + 0.05 * ease(s)), 980, 470)
        n = 1 if s <= 0 else int(min(1000, round(1000 ** s)))
        pim = Image.fromarray(img); dr = ImageDraw.Draw(pim)
        dr.text((1560, 150), f'{n}', font=ImageFont.truetype(CARDO, 120), fill=(232, 220, 196), anchor='mm')
        dr.text((1560, 232), 'kere', font=ImageFont.truetype(CARDOI, 44), fill=(214, 178, 112), anchor='mm')
        return np.array(pim)
    if 'sar0' in ev and ev['sar0'] <= t < ev['sar1']:
        a, b = ev['sar0'], ev['sar1']; g = 1 - abs((t - a) / (b - a) * 2 - 1)
        dt = ev.get('dokun', a - 0.6)
        tt = dt + 0.5 - (t - a) / (b - a) * 0.9; d = aralik(tt, dt, dt + 0.5)
        img = kamera(_telefon_kare(t, 1.0, d).bitir(), (1.0 + yak * ease(t / sure)) * (1 + 0.08 * g), 980, 470)
        return _geri_sar(img, 0.4 + 0.6 * g, t)
    d = 0.0
    if 'dokun' in ev and t >= ev['dokun']: d = aralik(t, ev['dokun'], ev['dokun'] + 0.5)
    if 'dokun2' in ev and t >= ev['dokun2']: d = aralik(t, ev['dokun2'], ev['dokun2'] + 0.5)   # ikinci dokunuş
    img = _telefon_kare(t, 1.0 + 0.5 * d * (1 - d), d).bitir()
    return kamera(img, 1.0 + yak * ease(t / sure), 980, 470)

# ------------------------------------------------------------------ Libet deneyi
@sahne
def libet(t, sure, ev):
    """Masada oturan biri, başında elektrot başlığı; duvarda hızlı dönen noktalı saat; ekranda beyin dalgası.
    bilek: eli kalkar · isaret: saatte o an işaretlenir · dalga: ekrandaki dalga yükselir (hazırlık)."""
    k = Kare(t, zemin_cizgi=790)
    lm, koni = lamba(700, 250, 0, 110)
    k.isik(koni(790, 380), guc=0.5); k.lamba(700, 254, guc=0.8)
    # saat (duvar), krem kadran ışıkta
    cx, cy, r = 1330, 330, 150
    kad = elips(cx, cy, r, r); k.kagit(kad, KREM, 0.55)
    ts = bos()
    for i in range(60):
        a = i / 60 * 2 * math.pi; L = 22 if i % 5 == 0 else 10
        cv2.line(ts, (int(cx + (r - 8) * math.sin(a)), int(cy - (r - 8) * math.cos(a))), (int(cx + (r - 8 - L) * math.sin(a)), int(cy - (r - 8 - L) * math.cos(a))), 255, 3 if i % 5 == 0 else 2, cv2.LINE_AA)
    k.boya(ts, (0.1, 0.08, 0.06), 0.9)
    cer = elips(cx, cy, r + 14, r + 14); cer = np.where(elips(cx, cy, r, r) > 0, 0, cer).astype(np.uint8); k.silu(cer)
    a = (t / 2.56) * 2 * math.pi
    nok = elips(cx + (r - 40) * math.sin(a), cy - (r - 40) * math.cos(a), 12, 12); k.parla(nok, ALTIN, 1.4, 10)
    if 'isaret' in ev and t >= ev['isaret']:
        ai = (ev['isaret'] / 2.56) * 2 * math.pi
        hal = bos(); cv2.circle(hal, (int(cx + (r - 40) * math.sin(ai)), int(cy - (r - 40) * math.cos(ai))), 26, 255, 4, cv2.LINE_AA)
        k.parla(hal, ALTIN, 0.9 * aralik(t, ev['isaret'], ev['isaret'] + 0.3), 6)
    # ekran: beyin dalgası
    e0, e1, ey0, ey1 = 1160, 1560, 560, 760
    k.isik(dik(e0, ey0, e1, ey1), SOGUK, 0.35, 40, False)
    sc_ = dik(e0, ey0, e1, ey1); k.boya(sc_, (0.05, 0.08, 0.12), 1.0)
    pts = []; tp = ev.get('dalga', 1e9)
    for i in range(120):
        x = e0 + 10 + i * (e1 - e0 - 20) / 119; tt = t - (119 - i) * 0.03
        y = (ey0 + ey1) / 2 + 18 * math.sin(tt * 9 + i * 0.3) * math.sin(tt * 2.3 + i * 0.11)
        if tt > tp: y -= 70 * aralik(tt, tp, tp + 0.9)
        pts.append((x, y))
    k.parla(cizgi(pts, 3), SOGUK, 0.9, 4)
    k.silu(dik(e0 - 14, ey0 - 14, e1 + 14, ey0) | dik(e0 - 14, ey1, e1 + 14, ey1 + 14) | dik(e0 - 14, ey0, e0, ey1) | dik(e1, ey0, e1 + 14, ey1) | dik(1350, ey1 + 14, 1370, 790))
    # masa ve kişi; bilek hareketi
    k.silu(masa(420, 1000, 600, 26, 190))
    b = aralik(t, ev.get('bilek', 1e9), ev.get('bilek', 1e9) + 0.25) * (1 - aralik(t, ev.get('bilek', 1e9) + 0.6, ev.get('bilek', 1e9) + 0.9))
    adam, sandalye = adam_oturan(520, 790, 0.95, bakis=0.35, el=(860, 590 - 45 * b))
    k.silu(sandalye); k.silu(adam)
    hx, hy = 520 + 72 * 0.95, 790 - 322 * 0.95
    bas = bos()
    for i in range(7):
        aa = math.radians(-160 + i * 26); elips(hx + 66 * math.cos(aa), hy - 10 + 70 * math.sin(aa), 9, 9, m=bas)
    k.silu(bas)
    kab_pts = [(hx + 40, hy - 30), (hx + 150, hy + 40), (1000, 560), (1150, 640)]
    kab = cizgi(kab_pts, 4); k.silu(kab)
    # ölçüm: elektrotlar sırayla yanar, kablodan sinyal akar
    olc = ev.get('olc', 1e9)
    if t >= olc:
        for i in range(7):
            aa = math.radians(-160 + i * 26); g = aralik(t, olc + i * 0.12, olc + i * 0.12 + 0.25)
            k.parla(elips(hx + 66 * math.cos(aa), hy - 10 + 70 * math.sin(aa), 6, 6), SOGUK, 1.3 * g, 8)
        sig = bos()
        for j in range(3):
            u = ((t - olc) * 0.7 + j / 3) % 1.0
            n_ = len(kab_pts) - 1; q = u * n_; i0 = min(int(q), n_ - 1); f = q - i0
            x = kab_pts[i0][0] + (kab_pts[i0 + 1][0] - kab_pts[i0][0]) * f; y = kab_pts[i0][1] + (kab_pts[i0 + 1][1] - kab_pts[i0][1]) * f
            elips(x, y, 7, 7, m=sig)
        k.parla(sig, SOGUK, 1.1 * aralik(t, olc, olc + 0.4), 10)
    # not alan doktor (sağda, ekranın ışığında): yaz anlarında kalem oynar
    dx_, dy_ = 1760, 800
    yaz = any(a <= t < a + 1.6 for k_, a in ev.items() if k_.startswith('yaz'))
    k.isik(elips(dx_ - 40, 470, 200, 300), SOGUK, 0.12, 60, False)
    dok = adam_ayakta(W - dx_, dy_, 0.82, bakis=0.6, kol='one')[:, ::-1].copy(); k.silu(dok)
    px, py = dx_ - 182 * 0.82, dy_ - 440 * 0.82            # pano elinde, kişiye dönük
    pano = poly([(px - 52, py - 70), (px + 20, py - 76), (px + 26, py + 40), (px - 46, py + 46)]); k.kagit(pano, KREM, 0.55)
    kal = 1.0 if yaz else 0.0
    ph = (t * 2.7) % 1.0
    kx = px - 36 + 44 * kal * ph; ky = py - 50 + 22 * kal * math.floor((t * 2.7) % 4) / 4 + 3 * kal * math.sin(t * 45)
    k.silu(cizgi([(dx_ - 30, dy_ - 380 * 0.82), (kx + 30, ky + 46), (kx + 4, ky + 6)], 15))
    k.silu(cizgi([(kx + 4, ky + 6), (kx - 6, ky - 6)], 4))
    # ŞİMDİ!: kişinin söylediği an
    for a in [ev.get('simdi', 1e9), ev.get('simdi2', 1e9)]:
        if a <= t < a + 2.2:
            g = aralik(t, a, a + 0.15) * (1 - aralik(t, a + 1.7, a + 2.2)); s_ = 1 + 0.25 * (1 - aralik(t, a, a + 0.25))
            k.parla(tasi(yazi('ŞİMDİ!', hx + 230, hy - 120, 78, font='fira'), olcek=s_, merkez=(hx + 230, hy - 120)), KREM if a == ev.get('simdi') else ALTIN, 1.3 * g, 8)
    img = k.bitir()
    return kamera(img, 1.02 + 0.06 * ease(t / sure), 960, 520)

def _isilti(k, m, renk, guc, yay=6):
    """Yalnız ışıma (parla gibi maskeyi opak boyamaz)."""
    if guc > 0: k.img += renk * (cv2.GaussianBlur(noir.f32(m), (0, 0), yay) * guc)[..., None]

# ------------------------------------------------------------------ 2008: sağ / sol düğme
@sahne
def dugme(t, sure, ev):
    """Lamba altında masa; iki el, iki düğme (SOL / SAĞ). Üstte ekranda beyin taraması.
    yan: düğmeler yanar · tahmin: ekranda 'SOL?' belirir, beynin sol yarısı ışır · bas: sol el basar (tık)."""
    k = Kare(t, zemin_cizgi=None)
    lm, koni = lamba(960, 120, 0, 90)
    k.isik(koni(900, 380), guc=0.55); k.lamba(960, 124, guc=0.9); k.havuz(960, 860, 560, 90, ALTIN, 0.35)
    # masa yüzeyi
    k.silu(poly([(0, 760), (1920, 760), (1920, 1080), (0, 1080)]))
    k.kagit(poly([(330, 760), (1590, 760), (1700, 1080), (220, 1080)]), np.array((0.20, 0.14, 0.09), np.float32), 0.55)
    # ekran: beyin taraması
    e0, e1, ey0, ey1 = 700, 1220, 230, 600
    k.isik(dik(e0, ey0, e1, ey1), SOGUK, 0.3, 40, False)
    k.boya(dik(e0, ey0, e1, ey1), np.array((0.04, 0.07, 0.11), np.float32), 1.0)
    bx, by = (e0 + e1) / 2, (ey0 + ey1) / 2 + 6
    # beyin (üstten): iki yarım küre çizgisi + kıvrımlar
    cizim = bos(); rng = np.random.default_rng(11)
    for sg in (-1, 1):
        pts = [(bx + sg * (6 + 135 * abs(math.sin(a_)) ** 0.9), by - 125 * math.cos(a_)) for a_ in np.linspace(0, math.pi, 30)]
        cv2.polylines(cizim, [np.array(pts, np.int32)], False, 255, 3, cv2.LINE_AA)
        for j in range(7):
            y0 = by - 95 + j * 30; L = 100 - abs(j - 3) * 14
            q = [(bx + sg * (20 + u * L), y0 + 9 * math.sin(u * 9 + j)) for u in np.linspace(0, 1, 14)]
            cv2.polylines(cizim, [np.array(q, np.int32)], False, 255, 2, cv2.LINE_AA)
    k.parla(cizim, SOGUK, 0.55 + 0.08 * math.sin(t * 5), 3)
    th = ev.get('tahmin', 1e9); gt = aralik(t, th, th + 0.8)
    sol = np.where(dik(0, 0, bx - 3, H) > 0, elips(bx, by, 140, 125), 0).astype(np.uint8)
    _isilti(k, sol, ALTIN, 0.32 * gt * (0.85 + 0.15 * math.sin(t * 7)), 30)
    if gt > 0.02: _isilti(k, np.where(sol > 0, cizim, 0).astype(np.uint8), ALTIN, 1.4 * gt, 4); k.boya(np.where(sol > 0, cizim, 0).astype(np.uint8), ALTIN, gt)
    tara = int(ey0 + (ey1 - ey0) * ((t * 0.45) % 1.0))          # tarama çizgisi
    _isilti(k, dik(e0 + 8, tara - 2, e1 - 8, tara + 2), SOGUK, 0.5 * (1 - gt), 6)
    if gt > 0: k.parla(yazi('SOL?', bx - 185, ey0 + 62, 50, font='fira'), ALTIN, 1.2 * gt, 6)
    k.silu(dik(e0 - 14, ey0 - 14, e1 + 14, ey0) | dik(e0 - 14, ey1, e1 + 14, ey1 + 14) | dik(e0 - 14, ey0, e0, ey1) | dik(e1, ey0, e1 + 14, ey1) | dik(950, ey1 + 14, 970, 760))
    # düğmeler
    yan = aralik(t, ev.get('yan', 0.5), ev.get('yan', 0.5) + 0.4)
    bs = ev.get('bas', 1e9); inis = aralik(t, bs - 0.18, bs) * (1 - aralik(t, bs + 0.35, bs + 0.7))
    BY = 830
    for cx, ad, isol in [(700, 'SOL', True), (1220, 'SAĞ', False)]:
        k.silu(elips(cx, BY + 16, 118, 40))
        d = 10 * inis if isol else 0
        k.kagit(elips(cx, BY + d, 92, 30), np.array((0.62, 0.22, 0.12) if isol else (0.50, 0.42, 0.30), np.float32), 0.45 + 0.5 * yan)
        _isilti(k, elips(cx, BY + d, 92, 30), ALTIN, (0.18 * yan + (0.9 * aralik(t, bs, bs + 0.08) * (1 - aralik(t, bs + 0.4, bs + 1.6)) if isol else 0)), 18)
        m_ = yazi(ad, cx, BY + 80, 34, font='fira'); _isilti(k, m_, KREM, 0.4 * yan, 3); k.boya(m_, KREM * 0.8, yan)
    # tek el: ortada bekler, tahminden sonra sola kayar, basar
    git = aralik(t, bs - 0.9, bs - 0.25)
    hx_ = 960 + (700 - 960) * git + 14 * math.sin(t * 1.3) * (1 - git)
    hy_ = 700 + 50 * git + 34 * inis
    k.silu(cizgi([(1180, 1080), (1080, 900), (hx_ + 40, hy_ + 10)], 62))
    k.silu(elips(hx_ + 22, hy_ + 8, 52, 36, ang=-20))
    k.silu(cizgi([(hx_ + 2, hy_ + 18), (hx_ - 4, hy_ + 62 + 6 * inis)], 20))
    img = k.bitir()
    return kamera(img, 1.04 + 0.05 * ease(t / sure), 960, 600)

# ------------------------------------------------------------------ kafa: sinir hücreleri
@sahne
def kafa(t, sure, ev):
    """Büyük profil kafa silüeti; içinde altın sinir ağı, sinyaller ağ boyunca itilerek ilerler."""
    k = Kare(t, zemin_cizgi=None)
    k.isik(elips(1240, 360, 520, 380), ALTIN, 0.18, 120, False)
    hx, hy, s = 960, 520, 3.4
    kafam = elips(hx, hy, 64 * s, 74 * s)
    elips(hx + 62 * s, hy + 10 * s, 18 * s, 13 * s, m=kafam); elips(hx + 40 * s, hy + 50 * s, 30 * s, 22 * s, m=kafam)
    dik(hx - 40 * s, hy + 40 * s, hx + 30 * s, H, kafam)
    k.lamba(1500, 140, ALTIN, 0.9, ampul=False)
    k.silu(kafam)
    rng = np.random.default_rng(3); N = 60
    P = np.stack([hx + rng.uniform(-50, 40, N) * s, hy + rng.uniform(-55, 30, N) * s], 1)
    ic = np.array([cv2.pointPolygonTest(np.array([[hx + 64 * s * math.cos(a) * .82, hy + 74 * s * math.sin(a) * .8] for a in np.linspace(0, 2 * math.pi, 40)], np.float32), (float(x), float(y)), False) >= 0 for x, y in P])
    P = P[ic]
    ag = bos(); kenarlar = []
    for i in range(len(P)):
        d = np.linalg.norm(P - P[i], axis=1); js = np.argsort(d)[1:3]
        for j in js: kenarlar.append((i, j)); cv2.line(ag, tuple(int(v) for v in P[i]), tuple(int(v) for v in P[j]), 255, 2, cv2.LINE_AA)
    g = aralik(t, 0.2, 1.2)
    k.parla(ag, ALTIN, 0.22 * g, 3)
    dm = bos()
    for p in P: elips(p[0], p[1], 6, 6, m=dm)
    k.parla(dm, ALTIN, 0.5 * g, 6)
    sig = bos()
    for n, (i, j) in enumerate(kenarlar[::2]):
        u = ((t * 0.9 + n * 0.137) % 1.0)
        x, y = P[i] + (P[j] - P[i]) * u; elips(x, y, 7, 7, m=sig)
    k.parla(sig, ALTIN, 1.2 * g, 10)
    img = k.bitir()
    return kamera(img, 1.0 + 0.08 * ease(t / sure), 1000, 470)

# ------------------------------------------------------------------ mahkeme
@sahne
def mahkeme(t, sure, ev):
    """Yüksek kürsüde hâkim, aşağıda ışık havuzunda duran sanık. vur: tokmak iner (sarsıntı)."""
    k = Kare(t, zemin_cizgi=860)
    lm, koni = lamba(1180, 300, 0, 100)
    k.isik(koni(860, 300), guc=0.55); k.lamba(1180, 304, guc=0.9); k.havuz(1180, 870, 300, 50, ALTIN, 0.4)
    k.isik(dik(260, 120, 900, 560), ALTIN, 0.12, 80, False)
    vur = ev.get('vur', 1e9); a = aralik(t, vur - 0.5, vur - 0.1) * (1 - aralik(t, vur, vur + 0.08)); hit = t >= vur
    hakim, _ = adam_oturan(560, 470, 0.95, bakis=-0.3, el=(780 - 10 * a, 280 - 110 * a if not hit else 300), sandalye=False)
    k.silu(hakim)
    kur = poly([(240, 330), (900, 330), (900, 880), (240, 880)]); k.silu(kur)
    tk = cizgi([(780 - 10 * a, 280 - 110 * a if not hit else 300), (830, (260 - 120 * a) if not hit else 300)], 12); k.silu(tk)
    k.silu(elips(840, (250 - 120 * a) if not hit else 296, 26, 16))
    san = adam_ayakta(1240, 870, 0.95, bakis=0.2, bas_salla=0.4 + 0.3 * aralik(t, vur, vur + 0.6)); k.silu(san)
    img = k.bitir()
    if hit and t < vur + 0.25:
        sh = int(10 * (1 - (t - vur) / 0.25)); img = np.roll(img, sh, axis=0)
    return kamera(img, 1.02 + 0.05 * ease(t / sure), 960, 520)

# ------------------------------------------------------------------ ışıkta tek kişi
@sahne
def tek(t, sure, ev):
    """Karanlıkta tek ışık konisinin altında duran biri; yukarı bakar.
    duvar: iki yandan karanlık duvarlar belirir · sikis: duvarlar ışığın kenarına kadar yaklaşır."""
    k = Kare(t, zemin_cizgi=860)
    # lamba yukarıda, adam biraz küçük: kafası lambaya değmesin (16 Ara, Ömer)
    lm, koni = lamba(960, 120, 0, 90)
    k.isik(koni(860, 330), guc=0.65); k.lamba(960, 124, guc=1.0); k.havuz(960, 870, 330, 55, ALTIN, 0.5)
    k.silu(lm)
    k.silu(adam_ayakta(930, 870, 0.86, bakis=0.5 * aralik(t, 0.5, 2.0)))
    if 'duvar' in ev:
        g = aralik(t, ev['duvar'], ev['duvar'] + 1.2); s_ = aralik(t, ev.get('sikis', 1e9), ev.get('sikis', 1e9) + 3.0)
        ic = 760 - 330 * s_
        for yon in (-1, 1):
            x_ic = 960 + yon * ic; x_dis = 960 + yon * (ic + 900)
            m = dik(min(x_ic, x_dis), 60 - (1 - g) * 400, max(x_ic, x_dis), 900)
            k.silu(m)
            kenar = dik(x_ic - 3, 60, x_ic + 3, 900); k.parla(kenar, ALTIN, 0.35 * g, 8)
    img = k.bitir()
    return kamera(img, 1.0 + 0.10 * ease(t / sure), 960, 600)
