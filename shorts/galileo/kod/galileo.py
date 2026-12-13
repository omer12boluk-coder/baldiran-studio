# Baldıran · Yanlış Bilinenler #6 · Galileo "Yine de dönüyor"
# Noir silüet tarzı, dikey 1080x1920, tamamen kod (kredisiz).
#
#   python3 galileo.py kontak out.jpg            her sahneden 3 kare
#   python3 galileo.py kare L4 2.0 out.png        tek kare
#   python3 galileo.py video out.mp4 [zaman.json] tüm Short (sessiz); zaman.json yoksa tahmini süreler
#
# zaman.json (ses gelince): {"satirlar":[{"id":"L1","bas":0.0,"son":2.1},...], "kelimeler":[{"w":"Galileo","bas":0.1,"son":0.5},...], "toplam":44.0}
import sys, os, json, subprocess, tempfile
import numpy as np, cv2
cv2.setNumThreads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noir import (Kare, W, H, ALTIN, SOGUK, KREM, SILUET, bos, poly, elips, dik, cizgi, birlestir, yazi,
                  tasi, kamera, cember_ciz, ease, aralik, f32)
from figur import _bas, masa, lamba
from PIL import Image, ImageDraw, ImageFont

FD = '/mnt/project-files/baldiran/maskot/kod/fonts/'
ANTON, CARDO, CARDOI, FIRA, FIRAB = (FD + f for f in ('Anton-Regular.ttf', 'Cardo-Regular.ttf', 'Cardo-Italic.ttf',
                                                     'FiraSans-SemiBold.ttf', 'FiraSans-Bold.ttf'))
KIRMIZI = np.array([0.82, 0.26, 0.2], np.float32)
ATES = np.array([1.0, 0.5, 0.16], np.float32)
FPS = 24

SATIRLAR = [  # id, metin (altyazı için), tahmini süre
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

# ---------------------------------------------------------------- figürler
def galileo_bas(hx, hy, s, bakis=0.0):
    """Sakallı profil kafa (sağa bakar)."""
    m = _bas(hx, hy, s, bakis)
    # gür sakal: çeneden boyuna
    poly([(hx - 10 * s, hy + 30 * s), (hx + 58 * s, hy + 28 * s), (hx + 74 * s, hy + 70 * s),
          (hx + 50 * s, hy + 130 * s), (hx + 10 * s, hy + 150 * s), (hx - 30 * s, hy + 100 * s)], m)
    # takke
    elips(hx - 6 * s, hy - 60 * s, 62 * s, 28 * s, -8, m=m)
    return m

def galileo_diz(x, y, s=1.0, el=0.0):
    """Diz çökmüş Galileo (sağa, masaya bakar). x,y: dizin yere değdiği nokta. el 0..1: sağ el yemine kalkar."""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    m = bos()
    # cüppe: dizden yere yayılan etek + gövde
    poly([P(-230, 0), P(-200, -120), P(-120, -200), P(-40, -380), P(60, -400), P(110, -330), P(70, -180), P(120, 0)], m)
    poly([P(-260, 6), P(150, 6), P(130, -40), P(-240, -40)], m)
    m = np.maximum(m, galileo_bas(*P(70, -470), s * 1.0, bakis=-0.4))
    # kol: omuzdan öne, el kitabın üstünde / yukarıda
    sh = P(70, -350)
    ex, ey = P(230, -300 - 120 * el)
    cizgi([sh, P(150, -270 + 10 * el), (ex, ey)], 46 * s, m)
    elips(ex + 10 * s, ey, 26 * s, 20 * s, m=m)
    return m

def galileo_ayakta(x, y, s=1.0, don=0.0, bakis=0.0):
    """Ayakta, uzun cüppeli. don 0..1: hafif sırtını döner (omuz düşer). bakis: başını kaldırır."""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    m = bos()
    poly([P(-120, 0), P(-90, -300), P(-70, -520), P(-20, -560), P(60, -556), P(96, -500), P(110, -300), P(140, 0)], m)
    dik(*P(-10, -610), *P(46, -540), m)
    m = np.maximum(m, galileo_bas(*P(24 - 20 * don, -660), s * 0.95, bakis))
    cizgi([P(70, -520), P(96, -380), P(70, -250)], 40 * s, m)
    return m

def yargic(x, y, s=1.0, sapka=True):
    """Masanın arkasında oturan yargıç: omuzlar + baş + (kare kardinal şapkası)."""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    m = poly([P(-90, 0), P(-80, -110), P(-40, -150), P(40, -150), P(80, -110), P(90, 0)])
    elips(*P(0, -200), 48 * s, 58 * s, m=m)
    if sapka:
        dik(*P(-50, -268), *P(50, -232), m)
        for k in (-28, 0, 28): elips(*P(k, -272), 14 * s, 14 * s, m=m)
    return m

def pencere(cx, top, w, h):
    """Kemerli yüksek pencere (ışık alanı) + kayıtlar."""
    m = dik(cx - w / 2, top + w / 2, cx + w / 2, top + h)
    elips(cx, top + w / 2, w / 2, w / 2, m=m)
    kayit = cizgi([(cx, top + 6), (cx, top + h)], 10)
    cizgi([(cx - w / 2, top + h * 0.55), (cx + w / 2, top + h * 0.55)], 10, kayit)
    return m, kayit

def alev(cx, taban, gen, boy, t, seed=0):
    """Titreyen alev maskesi."""
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6.28, 9)
    pts = []
    n = 9
    for i in range(n + 1):
        u = i / n
        x = cx - gen / 2 + gen * u
        tepe = boy * (0.45 + 0.55 * np.sin(np.pi * u)) * (0.75 + 0.25 * np.sin(t * 9 + ph[i % 9]))
        pts.append((x + 14 * np.sin(t * 7 + ph[i % 9]), taban - tepe))
        if i < n: pts.append((x + gen / n / 2, taban - tepe * 0.45))
    return poly([(cx - gen / 2, taban)] + pts + [(cx + gen / 2, taban)])

