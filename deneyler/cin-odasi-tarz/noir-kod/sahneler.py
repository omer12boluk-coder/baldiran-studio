# Çin Odası videosunun animasyonlu sahneleri, noir silüet tarzında.
# Her sahne: fonksiyon(t, sure) -> uint8 RGB kare. sure = sesin süresi; zamanlamalar orana göre ölçeklenir.
# Kullanım: python3 ciz.py C22 out.mp4 [sure]   |   python3 ciz.py C22 kare.png 4.0 --kare
import sys, os
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ortak', 'noir'))
from noir import *
from figur import *

AD_X, AD_Y = 365, 760          # oturan adamın kalçası
KITAP = (860, 638)
KAPI = (1478, 256, 1762, 752)
LAMBA = (860, 322)

def oda(t, kagit_x=None, bakis=0.0, sayfa=0.0, el=None, masada=None, cevap_yaz=0.0, adam=True, omuz=0.0,
        kapi_acik=0.0, isik=1.0, k=None):
    """Standart oda. kagit_x: kapı altından gelen kâğıdın x'i (None: yok). masada: masadaki kâğıdın durumu
    (None | 'soru' | 'cevap'). cevap_yaz 0..1: cevap işareti beliriyor."""
    k = k or Kare(t)
    lm, koni = lamba(*LAMBA)
    k.isik(koni(700), guc=0.55 * isik)
    d = kapi(*KAPI, acik=kapi_acik)
    k.isik(birlestir(d['aralik'], d['aralik']), SOGUK, guc=1.2, yumusak=8, dusus=False)
    k.isik(d['yayilma'], SOGUK, guc=0.6, yumusak=14, dusus=False)
    k.havuz(860, 700, 420, 70, guc=0.35 * isik)
    k.lamba(LAMBA[0], LAMBA[1] + 4, guc=isik)
    # raf ve kitaplar
    raf = dik(90, 300, 520, 322)
    x = 110
    for wd, hh in ((34, 120), (28, 104), (40, 128), (30, 96), (36, 116), (26, 90), (42, 124), (32, 110)):
        dik(x, 300 - hh, x + wd, 300, raf); x += wd + 6
    k.silu(raf)
    k.silu(lm)
    k.silu(d['kasa']); k.silu(d['kanat'])
    if kagit_x is not None:
        km, kt = kagit(kagit_x + 115, 826, aci=3)
        k.kagit(km, SOGUK * 0.9 + 0.08); k.boya(kt, MUREKKEP)
    if adam:
        am, ch = adam_oturan(AD_X, AD_Y, bakis=bakis, el=el or (880, 610), omuz=omuz)
        k.silu(ch)
    k.silu(masa(520, 1270, 640))
    # masadaki kâğıt yığını
    st = bos()
    for i in range(6): dik(1080 + (i % 2) * 6, 600 - i * 7, 1220 + (i % 2) * 6, 606 - i * 7, st)
    k.kagit(st, isik=0.9)
    kb, sat = kitap_acik(*KITAP, sayfa=sayfa)
    k.kagit(kb); k.boya(sat, MUREKKEP, 0.8)
    if masada:
        km, kt = kagit(1110, 626, w=150, h=44, aci=-4, yazi_txt='你懂吗？' if masada == 'soru' else '', boy=28)
        k.kagit(km)
        if masada == 'soru': k.boya(kt, MUREKKEP)
        else:
            ct = yazi('懂', 1110, 626, 30, 'cjk')
            k.boya(ct, MUREKKEP, cevap_yaz)
    if adam: k.silu(am)
    return k

