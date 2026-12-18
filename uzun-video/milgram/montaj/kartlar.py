# Milgram kod kartları: tam kare çizen fonksiyonlar. Her biri (t, dur, ...) alır, 1920x1080 RGB döner.
# Dil: karanlık oda + tek sıcak ışık (noir), kanal renkleri, Anton / Cardo / Fira Sans.
#   python3 kartlar.py deneme   -> out/kart_*.png
import os, sys, math, random
import numpy as np
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
from r2 import W, H, F, ANT, CAR, CARI, FIR, FIRR, NAVY, GOLD, CREAM, RED, INK, ease, eout, cached, stamp_img, paper_tag
from PIL import Image, ImageDraw, ImageFilter

DIM = (120, 112, 98)
VOLTS = list(range(15, 451, 15))                         # 30 düğme
GRUP = [('HAFİF ŞOK', 15, 60), ('ORTA ŞOK', 75, 120), ('GÜÇLÜ ŞOK', 135, 180), ('ÇOK GÜÇLÜ ŞOK', 195, 240),
        ('YOĞUN ŞOK', 255, 300), ('AŞIRI YOĞUN ŞOK', 315, 360), ('TEHLİKE: AĞIR ŞOK', 375, 420), ('XXX', 435, 450)]


def zemin(seed=0, cx=.5, cy=.38, r=.75):
    """Lacivert-siyah fon, üstte tek sıcak ışık havuzu."""
    def yap():
        sw, shh = W // 4, H // 4
        im = Image.new('RGB', (sw, shh), (9, 11, 18)); d = ImageDraw.Draw(im)
        for i in range(40, 0, -1):
            k = i / 40; rr = r * sw * k
            c = tuple(int(9 + (a - 9) * (1 - k) ** 1.6 * .55) for a in (255, 219, 153))
            d.ellipse((cx * sw - rr, cy * shh - rr * .7, cx * sw + rr, cy * shh + rr * .7), fill=c)
        return im.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    return cached(('zemin', seed, cx, cy, r), yap).copy()


