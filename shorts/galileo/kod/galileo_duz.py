# Baldıran · Yanlış Bilinenler #6 · Galileo — eski Shortların düz çizim tarzı (lacivert zemin, renkli düz karakterler).
# Dikey 1080x1920, tamamen kod, kredisiz.
#
#   python3 galileo_duz.py kontak out.jpg
#   python3 galileo_duz.py kare L4 2.0 out.png
#   python3 galileo_duz.py video out.mp4 [zaman.json] [ses.wav]
import sys, os, json, subprocess, tempfile, math
import numpy as np, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 24
FD = '/mnt/project-files/baldiran/maskot/kod/fonts/'
ANTON, CARDO, CARDOI, FIRA, FIRAB = (FD + f for f in ('Anton-Regular.ttf', 'Cardo-Regular.ttf', 'Cardo-Italic.ttf',
                                                     'FiraSans-SemiBold.ttf', 'FiraSans-Bold.ttf'))
def hx(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
ALTIN, KREM, KIRMIZI = hx('deb25c'), hx('efe6d4'), hx('d2503f')
TEN, TEN_G = hx('e8b98a'), hx('c9966a')
SAKAL_GRI, SAC_GRI = hx('d8d2c4'), hx('b9b2a4')
SIYAH = hx('1d1a22')
GAL_CUPPE, GAL_KENAR = hx('3d3446'), hx('6a5a78')
KARD_CUPPE, KARD_KOYU, BEYAZ = hx('b8322c'), hx('8c231f'), hx('f1ece2')
KESIS = hx('4a3a30')
SUTUN, SUTUN_K = hx('3a4670'), hx('2c365a')
ZEMIN_BANT = hx('2a3462')
MASA, MASA_K = hx('7a2a26'), hx('5c1e1b')
KAGIT, MUREKKEP = hx('efe3c8'), hx('5a4a3a')
ATES1, ATES2, ATES3 = hx('f2a33a'), hx('e2572e'), hx('ffd76a')

SATIRLAR = [
    ('L1', 'Galileo bu sözü hiç söylemedi.', 2.3),
    ('L2', '"Yine de dönüyor."', 1.8),
    ('L3', 'Hikâyeyi bilirsin. 1633, Roma. Engizisyon mahkemesi.', 4.2),
    ('L4', "Altmış dokuz yaşındaki Galileo diz çöküyor. Dünya'nın döndüğü fikrinden vazgeçtiğine yemin ediyor.", 5.6),
    ('L5', 'Sonra kalkarken fısıldıyor: "Yine de dönüyor."', 3.4),
    ('L6', 'Güzel hikâye. Ama mahkeme kayıtlarında bu söz yok. Öğrencisinin yazdığı ilk biyografide de yok.', 6.2),
    ('L7', "Söz ilk kez 1757'de, Londra'da çıkan bir kitapta geçiyor. Galileo öldükten 115 yıl sonra.", 6.6),
    ('L8', "Hâkimlerin önünde söyleseydi, büyük ihtimalle canıyla öderdi. Otuz üç yıl önce aynı Roma'da Giordano Bruno, fikirlerinden dönmediği için yakılmıştı.", 8.0),
    ('L9', 'Yani Galileo o gün sustu. O cümleyi ona yıllar sonra biz söylettik.', 4.6),
    ('L10', 'Sen olsan susar mıydın? Yorumlara yaz.', 3.0),
    ('KART', '', 2.2),
]

# ------------------------------------------------------------ yardımcılar
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def ar(t, a, b): return ease((t - a) / max(b - a, 1e-6))
def pop(t, a, d=0.25):
    """0'dan 1'e hafif taşmalı büyüme."""
    u = min(max((t - a) / d, 0), 1)
    return 0 if u <= 0 else 1 + 0.12 * math.sin(u * math.pi) * (1 - u) + (u - 1) * 0 if u >= 1 else (1.12 * math.sin(u * math.pi / 2))

_F = {}
def font(p, s):
    s = int(s)
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]

def P(pts): return np.array([[int(round(x)), int(round(y))] for x, y in pts], np.int32)
def poly(img, pts, c): cv2.fillPoly(img, [P(pts)], c, cv2.LINE_AA)
def daire(img, x, y, r, c): cv2.circle(img, (int(x), int(y)), max(1, int(r)), c, -1, cv2.LINE_AA)
def elips(img, x, y, rx, ry, c, a=0, a0=0, a1=360): cv2.ellipse(img, (int(x), int(y)), (max(1, int(rx)), max(1, int(ry))), a, a0, a1, c, -1, cv2.LINE_AA)
def cizgi(img, pts, c, th):
    pts = P(pts)
    cv2.polylines(img, [pts], False, c, max(1, int(th)), cv2.LINE_AA)
    for p in pts: cv2.circle(img, tuple(int(v) for v in p), max(1, int(th)) // 2, c, -1, cv2.LINE_AA)
def dik(img, x0, y0, x1, y1, c): cv2.rectangle(img, (int(x0), int(y0)), (int(x1), int(y1)), c, -1, cv2.LINE_AA)
def yuvarlak_dik(img, x0, y0, x1, y1, r, c):
    dik(img, x0 + r, y0, x1 - r, y1, c); dik(img, x0, y0 + r, x1, y1 - r, c)
    for x, y in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): daire(img, x, y, r, c)