# ---------------------------------------------------------------- sahneler
def C06(t, sure=3.0):
    """Başlık kartı: kapalı kapı, altından ışık, ÇİN ODASI yazısı."""
    u = t / sure
    k = Kare(t, zemin_cizgi=820)
    d = kapi(810, 250, 1110, 810)
    k.isik(d['aralik'], SOGUK, 1.4, 8, False); k.isik(d['yayilma'], SOGUK, 0.8, 16, False)
    k.lamba(960, 830, SOGUK, 0.6, ampul=False)
    k.silu(d['kasa']); k.silu(d['kanat']); k.silu(d['tokmak'])
    ttl = yazi('ÇİN ODASI', 960, 140, 110, 'anton')
    k.parla(ttl, ALTIN, 0.5 * aralik(u, 0.15, 0.45), 10)
    img = k.bitir()
    return kamera(img, 1.0 + 0.04 * u, 960, 520)

def _hakem(t, perde_titreme=0.0, perde_acik=0.0, arka='insan', soru=0.0, sure=9.0):
    k = Kare(t)
    # iki kabin, arkadan ışık
    kab = [(1000, 200, 1340, 760), (1460, 200, 1800, 760)]
    for i, (x0, y0, x1, y1) in enumerate(kab):
        k.isik(dik(x0, y0, x1, y1), ALTIN, 0.55 * (1 - 0.8 * perde_acik * (arka == ('bos', 'bos'))), 30, False)
    lm, koni = lamba(470, 330)
    k.isik(koni(720, 330), guc=0.45)
    k.lamba(470, 334, guc=0.8)
    k.silu(lm)
    # perdelerin arkası
    for i, (x0, y0, x1, y1) in enumerate(kab):
        kind = arka[i] if isinstance(arka, (list, tuple)) else ('insan' if i == 0 else 'makine')
        if kind == 'insan':
            k.silu(adam_ayakta((x0 + x1) / 2, y1, 0.85, topuz=False))
        elif kind == 'makine':
            m = dik(x0 + 90, y0 + 170, x1 - 90, y1)
            for j in range(4): elips(x0 + 130 + j * 26, y0 + 210, 7, 7, m=m)
            cizgi([((x0 + x1) / 2, y0 + 170), ((x0 + x1) / 2 + 30, y0 + 90)], 6, m)
            k.silu(m)
            if perde_acik > 0:
                led = bos()
                for j in range(4): elips(x0 + 130 + j * 26, y0 + 210, 6, 6, m=led)
                k.parla(led, ALTIN, 0.6 * perde_acik)
        elif kind == 'telefon':
            m, sc = ekran((x0 + x1) / 2 - 70, y0 + 200, (x0 + x1) / 2 + 70, y0 + 450, 14)
            k.silu(m); k.parla(sc, SOGUK, 0.3)
        elif kind == 'oda':
            m = dik(x0 + 60, y0 + 140, x1 - 60, y1 - 40)
            k.silu(m)
            mini = adam_oturan((x0 + x1) / 2 - 40, y1 - 120, 0.35, el=((x0 + x1) / 2 + 40, y1 - 190))[0]
            k.isik(poly([((x0 + x1) / 2, y0 + 150), ((x0 + x1) / 2 + 90, y1 - 60), ((x0 + x1) / 2 - 90, y1 - 60)]), ALTIN, 0.4, 10, False)
            k.silu(mini)
    # perdeler (ışıklı kumaş, arkadaki silüet hafif görünür)
    for i, (x0, y0, x1, y1) in enumerate(kab):
        pm, kv = perde(x0, y0, x1, y1, perde_titreme, perde_acik, t + i)
        a = f32(pm)
        k.img = k.img * (1 - 0.58 * a[..., None]) + (ALTIN * 0.42) * (0.58 * a[..., None])
        k.boya(kv, ALTIN * 0.22, 0.6 * (1 - perde_acik))
        k.silu(dik(x0 - 20, y0 - 30, x1 + 20, y0))            # korniş
        harf = yazi('AB'[i], (x0 + x1) / 2, y0 - 70, 60, 'anton')
        k.parla(harf, ALTIN, 0.3)
    # hakem
    am, ch = adam_oturan(330, 760, 1.0, bakis=0.3, el=(700, 618))
    k.silu(ch)
    k.silu(masa(520, 860, 640, bacak=290))
    ek, es = ekran(600, 470, 800, 600, 12)
    k.silu(ek); k.parla(es, SOGUK, 0.25 + 0.05 * np.sin(t * 9))
    k.silu(am)
    if soru > 0:
        q = yazi('?', 420, 250 - 10 * np.sin(t * 3), 150, 'anton')
        k.parla(q, ALTIN, 0.5 * soru, 10)
    return k.bitir()

