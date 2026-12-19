# Kötülük videosu, KAYIT 2 (Sadizm), ferah tarz. Ömer'in sesi henüz yok: zamanlama tahmini (TIMING),
# altta geçici anlatım satırı (GECICI=1). Ses gelince TIMING ses satırlarına göre güncellenir.
# Kullanım: python3 k2.py [a b out]  -> k2_video.mp4
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
from ferah import *

FPS = 24
G2 = os.path.join(B, 'gorsel', 'k2')
GECICI = os.environ.get('GECICI', '0') == '1'  # Ömer: alttaki küçük yazılar kalksın
_c = {}
def C(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def I(n): return C('i' + n, lambda: Image.open(os.path.join(G2, n)).convert('RGB'))
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3

# ---- sahne zamanları (saniye, Kayıt 2 içinde) ----
S = [('kurt', 0.0, 10.2), ('amac', 10.2, 15.4), ('vlad', 15.4, 24.6), ('y1462', 24.6, 33.8), ('brosur', 33.8, 40.0),
     ('prop', 40.0, 45.4), ('efsane', 45.4, 49.0), ('korku', 49.0, 54.6), ('alfred', 54.6, 57.6), ('klip', 57.6, 62.6),
     ('kaos', 62.6, 68.0), ('sadizm', 68.0, 76.0), ('nadir', 76.0, 79.2), ('deney', 79.2, 103.0), ('gundelik', 103.0, 111.0),
     ('son', 111.0, 114.0)]
DUR = S[-1][2]
# geçici anlatım (prompter'dan), Ömer'in kaydı gelince silinir
NAR = [(0.3, 2.6, 'Ama bilmek de tek başına yetmiyor.'), (2.8, 6.0, 'Bir kurt, kuzuyu parçalarken ne yaptığını bilir.'),
       (6.1, 8.2, 'Yine de kimse ona kötü demez.'), (8.3, 10.0, 'Kurt açtır, o kadar.'),
       (10.4, 15.2, 'Bizi asıl ürperten, acıyı amaç edinen biri.'),
       (15.6, 18.6, 'Kazıklı Voyvoda. Eflak\'ın hükümdarı, Üçüncü Vlad.'), (18.8, 24.3, 'Düşmanlarını kazığa oturttuğu için, bu adla anılıyor.'),
       (24.8, 29.3, 'Bin dört yüz altmış ikide Fatih Sultan Mehmet\'in ordusu Eflak\'a girdiğinde,'),
       (29.4, 32.3, 'rivayete göre karşısında kazıklardan bir orman buldu.'), (32.4, 33.6, 'Binlerce ceset.'),
       (34.0, 39.8, 'Dönemin Alman broşürleri, onu kazıkların arasında yemek yerken çizdi.'),
       (40.2, 45.2, 'Bu hikâyelerin bir kısmı, düşmanlarının propagandasıydı.'), (45.6, 48.8, 'Ama efsane neden bu kadar tuttu?'),
       (49.2, 54.4, 'Çünkü hepimizin korktuğu şeyi anlatıyor: Başkasının acısını izlemekten zevk alan birini.'),
       (54.8, 57.4, 'Kara Şövalye\'de Alfred, Joker için şöyle der:'),
       (62.8, 67.8, 'Para istemiyor. Güç istemiyor. Yalnızca kaos.'),
       (68.2, 73.4, 'Buna sadizm diyoruz. Başkasının acısını bile bile, ve keyifle istemek.'), (73.6, 75.8, 'Kötülüğün en tanıdık yüzü bu.'),
       (76.2, 79.0, 'Ve sandığımız kadar nadir de değil.'),
       (79.4, 84.0, 'İki bin on üçte Kanadalı psikologlar, gönüllülere bir laboratuvarda dört iş önerdi.'),
       (84.1, 89.6, 'Buzlu suya el sokmak, tuvalet temizlemek, bir böcek ilaçlayıcısına yardım etmek,'),
       (89.7, 92.4, 'ya da canlı böcekleri, küçük bir öğütme makinesine atmak.'),
       (92.6, 96.2, 'Böcekler aslında hiç zarar görmedi. Ama gönüllüler bunu bilmiyordu.'),
       (96.4, 102.8, 'Yaklaşık dörtte biri, böcekleri öğütmeyi seçti. Bir kısmı da bundan keyif aldığını söyledi.'),
       (103.2, 110.8, 'Araştırmacılar buna gündelik sadizm dedi. Seri katillerde değil, sıradan insanlarda.'),
       (111.2, 113.6, 'Ama tek yüzü bu mu?')]

def A(t, a, d=0.6): return ss((t - a) / d)
def T(img, t, a, xy, s, size, col=WHITE, w='Light', anchor='mm', track=0, caps=False, d=0.7, rise=14, alpha=255):
    u = A(t, a, d)
    if u <= 0: return
    text(img, (xy[0], xy[1] + (1 - eo((t - a) / d)) * rise), s, size, col, w, anchor, track, int(alpha * u), caps)
def TT(img, t, a, e, xy, s, size, col=WHITE, w='Light', anchor='mm', track=0, d=0.7, rise=14, alpha=255):
    # a'da gelir, e'de söner
    T(img, t, a, xy, s, size, col, w, anchor, track, d=d, rise=rise, alpha=int(alpha * (1 - A(t, e - 0.45, 0.45))))
def REVEAL(img, sharp, t, a0, d=1.3):
    # yazı + bulanıklık yavaşça gider, resmin kendisi görünür
    r = ss((t - a0) / d)
    return img if r <= 0 else Image.blend(img, sharp, r)
def CAP(img, t, a, cx, y, s):
    # tablonun adı: resmin hemen altında, ortalı
    T(img, t, a, (cx, y), s, 20, FAINT, 'Regular', 'mm', 1, rise=0)
def H_(img, t, a, x0, y, x1, alpha=110, d=0.9, col=WHITE):
    u = eo((t - a) / d)
    if u <= 0: return
    cx = (x0 + x1) / 2; hw = (x1 - x0) / 2 * u; hair(img, cx - hw, y, cx + hw, alpha, col)
def DIV(img, t, a, cx, y, half=300, label=None, size=26):
    u = eo((t - a) / 0.9)
    if u <= 0: return
    if label:
        g = tw(label, size, 'Regular', 3) / 2 + 28
        text(img, (cx, y), label, size, WHITE, 'Regular', 'mm', 3, int(255 * A(t, a + 0.2)))
        hair(img, cx - g - (half - g) * u, y, cx - g); hair(img, cx + g, y, cx + g + (half - g) * u)
    else:
        hair(img, cx - 14 - (half - 14) * u, y, cx - 14); hair(img, cx + 14, y, cx + 14 + (half - 14) * u)
        diamond(img, cx, y, 5, WHITE, False, int(220 * u))
def push(base, t, a, b, z0=1.0, z1=1.05, fx=0.5, fy=0.5):
    z = z0 + (z1 - z0) * ss((t - a) / (b - a)); cw, ch = W / z, H / z
    x0 = (W - cw) * fx; y0 = (H - ch) * fy
    return base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def JOKER():
    # Alfred klibinin ilk karesi (Joker'in ekrandaki yüzü), bulanık zemin için
    return C('joker', lambda: clip_frame(0.5).convert('RGB'))
def CAB():
    return C('cab', lambda: Image.open(os.path.join(B, 'cabanel.jpg')).convert('RGB'))
def BL(key, im, **k):
    # görselsiz yazı sahneleri: konuya bağlı bir görselin bulanık, koyu hâli (doku olarak)
    kw = dict(blur=40, dark=0.66, sat=0.45); kw.update(k); return BG(key, im, **kw)
def PLAIN(key):
    # görselsiz yazı sahneleri: sahte bulanık resim yok, sade koyu zemin, ortada hafif aydınlık
    def mk():
        im = Image.new('RGBA', (W, H), (11, 12, 15, 255)); m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).ellipse([360, 140, 1560, 940], fill=255)
        lit = Image.new('RGBA', (W, H), (30, 32, 38, 255)); lit.putalpha(m.filter(ImageFilter.GaussianBlur(260))); im.alpha_composite(lit)
        return im
    return C(key, mk)