def karis(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))

# ------------------------------------------------------------ zemin
_C = {}
def zemin(sicak=(0.0, 0.0), bant=True, renk_ust=hx('1e2846'), renk_alt=hx('0c1020'), bant_y=1240):
    k = ('z', sicak, bant, renk_ust, renk_alt, bant_y)
    if k not in _C:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        img = np.array(renk_ust, np.float32) * (1 - y) + np.array(renk_alt, np.float32) * y
        img = np.repeat(img, W, axis=1)
        if sicak[1] > 0:
            Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((X - W / 2) / 520) ** 2 + ((Y - sicak[0]) / 520) ** 2)
            img += (np.array([120, 90, 50], np.float32) * sicak[1] * np.clip(1 - d, 0, 1) ** 2)[..., None][..., 0][..., None] if False else \
                   np.clip(1 - d, 0, 1)[..., None] ** 2 * np.array([110, 80, 40], np.float32) * sicak[1]
        r = np.random.default_rng(3)
        for _ in range(70):
            x, yy = r.integers(0, W), r.integers(0, int(H * 0.75))
            a = r.uniform(0.15, 0.5)
            cv2.circle(img, (int(x), int(yy)), int(r.integers(1, 3)), tuple(float(v) for v in np.array(KREM) * a + img[yy, x] * (1 - a)), -1, cv2.LINE_AA)
        img = np.clip(img, 0, 255).astype(np.uint8)
        if bant:
            dik(img, 0, bant_y, W, H, ZEMIN_BANT)
            dik(img, 0, bant_y + 220, W, H, hx('141a30'))
        _C[k] = img
    return _C[k].copy()

def sutun(img, x, top, bot, w=56):
    dik(img, x - w / 2 - 10, top, x + w / 2 + 10, top + 22, SUTUN)
    dik(img, x - w / 2, top + 22, x + w / 2, bot - 22, SUTUN)
    for k in (-0.25, 0, 0.25): dik(img, x + k * w - 3, top + 30, x + k * w + 3, bot - 30, SUTUN_K)
    dik(img, x - w / 2 - 10, bot - 22, x + w / 2 + 10, bot, SUTUN)

# ------------------------------------------------------------ karakterler (eski Shortların düz tarzı)
def kafa(img, x, y, r, sakal=None, sac=None, sapka=None, yon=1, goz_kapali=False, agiz=0.0, ten=TEN):
    """x,y: kafa merkezi. yon 1 sağa, -1 sola bakar."""
    if sac: elips(img, x - 6 * yon, y - r * 0.15, r * 1.06, r * 1.02, sac)
    daire(img, x, y, r, ten)
    if sakal:
        poly(img, [(x - r * 0.95, y - r * 0.05), (x + r * 0.95, y - r * 0.05), (x + r * 0.85, y + r * 0.7),
                   (x + r * 0.25 * yon, y + r * 1.55), (x - r * 0.5, y + r * 1.1)], sakal)
        elips(img, x + r * 0.3 * yon, y + r * 0.12, r * 0.42, r * 0.12, sakal)   # bıyık
        if agiz > 0: elips(img, x + r * 0.3 * yon, y + r * 0.35, r * 0.18, r * 0.1 * agiz, SIYAH)
    gx, gy = x + r * 0.38 * yon, y - r * 0.2
    if goz_kapali: cizgi(img, [(gx - r * 0.12, gy), (gx + r * 0.12, gy)], SIYAH, max(3, r * 0.07))
    else: daire(img, gx, gy, r * 0.11, SIYAH)
    if sapka == 'takke':
        elips(img, x - 2 * yon, y - r * 0.62, r * 0.98, r * 0.5, SIYAH, 0, 180, 360)
    elif sapka == 'biretta':
        poly(img, [(x - r * 0.95, y - r * 0.5), (x + r * 0.95, y - r * 0.5), (x + r * 0.8, y - r * 1.3), (x - r * 0.8, y - r * 1.3)], KARD_CUPPE)
        for k in (-0.45, 0, 0.45): elips(img, x + k * r, y - r * 1.32, r * 0.2, r * 0.16, KARD_KOYU)
        daire(img, x, y - r * 1.5, r * 0.16, KARD_KOYU)
    elif sapka == 'kukuleta':
        elips(img, x - 8 * yon, y - r * 0.1, r * 1.2, r * 1.25, KESIS, 0, 150, 390)