def C09(t, sure=9.0):
    img = _hakem(t, sure=sure)
    return kamera(img, 1.06 - 0.06 * t / sure, 900, 520)
def C10(t, sure=6.0):
    u = t / sure
    return _hakem(t, perde_titreme=1.0, soru=aralik(u, 0.15, 0.4), sure=sure)
def C15(t, sure=10.0):
    return kamera(_hakem(t, arka='telefon', sure=sure), 1.0 + 0.05 * t / sure, 1400, 500)
def C17(t, sure=5.0):
    u = t / sure
    return _hakem(t, perde_acik=aralik(u, 0.1, 0.6), arka=('bos', 'bos'), sure=sure)
def C30(t, sure=8.0):
    u = t / sure
    return kamera(_hakem(t, perde_acik=aralik(u, 0.2, 0.6), arka=('oda', 'oda'), sure=sure), 1.0 + 0.08 * u, 1400, 480)

def C13(t, sure=12.0):
    """Terminal başında kadın; kapıda duran adam dışarı çıkar, kapı kapanır."""
    u = t / sure
    k = Kare(t)
    kp = (1380, 230, 1640, 760)
    ac = 1 - aralik(u, 0.55, 0.9)                     # kapı açık başlar, kapanır
    d = kapi(*kp, acik=0.9 * ac)
    k.isik(d['bosluk'], ALTIN, 0.9 * ac + 0.02, 6, False)
    k.isik(poly([(kp[0], kp[3]), (kp[2], kp[3]), (kp[2] - 200, 1080), (kp[0] - 520, 1080)]), ALTIN, 0.45 * ac, 20, False)
    k.isik(d['aralik'], ALTIN, 1.0, 6, False)
    k.lamba(1510, 480, ALTIN, 1.0 * ac + 0.2, ampul=False)
    k.silu(d['kasa'])
    # kapıdaki adam: önce durur, sonra dışarı çıkar
    cik = aralik(u, 0.38, 0.6)
    if cik < 1:
        k.silu(adam_ayakta(1480 + 160 * cik, 760, 0.9, adim=t * 6 * (cik > 0), kol='yan'))
    k.silu(d['kanat'])
    # terminal + kadın
    ek, es = ekran(640, 430, 900, 610, 16)
    k.isik(poly([(640, 430), (900, 430), (980, 760), (420, 760)]), SOGUK, 0.25, 30, False)
    k.lamba(770, 520, SOGUK, 0.8, ampul=False)
    k.silu(masa(520, 1000, 640, bacak=290))
    k.silu(ek)
    sat = bos()
    n = int(5 * aralik(u, 0.0, 0.7))
    for j in range(n + 1):
        cv2.line(sat, (665, 455 + j * 26), (665 + 140 + (j * 53) % 90, 455 + j * 26), 255, 6)
    k.parla(es, SOGUK * 0.35, 0.2)
    k.parla(sat, np.array([0.55, 0.95, 0.7]), 0.4, 3)
    am, ch = adam_oturan(380, 760, 1.0, bakis=0.2 + 0.3 * aralik(u, 0.3, 0.5), el=(640, 600), topuz=True)
    k.silu(ch); k.silu(am)
    return k.bitir()

def C18(t, sure=3.0):
    u = t / sure
    return kamera(_kapi_karti(t), 1.0 + 0.5 * ease(u), 960, 760)
def _kapi_karti(t):
    k = Kare(t, zemin_cizgi=820)
    d = kapi(810, 250, 1110, 810)
    k.isik(d['aralik'], SOGUK, 1.4, 8, False); k.isik(d['yayilma'], SOGUK, 0.8, 16, False)
    k.lamba(960, 830, SOGUK, 0.6, ampul=False)
    k.silu(d['kasa']); k.silu(d['kanat']); k.silu(d['tokmak'])
    return k.bitir()

