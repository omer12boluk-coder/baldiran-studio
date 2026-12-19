# Kayıt 2 · Sadizm: sahne kareleri (koyu tarz, animasyonsuz önizleme).
# Görseller gorsel/k2/ (hepsi kamu malı, kaynaklar KAYNAKLAR.md).
# Kullanım: python3 k2_ornek.py [a1 a2 ...] -> k2-ornek/*.png + hepsi.jpg
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import kinetic as KN
from kinetic import K
import koyu as KY
from koyu import W, H, BG, LINE, STEEL, RED, CREAM, T, F, base, vig, grain, label, cover, darken

B = os.path.dirname(os.path.abspath(__file__))
G2 = os.path.join(B, 'gorsel', 'k2'); OUT = os.path.join(B, 'k2-ornek'); os.makedirs(OUT, exist_ok=True)
DIM = KN.DIM; GOLD = KN.GOLD

def img_(n): return Image.open(os.path.join(G2, n)).convert('RGB')

def credit(img, s):
    label(ImageDraw.Draw(img), (40, H - 30), s, 16, (150, 150, 150), 'ls', 2)

def side_fade(img, x0, x1, left_dark=True):
    """x0..x1 arasında yatay geçiş: soldan (veya sağdan) koyu zemine erir."""
    m = Image.linear_gradient('L').rotate(-90 if left_dark else 90, expand=True).resize((x1 - x0, H))
    band = Image.new('RGBA', (x1 - x0, H), BG + (255,)); band.putalpha(m)
    img.alpha_composite(band, (x0, 0))

def portrait(im, cx, h, box=None):
    """Portreyi yüksekliği h olacak şekilde ölçekleyip (cx) merkezli döndürür."""
    if box: im = im.crop(box)
    s = h / im.height; im = im.resize((round(im.width * s), h), Image.LANCZOS).convert('RGBA')
    return im, cx - im.width // 2

# ---------- a1. Kurt: "Kurt açtır, o kadar." ----------
def a1():
    k = img_('kurt.jpg')
    img = base(); p, x = portrait(k, 1350, 1300, (0, 250, 1440, 1990))
    img.alpha_composite(darken(p, 0.25), (x, -110))
    side_fade(img, 700, 1060, True)
    d = ImageDraw.Draw(img); d.rectangle([0, 0, 700, H], fill=BG + (255,))
    K(img, T, 0, [('Bir kurt', 'n')], (110, 380), 64, 'rise', anchor='l')
    K(img, T, 0, [('ne yaptığını', 'n', DIM), ('bilir.', 'n', DIM)], (110, 470), 52, 'rise', anchor='l')
    K(img, T, 0, [('Kurt', 'b'), ('açtır,', 'b'), ('o kadar.', 'b', RED)], (110, 640), 70, 'rise', anchor='l')
    vig(img, 0.55); credit(img, 'CANIS LUPUS · WIKIMEDIA COMMONS')
    return img

# ---------- a2. "acıyı amaç edinen biri" ----------
def a2():
    img = base((6, 7, 12))
    d = ImageDraw.Draw(img)
    # ince yatay çizgi + ortada kırmızı nokta: amaç
    d.line([(260, 560), (1660, 560)], fill=STEEL, width=2)
    for x in range(260, 1661, 140): d.line([(x, 548), (x, 572)], fill=STEEL, width=2)
    d.ellipse([1652, 552, 1668, 568], fill=RED)
    label(d, (260, 610), 'ARAÇ', 22, DIM, 'la', 6); label(d, (1660, 610), 'AMAÇ', 22, RED, 'ra', 6)
    K(img, T, 0, [('Bizi asıl', 'n'), ('ürperten,', 'n')], (960, 330), 64, 'rise')
    K(img, T, 0, [('acıyı', 'b', RED), ('amaç edinen', 'b'), ('biri.', 'b')], (960, 800), 84, 'rise')
    vig(img, 0.6)
    return img