def GRAD(img, side='left', frac=0.62, k=0.92):
    # görsel keskin kalır, yazının olduğu taraf koyulaşır
    if side in ('left', 'right'):
        g = Image.linear_gradient('L').rotate(-90 if side == 'left' else 90, expand=True).resize((int(W * frac), H))
        lay = Image.new('RGBA', g.size, (8, 9, 12, 255)); lay.putalpha(g.point(lambda p: int(p * k)))
        img.alpha_composite(lay, (0 if side == 'left' else W - g.width, 0))
    else:
        g = Image.linear_gradient('L').resize((W, int(H * frac)))
        lay = Image.new('RGBA', g.size, (8, 9, 12, 255)); lay.putalpha(g.point(lambda p: int(p * k)))
        img.alpha_composite(lay, (0, H - g.height))
def SPOT(img, k=0.6):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([300, 300, 1620, 800], fill=255)
    lay = Image.new('RGBA', (W, H), (6, 7, 10, 255)); lay.putalpha(m.filter(ImageFilter.GaussianBlur(140)).point(lambda p: int(p * k)))
    img.alpha_composite(lay)
def BG(key, *a, **k):
    def mk():
        im = bg(*a, **k); vig(im); return im
    return C(key, mk)
def PANEL(key, base_key, *a, **k):
    def mk():
        im = BG(base_key, *a, **k).copy(); panel(im, (240, 150, 1680, 930)); hair(im, 240, 240, 1680, 50); return im
    return C(key, mk)