def _kamera(im, t, dur, z0=1.0, z1=1.06, fx=.5, fy=.5):
    z = z0 + (z1 - z0) * ease(t / max(dur, .01))
    if abs(z - 1) < 1e-3: return im
    cw, ch = W / z, H / z; x0 = min(max(fx * W - cw / 2, 0), W - cw); y0 = min(max(fy * H - ch / 2, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def _yazi(d, xy, s, f, fill, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


# ---------- 1. şok cihazı ----------
def _panel_taban():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 70, W - 70, 330, 820
    d.rounded_rectangle((x0 + 10, y0 + 16, x1 + 10, y1 + 16), 18, fill=(0, 0, 0, 160))
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(176, 172, 160, 255), outline=(90, 86, 78, 255), width=4)
    _yazi(d, (W / 2, y0 + 50), 'ŞOK ÜRETECİ · TİP ZLB · DYSON ALET ŞİRKETİ', F(FIR, 30), (60, 56, 50))
    sp = (x1 - x0 - 120) / 29
    for i, v in enumerate(VOLTS):
        x = x0 + 60 + i * sp
        _yazi(d, (x, y0 + 130), str(v), F(FIR, 22), (50, 46, 40))
        d.ellipse((x - 13, y0 + 160, x + 13, y0 + 186), fill=(70, 30, 30), outline=(40, 30, 28), width=2)   # lamba
        d.rectangle((x - 9, y0 + 230, x + 9, y0 + 300), fill=(30, 30, 32))                                    # anahtar
        d.ellipse((x - 16, y0 + 286, x + 16, y0 + 318), fill=(20, 20, 22))
    for ad, a, b in GRUP:
        ia, ib = VOLTS.index(a), VOLTS.index(b)
        xa, xb = x0 + 60 + ia * sp - 22, x0 + 60 + ib * sp + 22
        d.line((xa, y0 + 360, xb, y0 + 360), fill=(60, 56, 50), width=3)
        _yazi(d, ((xa + xb) / 2, y0 + 400), ad, F(ANT, 28 if len(ad) < 14 else 24), (110, 20, 20) if 'TEHLİKE' in ad or ad == 'XXX' else (50, 46, 40))
    return im, (x0, sp, y0)


def panel(t, dur, olaylar=(), son_v=None, odak=True, gruplar=()):
    """olaylar: [(t_sn, volt)] o anda o düğmeye basılır; yanmış düğmeler kırmızı kalır."""
    fr = zemin(1, cy=.45, r=.9).convert('RGBA')
    taban, (x0, sp, y0) = cached(('panel',), _panel_taban)
    fr.alpha_composite(taban); d = ImageDraw.Draw(fr)
    cur = None; tbas = None
    for (tt, v) in olaylar:
        if t >= tt: cur = v; tbas = tt
    if son_v and cur is None: cur = son_v; tbas = -9
    for (tg, ad) in gruplar:                       # konuşulan etiketin çevresine altın çerçeve
        if t >= tg:
            a_, b_ = [(g[1], g[2]) for g in GRUP if g[0] == ad][0]
            xa = x0 + 60 + VOLTS.index(a_) * sp - 30; xb = x0 + 60 + VOLTS.index(b_) * sp + 30
            d.rounded_rectangle((xa, y0 + 370, xb, y0 + 430), 10, outline=GOLD + (int(255 * min(1, (t - tg) / .2)),), width=5)
    if cur:
        for i, v in enumerate(VOLTS):
            if v > cur: break
            x = x0 + 60 + i * sp
            yeni = (v == cur and t - tbas < .25)
            d.ellipse((x - 13, y0 + 160, x + 13, y0 + 186), fill=(255, 70, 50) if v == cur else (190, 50, 40))
            if v == cur:
                glow = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
                gd.ellipse((20, 20, 100, 100), fill=(255, 80, 50, 120)); glow = glow.filter(ImageFilter.GaussianBlur(14))
                fr.alpha_composite(glow, (int(x - 60), int(y0 + 173 - 60)))
            yy = y0 + 220 if (v == cur and yeni) else y0 + 236
            d.rectangle((x - 9, yy, x + 9, y0 + 300), fill=(200, 196, 186))          # basılmış anahtar
        # büyük gösterge
        f = F(ANT, 150); s = f'{cur} VOLT'
        col = RED if cur >= 375 else GOLD
        d.text((W / 2 + 4, 170 + 6), s, font=f, fill=(0, 0, 0, 180), anchor='mm'); d.text((W / 2, 170), s, font=f, fill=col, anchor='mm')
    out = fr.convert('RGB')
    if odak and cur:
        i = VOLTS.index(cur); fx = (x0 + 60 + i * sp) / W
        out = _kamera(out, t, dur, 1.0, 1.08, .5 + (fx - .5) * .4, .45)
    else:
        out = _kamera(out, t, dur, 1.0, 1.05)
    return out


# ---------- 2. gazete ilanı ----------
def ilan(t, dur):
    fr = zemin(2, cy=.45).convert('RGBA')
    def kagit():
        w, h = 900, 1000
        im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); sh = Image.new('L', im.size, 0)
        ImageDraw.Draw(sh).rectangle((24, 30, w + 24, h + 30), fill=170); sh = sh.filter(ImageFilter.GaussianBlur(12))
        im.paste(Image.new('RGBA', im.size, (0, 0, 0, 255)), (0, 0), sh)
        d = ImageDraw.Draw(im); d.rectangle((20, 20, w + 20, h + 20), fill=(232, 224, 204, 255))
        rnd = random.Random(4)
        for _ in range(2500):
            x, y = rnd.randrange(20, w + 20), rnd.randrange(20, h + 20); c = rnd.randint(200, 225)
            d.point((x, y), fill=(c, c - 8, c - 25, 255))
        d.rectangle((50, 50, w - 10, h - 10), outline=INK, width=4)
        y = 90
        for s, f, gap in (('İLAN', F(ANT, 54), 80), ('HAFIZA ARAŞTIRMASI İÇİN', F(ANT, 60), 74), ('KATILIMCI ARANIYOR', F(ANT, 60), 110),
                          ('Bir saatlik katılım için', F(CAR, 44), 58), ('4 dolar + 50 sent yol parası', F(CAR, 52), 100),
                          ('İşçiler · berberler · satıcılar', F(CARI, 40), 52), ('memurlar · inşaatçılar · garsonlar', F(CARI, 40), 52),
                          ('20 ile 50 yaş arası erkekler', F(CARI, 40), 110), ('YALE ÜNİVERSİTESİ', F(ANT, 50), 60), ('New Haven · 1961', F(CAR, 40), 90)):
            d.text((w / 2 + 20, y), s, font=f, fill=INK, anchor='mm'); y += gap
        d.text((w / 2 + 20, h - 30), 'temsili: 1961 ilanından çeviri', font=F(FIRR, 22), fill=(110, 100, 86), anchor='mm')
        return im.rotate(-3, resample=Image.BICUBIC, expand=True)
    k = cached(('ilan',), kagit)
    a = eout(t / .6); y = H / 2 - k.height / 2 + (1 - a) * 80
    fr.alpha_composite(k, (int(W / 2 - k.width / 2), int(y)))
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.12, .5, .42)


