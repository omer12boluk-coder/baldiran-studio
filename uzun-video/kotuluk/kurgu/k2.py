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
import kinetic as KN
D_, GO_, RD_ = KN.DIM, KN.GOLD, KN.RED
_BOT = {}
def BOTG(img, k=0.62):
    if k not in _BOT:
        g = Image.linear_gradient('L').resize((W, 380)); l = Image.new('RGBA', (W, 380), (0, 0, 0, 255)); l.putalpha(g.point(lambda p: int(p * k))); _BOT[k] = l
    img.alpha_composite(_BOT[k], (0, H - 380))
def CAPS(img, t, L, grad=True):
    # açılıştaki gibi alt yazı: kutusuz, önemli kelime renkli
    if grad: BOTG(img)
    for a0, a1, parts in L: KN.K(img, t, a0, parts, (960, 955), 58, 'rise', 0.1, t_out=a1)
def FIT(im, w, h, fy=0.5):
    # cover: kutuyu doldur, dikeyde fy hizası
    s_ = max(w / im.width, h / im.height); im = im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h)).convert('RGBA')
def JOKBAR():
    # klibin ilk karesi; üst etiket ve alt yazı şeritleri temizlenir
    im = clip_frame(0.5).copy(); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 174], fill=(0, 0, 0, 255)); d.rectangle([0, 872, W, H], fill=(0, 0, 0, 255)); return im
def FULL(key, name, focus=None, dark=0.12, sat=0.9):
    return BG(key, I(name), blur=0, dark=dark, sat=sat, focus=focus)