def galileo(img, x, y, s=1.0, kol=0.0, yon=1, bakis=0.0, agiz=0.0, goz_kapali=False, egik=0.0, teleskop=False):
    """Ayakta Galileo. x,y: ayakların ortası. kol 0..1 sağ kol yukarı kalkar."""
    S = lambda dx, dy: (x + dx * s * yon, y + dy * s)
    poly(img, [S(-110, 0), S(110, 0), S(80, -360), S(-80, -360)], GAL_CUPPE)          # cüppe
    poly(img, [S(-110, 0), S(-80, 0), S(-58, -360), S(-80, -360)], GAL_KENAR)
    poly(img, [S(80, 0), S(110, 0), S(80, -360), S(58, -360)], GAL_KENAR)
    elips(img, *S(-34, 4), 34 * s, 12 * s, SIYAH); elips(img, *S(34, 4), 34 * s, 12 * s, SIYAH)
    elips(img, *S(0, -362), 84 * s, 26 * s, GAL_KENAR)                                 # yaka
    # kol
    sh = S(56, -330)
    if teleskop:
        el = S(140, -420)
        cizgi(img, [sh, S(110, -360), el], GAL_CUPPE, 34 * s)
        cizgi(img, [S(90, -405), S(240, -520)], hx('b08a4a'), 22 * s)
        cizgi(img, [S(232, -514), S(262, -538)], hx('8a6a3a'), 26 * s)
        daire(img, *el, 18 * s, TEN)
    else:
        a = math.radians(-70 - 110 * kol)
        el = (sh[0] + 150 * s * math.cos(a) * -1 * yon * -1 if False else sh[0] + yon * 150 * s * math.sin(math.radians(20 + 120 * kol)),
              sh[1] + 150 * s * math.cos(math.radians(20 + 120 * kol)))
        mid = ((sh[0] + el[0]) / 2 + 14 * s * yon, (sh[1] + el[1]) / 2 + 10 * s)
        cizgi(img, [sh, mid, el], GAL_CUPPE, 34 * s)
        daire(img, *el, 18 * s, TEN)
    kafa(img, *S(4 + 10 * egik, -432 + 30 * egik - 10 * bakis), 66 * s, sakal=SAKAL_GRI, sac=SAC_GRI, sapka='takke', yon=yon,
         agiz=agiz, goz_kapali=goz_kapali)

def galileo_diz(img, x, y, s=1.0, kol=0.0, yon=1):
    """Diz çökmüş Galileo; x,y: dizin yere değdiği nokta. kol 0..1 yemin eli kalkar."""
    S = lambda dx, dy: (x + dx * s * yon, y + dy * s)
    poly(img, [S(-170, 0), S(70, 0), S(50, -60), S(-150, -70)], GAL_CUPPE)              # bacaklar/etek
    poly(img, [S(-110, -40), S(60, -40), S(55, -260), S(-60, -270)], GAL_CUPPE)          # gövde
    poly(img, [S(-110, -40), S(-86, -40), S(-58, -270), S(-80, -270)], GAL_KENAR)
    elips(img, *S(-170, -6), 30 * s, 12 * s, SIYAH)
    elips(img, *S(0, -272), 76 * s, 22 * s, GAL_KENAR)
    sh = S(40, -240)
    el = S(150, -260 - 110 * kol)
    cizgi(img, [sh, S(100, -200 + 30 * kol), el], GAL_CUPPE, 32 * s)
    daire(img, *el, 17 * s, TEN)
    kafa(img, *S(18, -336), 62 * s, sakal=SAKAL_GRI, sac=SAC_GRI, sapka='takke', yon=yon)

def kardinal(img, x, y, s=1.0, yon=1, otur=True, bakis_yere=False):
    """Masanın arkasında oturan kardinal (sadece üst gövde görünür). x,y: masa üst kenarı ortası."""
    S = lambda dx, dy: (x + dx * s * yon, y + dy * s)
    poly(img, [S(-80, 0), S(80, 0), S(62, -150), S(-62, -150)], KARD_CUPPE)
    elips(img, *S(0, -150), 70 * s, 22 * s, BEYAZ)
    kafa(img, *S(0, -210), 52 * s, sapka='biretta', yon=yon, goz_kapali=bakis_yere)

def bruno(img, x, y, s=1.0):
    """Kazığa bağlı keşiş silüeti (kukuleta, koyu cüppe)."""
    S = lambda dx, dy: (x + dx * s, y + dy * s)
    poly(img, [S(-70, 0), S(70, 0), S(52, -300), S(-52, -300)], KESIS)
    kafa(img, *S(0, -350), 56 * s, sakal=hx('3a2a20'), sapka='kukuleta', yon=1, goz_kapali=True)
    cizgi(img, [S(-90, -160), S(90, -160)], hx('a07a4a'), 8 * s)   # ip