# ---------- 3. hileli kura ----------
def kura(t, dur, t_ac=0.6, t_ikinci=None):
    fr = zemin(3).convert('RGBA'); d = ImageDraw.Draw(fr)
    def fis(yazi, acik):
        w, h = 560, 300
        im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rectangle((18, 22, w + 18, h + 22), fill=(0, 0, 0, 120))
        dd.rectangle((10, 10, w + 10, h + 10), fill=CREAM + (255,))
        if acik: dd.text((w / 2 + 10, h / 2 + 10), yazi, font=F(ANT, 92), fill=INK, anchor='mm')
        else:
            dd.line((10, h / 2 + 10, w + 10, h / 2 + 10), fill=(180, 170, 150), width=3)
            dd.text((w / 2 + 10, h / 2 + 10), '?', font=F(ANT, 120), fill=(200, 190, 170), anchor='mm')
        return im
    t2 = t_ikinci if t_ikinci is not None else t_ac + 1.4
    for i, (tx, ta) in enumerate((( 'ÖĞRETMEN', t_ac), ('ÖĞRETMEN', t2))):
        im = cached(('fis', tx, t >= ta), lambda: fis(tx, t >= ta))
        x = W / 2 + (-330 if i == 0 else 330) - im.width / 2; y = H / 2 - im.height / 2 + 40
        rot = -4 if i == 0 else 3
        fr.alpha_composite(im.rotate(rot, expand=True, resample=Image.BICUBIC), (int(x), int(y)))
        lab = 'SENİN KÂĞIDIN' if i == 0 else 'ONUN KÂĞIDI'
        d.text((W / 2 + (-330 if i == 0 else 330), H / 2 - 190), lab, font=F(FIR, 34), fill=CREAM, anchor='mm')
    if t >= t2 + .6:
        s = cached(('st', 'HİLELİ'), lambda: stamp_img('HİLELİ', 130))
        a = min(1, (t - t2 - .6) / .15); sc = 1.6 - .6 * a
        s2 = s.resize((int(s.width * sc), int(s.height * sc))).rotate(-8, expand=True)
        fr.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(H / 2 + 250 - s2.height / 2)))
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.05)


# ---------- 4. iki oda şeması ----------
def odalar(t, dur, vurgu=None, ses=False):
    """Kuşbakışı: solda öğretmen + cihaz + deneyci, ortada duvar, sağda bağlı öğrenci."""
    fr = zemin(4, cy=.5, r=1.0).convert('RGBA'); d = ImageDraw.Draw(fr)
    L, R, T, B = 220, W - 220, 230, 900; mx = W / 2 + 160
    d.rectangle((L, T, R, B), outline=CREAM, width=6)
    d.rectangle((mx - 10, T, mx + 10, B), fill=CREAM)                                     # duvar
    d.text(((L + mx) / 2, T - 50), 'ANA ODA', font=F(ANT, 46), fill=CREAM, anchor='mm')
    d.text(((mx + R) / 2, T - 50), 'YAN ODA', font=F(ANT, 46), fill=CREAM, anchor='mm')
    def kisi(x, y, ad, renk, alt=None):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=renk)
        d.text((x, y + 88), ad, font=F(ANT, 40), fill=renk, anchor='mm')
        if alt: d.text((x, y + 132), alt, font=F(FIRR, 28), fill=DIM, anchor='mm')
    ogr = (L + 300, 600); dny = (L + 300, 360); cih = (L + 600, 600); ogn = (mx + 330, 560)
    d.rectangle((cih[0] - 90, cih[1] - 50, cih[0] + 90, cih[1] + 50), fill=(60, 58, 54), outline=GOLD, width=3)
    d.text((cih[0], cih[1] + 90), 'CİHAZ', font=F(ANT, 34), fill=GOLD, anchor='mm')
    renk = lambda k: RED if vurgu == k else (GOLD if k == 'ogretmen' else CREAM)
    kisi(*ogr, 'ÖĞRETMEN', renk('ogretmen'), 'sen')
    kisi(*dny, 'DENEYCİ', renk('deneyci'), 'beyaz önlük')
    kisi(*ogn, 'ÖĞRENCİ', renk('ogrenci'), 'sandalyeye bağlı')
    a = ease(t / 1.2)                                                                       # kablo
    x1 = cih[0] + 90 + (ogn[0] - 50 - cih[0] - 90) * a
    for k in range(int((x1 - cih[0] - 90) / 30)):
        xx = cih[0] + 90 + k * 30; d.line((xx, cih[1] - 20 + (k % 2) * 4, xx + 18, cih[1] - 20 + (k % 2) * 4), fill=GOLD, width=4)
    if ses:
        for i in range(3):
            ph = (t * 1.3 + i / 3) % 1
            r = 40 + ph * 160; al = int(255 * (1 - ph))
            d.arc((mx - r, ogn[1] - r, mx + r, ogn[1] + r), 110, 250, fill=(255, 90, 70, al), width=5)
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.04)