# ---------- a3. Kazıklı Voyvoda: Ambras portresi ----------
def a3():
    v = img_('vlad_ambras.jpg')
    img = base(); p, x = portrait(v, 1330, 1250, (250, 150, 2780, 3400))
    img.alpha_composite(darken(p, 0.12), (x, -90))
    side_fade(img, max(0, x), max(0, x) + 360, True)
    d = ImageDraw.Draw(img); d.rectangle([0, 0, max(0, x), H], fill=BG + (255,))
    label(d, (110, 300), 'EFLAK VOYVODASI · 1431-1476', 24, LINE, 'la', 5)
    d.line([(110, 335), (520, 335)], fill=RED, width=3)
    K(img, T, 0, [('Kazıklı', 'b')], (105, 470), 120, 'rise', anchor='l')
    K(img, T, 0, [('Voyvoda', 'b', RED)], (105, 600), 120, 'rise', anchor='l')
    K(img, T, 0, [('Üçüncü Vlad', 'si', DIM)], (110, 720), 58, 'rise', anchor='l')
    vig(img, 0.5); credit(img, 'AMBRAS ŞATOSU PORTRESİ · 16. YÜZYIL · KAMU MALI')
    return img

# ---------- a4. 1462: Fatih'in ordusu + kazık ormanı (çizgi, kan yok) ----------
def a4():
    img = base((7, 9, 15))
    m = img_('fatih_bellini.jpg')
    p, x = portrait(m, 330, 1080, (300, 500, 2900, 3900))
    p = ImageOps.grayscale(p.convert('RGB')).convert('RGBA'); p = darken(p, 0.2)
    img.alpha_composite(p, (x, 0)); side_fade(img, x + p.width - 330, x + p.width, False)
    d = ImageDraw.Draw(img)
    # ufuk + kazık ormanı: ince dikey çizgiler, uzaklaştıkça kısa ve sönük
    import random
    rnd = random.Random(4); hy = 820
    d.line([(760, hy), (W, hy)], fill=STEEL, width=2)
    for row, (n, hmin, hmax, col, w) in enumerate([(60, 40, 90, (70, 78, 96), 2), (38, 110, 220, (130, 136, 150), 3), (16, 260, 430, LINE, 4)]):
        for i in range(n):
            xx = rnd.uniform(780, W - 30); hh = rnd.uniform(hmin, hmax); yb = hy + row * 40
            d.line([(xx, yb), (xx + rnd.uniform(-6, 6), yb - hh)], fill=col, width=w)
    K(img, T, 0, [('1462', 'b', RED)], (1300, 220), 150, 'rise')
    K(img, T, 0, [('rivayete göre', 'si', DIM)], (1300, 345), 46, 'rise')
    K(img, T, 0, [('kazıklardan', 'n'), ('bir orman', 'b')], (1300, 425), 60, 'rise')
    label(d, (770, hy + 140), 'FATİH SULTAN MEHMET · GENTILE BELLINI, 1480', 18, (150, 150, 150), 'la', 3)
    vig(img, 0.55)
    return img

# ---------- a5. Alman broşürü, 1499: kazıkların arasında yemek ----------
def a5():
    img = base((10, 11, 15))
    pg = img_('vlad_1499_sayfa.jpg').convert('RGBA')
    s = 980 / pg.height; pg = pg.resize((round(pg.width * s), 980), Image.LANCZOS)
    pr = pg.rotate(1.5, expand=True, resample=Image.BICUBIC)
    shd = Image.new('RGBA', pr.size, (0, 0, 0, 0)); shd.putalpha(pr.getchannel('A').point(lambda v: int(v * 0.7)))
    px = 1250 - pr.width // 2
    img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(25)), (px + 18, 70)); img.alpha_composite(pr, (px, 50))
    d = ImageDraw.Draw(img)
    label(d, (110, 300), 'NÜRNBERG · 1499 · BROŞÜR', 24, LINE, 'la', 5)
    d.line([(110, 335), (470, 335)], fill=RED, width=3)
    K(img, T, 0, [('kazıkların', 'n')], (105, 460), 72, 'rise', anchor='l')
    K(img, T, 0, [('arasında', 'n')], (105, 550), 72, 'rise', anchor='l')
    K(img, T, 0, [('yemek', 'b', RED)], (105, 660), 96, 'rise', anchor='l')
    vig(img, 0.6); credit(img, 'MARKUS AYRER · NÜRNBERG 1499 · KAMU MALI')
    return img