def stamp(txt, cx, cy, size, aci=-6, olcek=1.0):
    m = yazi(txt, cx, cy, size * olcek, ANTON, rot=aci)
    # çerçeve
    im = Image.new('L', (W, H), 0)
    f = ImageFont.truetype(ANTON, int(size * olcek))
    bx = ImageDraw.Draw(im).textbbox((cx, cy), txt, font=f, anchor='mm')
    pad = 22 * olcek
    ImageDraw.Draw(im).rectangle([bx[0] - pad, bx[1] - pad, bx[2] + pad, bx[3] + pad], outline=255, width=int(9 * olcek))
    a = np.array(im)
    M = cv2.getRotationMatrix2D((cx, cy), aci, 1.0)
    return np.maximum(m, cv2.warpAffine(a, M, (W, H)))

def yaz_ilerle(txt, x, y, size, font, ilerleme, anchor='mm'):
    """Yazıyı soldan sağa açar (daktilo değil, perde)."""
    m = yazi(txt, x, y, size, font, anchor)
    if ilerleme >= 1: return m
    cols = np.where(m.max(0) > 0)[0]
    if len(cols) == 0: return m
    x0, x1 = cols[0], cols[-1]
    kes = int(x0 + (x1 - x0 + 1) * max(ilerleme, 0))
    m[:, kes:] = 0
    return m

def sarsinti(t, t0, guc=14, sure=0.35):
    if t < t0 or t > t0 + sure: return 0, 0
    u = 1 - (t - t0) / sure
    return guc * u * np.sin(t * 90), guc * u * np.cos(t * 77)