def C22(t, sure=9.0):
    """Ana döngü: kâğıt gelir, kitapla eşleştirilir, cevap kapının altından geri gider. Üç hareketli plan."""
    u = t / sure
    if u < 0.28:                                  # plan 1: kapının dibi, kâğıt içeri kayar
        v = u / 0.28
        img = oda(t, kagit_x=1560 - 260 * ease(v / 0.8)).bitir()
        return kamera(img, 1.9 - 0.15 * v, 1500, 760)
    if u < 0.72:                                  # plan 2: masada eşleştirme
        v = (u - 0.28) / 0.44
        fx = 760 + 160 * ((v * 3.2) % 1) if v < 0.55 else 1080 + 40 * np.sin(v * 30)
        el = (fx, 606) if v < 0.55 else (fx, 610)
        img = oda(t, bakis=0.0, sayfa=aralik(v, 0.42, 0.55), el=el, masada='cevap' if v > 0.55 else 'soru',
                  cevap_yaz=aralik(v, 0.6, 0.85)).bitir()
        return kamera(img, 1.25 + 0.1 * v, 860 + 60 * v, 560)
    v = (u - 0.72) / 0.28                          # plan 3: cevap kapının altından dışarı
    img = oda(t, kagit_x=1300 + 300 * ease(v / 0.85)).bitir()
    return kamera(img, 1.75 + 0.15 * v, 1520, 770)