# ---------- a6. Propaganda: düşman baskısı damgası ----------
def a6():
    img = base((10, 11, 15))
    for n, cx, rot, h in [('vlad_bamberg1491.jpg', 640, -4, 820), ('vlad_rosenwald.jpg', 1280, 3, 820)]:
        p = img_(n).convert('RGBA'); s = h / p.height; p = p.resize((round(p.width * s), h), Image.LANCZOS)
        p = darken(p, 0.35).rotate(rot, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(p, (cx - p.width // 2, 110))
    d = ImageDraw.Draw(img)
    # kırmızı damga
    st = Image.new('RGBA', (900, 190), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    ds.rectangle([6, 6, 894, 184], outline=RED + (235,), width=8)
    ds.text((450, 98), 'PROPAGANDA', font=F('b', 120), fill=RED + (235,), anchor='mm')
    st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(st, (960 - st.width // 2, 420 - st.height // 2))
    K(img, T, 0, [('bir kısmı', 'n'), ('düşmanlarının', 'n', DIM), ('propagandasıydı.', 'b')], (960, 990), 52, 'rise')
    vig(img, 0.6); credit(img, 'BAMBERG 1491 · DRACOLE WAJDA, 1500 CİVARI (ROSENWALD KOLEKSİYONU) · KAMU MALI')
    return img

# ---------- a7. "Ama efsane neden bu kadar tuttu?" ----------
def a7():
    img = base((5, 6, 10))
    g = img_('vlad_1499_gravur.jpg'); g = cover(g)
    g = darken(g, 0.82); img.alpha_composite(g)
    K(img, T, 0, [('Ama efsane', 'n'), ('neden', 'n')], (960, 430), 80, 'rise')
    K(img, T, 0, [('bu kadar', 'b'), ('tuttu?', 'b', RED)], (960, 560), 110, 'rise')
    vig(img, 0.7)
    return img

# ---------- a8. Kara Şövalye klibi (yer tutucu: Ömer'in klibi gelecek) ----------
def a8():
    img = base((0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 120], fill=(0, 0, 0)); d.rectangle([0, H - 120, W, H], fill=(0, 0, 0))
    label(d, (960, 470), 'KLİP · KARA ŞÖVALYE (2008) · ALFRED', 26, STEEL, 'mm', 6)
    d.text((960, 900), 'Bazı insanlar sadece dünyanın yanışını izlemek ister.', font=F('n', 44), fill=CREAM, anchor='mm')
    return img

# ---------- a9. Para / güç / kaos ----------
def a9():
    img = base(); d = ImageDraw.Draw(img)
    rows = [('Para', 330), ('Güç', 500)]
    for s, y in rows:
        K(img, T, 0, [(s, 'b', DIM)], (960, y), 110, 'rise')
        f = F('b', 110); tw = f.getlength(s); d.line([(960 - tw / 2 - 30, y + 4), (960 + tw / 2 + 30, y + 4)], fill=RED, width=8)
    label(d, (960, 420), 'İSTEMİYOR', 22, STEEL, 'mm', 8); label(d, (960, 590), 'İSTEMİYOR', 22, STEEL, 'mm', 8)
    K(img, T, 0, [('Yalnızca', 'si', CREAM), ('kaos.', 'b', RED)], (960, 780), 130, 'rise')
    vig(img, 0.6)
    return img

# ---------- a10. Sadizm tanımı ----------
def a10():
    img = base(); d = ImageDraw.Draw(img)
    K(img, T, 0, [('sadizm', 'b')], (960, 380), 190, 'rise')
    label(d, (960, 500), 'İSİM', 22, STEEL, 'mm', 8)
    d.line([(560, 545), (1360, 545)], fill=STEEL, width=2)
    K(img, T, 0, [('Başkasının acısını', 'n')], (960, 640), 60, 'rise')
    K(img, T, 0, [('bile bile', 'b', GOLD), ('ve', 'n'), ('keyifle', 'b', RED), ('istemek.', 'n')], (960, 730), 60, 'rise')
    vig(img, 0.6)
    return img

# ---------- a11. 2013 deneyi: dört iş ----------
def bug(d, cx, cy, s, col):
    d.ellipse([cx - 18 * s, cy - 28 * s, cx + 18 * s, cy + 28 * s], outline=col, width=3)
    d.ellipse([cx - 12 * s, cy - 44 * s, cx + 12 * s, cy - 24 * s], outline=col, width=3)
    for k in (-1, 1):
        for dy in (-10, 4, 18):
            d.line([(cx + k * 18 * s, cy + dy * s), (cx + k * 40 * s, cy + (dy - 10) * s)], fill=col, width=3)

def a11():
    img = base(); d = ImageDraw.Draw(img)
    label(d, (960, 130), 'LABORATUVAR · 2013 · KANADA', 26, LINE, 'mm', 6)
    tasks = [('Buzlu suya', 'el sokmak'), ('Tuvalet', 'temizlemek'), ('İlaçlayıcıya', 'yardım etmek'), ('Böcekleri', 'öğütmek')]
    cw, ch, gap = 380, 420, 40; x0 = 960 - (4 * cw + 3 * gap) // 2; y0 = 280
    for i, (a, b) in enumerate(tasks):
        x = x0 + i * (cw + gap); hot = i == 3; col = RED if hot else STEEL
        d.rectangle([x, y0, x + cw, y0 + ch], outline=col, width=3 if hot else 2)
        label(d, (x + 30, y0 + 40), f'İŞ {i + 1}', 20, col, 'la', 6)
        cx, cy = x + cw // 2, y0 + 190
        if i == 0:
            d.rectangle([cx - 70, cy - 40, cx + 70, cy + 50], outline=LINE, width=3)
            for k in range(3): d.line([(cx - 60, cy - 10 + k * 22), (cx + 60, cy - 10 + k * 22)], fill=STEEL, width=2)
        elif i == 1:
            d.ellipse([cx - 60, cy - 20, cx + 60, cy + 50], outline=LINE, width=3); d.rectangle([cx - 50, cy - 80, cx + 50, cy - 20], outline=LINE, width=3)
        elif i == 2:
            d.rectangle([cx - 30, cy - 50, cx + 30, cy + 60], outline=LINE, width=3); d.line([(cx + 30, cy - 30), (cx + 80, cy - 60)], fill=LINE, width=3)
        else:
            d.polygon([(cx - 80, cy - 60), (cx + 80, cy - 60), (cx + 40, cy + 10), (cx - 40, cy + 10)], outline=RED, width=3)
            d.rectangle([cx - 40, cy + 10, cx + 40, cy + 70], outline=RED, width=3)
            bug(d, cx, cy - 95, 0.8, LINE)
        d.text((x + cw // 2, y0 + ch - 105), a, font=F('n', 36), fill=CREAM if not hot else RED, anchor='mm')
        d.text((x + cw // 2, y0 + ch - 60), b, font=F('b', 36), fill=CREAM if not hot else RED, anchor='mm')
    K(img, T, 0, [('Yaklaşık', 'n'), ('dörtte biri', 'b', RED), ('bunu seçti.', 'n')], (960, 860), 64, 'rise')
    label(d, (960, 950), 'BÖCEKLER ASLINDA ZARAR GÖRMEDİ · GÖNÜLLÜLER BİLMİYORDU', 20, DIM, 'mm', 4)
    vig(img, 0.5); credit(img, 'BUCKELS, JONES, PAULHUS · PSYCHOLOGICAL SCIENCE · 2013')
    return img

# ---------- a12. Gündelik sadizm ----------
def a12():
    img = base(); d = ImageDraw.Draw(img)
    # kalabalık: aynı basit büstler, biri kırmızı kenarlı
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    xs = [260, 560, 860, 1160, 1460, 1760]
    for x in xs: KY.bust(dm, x, 840, 0.62, 255)
    sil = Image.new('RGBA', (W, H), (22, 26, 38, 255)); sil.putalpha(m); img.alpha_composite(sil)
    m2 = Image.new('L', (W, H), 0); KY.bust(ImageDraw.Draw(m2), 1160, 840, 0.62, 255)
    rim = ImageChops_sub(m2.filter(ImageFilter.MaxFilter(7)), m2)
    rl = Image.new('RGBA', (W, H), RED + (0,)); rl.putalpha(rim); img.alpha_composite(rl)
    K(img, T, 0, [('gündelik', 'si', GOLD), ('sadizm', 'b')], (960, 220), 110, 'rise')
    K(img, T, 0, [('Seri katillerde değil,', 'n', DIM)], (960, 360), 52, 'rise')
    K(img, T, 0, [('sıradan insanlarda.', 'b')], (960, 440), 60, 'rise')
    vig(img, 0.55)
    return img

def ImageChops_sub(a, b):
    from PIL import ImageChops
    return ImageChops.subtract(a, b)

ALL = ['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'a9', 'a10', 'a11', 'a12']
if __name__ == '__main__':
    want = sys.argv[1:] or ALL
    for n in want:
        im = globals()[n](); grain(im, 8)
        im.convert('RGB').save(os.path.join(OUT, n + '.png')); print(n)
    ims = [Image.open(os.path.join(OUT, n + '.png')).resize((640, 360)) for n in ALL if os.path.exists(os.path.join(OUT, n + '.png'))]
    sh = Image.new('RGB', (640 * 3 + 40, ((len(ims) + 2) // 3) * 370 + 10), (30, 30, 30))
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 3) * 650, 10 + (i // 3) * 370))
    sh.save(os.path.join(OUT, 'hepsi.jpg'), quality=88)