def alev(img, cx, taban, gen, boy, t, renk, seed=0):
    ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
    pts = [(cx - gen / 2, taban)]
    n = 7
    for i in range(n):
        u = (i + 0.5) / n
        x = cx - gen / 2 + gen * u
        tepe = boy * (0.5 + 0.5 * math.sin(math.pi * u)) * (0.78 + 0.22 * math.sin(t * 10 + ph[i]))
        pts += [(x - gen / n / 2, taban - tepe * 0.4), (x + 10 * math.sin(t * 8 + ph[i]), taban - tepe)]
    pts += [(cx + gen / 2, taban - boy * 0.15), (cx + gen / 2, taban)]
    poly(img, pts, renk)

def konusma_balonu(img, x, y, w, h, kuyruk, c=KREM):
    yuvarlak_dik(img, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 36, c)
    poly(img, [(x - 30, y + h / 2 - 4), (x + 20, y + h / 2 - 4), kuyruk], c)

def kitap(img, cx, cy, w, h, renk, sirt=None):
    yuvarlak_dik(img, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10, renk)
    dik(img, cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 14, sirt or karis(renk, (0, 0, 0), 0.2))

def kagit(img, cx, cy, w, h, aci=0):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    c, s_ = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    poly(img, [(cx + px * c - py * s_, cy + px * s_ + py * c) for px, py in pts], KAGIT)
    for j in range(7):
        yy = -h / 2 + 90 + j * (h - 140) / 7
        x0, x1 = -w / 2 + 40, w / 2 - 40 - (j % 3) * 40
        cizgi(img, [(cx + x0 * c - yy * s_, cy + x0 * s_ + yy * c), (cx + x1 * c - yy * s_, cy + x1 * s_ + yy * c)], MUREKKEP, 6)

def uzun_masa(img, x0, x1, y, h=170):
    dik(img, x0, y, x1, y + 26, MASA_K)
    dik(img, x0 + 10, y + 26, x1 - 10, y + h, MASA)
    for k in range(1, 6):
        xx = x0 + (x1 - x0) * k / 6
        dik(img, xx - 3, y + 34, xx + 3, y + h - 8, MASA_K)
    dik(img, x0 + 10, y + h - 16, x1 - 10, y + h, ALTIN)

# ------------------------------------------------------------ yazı katmanı (PIL)
class Yazi:
    def __init__(self, img): self.im = Image.fromarray(img); self.dr = ImageDraw.Draw(self.im)
    def t(self, txt, x, y, f, s, c, anchor='mm', golge=True, alfa=1.0, olcek=1.0, aci=0):
        if alfa <= 0.01: return
        fs = font(f, s * olcek)
        if aci or alfa < 1:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            if golge: d.text((x + 5, y + 6), txt, font=fs, fill=(6, 8, 16, int(200 * alfa)), anchor=anchor)
            d.text((x, y), txt, font=fs, fill=c + (int(255 * alfa),), anchor=anchor)
            if aci: lay = lay.rotate(aci, center=(x, y), resample=Image.BICUBIC)
            self.im.paste(lay, (0, 0), lay); self.dr = ImageDraw.Draw(self.im)
        else:
            if golge: self.dr.text((x + 5, y + 6), txt, font=fs, fill=(6, 8, 16), anchor=anchor)
            self.dr.text((x, y), txt, font=fs, fill=c, anchor=anchor)
    def damga(self, txt, x, y, s, c=KIRMIZI, olcek=1.0, aci=-8, alfa=1.0):
        if alfa <= 0.01: return
        fs = font(ANTON, s * olcek)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bx = d.textbbox((x, y), txt, font=fs, anchor='mm'); p = 20 * olcek
        d.rounded_rectangle([bx[0] - p, bx[1] - p, bx[2] + p, bx[3] + p], radius=int(12 * olcek), outline=c + (int(255 * alfa),), width=int(10 * olcek))
        d.text((x, y), txt, font=fs, fill=c + (int(255 * alfa),), anchor='mm')
        lay = lay.rotate(aci, center=(x, y), resample=Image.BICUBIC)
        self.im.paste(lay, (0, 0), lay); self.dr = ImageDraw.Draw(self.im)
    def np(self): return np.array(self.im)

def baslik(Y, txt, t, a=0.0, c=ALTIN, y=330, s=96):
    g = ar(t, a, a + 0.25)
    Y.t(txt, W / 2, y + 30 * (1 - g), ANTON, s, c, alfa=g)