def C23(t, sure=7.0):
    """Kapının dışı: silüet kâğıdı okur, başını sallar."""
    u = t / sure
    k = Kare(t, zemin_cizgi=800)
    lm, koni = lamba(1300, 300, gen=90)
    k.isik(koni(800, 360), guc=0.5)
    k.lamba(1300, 304, guc=1.0)
    k.silu(lm)
    d = kapi(420, 230, 700, 800)
    k.isik(d['aralik'], ALTIN, 1.0, 6, False)
    k.silu(d['kasa']); k.silu(d['kanat']); k.silu(d['tokmak'])
    salla = max(0.0, np.sin((u - 0.45) * 14)) * (0.45 < u < 0.8)
    k.silu(adam_ayakta(1080, 800, 0.95, kol='one', bas_salla=0.5 * salla + 0.3, egilme=0.15))
    km, kt = kagit(1080 + 182 * 0.95 + 70, 800 - 424 * 0.95 - 10, w=140, h=90, aci=-12, yazi_txt='懂', boy=40)
    k.kagit(km); k.boya(kt, MUREKKEP)
    if u > 0.55:
        ok = yazi('✓', 1460, 250, 90, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        k.parla(ok, ALTIN, 0.4 * aralik(u, 0.55, 0.7))
    return kamera(k.bitir(), 1.0 + 0.06 * u, 1100, 500)

def C24(t, sure=3.0):
    u = t / sure
    k = oda(t)
    c = cember_ciz(470, 560, 250, 300, aralik(u, 0.1, 0.75), th=8)
    k.parla(c, ALTIN, 0.7, 6)
    return kamera(k.bitir(), 1.35, 560, 560)

def C27(t, sure=7.0):
    u = t / sure
    om = max(0.0, np.sin(np.clip((u - 0.25) / 0.4, 0, 1) * np.pi))
    k = oda(t, omuz=om, el=(560, 520) if om > 0.05 else None)
    g = yazi('汉堡', 1180, 300, 150, 'cjk')
    k.parla(g, ALTIN, 0.35 * aralik(u, 0.05, 0.25), 8)
    box = bos()
    cv2.rectangle(box, (1080, 410), (1280, 540), 255, 6, cv2.LINE_AA)
    k.parla(box, ALTIN, 0.3 * aralik(u, 0.3, 0.5), 5)
    k.parla(yazi('?', 1180, 475, 90, 'anton'), ALTIN, 0.3 * aralik(u, 0.4, 0.6), 5)
    return kamera(k.bitir(), 1.15, 760, 500)

def C33(t, sure=10.0):
    """Kapının altından içeri yağan onlarca kâğıt."""
    u = t / sure
    k = oda(t)
    rng = np.random.default_rng(4)
    n = 60
    for i in range(n):
        st = rng.uniform(0, 0.8)
        v = (u - st) / 0.35
        if v <= 0: continue
        v = min(v, 1.0)
        dist = rng.uniform(150, 900) * ease(v)
        ang = rng.uniform(-0.25, 0.35)
        x = 1600 - dist * np.cos(ang); y = 830 + dist * np.sin(ang) * 0.35 + rng.uniform(-10, 60)
        km, kt = kagit(x, y, w=150, h=46, aci=rng.uniform(-25, 25), yazi_txt=rng.choice(['你懂吗？', '为什么？', '是谁？', '好吗？']), boy=26)
        k.kagit(km, SOGUK * 0.8 + 0.1); k.boya(kt, MUREKKEP, 0.9)
    return kamera(k.bitir(), 1.1 - 0.1 * u, 1100, 640)

def C34(t, sure=9.0):
    """Kamera geri çekilir: oda tek bir altın çerçevenin içinde."""
    u = t / sure
    k = oda(t, masada='soru')
    img = k.bitir()
    sc = 1.3 - 0.62 * ease(u / 0.7)
    sm = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    can = Kare(t, zemin_cizgi=0, sis=False)
    can.img[:] = ZEMIN * 0.6
    base = can.bitir(gren=0.02)
    h, w = sm.shape[:2]
    if sc >= 1:
        y0, x0 = (h - H) // 2, (w - W) // 2
        return sm[y0:y0 + H, x0:x0 + W]
    y0, x0 = (H - h) // 2, (W - w) // 2
    base[y0:y0 + h, x0:x0 + w] = sm
    fr = bos(); cv2.rectangle(fr, (x0 - 10, y0 - 10), (x0 + w + 10, y0 + h + 10), 255, 10, cv2.LINE_AA)
    a = f32(fr) * aralik(u, 0.6, 0.85)
    out = base.astype(np.float32) / 255
    out = out * (1 - a[..., None]) + ALTIN * a[..., None]
    out += ALTIN * cv2.GaussianBlur(a, (0, 0), 12)[..., None] * 0.6
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def C28(t, sure=8.0):
    """Adamın yerine işlemci geçer; kâğıtlar bu kez kablolardan akar."""
    u = t / sure
    g = aralik(u, 0.15, 0.4)
    k = oda(t, adam=g < 0.5)
    if g >= 0.5:
        ch = islemci(420, 560, 110 * aralik(u, 0.2, 0.45) + 1)
        k.silu(ch)
        kab = bos()
        cizgi([(530, 560), (700, 600), (760, 620)], 8, kab)
        cizgi([(530, 600), (900, 760), (1400, 800), (1520, 770)], 8, kab)
        k.silu(kab)
        # kablodan akan küçük kâğıtlar
        for i in range(6):
            v = (u * 2.2 + i / 6) % 1
            pts = np.array([(1520, 770), (1400, 800), (900, 760), (530, 600)], np.float32)
            seg = v * 3; j = min(int(seg), 2); f = seg - j
            x, y = pts[j] * (1 - f) + pts[j + 1] * f
            km, _ = kagit(x, y - 14, w=46, h=16, aci=8, yazi_txt='')
            k.kagit(km, SOGUK * 0.8 + 0.1)
        led = bos()
        for i in range(3): elips(390 + i * 30, 560, 8, 8, m=led)
        k.parla(led, ALTIN, 0.6 + 0.3 * np.sin(t * 8))
    img = k.bitir()
    return kamera(img, 1.15, 820, 600)

def C38(t, sure=10.0):
    """Odadaki kitabın yerine kameralı, kollu basit bir robot."""
    u = t / sure
    k = oda(t, adam=False)
    x = 860; y = 640
    r = dik(x - 70, y - 150, x + 70, y)                         # gövde
    dik(x - 50, y - 240, x + 50, y - 160, r)                    # kafa
    cizgi([(x, y - 240), (x, y - 280)], 6, r)
    a = 0.4 * np.sin(t * 2)
    cizgi([(x + 70, y - 120), (x + 160, y - 170 + 30 * a), (x + 240, y - 130 + 40 * a)], 18, r)
    cizgi([(x - 70, y - 120), (x - 170, y - 90), (x - 230, y - 20)], 18, r)
    k.silu(r)
    lens = elips(x + 20, y - 200, 22, 22)
    k.parla(lens, SOGUK, 0.6 + 0.2 * np.sin(t * 6), 8)
    goz = poly([(x + 40, y - 200), (x + 520, y - 330), (x + 520, y - 60)])
    k.isik(goz, SOGUK, 0.25 * aralik(u, 0.2, 0.5), 20, False)
    return kamera(k.bitir(), 1.2 - 0.08 * u, 900, 520)

def C40(t, sure=9.0):
    """Kapının altından bu kez piksel ve sayı şeritleri akar."""
    u = t / sure
    k = oda(t)
    rng = np.random.default_rng(9)
    px = bos(); nums = bos()
    for i in range(140):
        st = rng.uniform(0, 0.85)
        v = (u - st) / 0.3
        if v <= 0: continue
        v = min(v, 1)
        x = 1600 - rng.uniform(200, 1000) * ease(v); y = 790 + rng.uniform(0, 120)
        sz = int(rng.uniform(8, 20))
        dik(x, y, x + sz, y + sz, px)
    for j in range(4):
        x = 1600 - ((u * 900 + j * 260) % 1100)
        nums = yazi(''.join(str(int(c)) for c in rng.integers(0, 2, 14)), x, 820 + j * 30, 26, 'mono', m=nums)
    k.parla(px, SOGUK, 0.25, 4)
    k.parla(nums, ALTIN, 0.25, 3)
    return kamera(k.bitir(), 1.25, 1150, 700)

def C42(t, sure=13.0):
    """Odayı dolduran borular ve vanalar; adam vanaları açıp kapar."""
    u = t / sure
    k = oda(t, el=(620 + 60 * np.sin(t * 3), 470))
    b = bos(); v = bos()
    for i in range(7):
        y = 120 + i * 80
        cizgi([(0, y), (300 + i * 40, y), (300 + i * 40, y + 60), (1920, y + 60)], 22, b)
        for j in range(3):
            vx = 520 + j * 420 + (i * 70) % 200
            elips(vx, y + 60, 26, 26, m=v)
    k.img = k.img * (1 - 0.0)
    a = f32(b) * aralik(u, 0.0, 0.25)
    k.silu((a * 255).astype(np.uint8))
    k.silu((f32(v) * aralik(u, 0.0, 0.25) * 255).astype(np.uint8))
    # su akışı: bazı borularda yanıp sönen altın noktalar
    fl = bos()
    for i in range(7):
        y = 180 + i * 80
        for q in range(6):
            x = ((t * 260 + q * 330 + i * 90) % 1920)
            if (i + int(t * 1.5)) % 3: elips(x, y, 6, 6, m=fl)
    k.parla(fl, ALTIN, 0.5 * aralik(u, 0.2, 0.35), 5)
    return kamera(k.bitir(), 1.0 + 0.06 * u, 960, 480)

SAHNE = {'C06': (C06, 3.0), 'C09': (C09, 9.0), 'C10': (C10, 6.0), 'C13': (C13, 12.0), 'C15': (C15, 10.0),
         'C17': (C17, 5.0), 'C18': (C18, 3.0), 'C22': (C22, 9.0), 'C23': (C23, 7.0), 'C24': (C24, 3.0),
         'C27': (C27, 7.0), 'C30': (C30, 8.0), 'C33': (C33, 10.0), 'C34': (C34, 9.0),
         'C28': (C28, 8.0), 'C38': (C38, 10.0), 'C40': (C40, 9.0), 'C42': (C42, 13.0)}