# ---------- 5. dört cümle ----------
CUMLELER = ['Lütfen devam edin.', 'Deney, devam etmenizi gerektiriyor.', 'Devam etmeniz kesinlikle şart.', 'Başka seçeneğiniz yok, devam etmelisiniz.']
def cumleler(t, dur, zamanlar=(0.3, 1.6, 2.9, 4.2), kirmizi=None, sonuc=None):
    """kirmizi: 4. cümle kırmızı ve vurgulu (t'den sonra). sonuc: (t, metin) 4. satırın yanına damga."""
    fr = zemin(5, cx=.35).convert('RGBA'); d = ImageDraw.Draw(fr)
    y = 230
    for i, (c, tz) in enumerate(zip(CUMLELER, zamanlar)):
        if t < tz: break
        a = eout((t - tz) / .35)
        kr = kirmizi is not None and i == 3 and t >= kirmizi
        col = (255, 110, 90) if kr else CREAM
        x = 200 + (1 - a) * 60
        d.rectangle((x, y - 6, x + 88, y + 82), fill=RED if kr else GOLD)
        d.text((x + 44, y + 38), str(i + 1), font=F(ANT, 64), fill=NAVY, anchor='mm')
        d.text((x + 130, y + 38), '“' + c + '”', font=F(CARI, 62 if i < 3 else 66), fill=col + (int(255 * a),), anchor='lm')
        y += 150
    if sonuc and t >= sonuc[0]:
        s = cached(('st', sonuc[1]), lambda: stamp_img(sonuc[1], 84))
        a = min(1, (t - sonuc[0]) / .15); sc = 1.5 - .5 * a; s2 = s.resize((int(s.width * sc), int(s.height * sc))).rotate(-6, expand=True)
        fr.alpha_composite(s2, (int(W - 120 - s2.width), int(840 - s2.height / 2)))
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.04, .4, .5)


# ---------- 6. oranlar ----------
def oran(t, dur, ust, alt, dolu=0, toplam=40, t_dolu=0.8, buyuk=None, t_buyuk=None):
    """Üstte etiket + büyük oran; altta 'toplam' kişilik silüet ızgarası, 'dolu' tanesi kırmızıya döner."""
    fr = zemin(6).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.text((W / 2, 150), ust, font=F(FIR, 44), fill=GOLD, anchor='mm')
    yazi = buyuk if (buyuk and t_buyuk is not None and t >= t_buyuk) else alt
    f = F(ANT, 200); d.text((W / 2 + 6, 340 + 8), yazi, font=f, fill=(0, 0, 0, 170), anchor='mm')
    d.text((W / 2, 340), yazi, font=f, fill=RED if yazi == buyuk else CREAM, anchor='mm')
    if toplam:
        cols = 20 if toplam > 20 else toplam; rows = math.ceil(toplam / cols); sx = 74; sy = 120
        x0 = W / 2 - (cols - 1) * sx / 2; y0 = 620
        n = int(dolu * ease((t - t_dolu) / 2.2)) if t > t_dolu else 0
        for i in range(toplam):
            x = x0 + (i % cols) * sx; y = y0 + (i // cols) * sy
            c = RED if i < n else (90, 86, 80)
            d.ellipse((x - 14, y - 40, x + 14, y - 12), fill=c); d.rounded_rectangle((x - 22, y - 8, x + 22, y + 44), 12, fill=c)
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.05)