def INSET(img, t, a, im, box, **k):
    u = A(t, a, 0.8)
    if u <= 0: return
    lay = img.copy(); inset(lay, im, box, **k)
    img.alpha_composite(Image.blend(img, lay, u) if u < 1 else lay) if False else None
    if u >= 1: img.paste(lay, (0, 0))
    else: img.paste(Image.blend(img, lay, u), (0, 0))

def BOCEK():
    # böcek levhası, ters çevrilip koyulaştırılmış: koyu zeminde ince çizgiler
    def mk():
        from PIL import ImageOps
        im = ImageOps.invert(I('bocek_levha.jpg')).crop((0, 300, 1817, 1322))
        return BG('bocekb', im, blur=3, dark=0.72, sat=0.0)
    return C('bocek', mk)
def _pp():
    im = BL('bkurt', I('kurt.jpg'), focus=(0, 330, 1440, 1140)).copy(); panel(im, (240, 150, 1680, 930)); hair(im, 240, 240, 1680, 50); return im

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < S[-1][2] else S[-1]
    n, a, b = sc
    if n == 'kurt':
        img = push(BG('kurt', I('kurt.jpg'), blur=0, dark=0.12, sat=0.9, focus=(0, 330, 1440, 1140)), t, a, b, 1.0, 1.06, 0.8, 0.4)
        GRAD(img, 'left', 0.66, 0.95)
        T(img, t, 0.4, (130, 380), 'Bir kurt, kuzuyu parçalarken', 34, SOFT, 'Light', 'lm')
        T(img, t, 1.0, (130, 430), 'ne yaptığını bilir.', 34, SOFT, 'Light', 'lm')
        T(img, t, 5.8, (124, 560), 'KURT AÇTIR', 110, WHITE, 'Light', 'lm', 12, d=1.0)
        u = eo((t - 6.6) / 0.9)
        if u > 0: hair(img, 130, 650, 130 + 420 * u, 130)
        T(img, t, 8.4, (130, 710), 'o kadar.', 36, SOFT, 'Light', 'lm')
        credit(img, 'CANIS LUPUS · WIKIMEDIA COMMONS')
    elif n == 'amac':
        img = push(BL('bamac', I('vlad_1499_gravur.jpg'), sat=0.0), t, a, b, 1.0, 1.03)
        T(img, t, a + 0.2, (960, 330), 'Bizi asıl ürperten,', 34, SOFT)
        u = eo((t - a - 1.2) / 2.2)
        if u > 0:
            hair(img, 660, 540, 1260, 120)
            for x in range(660, 1261, 60): vhair(img, x, 534, 546, 90)
            diamond(img, 660 + 600 * u, 540, 9, RED, True, 255)
            text(img, (660, 590), 'ARAÇ', 20, FAINT, 'Regular', 'mm', 6, int(255 * cl(u * 3)))
            text(img, (1260, 590), 'AMAÇ', 20, RED, 'Regular', 'mm', 6, int(255 * cl(u * 3)))
        T(img, t, a + 2.6, (960, 740), 'ACIYI AMAÇ EDİNEN BİRİ', 72, WHITE, 'Light', 'mm', 10, d=1.0)
    elif n == 'vlad':
        img = PANEL('vladp', 'vladb', I('vlad_ambras.jpg'), blur=36, dark=0.55).copy()
        text(img, (300, 205), 'EFLAK', 20, SOFT, 'Regular', 'lm', 4)
        text(img, (960, 205), 'HÜKÜMDARLAR', 20, FAINT, 'Regular', 'mm', 4)
        text(img, (1620, 205), '1431 – 1476', 20, FAINT, 'Regular', 'rm', 4)
        INSET(img, t, a + 0.3, I('vlad_ambras.jpg'), (1040, 290, 1580, 880))
        DIV(img, t, a + 0.5, 640, 380, 300, 'KAZIKLI VOYVODA', 30)
        T(img, t, a + 1.8, (640, 470), 'Üçüncü Vlad', 54)
        T(img, t, a + 3.6, (640, 560), 'Düşmanlarını kazığa oturttuğu için', 28, SOFT)
        T(img, t, a + 4.4, (640, 602), 'bu adla anılıyor.', 28, SOFT)
        CAP(img, t, a + 1.2, 1310, 905, 'Ambras Şatosu portresi · 16. yüzyıl')
    elif n == 'y1462':
        img = push(BG('1462', I('kazik_ormani_papa1617.jpg'), blur=0, dark=0.18, sat=0.6, focus=(0, 110, 1160, 762)), t, a, b, 1.0, 1.07, 0.15, 0.3)
        GRAD(img, 'bottom', 0.72, 0.99)
        T(img, t, a + 0.3, (960, 640), 'RİVAYETE GÖRE', 22, SOFT, 'Regular', 'mm', 8)
        T(img, t, a + 0.6, (960, 740), '1462', 150, WHITE, 'ExtraLight', 'mm', 18, d=1.2)
        T(img, t, a + 1.9, (960, 860), 'Fatih Sultan Mehmet\'in ordusu Eflak\'a girdiğinde,', 32, SOFT)
        T(img, t, a + 4.9, (960, 912), 'karşısında kazıklardan bir orman buldu.', 32)
        T(img, t, a + 7.8, (960, 985), 'binlerce ceset', 24, RED, 'Regular', 'mm', 6)
        credit(img, 'TEMSİLÎ · GEORG HUFNAGEL GRAVÜRÜ, PÁPA · 1617')
    elif n == 'brosur':
        img = PANEL('brp', 'brb', I('vlad_1499_gravur.jpg'), blur=30, dark=0.62, sat=0.3).copy()
        text(img, (300, 205), 'BROŞÜRLER', 20, SOFT, 'Regular', 'lm', 4)
        text(img, (1620, 205), 'NÜRNBERG · 1499', 20, FAINT, 'Regular', 'rm', 4)
        INSET(img, t, a + 0.2, I('vlad_1499_sayfa.jpg'), (300, 290, 745, 880), sat=1, dark=0.0)
        DIV(img, t, a + 0.4, 1240, 400, 330, 'DÖNEMİN ALMAN BROŞÜRLERİ', 26)
        T(img, t, a + 1.6, (1240, 500), 'Onu kazıkların arasında', 44)
        T(img, t, a + 2.6, (1240, 560), 'yemek yerken çizdi.', 44)
        CAP(img, t, a + 1.0, 522, 905, 'Markus Ayrer baskısı · Nürnberg, 1499')
    elif n == 'prop':
        img = BG('propb', I('vlad_bamberg1491.jpg'), blur=36, dark=0.62, sat=0.3).copy()
        INSET(img, t, a + 0.1, I('vlad_bamberg1491.jpg'), (560, 150, 900, 690), sat=0.8, dark=0.15)
        INSET(img, t, a + 0.5, I('vlad_rosenwald.jpg'), (1020, 150, 1360, 690), sat=0.8, dark=0.15)
        T(img, t, a + 1.2, (960, 880), 'Bu hikâyelerin bir kısmı,', 30, SOFT)
        u = A(t, a + 2.4, 0.25)
        if u > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle([700, 752, 1220, 818], outline=RED + (int(230 * u),), width=2)
            img.alpha_composite(lay); text(img, (960, 786), 'PROPAGANDA', 40, RED, 'Regular', 'mm', 14, int(255 * u))
        T(img, t, a + 2.6, (960, 930), 'düşmanlarının propagandasıydı.', 38)
        credit(img, 'BAMBERG 1491 · DRACOLE WAJDA, 1500 CİVARI · KAMU MALI')
    elif n in ('efsane', 'korku'):
        img = push(BG('efs', I('vlad_1499_gravur.jpg'), blur=0, dark=0.55, sat=0.0), t, 45.4, 54.6, 1.0, 1.08); SPOT(img, 0.75)
        if n == 'efsane':
            T(img, t, a + 0.2, (960, 460), 'Ama efsane', 40, SOFT)
            T(img, t, a + 1.0, (960, 560), 'NEDEN BU KADAR TUTTU?', 84, WHITE, 'Light', 'mm', 10, d=1.0)
            DIV(img, t, a + 1.8, 960, 660, 220)
        else:
            T(img, t, a + 0.2, (960, 430), 'Hepimizin korktuğu şey:', 34, SOFT)
            T(img, t, a + 2.0, (960, 540), 'BAŞKASININ ACISINI İZLEMEKTEN', 58, WHITE, 'Light', 'mm', 8, d=1.0)
            T(img, t, a + 3.0, (960, 625), 'ZEVK ALAN BİRİ', 58, RED, 'Light', 'mm', 8, d=1.0)
    elif n == 'alfred':
        img = BL('bkaos', JOKER(), dark=0.62, sat=0.6).copy()
        T(img, t, a + 0.2, (960, 500), 'KARA ŞÖVALYE · 2008', 24, FAINT, 'Regular', 'mm', 8)
        T(img, t, a + 0.6, (960, 570), 'Alfred, Joker için', 40, SOFT)
    elif n == 'klip':
        img = C('kclip', lambda: None)
        img = clip_frame(t - a)
    elif n == 'kaos':
        img = push(BL('bkaos', JOKER(), dark=0.62, sat=0.6), t, a, b, 1.0, 1.04)
        for k, (s_, x, at) in enumerate([('PARA', 700, a + 0.2), ('GÜÇ', 1220, a + 1.4)]):
            T(img, t, at, (x, 380), s_, 84, SOFT, 'Light', 'mm', 14, alpha=200)
            u = eo((t - at - 0.6) / 0.4); wd = tw(s_, 84, 'Light', 14) / 2 + 24
            if u > 0: hair(img, x - wd, 382, x - wd + 2 * wd * u, 220, RED, 3)
            T(img, t, at + 0.3, (x, 460), 'istemiyor', 30, SOFT, 'Regular', 'mm', 4)
        H_(img, t, a + 2.6, 760, 560, 1160, 70)
        T(img, t, a + 2.7, (960, 640), 'yalnızca', 34, SOFT)
        T(img, t, a + 3.0, (960, 740), 'KAOS', 140, WHITE, 'Light', 'mm', 22, d=1.0)
        # sonda bulanıklık ve yazı gider, Joker'in kendisi görünür (klipteki ekran, alt yazısız kırpım)
        img = REVEAL(img, push(BG('jokn', JOKER(), blur=0, dark=0.1, sat=0.9, focus=(320, 175, 1560, 870)), t, a, b, 1.0, 1.04), t, a + 3.6, 1.0)
    elif n == 'sadizm':
        img = push(BL('bsad', I('vlad_ambras.jpg'), focus=(250, 600, 2780, 2023)), t, a, b, 1.0, 1.04)
        T(img, t, a + 0.4, (960, 420), 'SADİZM', 150, WHITE, 'ExtraLight', 'mm', 24, d=1.2)
        DIV(img, t, a + 1.2, 960, 540, 300)
        T(img, t, a + 1.8, (960, 620), 'Başkasının acısını', 38, SOFT)
        T(img, t, a + 3.0, (960, 680), 'bile bile ve keyifle istemek.', 38)
        T(img, t, a + 5.6, (960, 800), 'KÖTÜLÜĞÜN EN TANIDIK YÜZÜ', 22, FAINT, 'Regular', 'mm', 8)
        img = REVEAL(img, push(BG('sadS', I('vlad_ambras.jpg'), blur=0, dark=0.12, sat=0.9, focus=(250, 600, 2780, 2023)), t, a, b, 1.0, 1.04), t, a + 6.0, 1.3)
    elif n == 'nadir':
        img = BL('bkurt', I('kurt.jpg'), focus=(0, 330, 1440, 1140)).copy()
        T(img, t, a + 0.2, (960, 520), 'Ve sandığımız kadar', 40, SOFT)
        T(img, t, a + 1.0, (960, 600), 'NADİR DEĞİL', 72, WHITE, 'Light', 'mm', 12, d=1.0)
        img = REVEAL(img, BG('kurt', I('kurt.jpg'), blur=0, dark=0.12, sat=0.9, focus=(0, 330, 1440, 1140)), t, a + 1.9, 1.1)
    elif n == 'deney':
        img = C('dep', lambda: _pp()).copy()
        text(img, (300, 205), 'LABORATUVAR', 20, SOFT, 'Regular', 'lm', 4)
        text(img, (1620, 205), 'KANADA · 2013', 20, FAINT, 'Regular', 'rm', 4)
        u = eo((t - a - 0.3) / 1.0)
        if u > 0: vhair(img, 860, 290, 290 + 590 * u, 60)
        T(img, t, a + 1.0, (300, 330), 'DÖRT İŞ', 20, FAINT, 'Regular', 'lm', 4, rise=0)
        opts = [('Buzlu suya el sokmak', 84.1), ('Tuvalet temizlemek', 85.6), ('İlaçlayıcıya yardım etmek', 87.0), ('Böcekleri öğütmek', 89.7)]
        sel = A(t, 96.4, 0.5)
        for i, (s, at) in enumerate(opts):
            y = 420 + i * 90; on = i == 3
            al = 255 if (on and sel > 0) or t < 96.4 else int(255 - 80 * sel)
            T(img, t, at, (800, y), s, 28, WHITE if (on and sel > 0) or t < 96.4 else FAINT, 'Regular' if on and sel > 0 else 'Light', 'rm', 0, rise=0, alpha=al)
            if on and sel > 0: diamond(img, 830, y, 6, RED, True, int(255 * sel))
        DIV(img, t, 96.4, 1270, 400, 330, 'SONUÇ', 26)
        T(img, t, 96.8, (1270, 500), 'Yaklaşık dörtte biri', 46)
        T(img, t, 97.8, (1270, 560), 'böcekleri öğütmeyi seçti.', 46)
        H_(img, t, 92.6, 1000, 650, 1540, 60)
        T(img, t, 92.6, (1270, 710), 'Böcekler aslında zarar görmedi.', 24, FAINT, 'Regular')
        T(img, t, 94.4, (1270, 748), 'Gönüllüler bunu bilmiyordu.', 24, FAINT, 'Regular')
        T(img, t, 100.0, (1270, 820), 'bir kısmı keyif aldığını söyledi', 22, RED, 'Regular', 'mm', 3)
        credit(img, 'BUCKELS, JONES, PAULHUS · PSYCHOLOGICAL SCIENCE · 2013')
    elif n == 'gundelik':
        img = push(BL('bgun', I('aman_elciler.jpg')), t, a, b, 1.0, 1.05)
        T(img, t, a + 0.2, (960, 380), 'ARAŞTIRMACILAR BUNA', 22, SOFT, 'Regular', 'mm', 8)
        T(img, t, a + 1.0, (960, 500), 'GÜNDELİK SADİZM', 110, WHITE, 'Light', 'mm', 14, d=1.2)
        T(img, t, a + 2.2, (960, 595), 'dedi.', 32, SOFT)
        DIV(img, t, a + 3.0, 960, 660, 300)
        T(img, t, a + 3.4, (960, 735), 'Seri katillerde değil, sıradan insanlarda.', 34)
    else:  # son
        img = push(BL('bson', CAB(), dark=0.7, focus=(500, 300, 2900, 1650)), t, a, b, 1.0, 1.05)
        T(img, t, a + 0.3, (960, 540), 'Ama tek yüzü bu mu?', 48, WHITE, d=1.0)
    # sahne geçişi: kısa kararma
    k = min(ss((t - a) / 0.35) if a > 0 else 1.0, 1 - ss((t - (b - 0.35)) / 0.35))
    if n == 'klip': k = 1.0
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    if GECICI and n not in ('klip',):
        for s0, s1, s in NAR:
            if s0 <= t < s1:
                al = int(150 * min(1, (t - s0) / 0.2, (s1 - t) / 0.2)); text(img, (960, 1040), s, 22, FAINT, 'Regular', 'mm', 0, al)
    return img.convert('RGB')