def kam(img, t, d, z0=1.0, z1=1.07, cx=W / 2, cy=H / 2, sx=0, sy=0):
    z = z0 + (z1 - z0) * (t / max(d, 1e-6))
    img = kamera(img, z, cx, cy)
    if sx or sy:
        M = np.float32([[1, 0, sx], [0, 1, sy]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return img

ZEMIN_Y = 1380  # oda zemini

def K(t, **kw):
    k = Kare(t, **kw)
    if not isinstance(k.fog, int): k.fog = k.fog * 0.45
    return k


# ---------------------------------------------------------------- sahneler
def L1(t, d):
    """Kanca: alıntı + HİÇ SÖYLEMEDİ damgası. İlk karede okunur."""
    k = K(t, zemin_cizgi=ZEMIN_Y)
    lm, koni = lamba(300, 360, 0, 110)
    k.isik(koni(ZEMIN_Y, 520), guc=0.3)
    k.lamba(300, 360)
    k.silu(lm)
    k.silu(galileo_ayakta(760, ZEMIN_Y + 120, 1.0, bakis=0.3))
    q = yazi('“Yine de dönüyor.”', W / 2, 470, 92, CARDOI)
    k.kagit(q)
    ol = 1.25 - 0.25 * ease(t / 0.22)
    st = stamp('HİÇ SÖYLEMEDİ', W / 2, 650, 120, -5, ol)
    k.boya(st, KIRMIZI)
    k.boya(yazi('GALİLEO BU SÖZÜ', W / 2, 330, 76, ANTON), ALTIN * 0.95)
    img = k.bitir()
    sx, sy = sarsinti(t, 0.05, 16, 0.3)
    return kam(img, t, d, 1.0, 1.05, W / 2, 800, sx, sy)

def L2(t, d):
    """Dünya güneşin etrafında: altın yörünge, kremden alıntı."""
    k = K(t, zemin_cizgi=0)
    cx, cy = W / 2, 900
    k.havuz(cx, cy, 260, 260, ALTIN, 0.9)
    k.parla(elips(cx, cy, 70, 70), ALTIN, 1.6, 30)
    yor = bos(); cv2.ellipse(yor, (int(cx), int(cy)), (380, 150), -12, 0, 360, 255, 3, cv2.LINE_AA)
    k.boya(yor, ALTIN * 0.6)
    a = -1.2 + t * 1.6
    ex = cx + 380 * np.cos(a) * np.cos(np.radians(-12)) - 150 * np.sin(a) * np.sin(np.radians(-12))
    ey = cy + 380 * np.cos(a) * np.sin(np.radians(-12)) + 150 * np.sin(a) * np.cos(np.radians(-12))
    k.parla(elips(ex, ey, 26, 26), SOGUK, 1.0, 10)
    q = yazi('“Yine de dönüyor.”', W / 2, 1330, 96, CARDOI)
    k.kagit(q, isik=0.4 + 0.6 * ease(t / 0.5))
    return kam(k.bitir(), t, d, 1.04, 1.0)

def _salon(k, t, yargic_say=5):
    """Mahkeme salonu: iki kemerli pencere (soğuk ay ışığı), uzun masa, yargıçlar."""
    for px in (250, 830):
        pm, kay = pencere(px, 420, 230, 400)
        k.isik(poly([(px - 115, 800), (px + 115, 800), (px + 330, ZEMIN_Y), (px - 60, ZEMIN_Y)]), SOGUK, 0.18, 30)
        k.boya(pm, SOGUK * 0.32)
        k.silu(kay)
    lm, koni = lamba(W / 2, 700, 0, 100)
    k.isik(koni(ZEMIN_Y, 480), guc=0.32)
    k.lamba(W / 2, 700)
    k.silu(lm)
    ys = birlestir(*[yargic(140 + i * (800 / (yargic_say - 1)), 1060, 0.95) for i in range(yargic_say)])
    k.silu(ys)
    k.silu(masa(60, W - 60, 1060, 40, 330))

def L3(t, d):
    k = K(t, zemin_cizgi=ZEMIN_Y)
    _salon(k, t)
    k.boya(yaz_ilerle('1633 · ROMA', W / 2, 260, 110, ANTON, aralik(t, 0.9, 1.5)), ALTIN)
    k.kagit(yaz_ilerle('ENGİZİSYON MAHKEMESİ', W / 2, 365, 56, FIRA, aralik(t, 2.0, 2.7)), isik=0.85)
    return kam(k.bitir(), t, d, 1.06, 1.0, W / 2, 800)

def L4(t, d):
    k = K(t, zemin_cizgi=ZEMIN_Y)
    _salon(k, t, 3)
    el = aralik(t, d * 0.45, d * 0.65)
    k.silu(galileo_diz(320, ZEMIN_Y + 90, 1.0, el))
    k.kagit(poly([(560, 1080), (700, 1072), (706, 1096), (566, 1104)]), isik=0.9)  # masadaki yemin metni
    k.kagit(yazi('69 YAŞINDA', W / 2, 250, 58, FIRA), isik=aralik(t, 0.4, 1.0) * 0.9)
    k.boya(yazi('YEMİN EDİYOR', W / 2, 345, 96, ANTON), ALTIN * aralik(t, d * 0.5, d * 0.7))
    return kam(k.bitir(), t, d, 1.0, 1.05, W / 2, 900)

def L5(t, d):
    k = K(t, zemin_cizgi=ZEMIN_Y, titreme=True)
    k.isik(poly([(0, 300), (W, 300), (W, ZEMIN_Y), (0, ZEMIN_Y)]), SOGUK, 0.07, 60)
    lm, koni = lamba(780, 520, 0, 100)
    k.isik(koni(ZEMIN_Y, 420), guc=0.28)
    k.lamba(780, 520)
    k.silu(lm)
    k.silu(galileo_ayakta(300, ZEMIN_Y + 30, 1.3, don=aralik(t, 0, 1.0), bakis=-0.2))
    w = aralik(t, d * 0.45, d * 0.8)
    q = yazi('...yine de dönüyor.', 740, 1230, 64, CARDOI)
    k.kagit(q, isik=0.75 * w)
    return kam(k.bitir(), t, d, 1.0, 1.08, W / 2, 1000)

def _belge_masasi(k):
    lm, koni = lamba(W / 2, 420, 0, 120)
    k.isik(koni(1350, 560), guc=0.34)
    k.lamba(W / 2, 420)
    k.silu(lm)
    k.silu(poly([(0, 1300), (W, 1300), (W, H), (0, H)]))

def L6(t, d):
    k = K(t, zemin_cizgi=0)
    _belge_masasi(k)
    h2 = d * 0.52
    # iki belge: mahkeme kaydı (sol), biyografi (sağ)
    for i, (cx, baslik, alt, t0) in enumerate([(300, 'PROCESSO', '1633', 0.0), (790, 'VİVİANİ', 'HAYATI', h2)]):
        g = aralik(t, t0, t0 + 0.4)
        if g <= 0: continue
        dy = 60 * (1 - g)
        sayfa = poly([(cx - 190, 760 + dy), (cx + 180, 750 + dy), (cx + 196, 1260 + dy), (cx - 176, 1270 + dy)])
        k.kagit(sayfa, isik=0.92 * g)
        sat = bos()
        for j in range(8):
            yy = int(900 + dy + j * 42)
            cv2.line(sat, (int(cx - 140), yy), (int(cx + 130 - (j % 3) * 50), yy - 2), 255, 5, cv2.LINE_AA)
        k.boya(sat, np.array([0.25, 0.2, 0.15]), 0.8 * g)
        k.boya(yazi(baslik, cx, 820 + dy, 52, CARDO), np.array([0.18, 0.13, 0.1]), g)
        k.boya(yazi(alt, cx, 870 + dy, 34, CARDO), np.array([0.3, 0.22, 0.16]), g)
        ts = t0 + (1.4 if i == 0 else 1.6)
        if t > ts:
            ol = 1.3 - 0.3 * ease((t - ts) / 0.18)
            k.boya(stamp('YOK', cx, 1080 + dy, 120, -10, ol), KIRMIZI)
    k.kagit(yazi('MAHKEME KAYITLARI', 300, 660, 50, FIRA), isik=0.85 * aralik(t, 0.2, 0.6))
    k.kagit(yazi('İLK BİYOGRAFİ', 790, 660, 50, FIRA), isik=0.85 * aralik(t, h2 + 0.2, h2 + 0.6))
    img = k.bitir()
    sx, sy = sarsinti(t, 1.4, 12)
    sx2, sy2 = sarsinti(t, h2 + 1.6, 12)
    return kam(img, t, d, 1.0, 1.05, W / 2, 1000, sx + sx2, sy + sy2)

def L7(t, d):
    """Zaman çizgisi 1642 → 1757 elle çizilir, sonra kitap."""
    k = K(t, zemin_cizgi=0)
    _belge_masasi(k)
    x0, x1, y = 170, 910, 640
    p = aralik(t, 0.6, 2.4)
    k.boya(cizgi([(x0, y), (x0 + (x1 - x0) * p, y)], 8), ALTIN)
    k.parla(elips(x0, y, 16, 16), ALTIN, 0.6)
    if p >= 1: k.parla(elips(x1, y, 16, 16), ALTIN, 0.8)
    k.kagit(yazi('1642', x0, y - 70, 64, ANTON), isik=0.9)
    k.kagit(yazi('ölümü', x0, y + 60, 40, CARDOI), isik=0.7)
    k.kagit(yazi('1757', x1, y - 70, 64, ANTON), isik=0.9 * aralik(t, 2.2, 2.5))
    k.kagit(yazi('Londra', x1, y + 60, 40, CARDOI), isik=0.7 * aralik(t, 2.2, 2.5))
    k.boya(yazi('115 YIL SONRA', W / 2, 290, 110, ANTON), ALTIN * aralik(t, d * 0.62, d * 0.78))
    # kitap: THE ITALIAN LIBRARY
    g = aralik(t, 0.3, 1.0)
    kap = poly([(250, 830), (830, 820), (850, 1280), (230, 1290)])
    k.boya(kap, np.array([0.32, 0.12, 0.08]) * g)
    k.boya(yazi('THE', W / 2, 920, 40, CARDO), ALTIN * 0.9 * g)
    k.boya(yazi('ITALIAN LIBRARY', W / 2, 990, 70, CARDO), ALTIN * g)
    k.boya(yazi('London · MDCCLVII', W / 2, 1090, 40, CARDOI), ALTIN * 0.8 * g)
    hl = aralik(t, 3.0, 3.6)
    k.kagit(yazi('“Eppur si move”', W / 2, 1190, 56, CARDOI), isik=hl)
    return kam(k.bitir(), t, d, 1.06, 1.0, W / 2, 900)

def L8(t, d):
    """1600, Campo de' Fiori: kazık, alev, kalabalık silüeti."""
    k = K(t, zemin_cizgi=ZEMIN_Y, zemin=np.array([0.05, 0.035, 0.04], np.float32))
    ates_on = aralik(t, d * 0.35, d * 0.55)
    fl = alev(W / 2, ZEMIN_Y - 40, 420, 520, t, 1)
    k.isik(elips(W / 2, ZEMIN_Y - 300, 620, 700), ATES, 0.45 * (0.3 + 0.7 * ates_on), 60)
    # kazık + figür
    kazik = dik(W / 2 - 16, 600, W / 2 + 16, ZEMIN_Y)
    fig = poly([(W / 2 - 70, 1180), (W / 2 - 60, 900), (W / 2 - 30, 860), (W / 2 + 30, 860), (W / 2 + 60, 900), (W / 2 + 70, 1180)])
    elips(W / 2, 800, 46, 56, m=fig)
    k.lamba(W / 2, ZEMIN_Y - 200, ATES, 1.2 * ates_on, ampul=False)
    k.silu(birlestir(kazik, fig))
    odun = bos()
    for j in range(7):
        a = -30 + j * 10
        cizgi([(W / 2 - 230 + j * 70, ZEMIN_Y + 10), (W / 2 - 200 + j * 60 + 40 * np.sin(a), ZEMIN_Y - 120)], 30, odun)
    k.silu(odun)
    k.boya(fl, ATES, 0.9 * ates_on)
    k.parla(alev(W / 2, ZEMIN_Y - 40, 220, 300, t * 1.3, 2), np.array([1, 0.8, 0.4]), 0.8 * ates_on, 8)
    kal = bos()
    for j, x in enumerate([60, 190, 320, 760, 890, 1020]):
        elips(x, ZEMIN_Y + 170, 70, 120, m=kal); elips(x, ZEMIN_Y + 20, 42, 50, m=kal)
    k.silu(kal)
    k.boya(yazi('1600 · ROMA', W / 2, 330, 96, ANTON), ALTIN * aralik(t, 0.3, 0.8))
    k.kagit(yazi('GIORDANO BRUNO', W / 2, 450, 64, FIRA), isik=0.9 * aralik(t, d * 0.3, d * 0.45))
    img = k.bitir()
    sx, sy = sarsinti(t, d * 0.88, 14, 0.4)
    return kam(img, t, d, 1.0, 1.08, W / 2, 1000, sx, sy)

def L9(t, d):
    """Pencerede gökyüzüne bakan Galileo; sessizlik."""
    k = K(t, zemin_cizgi=ZEMIN_Y)
    pm, kay = pencere(700, 360, 420, 720)
    k.boya(pm, np.array([0.07, 0.1, 0.18]))
    r = np.random.default_rng(5)
    yild = bos()
    for _ in range(40):
        x, y = r.uniform(500, 900), r.uniform(380, 1070)
        cv2.circle(yild, (int(x), int(y)), int(r.integers(1, 4)), 255, -1, cv2.LINE_AA)
    k.boya(np.where(pm > 0, yild, 0).astype(np.uint8), np.array([0.9, 0.92, 1.0]), 0.5 + 0.3 * np.sin(t * 3))
    k.isik(poly([(490, 1080), (910, 1080), (1000, ZEMIN_Y), (300, ZEMIN_Y)]), SOGUK, 0.25, 40)
    k.lamba(700, 600, SOGUK, 0.9, ampul=False)
    k.silu(kay)
    k.silu(galileo_ayakta(430, ZEMIN_Y + 30, 1.3, bakis=0.6))
    k.boya(yazi('O GÜN SUSTU.', W / 2, 250, 100, ANTON), ALTIN * aralik(t, 0.4, 1.0))
    return kam(k.bitir(), t, d, 1.08, 1.0, 560, 900)

def L10(t, d):
    k = K(t, zemin_cizgi=0)
    k.havuz(W / 2, 900, 520, 420, ALTIN, 0.25)
    for i, (s, y) in enumerate([('SEN OLSAN', 780), ('SUSAR', 930), ('MIYDIN?', 1080)]):
        g = aralik(t, 0.1 + i * 0.18, 0.4 + i * 0.18)
        k.boya(yazi(s, W / 2, y + 40 * (1 - g), 150, ANTON), ALTIN if i != 1 else KREM, g)
    k.kagit(yazi('Yorumlara yaz', W / 2, 1260, 60, CARDOI), isik=0.8 * aralik(t, 1.0, 1.5))
    return kam(k.bitir(), t, d, 1.0, 1.05)

def KART(t, d):
    """Sessiz seri kartı (altyazı yok)."""
    k = K(t, zemin_cizgi=0, zemin=np.array([0.02, 0.025, 0.04], np.float32))
    k.havuz(W / 2, 860, 500, 300, ALTIN, 0.2)
    g = aralik(t, 0.0, 0.35)
    k.boya(yazi('YANLIŞ', W / 2, 720, 150, ANTON), ALTIN, g)
    k.boya(yazi('BİLİNENLER', W / 2, 870, 150, ANTON), ALTIN, g)
    k.kagit(yazi('Sıradaki yanlışı kaçırma', W / 2, 1010, 54, CARDOI), isik=0.85 * g)
    b = aralik(t, 0.4, 0.8)
    pul = 1 + 0.04 * np.sin(t * 6)
    btn = dik(W / 2 - 230 * pul, 1110, W / 2 + 230 * pul, 1230)
    k.boya(btn, ALTIN, b)
    k.boya(yazi('ABONE OL', W / 2, 1170, 74, ANTON), np.array([0.05, 0.06, 0.1]), b)
    return k.bitir()

SAHNE = {s[0]: globals()[s[0]] for s in SATIRLAR}

# ---------------------------------------------------------------- üst katman: çubuk, rozet, altyazı
_F = {}
def font(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]

def ust_katman(img, T, toplam, kelimeler, kart=False):
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    # ilerleme çubuğu
    dr.rectangle([0, 0, W, 12], fill=(20, 24, 38))
    dr.rectangle([0, 0, int(W * min(T / toplam, 1)), 12], fill=(222, 178, 92))
    if not kart:
        dr.text((60, 82), 'BALDIRAN', font=font(ANTON, 50), fill=(239, 230, 212), anchor='ls')
        dr.text((60, 140), 'YANLIŞ BİLİNENLER  #6', font=font(FIRAB, 34), fill=(222, 178, 92), anchor='ls')
        # altyazı: o anki kelime öbeği
        grup = [g for g in kelimeler if g['bas'] <= T < g['son'] + 0.15]
        if grup:
            g = grup[-1]
            txt = g['metin']
            f = font(FIRAB, 66)
            y = 1470
            for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, 3), (-3, 3), (3, -3)]:
                dr.text((W / 2 + dx, y + dy), txt, font=f, fill=(5, 6, 10), anchor='mm')
            # etkin kelime altın
            dr.text((W / 2, y), txt, font=f, fill=(250, 246, 236), anchor='mm')
            if g.get('etkin') is not None:
                kel = txt.split(' ')
                i = None
                for j, (ws, we) in enumerate(g['etkin']):
                    if ws <= T: i = j
                if i is not None:
                    once = ' '.join(kel[:i]) + (' ' if i else '')
                    tam = dr.textlength(txt, font=f)
                    x0 = W / 2 - tam / 2 + dr.textlength(once, font=f)
                    dr.text((x0, y), kel[i], font=f, fill=(222, 178, 92), anchor='lm')
    return np.array(im)