def kam(img, t, d, z0=1.0, z1=1.06, cx=W / 2, cy=H / 2, sarsinti=(0, 0)):
    z = z0 + (z1 - z0) * ease(t / max(d, 1e-6))
    M = np.float32([[z, 0, W / 2 - cx * z + sarsinti[0]], [0, z, H / 2 - cy * z + sarsinti[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def sars(t, t0, g=16, d=0.35):
    if t < t0 or t > t0 + d: return (0, 0)
    u = 1 - (t - t0) / d
    return (g * u * math.sin(t * 95), g * u * math.cos(t * 81))

def nefes(t, f=1.3, a=4): return a * math.sin(t * f * 2 * math.pi / 2.5)

# ------------------------------------------------------------ sahneler
def L1(t, d):
    """Kanca: Galileo balonla 'Yine de dönüyor!' der, kırmızı çarpı + HİÇ SÖYLEMEDİ."""
    img = zemin((1000, 0.5))
    sutun(img, 120, 520, 1240); sutun(img, W - 120, 520, 1240)
    galileo(img, 360, 1240 + nefes(t), 1.15, kol=0.35, agiz=1.0)
    konusma_balonu(img, 770, 650, 480, 140, (520, 770))
    Y = Yazi(img)
    Y.t('Yine de dönüyor!', 770, 650, CARDOI, 62, hx('2a2230'), golge=False)
    Y.t('GALİLEO BU SÖZÜ', W / 2, 330, ANTON, 92, ALTIN)
    ol = 1.35 - 0.35 * ease(t / 0.2)
    Y.damga('HİÇ SÖYLEMEDİ', W / 2, 470, 104, KIRMIZI, ol, -6)
    img = Y.np()
    xg = ar(t, 0.35, 0.55)
    if xg > 0:
        cizgi(img, [(550, 600), (550 + 440 * xg, 600 + 100 * xg)], KIRMIZI, 22)
        if xg > 0.5: cizgi(img, [(990, 600), (990 - 440 * (xg - 0.5) * 2, 600 + 100 * (xg - 0.5) * 2)], KIRMIZI, 22)
    return kam(img, t, d, 1.0, 1.05, W / 2, 800, sars(t, 0.02, 14, 0.25))

def L2(t, d):
    """Güneş, yörüngede Dünya; teleskopla bakan Galileo."""
    img = zemin((0, 0), bant=True)
    cx, cy = 600, 680
    for r_, a_ in ((190, 0.10), (150, 0.18), (115, 0.3)):
        ov = img.copy(); daire(ov, cx, cy, r_, ALTIN); img = cv2.addWeighted(ov, a_, img, 1 - a_, 0)
    daire(img, cx, cy, 90, hx('f4c66a'))
    cv2.ellipse(img, (cx, cy), (330, 120), -10, 0, 360, karis(ALTIN, (20, 26, 50), 0.5), 4, cv2.LINE_AA)
    a = -0.8 + t * 1.9
    ca, sa = math.cos(math.radians(-10)), math.sin(math.radians(-10))
    ex = cx + 330 * math.cos(a) * ca - 120 * math.sin(a) * sa
    ey = cy + 330 * math.cos(a) * sa + 120 * math.sin(a) * ca
    daire(img, ex, ey, 34, hx('3f7fc4')); elips(img, ex - 8, ey - 4, 16, 10, hx('5aa35a'))
    galileo(img, 300, 1240, 1.0, teleskop=True, bakis=1)
    Y = Yazi(img)
    Y.t('“Yine de dönüyor.”', W / 2, 1060, CARDOI, 86, KREM, alfa=ar(t, 0.1, 0.5))
    return kam(Y.np(), t, d, 1.05, 1.0, W / 2, 900)

def _salon(img, t, n=3, bakis_yere=False):
    sutun(img, 90, 420, 1040); sutun(img, W - 90, 420, 1040)
    xs = [W / 2] if n == 1 else [260 + i * (W - 520) / (n - 1) for i in range(n)]
    for i, x in enumerate(xs):
        kardinal(img, x, 900 + nefes(t + i, 1, 2), 1.0, yon=1 if x < W / 2 else -1, bakis_yere=bakis_yere)
    uzun_masa(img, 120, W - 120, 900, 190)
    # haç
    dik(img, W / 2 - 8, 560, W / 2 + 8, 680, ALTIN); dik(img, W / 2 - 40, 590, W / 2 + 40, 604, ALTIN)

def L3(t, d):
    img = zemin((700, 0.35))
    _salon(img, t, 3)
    Y = Yazi(img)
    baslik(Y, '1633 · ROMA', t, 0.6, ALTIN, 300, 104)
    baslik(Y, 'ENGİZİSYON MAHKEMESİ', t, 1.9, KREM, 410, 54)
    return kam(Y.np(), t, d, 1.08, 1.0, W / 2, 900)

def L4(t, d):
    img = zemin((700, 0.35))
    _salon(img, t, 3)
    kol = ar(t, d * 0.5, d * 0.7)
    galileo_diz(img, 470, 1330, 1.05, kol=kol)
    kitap(img, 690, 1300, 170, 50, hx('6b3a1e'))
    Y = Yazi(img)
    baslik(Y, '69 YAŞINDA', t, 0.6, KREM, 300, 72)
    baslik(Y, 'YEMİN EDİYOR', t, d * 0.5, KIRMIZI, 400, 100)
    return kam(Y.np(), t, d, 1.0, 1.06, W / 2, 960)

def L5(t, d):
    img = zemin((700, 0.35))
    _salon(img, t, 3, bakis_yere=True)
    galileo(img, 420, 1440, 1.05, yon=-1, egik=ar(t, 0, 0.8) * 0.6, kol=0.0)
    w = ar(t, d * 0.4, d * 0.65)
    if w > 0:
        sub = img.copy()
        konusma_balonu(sub, 720, 1150, 420, 110, (540, 1220), KREM)
        img = cv2.addWeighted(sub, w * 0.9, img, 1 - w * 0.9, 0)
    Y = Yazi(img)
    Y.t('...yine de dönüyor.', 720, 1150, CARDOI, 54, hx('2a2230'), golge=False, alfa=w)
    baslik(Y, 'EFSANEYE GÖRE', t, 0.2, ALTIN, 300, 88)
    return kam(Y.np(), t, d, 1.0, 1.06, W / 2, 960)

def L6(t, d):
    img = zemin((900, 0.3))
    h2 = d * 0.5
    Y0 = 0
    g1, g2 = ar(t, 0.0, 0.35), ar(t, h2, h2 + 0.35)
    if g1 > 0: kagit(img, 300, 960 + 80 * (1 - g1), 380, 520, -4)
    if g2 > 0: kitap(img, 790, 960 + 80 * (1 - g2), 360, 500, hx('3c5a8a'))
    Y = Yazi(img)
    baslik(Y, 'KANIT?', t, 0.0, ALTIN, 300, 110)
    if g1 > 0:
        Y.t('PROCESSO', 300, 760 + 80 * (1 - g1), CARDO, 44, MUREKKEP, golge=False)
        Y.t('1633', 300, 810 + 80 * (1 - g1), CARDO, 34, MUREKKEP, golge=False)
        Y.t('MAHKEME KAYITLARI', 300, 1290, FIRAB, 40, KREM, alfa=g1)
    if g2 > 0:
        Y.t('VİVİANİ', 790, 900 + 80 * (1 - g2), CARDO, 54, ALTIN, golge=False)
        Y.t('Galileo’nun Hayatı', 790, 970 + 80 * (1 - g2), CARDOI, 36, KREM, golge=False)
        Y.t('İLK BİYOGRAFİ', 790, 1290, FIRAB, 40, KREM, alfa=g2)
    for cx, ts in ((300, 1.3), (790, h2 + 1.5)):
        if t > ts: Y.damga('YOK', cx, 1010, 130, KIRMIZI, 1.35 - 0.35 * ease((t - ts) / 0.18), -10)
    s1, s2 = sars(t, 1.3, 12), sars(t, h2 + 1.5, 12)
    return kam(Y.np(), t, d, 1.0, 1.05, W / 2, 1000, (s1[0] + s2[0], s1[1] + s2[1]))

def L7(t, d):
    img = zemin((900, 0.3))
    x0, x1, y = 170, 910, 640
    p = ar(t, 0.5, 2.3)
    cv2.line(img, (x0, y), (int(x0 + (x1 - x0) * p), y), ALTIN, 10, cv2.LINE_AA)
    daire(img, x0, y, 18, ALTIN)
    if p >= 1: daire(img, x1, y, 18, ALTIN)
    # kitap
    g = ar(t, 1.9, 2.4)
    if g > 0: kitap(img, W / 2, 1000 + 60 * (1 - g), 520, 400, hx('7a2a22'))
    Y = Yazi(img)
    Y.t('1642', x0 + 10, y - 70, ANTON, 70, KREM); Y.t('Galileo ölür', x0 + 30, y + 55, CARDOI, 38, KREM)
    Y.t('1757', x1 - 10, y - 70, ANTON, 70, KREM, alfa=ar(t, 2.1, 2.4)); Y.t('Londra', x1 - 20, y + 55, CARDOI, 38, KREM, alfa=ar(t, 2.1, 2.4))
    if g > 0:
        Y.t('THE', W / 2, 890 + 60 * (1 - g), CARDO, 40, ALTIN, golge=False)
        Y.t('ITALIAN', W / 2, 960 + 60 * (1 - g), CARDO, 72, ALTIN, golge=False)
        Y.t('LIBRARY', W / 2, 1040 + 60 * (1 - g), CARDO, 72, ALTIN, golge=False)
        Y.t('Baretti · 1757', W / 2, 1130 + 60 * (1 - g), CARDOI, 36, KREM, golge=False)
    baslik(Y, '115 YIL SONRA', t, d * 0.6, KIRMIZI, 330, 112)
    return kam(Y.np(), t, d, 1.05, 1.0, W / 2, 900)

def L8(t, d):
    img = zemin((900, 0.0), renk_ust=hx('2a1c26'), renk_alt=hx('120c14'))
    on = ar(t, d * 0.3, d * 0.5)
    if on > 0:
        ov = img.copy(); elips(ov, W / 2, 980, 520, 600, hx('7a3018')); img = cv2.addWeighted(ov, 0.45 * on, img, 1 - 0.45 * on, 0)
    dik(img, W / 2 - 14, 520, W / 2 + 14, 1240, hx('5a3a22'))
    bruno(img, W / 2, 1100, 1.0)
    for j in range(9):
        cizgi(img, [(W / 2 - 260 + j * 65, 1250), (W / 2 - 160 + j * 40, 1150)], hx('6a4426'), 26)
    if on > 0:
        alev(img, W / 2, 1250, 520 * on, 420 * on, t, ATES2, 1)
        alev(img, W / 2, 1250, 380 * on, 300 * on, t * 1.2, ATES1, 2)
        alev(img, W / 2, 1250, 200 * on, 170 * on, t * 1.4, ATES3, 3)
    for i, x in enumerate((150, 930)):
        kardinal(img, x, 1450, 0.9, yon=1 if x < W / 2 else -1)
    dik(img, 0, 1450, W, H, hx('1a1218'))
    Y = Yazi(img)
    baslik(Y, '1600 · ROMA', t, 0.2, ALTIN, 300, 104)
    baslik(Y, 'GIORDANO BRUNO', t, d * 0.3, KREM, 410, 60)
    return kam(Y.np(), t, d, 1.0, 1.06, W / 2, 1000, sars(t, d * 0.88, 14, 0.4))

def L9(t, d):
    img = zemin((0, 0), renk_ust=hx('141c36'), renk_alt=hx('0a0d1a'))
    # pencere
    wx0, wx1, wy0, wy1 = 560, 960, 520, 1080
    dik(img, wx0 - 20, wy0 - 20, wx1 + 20, wy1 + 20, hx('2c2430'))
    dik(img, wx0, wy0, wx1, wy1, hx('0c1430'))
    r = np.random.default_rng(9)
    for _ in range(30):
        x, y = r.integers(wx0 + 10, wx1 - 10), r.integers(wy0 + 10, wy1 - 10)
        daire(img, x, y, r.integers(2, 5), karis(KREM, (12, 20, 48), 0.3 + 0.3 * math.sin(t * 3 + x)))
    daire(img, 860, 620, 46, hx('efe6d4')); daire(img, 878, 608, 40, hx('0c1430'))
    dik(img, (wx0 + wx1) / 2 - 7, wy0, (wx0 + wx1) / 2 + 7, wy1, hx('2c2430'))
    dik(img, wx0, (wy0 + wy1) / 2 - 7, wx1, (wy0 + wy1) / 2 + 7, hx('2c2430'))
    galileo(img, 360, 1240, 1.1, bakis=1, kol=0.0, goz_kapali=False)
    Y = Yazi(img)
    baslik(Y, 'O GÜN SUSTU.', t, 0.3, ALTIN, 330, 110)
    return kam(Y.np(), t, d, 1.06, 1.0, 560, 900)

def L10(t, d):
    img = zemin((900, 0.45))
    galileo(img, W / 2, 1300, 1.0, kol=0.0)
    Y = Yazi(img)
    for i, (s, y, c) in enumerate([('SEN OLSAN', 330, ALTIN), ('SUSAR MIYDIN?', 460, KREM)]):
        baslik(Y, s, t, 0.1 + i * 0.25, c, y, 120)
    q = ar(t, 0.6, 0.9)
    Y.t('?', 720, 760, ANTON, 220, KIRMIZI, alfa=q, olcek=0.8 + 0.2 * q)
    Y.t('Yorumlara yaz', W / 2, 1400, CARDOI, 60, KREM, alfa=ar(t, 1.0, 1.4))
    return kam(Y.np(), t, d, 1.0, 1.04, W / 2, 900)

def KART(t, d):
    img = zemin((900, 0.4), bant=False, renk_ust=hx('121828'), renk_alt=hx('070a14'))
    Y = Yazi(img)
    g = ar(t, 0, 0.3)
    Y.t('YANLIŞ', W / 2, 760, ANTON, 160, ALTIN, alfa=g)
    Y.t('BİLİNENLER', W / 2, 920, ANTON, 160, ALTIN, alfa=g)
    Y.t('Sıradaki yanlışı kaçırma', W / 2, 1060, CARDOI, 56, KREM, alfa=g)
    img = Y.np()
    b = ar(t, 0.35, 0.7)
    if b > 0:
        pul = 1 + 0.04 * math.sin(t * 6)
        yuvarlak_dik(img, W / 2 - 230 * pul, 1150, W / 2 + 230 * pul, 1270, 60, ALTIN)
        Y = Yazi(img); Y.t('ABONE OL', W / 2, 1210, ANTON, 74, hx('101420'), golge=False); img = Y.np()
    return img

SAHNE = {s[0]: globals()[s[0]] for s in SATIRLAR}

# ------------------------------------------------------------ üst katman (eski Shortlardaki gibi)
def ust_katman(img, T, toplam, obek, kart=False):
    im = Image.fromarray(img); dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 10], fill=(60, 64, 80))
    dr.rectangle([0, 0, int(W * min(T / toplam, 1)), 10], fill=ALTIN)
    if not kart:
        f = font(CARDO, 42)
        x = 60
        for ch in 'BALDIRAN':
            dr.text((x, 92), ch, font=f, fill=(200, 192, 176), anchor='ls'); x += dr.textlength(ch, font=f) + 7
        fb = font(FIRAB, 34); txt = 'YANLIŞ BİLİNENLER  #6'
        tw = dr.textlength(txt, font=fb)
        dr.rounded_rectangle([56, 112, 56 + tw + 40, 168], radius=28, fill=(20, 22, 30), outline=ALTIN, width=3)
        dr.text((76, 141), txt, font=fb, fill=ALTIN, anchor='lm')
        g = [o for o in obek if o['bas'] <= T < o['son'] + 0.12]
        if g:
            txt = g[-1]['metin']
            fc = font(FIRAB, 60)
            tw = dr.textlength(txt, font=fc)
            y = 1500
            dr.rounded_rectangle([W / 2 - tw / 2 - 26, y - 50, W / 2 + tw / 2 + 26, y + 48], radius=18, fill=(14, 14, 20))
            dr.text((W / 2, y), txt, font=fc, fill=ALTIN, anchor='mm')
    return np.array(im)

def obekler(zaman):
    out = []
    for s in zaman['satirlar']:
        kel = [k for k in zaman.get('kelimeler', []) if s['bas'] - 0.05 <= k['bas'] < s['son']]
        if not kel:
            txt = dict((a, b) for a, b, _ in SATIRLAR)[s['id']].split()
            if not txt: continue
            n = len(txt); dur = s['son'] - s['bas']
            kel = [{'w': w, 'bas': s['bas'] + dur * i / n, 'son': s['bas'] + dur * (i + 1) / n} for i, w in enumerate(txt)]
        i = 0
        while i < len(kel):
            j = min(i + 2, len(kel))
            for q in range(i, j):
                if kel[q]['w'].rstrip('"”').endswith(('.', '?', ',', ':')): j = q + 1; break
            g = kel[i:j]
            out.append({'metin': ' '.join(x['w'] for x in g), 'bas': g[0]['bas'], 'son': g[-1]['son']})
            i = j
    return out

def tahmini_zaman():
    t, sat = 0.0, []
    for sid, _, dur in SATIRLAR:
        sat.append({'id': sid, 'bas': t, 'son': t + dur}); t += dur
    return {'satirlar': sat, 'kelimeler': [], 'toplam': t}

def _kare(a):
    sid, tl, d, T, toplam, ob, yol = a
    img = ust_katman(SAHNE[sid](tl, d), T, toplam, ob, kart=(sid == 'KART'))
    cv2.imwrite(yol, cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); return yol

def isler(zaman):
    ob = obekler(zaman); toplam = zaman['toplam']; sat = zaman['satirlar']; out = []
    for f in range(int(round(toplam * FPS))):
        T = f / FPS
        s = ([x for x in sat if x['bas'] <= T] or sat[:1])[-1]
        i = sat.index(s); son = sat[i + 1]['bas'] if i + 1 < len(sat) else toplam
        out.append((s['id'], T - s['bas'], son - s['bas'], T, toplam, ob))
    return out

def video(zaman, out, ses=None, cpu=4):
    from multiprocessing import Pool
    d = tempfile.mkdtemp(prefix='gald_')
    jobs = [a + (f'{d}/{i:05d}.png',) for i, a in enumerate(isler(zaman))]
    with Pool(cpu) as p: list(p.imap_unordered(_kare, jobs, chunksize=4))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{d}/%05d.png']
    if ses: cmd += ['-i', ses, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-r', str(FPS), out]
    subprocess.run(cmd, check=True); subprocess.run(['rm', '-rf', d])

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'kontak':
        z = tahmini_zaman(); ob = obekler(z); rows = []
        for s in z['satirlar']:
            sid = s['id']; d = s['son'] - s['bas']
            ims = [cv2.resize(ust_katman(SAHNE[sid](d * f, d), s['bas'] + d * f, z['toplam'], ob, sid == 'KART'), (270, 480)) for f in (0.08, 0.5, 0.92)]
            row = np.hstack(ims); cv2.putText(row, sid, (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.9, ALTIN, 2); rows.append(row)
        half = (len(rows) + 1) // 2
        while len(rows) < half * 2: rows.append(np.zeros_like(rows[0]))
        cv2.imwrite(a[1], cv2.cvtColor(np.hstack([np.vstack(rows[:half]), np.vstack(rows[half:])]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 82])
    elif a[0] == 'kare':
        z = tahmini_zaman(); s = [x for x in z['satirlar'] if x['id'] == a[1]][0]; tl = float(a[2])
        img = ust_katman(SAHNE[a[1]](tl, s['son'] - s['bas']), s['bas'] + tl, z['toplam'], obekler(z), a[1] == 'KART')
        cv2.imwrite(a[3], cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    elif a[0] == 'video':
        z = json.load(open(a[2])) if len(a) > 2 and a[2] != '-' else tahmini_zaman()
        video(z, a[1], ses=(a[3] if len(a) > 3 else None))