# Ömer'in kaydı (zaman2.py): yeni zaman -> eski görsel zamanı. Görseller aynı, yalnız zamanlama sese oturur.
import json as _json, numpy as _np
_Z = os.path.join(B, 'zaman2.json')
ZM = _json.load(open(_Z)).get('k2') if os.path.exists(_Z) else None
if ZM:
    _NW, _OD = zip(*ZM['anchors'])
    def M(tn): return float(_np.interp(tn, _NW, _OD))
    def MINV(to): return float(_np.interp(to, _OD, _NW))
    KOPRU = ZM.get('KOPRU', 0.0)   # 19 Ara: K1'den köprü cümlesi (y728), K2'nin başında kendi sahnesi
    def MINV(to): return KOPRU + float(_np.interp(to, _OD, _NW))
    _frame_eski = frame
    def kopru_frame(t):
        import kinetic as KN
        img = push(BL('kopru', Image.open(os.path.join(B, 'gorsel', 'antakya_gece.jpg')).convert('RGB').crop((0, 170, 2880, 1620)), dark=0.74, sat=0.3), t, 0, KOPRU, 1.0, 1.04)
        g = 1 - A(t, 3.45, 0.3)
        if g > 0:
            T(img, t, 0.5, (960, 450), 'Demek ki kötülük için', 40, SOFT, alpha=int(255 * g))
            KN.K(img, t, 1.84, [('bilerek', 'b', KN.GOLD), ('yapmak gerekiyor.', 'n')], (960, 550), 60, 'rise', 0.12)
        if t >= 3.45:
            T(img, t, 4.3, (960, 470), 'Ama bilmek de', 44, WHITE)
            KN.K(img, t, 5.0, [('tek başına', 'n'), ('yetmiyor.', 'b', RED)], (960, 570), 64, 'rise', 0.12)
        k = min(ss(t / 0.45), 1 - ss((t - (KOPRU - 2.2)) / 0.9))   # 20 Ara: yazıdan sonra kararır, ~1,3 sn siyah (kurt yeni bölüm gibi)
        if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
        return img.convert('RGB')
    def frame(t):
        if t < KOPRU: return kopru_frame(t)
        im = _frame_eski(M(t - KOPRU)); u = ss((t - KOPRU) / 0.5)
        return im if u >= 1 else Image.blend(Image.new('RGB', im.size, (0, 0, 0)), im.convert('RGB'), u)
    DUR = KOPRU + ZM['END']

_clip = {}
def clip_frame(tc):
    i = min(int(tc * FPS), 119)
    if 'f' not in _clip:
        p = os.path.join(B, 'klip', 'H_alfred.mp4')
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (W * H * 3)
        _clip['f'] = [Image.frombytes('RGB', (W, H), raw[k * W * H * 3:(k + 1) * W * H * 3]) for k in range(n)]
    fr = _clip['f']; return fr[min(i, len(fr) - 1)].convert('RGBA')

if __name__ == '__main__':
    out = os.path.join(B, 'k2_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