# ---------- 7. varyasyon çubukları ----------
CUBUK = [('Yale, ana deney', 65), ('Deneyci telefonda', 20), ('Salaş ofis, Bridgeport', 48), ('İki akran isyan ediyor', 10)]
def cubuklar(t, dur, zamanlar=(0.2, 1.5, 3.0, 4.5), etiket='SONUNA KADAR GİDENLER (YÜZDE)'):
    fr = zemin(7, cx=.4).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.text((200, 150), etiket, font=F(FIR, 40), fill=GOLD, anchor='lm')
    y = 290
    for (ad, v), tz in zip(CUBUK, zamanlar):
        if t < tz: break
        a = eout((t - tz) / .8)
        d.text((200, y), ad, font=F(CAR, 52), fill=CREAM, anchor='lm')
        bx = 820; bw = (W - 300 - bx) * v / 70 * a
        d.rectangle((bx, y - 34, bx + bw, y + 34), fill=RED if v == 65 else GOLD)
        s = ('~' if v in (20, 48) else '') + str(int(round(v * a)))
        d.text((bx + bw + 24, y), s, font=F(ANT, 64), fill=CREAM, anchor='lm')
        y += 170
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.04, .45, .5)


# ---------- 8. kitap kapağı (tipografik, gerçek kapak değil) ----------
def kitap(t, dur, baslik, yazar, yil, alt=None):
    fr = zemin(8).convert('RGBA')
    def kap():
        w, h = 620, 900
        im = Image.new('RGBA', (w + 50, h + 50), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rectangle((28, 34, w + 28, h + 34), fill=(0, 0, 0, 140))
        dd.rectangle((10, 10, w + 10, h + 10), fill=(30, 34, 52, 255)); dd.rectangle((10, 10, 40, h + 10), fill=(20, 22, 36, 255))
        dd.rectangle((70, 80, w - 20, 84), fill=GOLD + (255,))
        y = 150
        for ln in baslik.split('\n'):
            dd.text((w / 2 + 25, y), ln, font=F(ANT, 72), fill=CREAM, anchor='mm'); y += 90
        if alt:
            y += 10
            for ln in alt.split('\n'):
                dd.text((w / 2 + 25, y), ln, font=F(CARI, 38), fill=GOLD, anchor='mm'); y += 50
        dd.rectangle((70, h - 170, w - 20, h - 166), fill=GOLD + (255,))
        dd.text((w / 2 + 25, h - 110), yazar, font=F(FIR, 44), fill=CREAM, anchor='mm')
        dd.text((w / 2 + 25, h - 55), str(yil), font=F(FIRR, 34), fill=DIM, anchor='mm')
        return im
    k = cached(('kitap', baslik, yazar), kap)
    a = eout(t / .5); k2 = k.rotate(-2 * a, expand=True, resample=Image.BICUBIC)
    fr.alpha_composite(k2, (int(W / 2 - k2.width / 2), int(H / 2 - k2.height / 2 + (1 - a) * 60)))
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.06)


# ---------- 9. makaralı bant ----------
def bant(t, dur, ust='SASSEN BANTLARI', alt='Arjantin · 1957'):
    fr = zemin(9).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((420, 260, 1500, 820), 30, fill=(40, 40, 44), outline=(90, 86, 80), width=4)
    for cx in (720, 1200):
        r = 190; d.ellipse((cx - r, 520 - r, cx + r, 520 + r), fill=(22, 22, 24), outline=(120, 116, 108), width=6)
        for k in range(3):
            ang = t * 2.2 + k * 2 * math.pi / 3
            d.line((cx, 520, cx + 150 * math.cos(ang), 520 + 150 * math.sin(ang)), fill=(120, 116, 108), width=16)
        d.ellipse((cx - 28, 492, cx + 28, 548), fill=(160, 150, 130))
    d.line((720, 710, 1200, 710), fill=(70, 50, 30), width=10)
    d.text((W / 2, 170), ust, font=F(ANT, 84), fill=GOLD, anchor='mm')
    d.text((W / 2, 900), alt, font=F(CARI, 54), fill=CREAM, anchor='mm')
    return _kamera(fr.convert('RGB'), t, dur, 1.0, 1.05)