def _pp():
    im = BL('bkurt', I('kurt.jpg'), focus=(0, 330, 1440, 1140)).copy(); panel(im, (240, 150, 1680, 930)); hair(im, 240, 240, 1680, 50); return im

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < DUR else S[-1]
    n, a, b = sc
    if n == 'kurt':
        img = push(BG('kurt', I('kurt.jpg'), blur=0, dark=0.1, sat=0.9, focus=(0, 330, 1440, 1140)), t, a, b, 1.0, 1.06, 0.8, 0.4)
        CAPS(img, t, [(0.3, 2.6, [('Ama bilmek de tek başına', 'n', D_), ('yetmiyor.', 'b')]),
                      (2.8, 6.0, [('Bir kurt, kuzuyu parçalarken', 'n'), ('ne yaptığını bilir.', 'b', GO_)]),
                      (6.1, 8.2, [('Yine de kimse ona', 'n'), ('kötü', 'b', RD_), ('demez.', 'n')]),
                      (8.3, 10.0, [('Kurt', 'n'), ('açtır,', 'b', GO_), ('o kadar.', 'n', D_)])])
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
        img = push(FULL('vladF', 'vlad_ambras.jpg', focus=(0, 450, 3033, 2156)), t, a, b, 1.0, 1.05, 0.5, 0.35)
        CAPS(img, t, [(0.2, 3.2, [('Kazıklı', 'b', RD_), ('Voyvoda.', 'b')]),
                      (3.3, 6.0, [('Eflak\'ın hükümdarı,', 'n', D_), ('Üçüncü Vlad.', 'b')]),
                      (6.1, 9.0, [('Düşmanlarını', 'n'), ('kazığa', 'b', RD_), ('oturttuğu için bu adla anılıyor.', 'n')])])
        credit(img, 'AMBRAS ŞATOSU PORTRESİ · 16. YÜZYIL · KUNSTHISTORISCHES MUSEUM')
    elif n == 'y1462':
        img = push(BG('1462', I('kazik_ormani_papa1617.jpg'), blur=0, dark=0.12, sat=0.6, focus=(0, 110, 1160, 762)), t, a, b, 1.0, 1.07, 0.15, 0.3)
        CAPS(img, t, [(0.2, 4.7, [('Bin dört yüz altmış ikide', 'b', GO_), ('Fatih Sultan Mehmet\'in ordusu Eflak\'a girdiğinde,', 'n')]),
                      (4.8, 7.7, [('rivayete göre karşısında', 'n', D_), ('kazıklardan bir orman', 'b', RD_), ('buldu.', 'n')]),
                      (7.8, 9.2, [('Binlerce', 'n'), ('ceset.', 'b', RD_)])])
        credit(img, 'TEMSİLÎ · GEORG HUFNAGEL GRAVÜRÜ, PÁPA · 1617')
    elif n == 'brosur':
        img = push(BG('brF', I('vlad_1499_gravur.jpg'), blur=0, dark=0.08, sat=1.0, focus=(0, 230, 1194, 902)), t, a, b, 1.0, 1.07, 0.5, 0.4)
        CAPS(img, t, [(0.2, 3.0, [('Dönemin', 'n', D_), ('Alman broşürleri', 'b', GO_)]),
                      (3.1, 6.2, [('onu kazıkların arasında', 'n'), ('yemek yerken', 'b', RD_), ('çizdi.', 'n')])])
        credit(img, 'MARKUS AYRER BASKISI · NÜRNBERG · 1499')
    elif n == 'prop':
        img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        for k_, (nm, x0, at) in enumerate([('vlad_bamberg1491.jpg', 0, a), ('vlad_rosenwald.jpg', 960, a + 0.5)]):
            u = A(t, at, 0.6)
            if u > 0:
                im = C('pr' + nm, lambda nm=nm: FIT(I(nm), 960, H, 0.25))
                img.paste(Image.blend(Image.new('RGBA', im.size, (0, 0, 0, 255)), im, u), (x0, 0))
        CAPS(img, t, [(0.2, 5.4, [('Bu hikâyelerin bir kısmı,', 'n'), ('düşmanlarının', 'n', D_), ('propagandasıydı.', 'b', RD_)])])
        credit(img, 'BAMBERG 1491 · DRACOLE WAJDA, 1500 CİVARI · KAMU MALI')
    elif n in ('efsane', 'korku'):
        img = push(BG('efsF', I('vlad_1499_gravur.jpg'), blur=0, dark=0.25, sat=0.0), t, 45.4, 54.6, 1.0, 1.08)
        CAPS(img, t, [(45.6, 48.9, [('Ama efsane neden', 'n'), ('bu kadar tuttu?', 'b', GO_)]),
                      (49.2, 51.6, [('Çünkü hepimizin', 'n', D_), ('korktuğu', 'b', RD_), ('şeyi anlatıyor:', 'n', D_)]),
                      (51.7, 54.4, [('Başkasının acısını izlemekten', 'n'), ('zevk alan', 'b', RD_), ('birini.', 'n')])])
    elif n == 'alfred':
        img = C('jokS', lambda: JOKBAR()).copy()
        CAPS(img, t, [(a + 0.2, None, [('Kara Şövalye\'de', 'n', D_), ('Alfred,', 'b', GO_), ('Joker için şöyle der:', 'n')])])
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
        img = push(BG('sonC', CAB(), blur=0, dark=0.2, sat=0.9, focus=(500, 300, 2900, 1650)), t, a, b, 1.0, 1.05)
        CAPS(img, t, [(a + 0.2, None, [('Ama', 'n'), ('tek yüzü', 'b', GO_), ('bu mu?', 'n')])])
    # sahne geçişi: kısa kararma
    k = min(ss((t - a) / 0.35) if a > 0 else 1.0, 1 - ss((t - (b - 0.35)) / 0.35))
    if n == 'klip': k = 1.0
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    if GECICI and n not in ('klip',):
        for s0, s1, s in NAR:
            if s0 <= t < s1:
                al = int(150 * min(1, (t - s0) / 0.2, (s1 - t) / 0.2)); text(img, (960, 1040), s, 22, FAINT, 'Regular', 'mm', 0, al)
    return img.convert('RGB')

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