def obekler(zaman):
    """Kelime zamanlarını 2-4 kelimelik altyazı öbeklerine böler."""
    out = []
    for s in zaman['satirlar']:
        kel = [k for k in zaman.get('kelimeler', []) if s['bas'] - 0.05 <= k['bas'] < s['son']]
        if not kel:   # tahmini: metni eşit böl
            txt = dict((a, b) for a, b, _ in SATIRLAR)[s['id']].split()
            if not txt: continue
            n = len(txt); dur = s['son'] - s['bas']
            kel = [{'w': w, 'bas': s['bas'] + dur * i / n, 'son': s['bas'] + dur * (i + 1) / n} for i, w in enumerate(txt)]
        i = 0
        while i < len(kel):
            j = min(i + 3, len(kel))
            # cümle sonunda böl
            for q in range(i, j):
                if kel[q]['w'].rstrip('"”').endswith(('.', '?', ',', ':')): j = q + 1; break
            g = kel[i:j]
            out.append({'metin': ' '.join(x['w'] for x in g), 'bas': g[0]['bas'], 'son': g[-1]['son'],
                        'etkin': [(x['bas'], x['son']) for x in g]})
            i = j
    return out

def tahmini_zaman():
    t, sat = 0.0, []
    for sid, _, dur in SATIRLAR:
        sat.append({'id': sid, 'bas': t, 'son': t + dur}); t += dur
    return {'satirlar': sat, 'kelimeler': [], 'toplam': t}