# ---------- 10. Atina → Salamis haritası (stilize) ----------
def harita(t, dur, t_rota=0.8):
    fr = Image.new('RGB', (W, H), (16, 24, 40)); d = ImageDraw.Draw(fr)
    kara = (58, 52, 42)
    d.polygon([(700, 0), (W, 0), (W, H), (1180, H), (1120, 880), (1040, 760), (980, 640), (900, 560), (820, 470), (740, 360), (690, 200)], fill=kara)   # Attika
    d.polygon([(420, 520), (560, 470), (690, 520), (760, 600), (700, 690), (560, 720), (460, 660), (400, 590)], fill=kara)                              # Salamis
    d.polygon([(0, 0), (560, 0), (600, 140), (520, 260), (300, 320), (0, 300)], fill=kara)                                                              # kuzeybatı kıyısı
    ati = (1340, 330); sal = (560, 600)
    d.ellipse((ati[0] - 16, ati[1] - 16, ati[0] + 16, ati[1] + 16), fill=GOLD); d.text((ati[0] + 30, ati[1]), 'ATİNA', font=F(ANT, 64), fill=CREAM, anchor='lm')
    d.ellipse((sal[0] - 16, sal[1] - 16, sal[0] + 16, sal[1] + 16), fill=GOLD); d.text((sal[0], sal[1] + 70), 'SALAMİS', font=F(ANT, 64), fill=CREAM, anchor='mm')
    d.text((900, 900), 'SARONİK KÖRFEZİ', font=F(CARI, 40), fill=(90, 110, 140), anchor='mm')
    a = ease((t - t_rota) / 2.0)
    pts = [ati, (1150, 420), (950, 520), (760, 590), sal]
    # kesikli rota
    tot = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)); hedef = tot * a; acc = 0
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]; L_ = math.dist(p, q)
        for k in range(0, int(L_), 36):
            if acc + k > hedef: break
            u0, u1 = k / L_, min(1, (k + 20) / L_)
            d.line((p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0, p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1), fill=RED, width=8)
        acc += L_
    d.text((W / 2, 110), 'MİLATTAN ÖNCE 404 · OTUZLARIN EMRİ', font=F(FIR, 40), fill=GOLD, anchor='mm')
    return _kamera(fr, t, dur, 1.0, 1.08, .55, .5)


# ---------- 11. büyük soru ----------
def soru(t, dur, metin, alt=None, renk=CREAM):
    fr = Image.new('RGB', (W, H), (6, 7, 12)); d = ImageDraw.Draw(fr)
    a = eout(t / .5)
    f = F(ANT, 170); d.text((W / 2, H / 2 - (40 if alt else 0)), metin, font=f, fill=tuple(int(c * a) for c in renk), anchor='mm')
    if alt: d.text((W / 2, H / 2 + 130), alt, font=F(CARI, 64), fill=tuple(int(c * a) for c in GOLD), anchor='mm')
    return _kamera(fr, t, dur, 1.0, 1.04)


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


KARTLAR = dict(soz=soz, panel=panel, ilan=ilan, kura=kura, odalar=odalar, cumleler=cumleler, oran=oran, cubuklar=cubuklar,
               kitap=kitap, bant=bant, harita=harita, soru=soru)

if __name__ == '__main__' and sys.argv[1:2] == ['deneme']:
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    ornek = [('panel', 2.0, 4, dict(olaylar=[(0, 300), (1.5, 315)])), ('panel_xxx', 1.0, 3, dict(olaylar=[(0, 450)])),
             ('ilan', 1.5, 5, {}), ('kura', 3.0, 4, {}), ('odalar', 2.0, 4, dict(ses=True)),
             ('cumleler', 6.0, 7, dict(kirmizi=5.0, sonuc=(5.5, 'HERKES DURDU'))), ('oran', 3.5, 5, dict(ust='KIRK KİŞİDEN', alt='26 / 40', dolu=26)),
             ('cubuklar', 6, 7, {}), ('kitap', 1, 4, dict(baslik='KUDÜS’TE\nEICHMANN', yazar='HANNAH ARENDT', yil=1963, alt='Kötülüğün sıradanlığı\nüzerine bir rapor')),
             ('bant', 1, 4, {}), ('harita', 3, 4, {}), ('soru', 1, 3, dict(metin='BASAR MIYDIN?', alt='Dürüst ol.'))]
    for ad, t, dur, kw in ornek:
        fn = KARTLAR[ad.split('_')[0]]
        fn(t, dur, **kw).save(os.path.join(KOK, 'out', f'kart_{ad}.png'))
        print('ok', ad)