# ---------------------------------------------------------------- çizim
def _kare(a):
    sid, tl, d, T, toplam, kel, yol = a
    img = SAHNE[sid](tl, d)
    img = ust_katman(img, T, toplam, kel, kart=(sid == 'KART'))
    cv2.imwrite(yol, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    return yol

def isler(zaman):
    kel = obekler(zaman)
    toplam = zaman['toplam']
    sat = zaman['satirlar']
    out = []
    n = int(round(toplam * FPS))
    for f in range(n):
        T = f / FPS
        s = [x for x in sat if x['bas'] <= T] or sat[:1]
        s = s[-1]
        # sahne bir sonraki satıra kadar sürer
        idx = sat.index(s)
        son = sat[idx + 1]['bas'] if idx + 1 < len(sat) else toplam
        out.append((s['id'], T - s['bas'], son - s['bas'], T, toplam, kel))
    return out

def video(zaman, out, ses=None, cpu=4):
    from multiprocessing import Pool
    d = tempfile.mkdtemp(prefix='gal_')
    jobs = [a + (f'{d}/{i:05d}.png',) for i, a in enumerate(isler(zaman))]
    with Pool(cpu) as p: list(p.imap_unordered(_kare, jobs, chunksize=4))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{d}/%05d.png']
    if ses: cmd += ['-i', ses, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-r', str(FPS), out]
    subprocess.run(cmd, check=True)
    subprocess.run(['rm', '-rf', d])

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'kontak':
        rows = []
        for sid, _, dur in SATIRLAR:
            ims = [cv2.resize(SAHNE[sid](dur * f, dur), (270, 480)) for f in (0.08, 0.5, 0.92)]
            row = np.hstack(ims)
            cv2.putText(row, sid, (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (222, 178, 92), 2)
            rows.append(row)
        half = (len(rows) + 1) // 2
        while len(rows) < half * 2: rows.append(np.zeros_like(rows[0]))
        grid = np.hstack([np.vstack(rows[:half]), np.vstack(rows[half:])])
        cv2.imwrite(a[1], cv2.cvtColor(grid, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 82])
    elif a[0] == 'kare':
        sid, tl = a[1], float(a[2])
        d = dict((x, z) for x, _, z in SATIRLAR)[sid]
        z = tahmini_zaman()
        T = [s for s in z['satirlar'] if s['id'] == sid][0]['bas'] + tl
        img = ust_katman(SAHNE[sid](tl, d), T, z['toplam'], obekler(z), kart=(sid == 'KART'))
        cv2.imwrite(a[3], cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    elif a[0] == 'video':
        z = json.load(open(a[2])) if len(a) > 2 else tahmini_zaman()
        video(z, a[1], ses=(a[3] if len(a) > 3 else None))
